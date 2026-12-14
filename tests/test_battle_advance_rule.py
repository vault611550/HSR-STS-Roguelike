import random
from core.battle import Battle
from core.card import Card
from core.deck import Deck
from core.enemy import Enemy
from core.entity import Entity
from core.policies import greedy_policy
import pytest


def dash():
    return Card("疾走", 1, [{"type": "advance", "value": 30, "target": "self"}])


def strike():
    return Card("打擊", 1, [{"type": "damage", "value": 6}])


def make_battle(cards, hand_size=5):
    player = Entity("你", 80, 100)
    enemy = Enemy("史萊姆", 100, 50)
    battle = Battle(player, [enemy], deck=Deck(cards, random.Random(0)), hand_size=hand_size)
    battle.start_player_turn()
    return battle, enemy


def test_second_advance_in_same_turn_is_rejected_without_cost():
    battle, enemy = make_battle([dash() for _ in range(5)])
    battle.play_card(battle.deck.hand[0], enemy)
    assert battle.energy == 2
    second = battle.deck.hand[0]
    assert not battle.can_play(second)
    with pytest.raises(ValueError):
        battle.play_card(second, enemy)
    assert battle.energy == 2            # 沒扣能量
    assert len(battle.deck.hand) == 4    # 牌還在手上


def test_advance_allowance_resets_next_turn():
    battle, enemy = make_battle([dash() for _ in range(10)])
    battle.play_card(battle.deck.hand[0], enemy)
    battle.end_player_turn()
    battle.start_player_turn()
    assert battle.can_play(battle.deck.hand[0])


def test_non_advance_cards_are_unaffected():
    battle, enemy = make_battle([dash(), strike(), strike(), strike(), strike()])
    battle.play_card(next(c for c in battle.deck.hand if c.name == "疾走"), enemy)
    strike_card = next(c for c in battle.deck.hand if c.name == "打擊")
    assert battle.can_play(strike_card)
    battle.play_card(strike_card, enemy)
    assert enemy.hp == 94


def test_can_play_false_for_card_not_in_hand_or_too_expensive():
    battle, _ = make_battle([strike() for _ in range(5)])
    assert not battle.can_play(strike())                      # 不在手牌
    assert not battle.can_play(Card("貴", 9, []))             # 也不在手牌
    battle.energy = 0
    assert not battle.can_play(battle.deck.hand[0])           # 能量不足


def test_greedy_policy_skips_second_advance():
    battle, enemy = make_battle([dash() for _ in range(5)])
    battle.play_card(battle.deck.hand[0], enemy)
    assert greedy_policy(battle) is None   # 剩下的全是疾走,不能再出
