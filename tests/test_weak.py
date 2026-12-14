import random
from core.battle import Battle
from core.card import Card
from core.content import SLIME_ATTACK, make_slime
from core.deck import Deck
from core.effects import apply_card_effects
from core.enemy import Enemy
from core.entity import Entity
from core.statuses import (POISON, VULNERABLE, WEAK, end_of_action,
                           modify_damage, start_of_action)


def make():
    return Entity("單位", 50, 100)


def test_weak_reduces_damage_dealt_and_floors():
    source, target = make(), make()
    source.add_status(WEAK, 1)
    assert [modify_damage(v, source, target) for v in (6, 14, 3, 1, 0)] == [4, 10, 2, 0, 0]


def test_weak_attacker_and_vulnerable_target_stack_with_separate_floors():
    source, target = make(), make()
    source.add_status(WEAK, 1)
    target.add_status(VULNERABLE, 1)
    assert modify_damage(6, source, target) == 6    # 6 -> 4 -> 6
    assert modify_damage(14, source, target) == 15  # 14 -> 10 -> 15


def test_weak_on_target_does_not_reduce_damage_taken():
    source, target = make(), make()
    target.add_status(WEAK, 2)
    assert modify_damage(6, source, target) == 6


def test_weak_and_vulnerable_both_decrement_at_end_of_action():
    e = make()
    e.add_status(WEAK, 2)
    e.add_status(VULNERABLE, 1)
    end_of_action(e)
    assert e.get_status(WEAK) == 1
    assert VULNERABLE not in e.statuses


def test_poison_is_not_reduced_by_weak():
    e = make()
    e.add_status(POISON, 4)
    e.add_status(WEAK, 2)
    assert start_of_action(e) == 4


def test_weak_status_card_applies_to_target():
    player, enemy = Entity("你", 80, 100), Entity("史萊姆", 50, 60)
    card = Card("震懾", 1, [{"type": "status", "name": "weak", "value": 2}])
    apply_card_effects(card, player, enemy)
    assert enemy.get_status(WEAK) == 2 and player.get_status(WEAK) == 0


def test_weak_enemy_hits_player_for_less():
    player = Entity("你", 80, 100)
    slime = make_slime()
    slime.add_status(WEAK, 1)
    battle = Battle(player, [slime])
    battle.enemy_act(slime)
    assert player.hp == 76     # 6 -> 4


def test_weak_on_player_counts_down_after_player_turn():
    player = Entity("你", 80, 100)
    enemy = Enemy("史萊姆", 100, 50, attack=SLIME_ATTACK)
    battle = Battle(player, [enemy], deck=Deck([], random.Random(0)))
    player.add_status(WEAK, 2)
    assert battle.step(lambda b: None) is player
    assert player.get_status(WEAK) == 1
