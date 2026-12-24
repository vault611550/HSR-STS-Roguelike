import random

from core.battle import Battle
from core.card import Card
from core.deck import Deck
from core.entity import Entity

HEAL = Card("包紮", 1, [{"type": "heal", "value": 6, "target": "self"}], exhaust=True)


def test_exhaust_card_goes_to_exhaust_pile():
    deck = Deck([HEAL], random.Random(0))
    deck.draw(1)
    deck.play(HEAL)
    assert deck.exhaust_pile == [HEAL]
    assert deck.hand == []
    assert deck.discard_pile == []


def test_exhausted_card_is_not_reshuffled():
    deck = Deck([HEAL], random.Random(0))
    deck.draw(1)
    deck.play(HEAL)
    assert deck.draw(5) == []


def test_unplayed_exhaust_card_is_only_discarded():
    deck = Deck([HEAL], random.Random(0))
    deck.draw(1)
    deck.discard_hand()
    assert deck.exhaust_pile == []
    assert deck.draw(1) == [HEAL]   # 沒打出就會再抽到


def test_battle_play_card_exhausts():
    player = Entity("你", 80, 100)
    player.take_damage(20)
    deck = Deck([HEAL], random.Random(0))
    battle = Battle(player, [Entity("靶子", 30, 50)], deck=deck)
    battle.start_player_turn()
    battle.play_card(HEAL, player)
    assert player.hp == 66
    assert deck.exhaust_pile == [HEAL]
