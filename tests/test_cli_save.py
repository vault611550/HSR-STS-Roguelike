"""play_run 的 save_path:節點之間自動存檔、結束時刪檔、失敗只警告。"""
import pytest

from core.content import MAP_DATA
from core.policies import greedy_policy
from core.run import Run
from core.savegame import load_run, save_run
from ui import cli
from ui.cli import play_run

BATTLE = {"type": "battle", "encounter": "easy"}
REST = {"type": "rest"}


def skip(prompt=""):
    """獎勵一律跳過"""
    return "0"


def end_turn(prompt=""):
    """出牌時一律結束回合;被問到確認時回答 y(用來讓玩家輸掉)"""
    return "y" if "確定" in prompt else "0"


@pytest.fixture
def three_layer(monkeypatch):
    """戰鬥 -> 休息 -> 戰鬥;每層只有一個節點,不需要選路線"""
    monkeypatch.setitem(MAP_DATA, "test", [[BATTLE], [REST], [BATTLE]])
    return "test"


@pytest.fixture
def saves(monkeypatch):
    """記錄每次 save_run 被呼叫時的 (node_index, reward_offer),仍然真的存檔"""
    calls = []
    real = cli.save_run

    def spy(run, path):
        calls.append((run.node_index, list(run.reward_offer)))
        real(run, path)

    monkeypatch.setattr(cli, "save_run", spy)
    return calls


def test_saves_once_per_node_boundary_with_no_pending_reward(tmp_path, three_layer, saves):
    run = play_run(seed=0, map_name=three_layer, input_fn=skip, print_fn=lambda *a: None,
                   policy=greedy_policy, save_path=tmp_path / "run.json")
    assert run.is_cleared
    # 開局第 0 層、休息前第 1 層、最後一場前第 2 層;通關後不再存
    assert saves == [(0, []), (1, []), (2, [])]


def test_saved_before_route_prompt(tmp_path, monkeypatch):
    """選路線的當下,存檔已經是新的節點進度"""
    monkeypatch.setitem(MAP_DATA, "test", [[BATTLE], [REST, BATTLE], [BATTLE]])
    path = tmp_path / "run.json"
    seen = []

    def spy_input(prompt=""):
        seen.append(load_run(path).node_index)   # 每次被問問題時,讀目前存檔的進度
        return "1"                                # 獎勵拿第 1 張、路線選第 1 個(休息)

    play_run(seed=0, map_name="test", input_fn=spy_input, print_fn=lambda *a: None,
             policy=greedy_policy, save_path=path)
    # 第 1 層贏了的獎勵提示時,存檔還在第 0 層;第 2 層選路線時,存檔已是第 1 層
    assert seen == [0, 1]


def test_no_save_path_means_no_saving(three_layer, saves):
    run = play_run(seed=0, map_name=three_layer, input_fn=skip, print_fn=lambda *a: None,
                   policy=greedy_policy)
    assert run.is_cleared
    assert saves == []


def test_cleared_run_deletes_the_save(tmp_path, three_layer):
    path = tmp_path / "run.json"
    save_run(Run(), path)   # 先放一個過期的存檔
    run = play_run(seed=0, map_name=three_layer, input_fn=skip, print_fn=lambda *a: None,
                   policy=greedy_policy, save_path=path)
    assert run.is_cleared
    assert not path.exists()


def test_lost_run_deletes_the_save(tmp_path, monkeypatch):
    monkeypatch.setitem(MAP_DATA, "test", [[BATTLE], [BATTLE]])
    path = tmp_path / "run.json"
    lines = []
    run = play_run(seed=0, map_name="test", input_fn=end_turn, print_fn=lines.append,
                   save_path=path)
    assert run.is_over
    assert not path.exists()                      # 開局存過,打輸後刪除
    assert any(line.startswith("Run 結束") for line in lines)


def test_saving_does_not_change_output(tmp_path, three_layer):
    def output(path):
        lines = []
        play_run(seed=0, map_name=three_layer, input_fn=skip, print_fn=lines.append,
                 policy=greedy_policy, save_path=path)
        return lines
    assert output(None) == output(tmp_path / "run.json")   # 存檔是靜默的


def test_save_failure_only_warns(tmp_path, three_layer, monkeypatch):
    def boom(run, path):
        raise OSError("disk full")

    monkeypatch.setattr(cli, "save_run", boom)
    lines = []
    run = play_run(seed=0, map_name=three_layer, input_fn=skip, print_fn=lines.append,
                   policy=greedy_policy, save_path=tmp_path / "run.json")
    assert run.is_cleared                         # 遊戲照常打完
    warnings = [line for line in lines if "存檔失敗" in line]
    assert len(warnings) == 3 and "disk full" in warnings[0]


def test_non_oserror_in_save_is_not_swallowed(tmp_path, three_layer, monkeypatch):
    def bug(run, path):
        raise ValueError("a bug, not an environment problem")

    monkeypatch.setattr(cli, "save_run", bug)
    with pytest.raises(ValueError, match="a bug"):
        play_run(seed=0, map_name=three_layer, input_fn=skip, print_fn=lambda *a: None,
                 policy=greedy_policy, save_path=tmp_path / "run.json")


def test_delete_failure_only_warns(tmp_path, three_layer, monkeypatch):
    def boom(path):
        raise OSError("permission denied")

    monkeypatch.setattr(cli, "delete_save", boom)
    lines = []
    run = play_run(seed=0, map_name=three_layer, input_fn=skip, print_fn=lines.append,
                   policy=greedy_policy, save_path=tmp_path / "run.json")
    assert run.is_cleared
    assert any("無法刪除存檔" in line and "permission denied" in line for line in lines)
    assert lines[-1].startswith("通關")
