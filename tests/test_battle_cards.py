import random
import pytest
from core.battle import Battle, BattleResult
from core.card import Card
from core.deck import Deck
from core.entity import Entity

NUKE = Card("重擊", 1, [{"type": "damage", "value": 99}])


def strikes(n, cost=1):
    # 每張都是獨立物件(deck 以 is 辨識手牌)
    return [Card("打擊", cost, [{"type": "damage", "value": 6}]) for _ in range(n)]


def make_battle(cards, enemy_hp=20):
    player = Entity("你", 80, 100)
    enemy = Entity("史萊姆", enemy_hp, 50)
    deck = Deck(cards, random.Random(0))
    return Battle(player, [enemy], deck=deck), player, enemy, deck


def test_start_player_turn_refills_energy_and_draws():
    battle, _, _, deck = make_battle(strikes(10))
    assert battle.energy == 0
    drawn = battle.start_player_turn()
    assert battle.energy == 3
    assert len(drawn) == 5
    assert len(deck.hand) == 5


def test_play_card_spends_energy_and_deals_damage():
    battle, _, enemy, deck = make_battle(strikes(10))
    battle.start_player_turn()
    card = deck.hand[0]
    battle.play_card(card, enemy)
    assert battle.energy == 2
    assert enemy.hp == 14
    assert len(deck.hand) == 4
    assert deck.discard_pile == [card]


def test_play_card_not_in_hand_raises():
    battle, _, enemy, _ = make_battle(strikes(10))
    battle.start_player_turn()
    with pytest.raises(ValueError):
        battle.play_card(Card("外來", 1, []), enemy)


def test_not_enough_energy_raises_and_changes_nothing():
    battle, _, enemy, deck = make_battle(strikes(10, cost=2))
    battle.start_player_turn()
    battle.play_card(deck.hand[0], enemy)      # 能量 3 -> 1
    with pytest.raises(ValueError):
        battle.play_card(deck.hand[0], enemy)  # 需要 2,只剩 1
    assert battle.energy == 1
    assert len(deck.hand) == 4
    assert enemy.hp == 14


def test_invalid_target_does_not_spend_energy():
    player = Entity("你", 80, 100)
    e1 = Entity("史萊姆", 20, 50)
    e2 = Entity("哥布林", 15, 80)
    deck = Deck(strikes(10), random.Random(0))
    battle = Battle(player, [e1, e2], deck=deck)
    battle.start_player_turn()
    battle.use_card(NUKE, player, e2)          # 先殺掉 e2(底層,不花能量)
    with pytest.raises(ValueError):
        battle.play_card(deck.hand[0], e2)     # 目標已死亡
    assert battle.energy == 3
    assert len(deck.hand) == 5


def test_end_player_turn_discards_hand_and_clears_energy():
    battle, _, _, deck = make_battle(strikes(10))
    battle.start_player_turn()
    battle.end_player_turn()
    assert deck.hand == []
    assert len(deck.discard_pile) == 5
    assert battle.energy == 0


def test_hand_system_requires_deck():
    player = Entity("你", 80, 100)
    battle = Battle(player, [Entity("史萊姆", 20, 50)])   # 沒傳 deck
    with pytest.raises(RuntimeError):
        battle.start_player_turn()
    with pytest.raises(RuntimeError):
        battle.play_card(NUKE, battle.enemies[0])


def test_playing_last_kill_wins_the_battle():
    battle, _, enemy, deck = make_battle(strikes(10), enemy_hp=6)
    battle.start_player_turn()
    battle.play_card(deck.hand[0], enemy)
    assert battle.result is BattleResult.WON
    with pytest.raises(RuntimeError):
        battle.play_card(deck.hand[0], enemy)
