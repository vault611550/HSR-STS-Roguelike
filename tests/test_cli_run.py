import pytest

from core.battle import BattleResult
from core.content import MAP_DATA
from ui.cli import play, play_run


def silent(*args):
    pass


def fake_input_always_end_turn(prompt=""):
    """選牌時一律結束回合;被問到確認時回答 y。"""
    return "y" if "確定" in prompt else "0"


@pytest.fixture
def short_map(monkeypatch):
    """兩層的測試地圖,不受正式地圖內容調整影響"""
    monkeypatch.setitem(MAP_DATA, "test", [
        [{"type": "battle", "encounter": "easy"}],
        [{"type": "battle", "encounter": "trio"}],
    ])
    return "test"


def test_run_ends_when_player_dies_in_first_battle(short_map):
    lines = []
    run = play_run(seed=0, map_name=short_map,
                   input_fn=fake_input_always_end_turn, print_fn=lines.append)
    assert run.is_over and run.battles_won == 0
    assert any("第 1/2 層" in line for line in lines)
    assert not any("第 2/2 層" in line for line in lines)   # 第二層沒開打
    assert any(line.startswith("Run 結束") for line in lines)


def test_play_still_works_and_prints_result():
    lines = []
    result = play(seed=0, input_fn=fake_input_always_end_turn, print_fn=lines.append)
    assert result is BattleResult.LOST
    assert lines[-1] == "戰鬥結果:失敗"


def test_same_seed_gives_same_output(short_map):
    def output(seed):
        lines = []
        play_run(seed=seed, map_name=short_map,
                 input_fn=fake_input_always_end_turn, print_fn=lines.append)
        return lines
    assert output(3) == output(3)
