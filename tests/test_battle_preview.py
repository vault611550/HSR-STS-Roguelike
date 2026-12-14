import pytest
from core.battle import Battle
from core.card import Card
from core.enemy import Enemy
from core.entity import Entity

HIT = Card("打", 0, [{"type": "damage", "value": 1}])
NUKE = Card("重擊", 0, [{"type": "damage", "value": 99}])


def make_battle(player_speed, enemy_speeds):
    player = Entity("你", 80, player_speed)
    enemies = [Enemy(name, 20, speed, attack=HIT) for name, speed in enemy_speeds]
    return Battle(player, enemies), player, enemies


def names(order):
    return [unit.name for _, unit in order]


def test_pads_to_min_count_when_player_acts_early():
    battle, _, _ = make_battle(100, [("史萊姆", 60), ("哥布林", 110)])
    # 到玩家前只有「哥布林 → 你」2 次,補滿 5 次
    assert names(battle.preview_order()) == ["哥布林", "你", "史萊姆", "哥布林", "你"]


def test_shows_everything_until_player_when_longer_than_min():
    battle, player, _ = make_battle(25, [("甲", 110), ("乙", 70)])
    order = battle.preview_order()
    assert names(order) == ["甲", "乙", "甲", "甲", "乙", "甲", "你"]
    assert order[-1][1] is player   # 最後一個正好是玩家


def test_capped_by_limit_when_player_is_very_slow():
    battle, player, _ = make_battle(1, [("快", 100)])
    order = battle.preview_order(limit=10)
    assert len(order) == 10
    assert all(unit is not player for _, unit in order)


def test_empty_when_battle_is_over():
    battle, player, enemies = make_battle(100, [("史萊姆", 60)])
    battle.use_card(NUKE, player, enemies[0])
    assert battle.preview_order() == []


def test_preview_does_not_change_battle_state():
    battle, _, _ = make_battle(100, [("史萊姆", 60), ("哥布林", 110)])
    before = battle.timeline.now
    first = battle.preview_order()
    assert battle.preview_order() == first
    assert battle.timeline.now == before
    assert battle.next_actor() is first[0][1]


def test_invalid_arguments():
    battle, _, _ = make_battle(100, [("史萊姆", 60)])
    with pytest.raises(ValueError):
        battle.preview_order(min_count=-1)
    with pytest.raises(ValueError):
        battle.preview_order(min_count=10, limit=5)
