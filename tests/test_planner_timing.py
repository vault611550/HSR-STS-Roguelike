import random

from core.battle import Battle
from core.card import Card
from core.content import CARD_DATA
from core.deck import Deck
from core.enemy import Enemy
from core.entity import Entity
from core.planner import best_plan, smart_policy
from core.scoring import TEMPO_WEIGHT, score_timing, time_shift


def card(name):
    return Card.from_dict(CARD_DATA[name])


def make(names, enemy):
    deck = Deck([card(n) for n in names], random.Random(0))
    battle = Battle(Entity("你", 80, 100), [enemy], deck=deck)
    battle.next_actor()          # 時間軸走到玩家行動,和實戰一致
    battle.start_player_turn()
    return battle


def timing(battle, shift):
    return score_timing(shift, battle.preview_order(10, 10),
                        battle.player, battle.enemies)


def test_time_shift():
    plan = [(card("重擊"), None), (card("疾走"), None)]
    assert time_shift(plan) == 0


def test_delay_that_lets_enemy_act_costs_more():
    # 速度 40 的敵人在 250 行動,延後後仍插不到前面;速度 45 的在 222,會插進來
    slow = make(["重擊"], Enemy("慢", 100, 40, moves=[card("猛攻")]))
    fast = make(["重擊"], Enemy("快", 100, 45, moves=[card("猛攻")]))
    assert timing(slow, 30) == -TEMPO_WEIGHT * 30
    assert timing(fast, 30) < timing(slow, 30)


def test_prefers_strikes_when_delay_is_punished():
    enemy = Enemy("快", 100, 45, moves=[card("猛攻")])
    battle = make(["重擊", "打擊", "打擊", "打擊"], enemy)
    assert [c.name for c, _ in best_plan(battle)] == ["打擊"] * 3


def test_advance_played_when_it_skips_ahead_of_enemy():
    # 敵人在 190 行動,玩家原本 200,提前 30% 變 170
    enemy = Enemy("敵", 100, 10000 / 190, moves=[card("猛攻")])
    battle = make(["疾走"], enemy)
    assert smart_policy(battle)[0].name == "疾走"


def test_at_most_one_advance_in_plan():
    enemy = Enemy("敵", 100, 10000 / 190, moves=[card("猛攻")])
    battle = make(["疾走", "疾走"], enemy)
    assert len(best_plan(battle)) == 1
