"""play_run(run=...):從讀回來的 Run 接續。"""
import random

import pytest

from core.content import MAP_DATA
from core.policies import greedy_policy
from core.run import Run
from core.savegame import load_run
from ui import cli
from ui.cli import format_resume, play_run

BATTLE = {"type": "battle", "encounter": "easy"}
REST = {"type": "rest"}


class Crash(Exception):
    """模擬斷線 / 當機"""


def skip(prompt=""):
    return "0"


@pytest.fixture
def three_layer(monkeypatch):
    """戰鬥 -> 休息 -> 戰鬥;每層只有一個節點,不需要選路線"""
    monkeypatch.setitem(MAP_DATA, "test", [[BATTLE], [REST], [BATTLE]])
    return "test"


def test_resume_continues_from_the_run_state(three_layer):
    run = Run(map_name=three_layer)
    run.node_index = 1
    run.hp = 40
    lines = []
    result = play_run(seed=0, input_fn=skip, print_fn=lines.append,
                      policy=greedy_policy, run=run)
    assert result is run                      # 直接修改並回傳傳入的 Run
    assert run.is_cleared and run.battles_won == 1   # 只打了第 3 層
    assert lines[0] == "繼續存檔:第 2/3 層,血量 40/80"
    assert not any("第 1/3 層" in line for line in lines)   # 沒有從頭開始


def test_resume_ignores_map_name_argument(three_layer):
    run = Run(map_name=three_layer)
    run.node_index = 2
    result = play_run(seed=0, map_name="act1", input_fn=skip, print_fn=lambda *a: None,
                      policy=greedy_policy, run=run)
    assert result.is_cleared   # 用的是 run.map_name("test"),不是 act1


def test_resume_prints_relics_after_resume_line(three_layer):
    run = Run(map_name=three_layer, relics=["懷錶"])
    run.node_index = 2
    lines = []
    play_run(seed=0, input_fn=skip, print_fn=lines.append, policy=greedy_policy, run=run)
    assert lines[0].startswith("繼續存檔")
    assert lines[1] == cli.format_relics(run)


# ---- 不合法的組合:開打前就丟 ValueError ----

def test_run_and_relics_together_is_rejected(three_layer):
    with pytest.raises(ValueError, match="relics"):
        play_run(seed=0, input_fn=skip, print_fn=lambda *a: None,
                 run=Run(map_name=three_layer), relics=["懷錶"])


def test_finished_run_is_rejected(three_layer):
    run = Run(map_name=three_layer)
    run.hp = 0
    with pytest.raises(ValueError, match="結束"):
        play_run(seed=0, input_fn=skip, print_fn=lambda *a: None, run=run)


def test_run_with_pending_reward_is_rejected(three_layer):
    run = Run(map_name=three_layer)
    run.offer_rewards(random.Random(0))
    with pytest.raises(ValueError, match="獎勵"):
        play_run(seed=0, input_fn=skip, print_fn=lambda *a: None, run=run)


def test_invalid_resume_prints_and_saves_nothing(tmp_path, three_layer):
    run = Run(map_name=three_layer)
    run.hp = 0
    path = tmp_path / "run.json"
    lines = []
    with pytest.raises(ValueError):
        play_run(seed=0, input_fn=skip, print_fn=lines.append, run=run, save_path=path)
    assert lines == []
    assert not path.exists()


# ---- 存檔 + 接續 端到端 ----

def test_crash_then_resume_from_last_save(tmp_path, three_layer):
    path = tmp_path / "run.json"

    def crash_at_last_floor(line):
        if "第 3/3 層" in line:   # 第 3 層的標題;此時迴圈頂端的存檔(node_index 2)已完成
            raise Crash

    with pytest.raises(Crash):
        play_run(seed=0, map_name=three_layer, input_fn=skip, print_fn=crash_at_last_floor,
                 policy=greedy_policy, save_path=path)

    saved = load_run(path)
    assert saved.node_index == 2 and saved.battles_won == 1
    hp_before = saved.hp   # play_run 會直接修改 saved,先記下接續當下的血量

    lines = []
    run = play_run(seed=0, input_fn=skip, print_fn=lines.append, policy=greedy_policy,
                   save_path=path, run=saved)
    assert run.is_cleared and run.battles_won == 2
    assert lines[0] == f"繼續存檔:第 3/3 層,血量 {hp_before}/{saved.max_hp}"
    assert not path.exists()   # 通關後存檔被刪除


# ---- format_resume ----

def test_format_resume_for_cleared_run_does_not_overflow(three_layer):
    run = Run(map_name=three_layer)
    run.node_index = 3   # 等於層數 = 已通關
    assert format_resume(run) == "繼續存檔:第 3/3 層,血量 80/80"
