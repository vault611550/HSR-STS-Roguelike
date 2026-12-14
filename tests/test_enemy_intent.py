import pytest
from core.battle import Battle
from core.card import Card
from core.enemy import Enemy
from core.entity import Entity


def hit(name, value):
    return Card(name, 0, [{"type": "damage", "value": value}])


def test_intent_cycles_through_moves():
    a, b, c = hit("a", 1), hit("b", 2), hit("c", 3)
    enemy = Enemy("敵", 10, 50, moves=[a, b, c])
    seen = []
    for _ in range(4):
        seen.append(enemy.intent)
        enemy.advance_move()
    assert seen == [a, b, c, a]


def test_attack_only_enemy_is_a_single_move_cycle():
    attack = hit("撞", 5)
    enemy = Enemy("敵", 10, 50, attack=attack)
    assert enemy.intent is attack
    enemy.advance_move()
    assert enemy.intent is attack


def test_enemy_without_moves_has_no_intent():
    enemy = Enemy("啞巴", 10, 50)
    assert enemy.intent is None
    enemy.advance_move()   # 不報錯
    assert enemy.intent is None


def test_enemy_act_uses_intent_then_advances():
    first, second = hit("輕", 5), hit("重", 10)
    enemy = Enemy("敵", 10, 50, moves=[first, second])
    player = Entity("你", 80, 100)
    battle = Battle(player, [enemy])
    battle.enemy_act(enemy)
    assert player.hp == 75
    assert enemy.intent is second
    battle.enemy_act(enemy)
    assert player.hp == 65
    assert enemy.intent is first   # 循環回第一招


def test_announced_intent_matches_actual_action():
    enemy = Enemy("敵", 10, 50, moves=[hit("a", 3), hit("b", 7)])
    player = Entity("你", 80, 100)
    battle = Battle(player, [enemy])
    for _ in range(4):
        announced = enemy.intent.effects[0]["value"]
        before = player.hp
        battle.enemy_act(enemy)
        assert before - player.hp == announced
