import pytest
from core.battle import Battle, BattleResult
from core.card import Card
from core.enemy import Enemy
from core.entity import Entity

BITE = Card("咬", 0, [{"type": "damage", "value": 5}])


def make_battle():
    player = Entity("你", 80, 100)
    slime = Enemy("史萊姆", 20, 50, attack=BITE)
    return Battle(player, [slime]), player, slime


def test_enemy_is_an_entity_with_attack():
    slime = Enemy("史萊姆", 20, 50, attack=BITE)
    assert isinstance(slime, Entity)
    assert slime.hp == 20
    assert slime.attack is BITE


def test_enemy_act_damages_player():
    battle, player, slime = make_battle()
    battle.enemy_act(slime)
    assert player.hp == 75


def test_enemy_without_attack_raises():
    player = Entity("你", 80, 100)
    mute = Enemy("啞巴", 10, 50)
    battle = Battle(player, [mute])
    with pytest.raises(ValueError):
        battle.enemy_act(mute)


def test_enemy_not_in_battle_raises():
    battle, _, _ = make_battle()
    stranger = Enemy("路人", 10, 50, attack=BITE)
    with pytest.raises(ValueError):
        battle.enemy_act(stranger)


def test_enemy_can_kill_player():
    player = Entity("你", 5, 100)
    slime = Enemy("史萊姆", 20, 50, attack=BITE)
    battle = Battle(player, [slime])
    battle.enemy_act(slime)
    assert battle.result is BattleResult.LOST
    with pytest.raises(RuntimeError):
        battle.enemy_act(slime)
