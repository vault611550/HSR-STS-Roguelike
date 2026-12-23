import random

from core.battle import Battle
from core.content import CARDS, make_slime
from core.deck import Deck
from core.entity import Entity
from core.planner import best_plan, smart_policy


def _battle(*names):
    """手牌就是指定的牌的戰鬥。"""
    deck = Deck([CARDS[n] for n in names], random.Random(0))
    battle = Battle(Entity("你", 80, 100), [make_slime()], deck=deck)
    battle.start_player_turn()
    return battle


def _names(plan):
    return [card.name for card, _ in plan]


def test_banned_card_is_not_planned():
    battle = _battle("打擊", "小刀")
    assert "打擊" in _names(best_plan(battle))
    assert _names(best_plan(battle, banned={"打擊"})) == ["小刀"]


def test_smart_policy_returns_none_when_all_banned():
    battle = _battle("打擊")
    assert smart_policy(battle, banned={"打擊"}) is None
    assert len(battle.deck.hand) == 1    # 禁牌不改變手牌
