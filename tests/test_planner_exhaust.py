import random

import pytest

from core import scoring
from core.battle import Battle
from core.card import Card
from core.content import CARDS
from core.deck import Deck
from core.enemy import Enemy
from core.entity import Entity
from core.planner import best_plan


def plan_names(card, missing):
    player = Entity("你", 80, 100)
    player.take_damage(missing)
    battle = Battle(player, [Enemy("敵", 30, 50)], deck=Deck([card], random.Random(0)))
    battle.start_player_turn()
    return [c.name for c, _ in best_plan(battle)]


@pytest.mark.parametrize("name, missing, played", [
    ("包紮", 3, False), ("包紮", 4, True),
    ("回復", 6, False), ("回復", 7, True),
])
def test_default_threshold(name, missing, played):
    assert plan_names(CARDS[name], missing) == ([name] if played else [])


def test_threshold_is_adjustable(monkeypatch):
    monkeypatch.setattr(scoring, "EXHAUST_HEAL_THRESHOLD", 0.0)
    assert plan_names(CARDS["回復"], 1) == ["回復"]
    monkeypatch.setattr(scoring, "EXHAUST_HEAL_THRESHOLD", 0.75)
    assert plan_names(CARDS["回復"], 9) == []
    assert plan_names(CARDS["回復"], 10) == ["回復"]


def test_non_exhaust_heal_is_not_penalized():
    card = Card("急救", 1, [{"type": "heal", "value": 6, "target": "self"}])
    assert plan_names(card, 1) == ["急救"]


@pytest.mark.parametrize("value", [-0.1, 1.0])
def test_invalid_threshold(monkeypatch, value):
    monkeypatch.setattr(scoring, "EXHAUST_HEAL_THRESHOLD", value)
    with pytest.raises(ValueError):
        scoring.score_exhaust_waste([], 0)
