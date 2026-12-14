import pytest
from core.card import Card
from core.effects import apply_card_effects
from core.entity import Entity


def status_card(name, value, target=None):
    effect = {"type": "status", "name": name, "value": value}
    if target:
        effect["target"] = target
    return Card("狀態牌", 1, [effect])


def make_pair():
    return Entity("你", 80, 100), Entity("史萊姆", 50, 60)


def test_poison_effect_adds_stacks_to_target():
    player, enemy = make_pair()
    apply_card_effects(status_card("poison", 4), player, enemy)
    assert enemy.get_status("poison") == 4
    assert player.get_status("poison") == 0


def test_vulnerable_effect_adds_stacks_to_target():
    player, enemy = make_pair()
    apply_card_effects(status_card("vulnerable", 2), player, enemy)
    assert enemy.get_status("vulnerable") == 2


def test_applying_twice_stacks():
    player, enemy = make_pair()
    apply_card_effects(status_card("poison", 4), player, enemy)
    apply_card_effects(status_card("poison", 3), player, enemy)
    assert enemy.get_status("poison") == 7


def test_vulnerable_boosts_damage_card():
    player, enemy = make_pair()
    strike = Card("打擊", 1, [{"type": "damage", "value": 6}])
    apply_card_effects(status_card("vulnerable", 2), player, enemy)
    apply_card_effects(strike, player, enemy)
    assert enemy.hp == 41   # 50 - 9


def test_damage_is_unchanged_without_vulnerable():
    player, enemy = make_pair()
    apply_card_effects(Card("打擊", 1, [{"type": "damage", "value": 6}]), player, enemy)
    assert enemy.hp == 44


def test_unknown_status_name_raises():
    player, enemy = make_pair()
    with pytest.raises(ValueError):
        apply_card_effects(status_card("burning", 2), player, enemy)


def test_non_positive_status_value_raises():
    player, enemy = make_pair()
    for bad in (0, -3):
        with pytest.raises(ValueError):
            apply_card_effects(status_card("poison", bad), player, enemy)


def test_self_target_status_applies_to_source():
    player, enemy = make_pair()
    apply_card_effects(status_card("vulnerable", 1, "self"), player, enemy)
    assert player.get_status("vulnerable") == 1
    assert enemy.get_status("vulnerable") == 0
