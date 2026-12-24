from core.content import CARDS, make_starter_deck
from ui.cli import format_card


def test_only_heal_cards_exhaust():
    names = {name for name, card in CARDS.items() if card.exhaust}
    assert names == {"包紮", "回復"}


def test_starter_deck_keeps_exhaust_flag():
    flags = {card.name: card.exhaust for card in make_starter_deck()}
    assert flags["包紮"] and flags["回復"]
    assert not flags["打擊"]


def test_format_card_marks_exhaust():
    assert format_card(CARDS["包紮"]).endswith("[消耗]")
    assert "消耗" not in format_card(CARDS["打擊"])
