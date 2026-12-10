import random
from core.battle import Battle, BattleResult
from core.content import CARDS, make_goblin, make_slime, make_starter_deck
from core.deck import Deck
from core.effects import EFFECT_HANDLERS
from core.entity import Entity
from core.policies import greedy_policy


def test_enough_card_variety():
    assert len(CARDS) >= 7
    used = {e["type"] for c in CARDS.values() for e in c.effects}
    assert {"damage", "heal"} <= used            # 至少有攻擊與治療
    assert used <= set(EFFECT_HANDLERS)          # 卡牌用到的效果一定有登記 handler


def test_starter_deck_has_10_independent_cards():
    deck = make_starter_deck()
    assert len(deck) == 10
    assert len({id(c) for c in deck}) == 10   # 沒有同一個物件重複


def test_enemies_have_different_speeds():
    assert make_slime().speed != make_goblin().speed


def test_enemy_factories_return_fresh_objects():
    a, b = make_slime(), make_slime()
    a.take_damage(10)
    assert a is not b
    assert b.hp == b.max_hp


def test_greedy_policy_beats_slime_and_goblin_with_starter_deck():
    # 多個 seed 都應該能贏,避免測試只靠運氣通過
    for seed in range(20):
        player = Entity("你", 80, 100)
        battle = Battle(player, [make_slime(), make_goblin()],
                        deck=Deck(make_starter_deck(), random.Random(seed)))
        assert battle.run(greedy_policy) is BattleResult.WON, f"seed={seed}"
