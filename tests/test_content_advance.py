from core.battle import Battle
from core.content import CARDS, STARTER_DECK, make_slime
from core.entity import Entity
from ui.cli import format_card


def test_dash_exists_but_is_not_in_starter_deck():
    assert "疾走" in CARDS
    assert "疾走" not in STARTER_DECK
    assert {"type": "advance", "value": 30, "target": "self"} in CARDS["疾走"].effects


def test_format_card_shows_advance_with_percent():
    assert format_card(CARDS["疾走"]) == "疾走(費1):提前30%(自己)"


def test_playing_dash_moves_player_earlier():
    player = Entity("你", 80, 100)
    slime = make_slime()
    battle = Battle(player, [slime])
    battle.next_actor()                          # now=100,玩家重設為 100
    battle.use_card(CARDS["疾走"], player, slime)
    player_times = [t for t, u in battle.timeline.peek_order(4) if u is player]
    assert player_times[0] == 170                # now(100) + 70
