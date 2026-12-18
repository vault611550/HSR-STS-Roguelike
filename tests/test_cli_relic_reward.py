import pytest

from core.content import MAP_DATA, RELIC_POOL_DATA
from core.policies import greedy_policy
from ui.cli import play_run

BATTLE = {"type": "battle", "encounter": "easy"}
ELITE = {"type": "elite", "encounter": "easy"}
REST = {"type": "rest"}
REWARD_HEADER = "戰鬥獎勵:選 1 張加入牌組(0 跳過)"


def skip_reward(prompt=""):
    return "0"


@pytest.fixture
def elite_map(monkeypatch):
    """第 1 層精英、第 2 層一般戰鬥(單一選擇,不需要選路線)"""
    monkeypatch.setitem(MAP_DATA, "test", [[ELITE], [BATTLE]])
    return "test"


@pytest.fixture
def battle_map(monkeypatch):
    monkeypatch.setitem(MAP_DATA, "test", [[BATTLE], [BATTLE]])
    return "test"


def run_lines(map_name, relics=None, seed=0):
    lines = []
    run = play_run(seed=seed, map_name=map_name, input_fn=skip_reward,
                   print_fn=lines.append, policy=greedy_policy, relics=relics)
    return run, lines


def relic_lines(lines):
    return [line for line in lines if line.startswith("獲得遺物:")]


def test_elite_win_grants_relic(elite_map):
    run, lines = run_lines(elite_map)
    assert run.is_cleared
    assert len(run.relics) == 1
    assert relic_lines(lines) == [f"獲得遺物:{run.relics[0]}"]
    assert run.relics[0] in RELIC_POOL_DATA["elite"]


def test_relic_printed_before_card_reward(elite_map):
    _, lines = run_lines(elite_map)
    assert lines.index(relic_lines(lines)[0]) < lines.index(REWARD_HEADER)


def test_normal_battle_grants_no_relic(battle_map):
    run, lines = run_lines(battle_map)
    assert run.relics == []
    assert relic_lines(lines) == []


def test_all_relics_owned_prints_notice(elite_map):
    owned = list(RELIC_POOL_DATA["elite"])
    run, lines = run_lines(elite_map, relics=owned)
    assert run.relics == owned
    assert "沒有可拿的遺物" in lines
    assert relic_lines(lines) == []


def test_same_seed_same_relic(elite_map):
    a, _ = run_lines(elite_map, seed=3)
    b, _ = run_lines(elite_map, seed=3)
    assert a.relics == b.relics


def test_new_relic_works_in_next_battle(elite_map):
    _, lines = run_lines(elite_map)
    after = lines[lines.index(relic_lines(lines)[0]):]
    assert any(line.startswith("遺物觸發:") for line in after)


def test_real_map_elite_branch_grants_relic():
    """正式地圖第 3 層選精英(2),其餘獎勵都跳過"""
    def answer(prompt=""):
        return "2" if "路線" in prompt else "0"

    lines = []
    run = play_run(seed=0, input_fn=answer, print_fn=lines.append,
                   policy=greedy_policy)
    assert any(line.startswith("=====") and "精英" in line for line in lines)
    assert len(relic_lines(lines)) == 1
    assert len(run.relics) == 1
