import pytest
from core.entity import Entity
from core.statuses import (POISON, VULNERABLE, end_of_action, modify_damage,
                           start_of_action)


def make():
    return Entity("單位", 50, 100)


def test_add_and_get_status_stacks():
    e = make()
    assert e.get_status(POISON) == 0
    e.add_status(POISON, 3)
    e.add_status(POISON, 2)
    assert e.get_status(POISON) == 5


def test_add_status_rejects_non_positive():
    e = make()
    for bad in (0, -1):
        with pytest.raises(ValueError):
            e.add_status(POISON, bad)


def test_reduce_status_removes_at_zero():
    e = make()
    e.add_status(VULNERABLE, 2)
    e.reduce_status(VULNERABLE)
    assert e.get_status(VULNERABLE) == 1
    e.reduce_status(VULNERABLE)
    assert VULNERABLE not in e.statuses
    e.reduce_status(VULNERABLE)   # 沒有這個狀態:不報錯


def test_modify_damage_with_vulnerable_floors():
    source, target = make(), make()
    assert modify_damage(6, source, target) == 6   # 沒有易傷
    target.add_status(VULNERABLE, 1)
    assert [modify_damage(v, source, target) for v in (6, 14, 3, 1, 0)] == [9, 21, 4, 1, 0]


def test_poison_damages_at_start_and_decays():
    e = make()
    e.add_status(POISON, 3)
    assert start_of_action(e) == 3
    assert e.hp == 47 and e.get_status(POISON) == 2
    start_of_action(e)
    start_of_action(e)
    assert e.hp == 44 and POISON not in e.statuses


def test_poison_is_not_boosted_by_vulnerable():
    e = make()
    e.add_status(POISON, 4)
    e.add_status(VULNERABLE, 2)
    assert start_of_action(e) == 4


def test_vulnerable_decrements_at_end_of_action():
    e = make()
    e.add_status(VULNERABLE, 2)
    end_of_action(e)
    assert e.get_status(VULNERABLE) == 1


def test_no_status_is_a_noop():
    e = make()
    assert start_of_action(e) == 0
    end_of_action(e)
    assert e.hp == 50
