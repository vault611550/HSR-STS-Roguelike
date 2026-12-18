from types import SimpleNamespace

import pytest

from core.entity import Entity
from core.events import BATTLE_START, ENEMY_DIED, PLAYER_TURN_START, EventBus
from core.relics import attach_relics


def make_relic(name="小紅珠", trigger=PLAYER_TURN_START, effects=None):
    return {
        "name": name,
        "trigger": trigger,
        "effects": effects or [{"type": "heal", "value": 2, "target": "self"}],
    }


def make_battle(damage=10):
    """假的 battle:只有 attach_relics 需要的三樣東西。"""
    player = Entity("你", 80, 100)
    player.take_damage(damage)
    return SimpleNamespace(player=player, events=EventBus(), trigger_log=[])


def test_relic_effect_applies_on_trigger():
    battle = make_battle()          # hp 70
    attach_relics(battle, [make_relic()])
    battle.events.emit(PLAYER_TURN_START)
    assert battle.player.hp == 72


def test_trigger_is_logged():
    battle = make_battle()
    attach_relics(battle, [make_relic()])
    battle.events.emit(PLAYER_TURN_START)
    assert battle.trigger_log == ["小紅珠"]


def test_other_events_do_not_trigger():
    battle = make_battle()
    attach_relics(battle, [make_relic()])
    battle.events.emit(BATTLE_START)
    battle.events.emit(ENEMY_DIED)
    assert battle.player.hp == 70
    assert battle.trigger_log == []


def test_triggers_every_time():
    battle = make_battle()
    attach_relics(battle, [make_relic()])
    battle.events.emit(PLAYER_TURN_START)
    battle.events.emit(PLAYER_TURN_START)
    assert battle.player.hp == 74
    assert battle.trigger_log == ["小紅珠", "小紅珠"]


def test_dead_player_does_not_trigger():
    battle = make_battle(damage=80)  # 玩家死亡
    attach_relics(battle, [make_relic(trigger=ENEMY_DIED)])
    battle.events.emit(ENEMY_DIED)   # heal 對死者會報錯,這裡不應該丟例外
    assert battle.player.hp == 0
    assert battle.trigger_log == []


def test_multiple_relics_run_in_list_order():
    battle = make_battle()
    relics = [
        make_relic(name="甲"),
        make_relic(name="乙", effects=[{"type": "heal", "value": 3, "target": "self"}]),
    ]
    attach_relics(battle, relics)
    battle.events.emit(PLAYER_TURN_START)
    assert battle.player.hp == 75
    assert battle.trigger_log == ["甲", "乙"]


def test_each_relic_uses_its_own_data():
    # 防止迴圈變數被後面的遺物蓋掉(closure 陷阱)
    battle = make_battle()
    relics = [
        make_relic(name="甲", trigger=BATTLE_START),
        make_relic(name="乙", trigger=ENEMY_DIED,
                   effects=[{"type": "heal", "value": 5, "target": "self"}]),
    ]
    attach_relics(battle, relics)
    battle.events.emit(BATTLE_START)
    assert (battle.player.hp, battle.trigger_log) == (72, ["甲"])
    battle.events.emit(ENEMY_DIED)
    assert (battle.player.hp, battle.trigger_log) == (77, ["甲", "乙"])


def test_multi_effect_relic_applies_all_effects():
    battle = make_battle()
    relic = make_relic(effects=[
        {"type": "heal", "value": 2, "target": "self"},
        {"type": "status", "name": "weak", "value": 1, "target": "self"},
    ])
    attach_relics(battle, [relic])
    battle.events.emit(PLAYER_TURN_START)
    assert battle.player.hp == 72
    assert battle.player.get_status("weak") == 1
    assert battle.trigger_log == ["小紅珠"]   # 一次觸發只記一筆


def test_no_relics_is_fine():
    battle = make_battle()
    attach_relics(battle, [])
    battle.events.emit(PLAYER_TURN_START)
    assert battle.player.hp == 70


def test_unknown_trigger_raises():
    battle = make_battle()
    with pytest.raises(ValueError):
        attach_relics(battle, [make_relic(trigger="typo_event")])
