import random
from core.battle import Battle
from core.card import Card
from core.deck import Deck
from core.enemy import Enemy
from core.entity import Entity
from core.policies import greedy_policy


def make(cards, enemies, max_energy=3):
    player = Entity("你", 80, 100)
    deck = Deck(cards, random.Random(0))
    battle = Battle(player, enemies, deck=deck, max_energy=max_energy)
    battle.start_player_turn()
    return battle


def test_targets_lowest_hp_alive_enemy():
    tough = Enemy("硬", 30, 50)
    weak = Enemy("軟", 10, 50)
    battle = make([Card("打擊", 1, [])] * 5, [tough, weak])
    card, target = greedy_policy(battle)
    assert target is weak


def test_prefers_cheapest_affordable_card():
    cheap = Card("便宜", 1, [])
    pricey = Card("昂貴", 3, [])
    battle = make([cheap, pricey], [Enemy("史萊姆", 10, 50)])
    card, _ = greedy_policy(battle)
    assert card is cheap


def test_returns_none_when_nothing_affordable():
    battle = make([Card("貴", 2, [])] * 5, [Enemy("史萊姆", 10, 50)], max_energy=1)
    assert greedy_policy(battle) is None
