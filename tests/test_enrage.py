import random

import pytest

from core.battle import Battle
from core.deck import Deck
from core.entity import Entity
from core.statuses import ENRAGE, KNOWN_STATUSES, WEAK, modify_damage


def make_battle(enrage_time=None):
    player, enemy = Entity("你", 80, 100), Entity("敵", 50, 80)
    deck = Deck([], random.Random(0))
    return Battle(player, [enemy], deck=deck, enrage_time=enrage_time), enemy


def test_enrage_boosts_damage_before_weak():
    attacker, target = Entity("a", 10, 100), Entity("b", 10, 100)
    attacker.add_status(ENRAGE, 2)
    assert modify_damage(12, attacker, target) == 18
    attacker.add_status(WEAK, 1)
    assert modify_damage(12, attacker, target) == 13


def test_enrage_not_available_to_card_data():
    assert ENRAGE not in KNOWN_STATUSES


@pytest.mark.parametrize("now, level, remaining", [
    (700, 0, 100), (800, 1, 100), (860, 1, 40), (900, 2, 100), (1050, 3, 50),
])
def test_level_updates_at_player_turn(now, level, remaining):
    battle, enemy = make_battle(800)
    battle.timeline.now = now
    battle.start_player_turn()
    assert battle.enrage_level == level
    assert enemy.get_status(ENRAGE) == level
    assert battle.time_to_next_enrage() == remaining


def test_no_limit_never_enrages():
    battle, enemy = make_battle()
    battle.timeline.now = 5000
    battle.start_player_turn()
    assert enemy.get_status(ENRAGE) == 0
    assert battle.time_to_next_enrage() is None


def test_invalid_enrage_time():
    with pytest.raises(ValueError):
        make_battle(0)
