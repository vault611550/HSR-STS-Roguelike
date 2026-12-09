from core.card import Card
from core.targeting import needs_target


def test_damage_card_needs_target():
    assert needs_target(Card("打擊", 1, [{"type": "damage", "value": 6}]))


def test_self_only_card_does_not_need_target():
    assert not needs_target(Card("包紮", 1, [{"type": "heal", "value": 6, "target": "self"}]))


def test_mixed_card_needs_target():
    card = Card("吸取", 1, [{"type": "damage", "value": 4},
                          {"type": "heal", "value": 4, "target": "self"}])
    assert needs_target(card)


def test_card_without_effects_does_not_need_target():
    assert not needs_target(Card("空", 0, []))
