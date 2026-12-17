import pytest

from core.content import MAP_DATA
from core.policies import greedy_policy
from core.run import Run
from ui.cli import _choose_node, format_map, format_node, play_run

BATTLE = {"type": "battle", "encounter": "easy"}
ELITE = {"type": "elite", "encounter": "easy"}
REST = {"type": "rest"}


def silent(*args):
    pass


def no_input(prompt=""):
    raise AssertionError("不應該要求輸入")


@pytest.fixture
def fork_map(monkeypatch):
    monkeypatch.setitem(MAP_DATA, "test", [[REST, ELITE], [BATTLE]])
    return "test"


def test_format_node_shows_enemy_names():
    assert format_node(REST) == "休息"
    assert format_node(BATTLE) == "戰鬥:史萊姆、哥布林"


def test_format_map_marks_progress():
    run = Run()
    assert format_map(run) == "地圖:[戰鬥] → 戰鬥 → 休息/精英 → 戰鬥 → 休息 → Boss"
    run.advance_node()
    assert format_map(run) == "地圖:✓ → [戰鬥] → 休息/精英 → 戰鬥 → 休息 → Boss"


def test_single_choice_needs_no_input():
    assert _choose_node(Run(), no_input, silent) == BATTLE


def test_choose_node_retries_on_invalid_input(fork_map):
    answers = iter(["x", "0", "3", "2"])
    lines = []
    node = _choose_node(Run(map_name=fork_map), lambda p="": next(answers), lines.append)
    assert node == ELITE
    assert lines.count("無效的編號") == 3


def test_rest_path_gives_no_reward(fork_map):
    lines = []
    run = play_run(seed=0, map_name=fork_map, input_fn=lambda p="": "1",
                   print_fn=lines.append, policy=greedy_policy)
    assert run.battles_won == 1 and run.is_cleared
    assert len(run.deck) == 10
    assert any(line.startswith("休息回復") for line in lines)


def test_elite_path_gives_reward(fork_map):
    # 依序回答:路線 2(精英)、獎勵 1
    answers = iter(["2", "1"])
    run = play_run(seed=0, map_name=fork_map, input_fn=lambda p="": next(answers),
                   print_fn=silent, policy=greedy_policy)
    assert run.battles_won == 2 and run.is_cleared
    assert len(run.deck) == 11
