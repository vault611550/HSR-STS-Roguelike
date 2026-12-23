import random

from core.battle import Battle
from core.card import Card
from core.content import CARD_DATA
from core.deck import Deck
from core.enemy import Enemy
from core.entity import Entity
from core.planner import best_plan, smart_policy


def make(names, enemies, hp=80):
    player = Entity("你", 80, 100)
    player.hp = hp
    cards = [Card.from_dict(CARD_DATA[n]) for n in names]
    battle = Battle(player, enemies, deck=Deck(cards, random.Random(0)))
    battle.start_player_turn()
    return battle


def names(plan):
    return sorted(card.name for card, _ in plan)


def test_picks_expensive_card_over_cheap_ones():
    battle = make(["猛攻", "打擊"], [Enemy("敵", 100, 50)])
    assert names(best_plan(battle)) == ["猛攻"]


def test_focuses_lowest_hp_enemy():
    tough, weak = Enemy("硬", 30, 50), Enemy("軟", 10, 50)
    battle = make(["打擊"], [tough, weak])
    _, target = smart_policy(battle)
    assert target is weak


def test_splits_damage_to_kill_two():
    a, b = Enemy("甲", 6, 50), Enemy("乙", 6, 50)
    battle = make(["打擊", "打擊"], [a, b])
    assert {target.name for _, target in best_plan(battle)} == {"甲", "乙"}


def test_no_heal_at_full_hp():
    battle = make(["包紮"], [Enemy("敵", 30, 50)])
    assert smart_policy(battle) is None


def test_heals_when_hurt():
    battle = make(["包紮"], [Enemy("敵", 30, 50)], hp=50)
    assert smart_policy(battle)[0].name == "包紮"


def test_planning_does_not_change_state():
    enemy = Enemy("敵", 30, 50)
    battle = make(["打擊", "重擊"], [enemy])
    best_plan(battle)
    assert (enemy.hp, battle.energy, len(battle.deck.hand)) == (30, 3, 2)
