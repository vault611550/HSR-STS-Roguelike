import random

import pytest

from core.battle import BattleResult
from core.content import RELIC_DATA, make_encounter, make_enemy
from core.events import PLAYER_TURN_START
from core.run import Run


def skip(battle):
    return None


def start(run, enemy_key="goblin", seed=0):
    return run.start_battle([make_enemy(enemy_key)], random.Random(seed))


def test_relic_data_loaded_in_content():
    assert set(RELIC_DATA) == {"懷錶", "小紅珠", "嗜血之牙"}


def test_run_has_no_relics_by_default():
    assert Run().relics == []


def test_unknown_relic_raises():
    with pytest.raises(ValueError):
        Run(relics=["不存在的遺物"])


def test_duplicate_relic_raises():
    with pytest.raises(ValueError):
        Run(relics=["懷錶", "懷錶"])


def test_relics_list_is_copied():
    names = ["懷錶"]
    run = Run(relics=names)
    names.append("小紅珠")
    assert run.relics == ["懷錶"]


def test_default_relic_lists_are_not_shared():
    a, b = Run(), Run()
    a.relics.append("懷錶")
    assert b.relics == []


def test_no_relics_means_no_triggers():
    battle = start(Run())
    battle.step(skip)
    assert battle.trigger_log == []


def test_pocket_watch_from_run_lets_player_act_before_goblin():
    battle = start(Run())
    assert battle.step(skip) is not battle.player   # 沒遺物:哥布林(110)先動
    battle = start(Run(relics=["懷錶"]))
    assert battle.step(skip) is battle.player
    assert battle.trigger_log == ["懷錶"]


def test_red_bead_heals_player_carried_hp():
    run = Run(relics=["小紅珠"])
    run.hp = 50
    battle = start(run, "slime")
    battle.step(skip)               # 史萊姆慢,玩家先動
    assert battle.player.hp == 52


def test_relic_healing_is_carried_back_by_finish_battle():
    run = Run(relics=["小紅珠"])
    run.hp = 50
    battle = start(run, "slime")
    battle.step(skip)
    battle.enemies[0].take_damage(999)   # 直接讓敵人死亡,結束戰鬥
    battle._remove_dead()
    assert battle.result is BattleResult.WON
    run.finish_battle(battle)
    assert run.hp == 52


def test_each_battle_has_its_own_event_bus():
    run = Run(relics=["小紅珠"])
    run.hp = 50
    first = start(run, "slime")
    second = start(run, "slime")
    first.events.emit(PLAYER_TURN_START)
    assert first.player.hp == 52
    assert second.player.hp == 50        # 第一場的訂閱不會影響第二場


def test_all_relics_together_on_real_encounter():
    run = Run(relics=list(RELIC_DATA))
    battle = run.start_battle(make_encounter("trio"), random.Random(1))
    battle.step(skip)
    assert "懷錶" in battle.trigger_log
