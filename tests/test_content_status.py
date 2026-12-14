from core.battle import Battle
from core.content import CARDS, STARTER_DECK, make_slime, make_starter_deck
from core.entity import Entity
from ui.cli import format_card


def make_battle():
    player = Entity("你", 80, 100)
    slime = make_slime()
    return Battle(player, [slime]), player, slime


def test_new_cards_are_in_starter_deck_and_deck_is_still_10():
    assert "淬毒" in STARTER_DECK and "破甲" in STARTER_DECK
    deck = make_starter_deck()
    assert len(deck) == 10
    assert {"淬毒", "破甲"} <= {c.name for c in deck}


def test_format_status_cards():
    assert format_card(CARDS["淬毒"]) == "淬毒(費1):施加中毒4"
    assert format_card(CARDS["破甲"]) == "破甲(費1):施加易傷2"


def test_poison_card_applies_four_stacks():
    battle, player, slime = make_battle()
    battle.use_card(CARDS["淬毒"], player, slime)
    assert slime.get_status("poison") == 4


def test_vulnerable_then_heavy_strike_deals_21_and_still_delays_player():
    battle, player, slime = make_battle()
    battle.next_actor()                          # 玩家先動:now=100,玩家重設為 100
    battle.use_card(CARDS["破甲"], player, slime)
    battle.use_card(CARDS["重擊"], player, slime)
    assert slime.hp == 9                          # 30 - 21
    player_times = [t for t, u in battle.timeline.peek_order(4) if u is player]
    assert player_times[0] == 230                 # 重擊的延後 30% 照常生效


def test_vulnerable_with_multi_hit_floors_each_hit():
    battle, player, slime = make_battle()
    battle.use_card(CARDS["破甲"], player, slime)
    battle.use_card(CARDS["連擊"], player, slime)
    assert slime.hp == 18                         # 每段 3 -> 4,共 12
