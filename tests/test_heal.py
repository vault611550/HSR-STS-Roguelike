import pytest
from core.card import Card
from core.effects import apply_card_effects
from core.entity import Entity


def test_heal_restores_hp():
    e = Entity("你", 50, 100)
    e.take_damage(20)
    assert e.heal(8) == 8
    assert e.hp == 38


def test_heal_is_capped_and_reports_actual_amount():
    e = Entity("你", 50, 100)
    e.take_damage(5)
    assert e.heal(99) == 5   # 只回了 5,不是 99
    assert e.hp == 50


def test_heal_invalid_inputs():
    e = Entity("你", 50, 100)
    with pytest.raises(ValueError):
        e.heal(-1)
    e.take_damage(999)
    with pytest.raises(ValueError):
        e.heal(5)            # 已死亡不能治療


def test_heal_effect_with_self_target_heals_source_not_target():
    player = Entity("你", 50, 100)
    enemy = Entity("史萊姆", 30, 60)
    player.take_damage(20)
    enemy.take_damage(10)
    card = Card("包紮", 1, [{"type": "heal", "value": 6, "target": "self"}])
    apply_card_effects(card, player, enemy)
    assert player.hp == 36   # 玩家回血
    assert enemy.hp == 20    # 敵人沒被治療


def test_effect_without_target_field_acts_on_chosen_target():
    player = Entity("你", 50, 100)
    enemy = Entity("史萊姆", 30, 60)
    enemy.take_damage(10)
    card = Card("治療別人", 1, [{"type": "heal", "value": 4}])
    apply_card_effects(card, player, enemy)
    assert enemy.hp == 24


def test_unknown_effect_target_raises():
    player = Entity("你", 50, 100)
    enemy = Entity("史萊姆", 30, 60)
    bad = Card("壞卡", 1, [{"type": "damage", "value": 1, "target": "everyone"}])
    with pytest.raises(ValueError):
        apply_card_effects(bad, player, enemy)
