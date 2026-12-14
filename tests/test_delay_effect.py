import pytest
from core.battle import Battle
from core.card import Card
from core.effects import apply_card_effects
from core.enemy import Enemy
from core.entity import Entity


def delay_card(value, target=None):
    effect = {"type": "delay", "value": value}
    if target:
        effect["target"] = target
    return Card("延遲", 0, [effect])


def make_battle():
    player = Entity("你", 80, 100)
    enemy = Enemy("史萊姆", 100, 50)
    battle = Battle(player, [enemy])
    battle.next_actor()   # 玩家先動:now=100,玩家重設為 100,史萊姆剩 100
    return battle, player, enemy


def test_self_delay_pushes_player_back():
    battle, player, enemy = make_battle()
    battle.use_card(delay_card(30, "self"), player, enemy)   # 玩家 100 -> 130
    order = battle.timeline.peek_order(2)
    assert order[0][1] is enemy and order[0][0] == 200
    assert order[1][1] is player and order[1][0] == 230


def test_delay_on_enemy_pushes_enemy_back():
    battle, player, enemy = make_battle()
    battle.use_card(delay_card(20), player, enemy)   # 20% × 200 = 40:敵人 100 -> 140
    order = battle.timeline.peek_order(2)
    assert order[0][1] is player and order[0][0] == 200
    assert order[1][1] is enemy and order[1][0] == 240


def test_self_delay_limit_is_100():
    battle, player, enemy = make_battle()
    battle.use_card(delay_card(100, "self"), player, enemy)   # 100 可以
    battle, player, enemy = make_battle()
    with pytest.raises(ValueError):
        battle.use_card(delay_card(101, "self"), player, enemy)


def test_enemy_delay_limit_is_50():
    battle, player, enemy = make_battle()
    battle.use_card(delay_card(50), player, enemy)   # 50 可以
    battle, player, enemy = make_battle()
    with pytest.raises(ValueError):
        battle.use_card(delay_card(51), player, enemy)


def test_delay_without_battle_raises():
    player = Entity("你", 80, 100)
    enemy = Enemy("史萊姆", 100, 50)
    with pytest.raises(ValueError):
        apply_card_effects(delay_card(10, "self"), player, enemy)


def test_non_positive_delay_raises():
    battle, player, enemy = make_battle()
    for bad in (0, -10):
        with pytest.raises(ValueError):
            battle.use_card(delay_card(bad, "self"), player, enemy)
