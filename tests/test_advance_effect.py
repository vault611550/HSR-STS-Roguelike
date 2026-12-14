import pytest
from core.battle import Battle
from core.card import Card
from core.effects import apply_card_effects
from core.enemy import Enemy
from core.entity import Entity


def advance_card(value, target="self"):
    effect = {"type": "advance", "value": value}
    if target:
        effect["target"] = target
    return Card("拉條", 0, [effect])


def make_battle():
    player = Entity("你", 80, 100)
    enemy = Enemy("史萊姆", 100, 50)
    battle = Battle(player, [enemy])
    battle.next_actor()   # 玩家先動:now=100,玩家重設為 100,史萊姆剩 100
    return battle, player, enemy


def test_self_advance_pulls_player_forward():
    battle, player, enemy = make_battle()
    battle.use_card(advance_card(30), player, enemy)   # 玩家 100 -> 70
    order = battle.timeline.peek_order(2)
    assert order[0][1] is player and order[0][0] == 170
    assert order[1][1] is enemy and order[1][0] == 200


def test_advance_limit_is_50():
    battle, player, enemy = make_battle()
    battle.use_card(advance_card(50), player, enemy)   # 50 可以
    battle, player, enemy = make_battle()
    with pytest.raises(ValueError):
        battle.use_card(advance_card(51), player, enemy)


def test_non_positive_advance_raises():
    battle, player, enemy = make_battle()
    for bad in (0, -10):
        with pytest.raises(ValueError):
            battle.use_card(advance_card(bad), player, enemy)


def test_advance_on_other_unit_raises():
    battle, player, enemy = make_battle()
    with pytest.raises(ValueError):
        battle.use_card(advance_card(20, target=None), player, enemy)


def test_advance_without_battle_raises():
    player = Entity("你", 80, 100)
    enemy = Enemy("史萊姆", 100, 50)
    with pytest.raises(ValueError):
        apply_card_effects(advance_card(10), player, enemy)
