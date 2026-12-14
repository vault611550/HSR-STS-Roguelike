import random
from core.battle import Battle
from core.content import CARDS, STARTER_DECK, make_goblin, make_slime, make_starter_deck
from core.entity import Entity
from ui.cli import format_card, format_move, format_unit


def test_goblin_cycle_is_dagger_then_intimidate():
    goblin = make_goblin()
    assert [m.name for m in goblin.moves] == ["匕首", "威嚇"]
    assert goblin.intent.name == "匕首"


def test_intimidate_weakens_player_without_damage():
    player = Entity("你", 80, 100)
    goblin = make_goblin()
    battle = Battle(player, [goblin])
    battle.enemy_act(goblin)               # 匕首
    assert player.hp == 76
    battle.enemy_act(goblin)               # 威嚇
    assert player.hp == 76
    assert player.get_status("weak") == 2
    assert goblin.intent.name == "匕首"    # 循環回第一招


def test_weakened_player_strike_deals_4():
    player = Entity("你", 80, 100)
    slime = make_slime()
    battle = Battle(player, [slime])
    player.add_status("weak", 2)
    battle.use_card(CARDS["打擊"], player, slime)
    assert slime.hp == 26                  # 6 -> 4


def test_stun_card_in_starter_deck_and_deck_still_10():
    assert STARTER_DECK["震懾"] == 1 and STARTER_DECK["打擊"] == 2
    assert len(make_starter_deck()) == 10


def test_format_cards_and_moves_for_weak():
    assert format_card(CARDS["震懾"]) == "震懾(費1):施加虛弱2"
    assert format_move(make_goblin().moves[1]) == "威嚇(施加虛弱2)"


def test_format_unit_status_order_includes_weak():
    goblin = make_goblin()
    goblin.add_status("weak", 1)
    goblin.add_status("poison", 3)
    goblin.add_status("vulnerable", 2)
    assert format_unit(goblin) == "哥布林(18/18)[中毒3 易傷2 虛弱1]"
