import random
from core.battle import Battle
from core.content import CARDS, make_slime, make_starter_deck
from core.deck import Deck
from core.entity import Entity
from ui.cli import format_card


def test_heavy_strike_has_damage_and_self_delay():
    effects = CARDS["重擊"].effects
    assert {"type": "damage", "value": 14} in effects
    assert {"type": "delay", "value": 30, "target": "self"} in effects


def test_playing_heavy_strike_delays_the_player():
    player = Entity("你", 80, 100)
    slime = make_slime()
    battle = Battle(player, [slime], deck=Deck(make_starter_deck(), random.Random(0)))
    battle.next_actor()                        # 玩家先動:now=100,玩家重設為 100
    battle.use_card(CARDS["重擊"], player, slime)
    assert slime.hp == 16                      # 30 - 14
    # 玩家 remaining 100 -> 130,所以下次行動時間 = now(100) + 130 = 230
    player_times = [t for t, u in battle.timeline.peek_order(4) if u is player]
    assert player_times[0] == 230


def test_format_card_shows_delay_with_percent():
    assert format_card(CARDS["重擊"]) == "重擊(費2):傷害14 延後30%(自己)"
