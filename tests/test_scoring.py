from core.card import Card
from core.content import CARD_DATA
from core.entity import Entity
from core.scoring import (DAMAGE_WEIGHT, HEAL_WEIGHT, KILL_BONUS,
                          raw_damage, raw_heal, score_damage_heal)
from core.statuses import VULNERABLE, WEAK


def card(name):
    return Card.from_dict(CARD_DATA[name])


def units():
    return Entity("你", 80, 100), Entity("敵", 100, 50)


def test_raw_damage_rounds_each_hit():
    source, target = units()
    source.add_status(WEAK, 1)
    target.add_status(VULNERABLE, 1)
    # 每段 3 -> 虛弱 2 -> 易傷 3,共三段
    assert raw_damage(card("連擊"), source, target) == 9


def test_raw_damage_does_not_change_target():
    source, target = units()
    assert raw_damage(card("重擊"), source, target) == 14
    assert target.hp == 100


def test_raw_heal():
    assert raw_heal(card("回復")) == 12
    assert raw_heal(card("打擊")) == 0


def test_overkill_is_capped_and_gets_kill_bonus():
    assert score_damage_heal(14, 0, 5, 0) == DAMAGE_WEIGHT * 5 + KILL_BONUS


def test_overheal_scores_nothing():
    assert score_damage_heal(0, 6, 30, 0) == 0
    assert score_damage_heal(0, 6, 30, 4) == HEAL_WEIGHT * 4


def test_dead_target_gets_no_kill_bonus():
    assert score_damage_heal(6, 0, 0, 0) == 0
