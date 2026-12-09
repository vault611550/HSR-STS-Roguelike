import random
import pytest
from core.card import Card
from core.deck import Deck


def make_cards(n):
    return [Card(f"卡{i}", 1, []) for i in range(n)]


def make_deck(n=10, seed=0):
    return Deck(make_cards(n), random.Random(seed))


def test_draw_moves_cards_to_hand():
    deck = make_deck(10)
    drawn = deck.draw(5)
    assert len(drawn) == 5
    assert len(deck.hand) == 5
    assert len(deck.draw_pile) == 5


def test_same_seed_gives_same_order():
    a = make_deck(10, seed=42)
    b = make_deck(10, seed=42)
    assert [c.name for c in a.draw(10)] == [c.name for c in b.draw(10)]


def test_play_moves_card_to_discard():
    deck = make_deck(10)
    card = deck.draw(1)[0]
    deck.play(card)
    assert deck.hand == []
    assert deck.discard_pile == [card]


def test_play_removes_only_one_of_identical_cards():
    strike = Card("打擊", 1, [{"type": "damage", "value": 6}])
    deck = Deck([strike, strike, strike], random.Random(0))
    deck.draw(3)
    deck.play(deck.hand[0])
    assert len(deck.hand) == 2
    assert len(deck.discard_pile) == 1


def test_reshuffle_discard_when_draw_pile_empty():
    deck = make_deck(4)
    deck.draw(4)
    deck.discard_hand()
    assert deck.draw_pile == []
    drawn = deck.draw(2)
    assert len(drawn) == 2
    assert len(deck.discard_pile) == 0
    assert len(deck.draw_pile) == 2


def test_draw_stops_when_no_cards_left():
    deck = make_deck(3)
    assert len(deck.draw(5)) == 3


def test_invalid_inputs():
    deck = make_deck(3)
    with pytest.raises(ValueError):
        deck.draw(-1)
    with pytest.raises(ValueError):
        deck.play(Card("不在手牌", 1, []))
