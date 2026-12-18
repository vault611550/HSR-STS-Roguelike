import pytest

from core.content import MAP_DATA
from core.policies import greedy_policy
from ui.cli import format_relics, format_trigger, play_run


def always_skip_reward(prompt=""):
    return "0"


@pytest.fixture
def goblin_map(monkeypatch):
    """單層、單場戰鬥的測試地圖"""
    monkeypatch.setitem(MAP_DATA, "test", [[{"type": "battle", "encounter": "easy"}]])
    return "test"


def run_lines(map_name, relics=None, seed=0):
    lines = []
    run = play_run(seed=seed, map_name=map_name, input_fn=always_skip_reward,
                   print_fn=lines.append, policy=greedy_policy, relics=relics)
    return run, lines


def test_format_trigger():
    assert format_trigger("懷錶") == "遺物觸發:懷錶"


def test_format_relics_with_and_without_relics():
    from core.run import Run
    assert format_relics(Run()) == "遺物:無"
    assert format_relics(Run(relics=["懷錶", "小紅珠"])) == "遺物:懷錶、小紅珠"


def test_no_relics_prints_no_relic_lines(goblin_map):
    _, lines = run_lines(goblin_map)
    assert not any("遺物" in line for line in lines)


def test_relic_list_printed_at_start(goblin_map):
    _, lines = run_lines(goblin_map, relics=["懷錶"])
    assert lines[0] == "遺物:懷錶"


def test_trigger_message_printed_during_battle(goblin_map):
    _, lines = run_lines(goblin_map, relics=["懷錶"])
    assert "遺物觸發:懷錶" in lines


def test_battle_start_relic_prints_once_per_battle(goblin_map):
    _, lines = run_lines(goblin_map, relics=["懷錶"])
    assert lines.count("遺物觸發:懷錶") == 1


def test_per_turn_relic_prints_every_player_turn(goblin_map):
    _, lines = run_lines(goblin_map, relics=["小紅珠"])
    triggers = lines.count("遺物觸發:小紅珠")
    turn_ends = lines.count("—— 你的回合結束 ——")
    # 每個玩家回合開始都觸發;最後一回合若因戰鬥結束沒有「回合結束」行,最多多 1 次
    assert triggers - turn_ends in (0, 1)


def test_trigger_printed_before_turn_end_line(goblin_map):
    _, lines = run_lines(goblin_map, relics=["小紅珠"])
    first_trigger = lines.index("遺物觸發:小紅珠")
    first_end = lines.index("—— 你的回合結束 ——")
    assert first_trigger < first_end


def test_unknown_relic_raises(goblin_map):
    with pytest.raises(ValueError):
        run_lines(goblin_map, relics=["不存在的遺物"])


def test_same_seed_same_output_with_relics(goblin_map):
    assert run_lines(goblin_map, ["小紅珠"], 3)[1] == run_lines(goblin_map, ["小紅珠"], 3)[1]
