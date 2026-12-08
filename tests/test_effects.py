import pytest
from core.card import Card
from core.effects import apply_card_effects
from core.entity import Entity

STRIKE = {"name": "打擊", "cost": 1, "effects": [{"type": "damage", "value": 6}]}


def make_pair():
    return Entity("你", 80, 100), Entity("史萊姆", 20, 80)


def test_strike_deals_6_damage():
    player, enemy = make_pair()
    apply_card_effects(Card.from_dict(STRIKE), player, enemy)
    assert enemy.hp == 14


def test_multiple_effects_apply_in_order():
    player, enemy = make_pair()
    double = Card("連擊", 1, [{"type": "damage", "value": 4}, {"type": "damage", "value": 4}])
    apply_card_effects(double, player, enemy)
    assert enemy.hp == 12


def test_unknown_effect_type_raises():
    player, enemy = make_pair()
    bad = Card("壞卡", 1, [{"type": "nonexistent", "value": 1}])
    with pytest.raises(ValueError):
        apply_card_effects(bad, player, enemy)


def test_card_from_dict_keeps_data():
    card = Card.from_dict(STRIKE)
    assert (card.name, card.cost) == ("打擊", 1)
    assert card.effects == [{"type": "damage", "value": 6}]
