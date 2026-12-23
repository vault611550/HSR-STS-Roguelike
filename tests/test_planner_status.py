import random

from core.battle import Battle
from core.card import Card
from core.content import CARD_DATA
from core.deck import Deck
from core.enemy import Enemy
from core.entity import Entity
from core.planner import best_plan, smart_policy
from core.scoring import score_status
from core.statuses import VULNERABLE


def card(name):
    return Card.from_dict(CARD_DATA[name])


def make(names, enemies):
    deck = Deck([card(n) for n in names], random.Random(0))
    battle = Battle(Entity("你", 80, 100), enemies, deck=deck)
    battle.start_player_turn()
    return battle


def test_vulnerable_is_played_before_attack():
    enemy = Enemy("敵", 100, 50)
    battle = make(["打擊", "破甲"], [enemy])
    assert smart_policy(battle)[0].name == "破甲"
    assert enemy.get_status(VULNERABLE) == 0   # 規劃不改變狀態


def test_plays_poison():
    battle = make(["淬毒"], [Enemy("敵", 100, 50)])
    assert smart_policy(battle)[0].name == "淬毒"


def test_no_status_on_enemy_that_will_die():
    battle = make(["打擊", "淬毒"], [Enemy("敵", 6, 50)])
    assert [c.name for c, _ in best_plan(battle)] == ["打擊"]


def test_weak_goes_to_the_stronger_attacker():
    small = Enemy("小", 100, 50, moves=[card("打擊")])
    big = Enemy("大", 100, 50, moves=[card("猛攻")])
    battle = make(["震懾"], [small, big])
    assert smart_policy(battle)[1] is big


def test_poison_value_is_capped_by_hp():
    enemy = Enemy("敵", 3, 50)
    plan = [(card("淬毒"), enemy)]
    assert score_status(plan, enemy, Entity("你", 80, 100), 3) == 0.8 * 3
