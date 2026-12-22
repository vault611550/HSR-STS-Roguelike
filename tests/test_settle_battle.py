import random

import pytest

from core.battle import BattleResult
from core.content import RELIC_POOL_DATA, make_encounter
from core.run import Run

ELITE_LAYER = 2   # act1 第 3 層:休息 / 精英


def _battle(run, rng, won=True):
    """建立一場戰鬥,直接指定勝負。"""
    battle = run.start_battle(make_encounter("easy"), rng)
    if won:
        for enemy in battle.enemies:
            enemy.hp = 0
    else:
        battle.player.hp = 0
    return battle


def test_win_normal_battle_advances_without_relic():
    run, rng = Run(), random.Random(0)
    battle = _battle(run, rng)
    battle.player.hp = 50
    assert run.settle_battle(battle, "battle", rng) == (BattleResult.WON, None)
    assert (run.hp, run.battles_won, run.node_index) == (50, 1, 1)
    assert run.relics == []


def test_win_elite_grants_relic():
    run, rng = Run(), random.Random(0)
    run.node_index = ELITE_LAYER
    result, relic = run.settle_battle(_battle(run, rng), "elite", rng)
    assert result is BattleResult.WON
    assert run.relics == [relic]
    assert run.node_index == ELITE_LAYER + 1


def test_win_elite_with_all_relics_returns_none():
    run, rng = Run(relics=RELIC_POOL_DATA["elite"]), random.Random(0)
    run.node_index = ELITE_LAYER
    assert run.settle_battle(_battle(run, rng), "elite", rng)[1] is None
    assert run.node_index == ELITE_LAYER + 1


def test_loss_does_not_advance_or_grant():
    run, rng = Run(), random.Random(0)
    run.node_index = ELITE_LAYER
    battle = _battle(run, rng, won=False)
    assert run.settle_battle(battle, "elite", rng) == (BattleResult.LOST, None)
    assert run.is_over
    assert run.node_index == ELITE_LAYER
    assert run.relics == []


@pytest.mark.parametrize("node_type", ["elite", "rest", "boss"])
def test_wrong_node_type_changes_nothing(node_type):
    run, rng = Run(), random.Random(0)
    battle = _battle(run, rng)
    before = run.to_dict()
    with pytest.raises(ValueError):
        run.settle_battle(battle, node_type, rng)
    assert run.to_dict() == before


def test_ongoing_battle_changes_nothing():
    run, rng = Run(), random.Random(0)
    battle = run.start_battle(make_encounter("easy"), rng)
    before = run.to_dict()
    with pytest.raises(RuntimeError):
        run.settle_battle(battle, "battle", rng)
    assert run.to_dict() == before
