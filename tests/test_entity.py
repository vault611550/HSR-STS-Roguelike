import pytest
from core.entity import Entity


def test_new_entity_has_full_hp():
    e = Entity("史萊姆", max_hp=20, speed=100)
    assert e.hp == 20
    assert e.is_alive


def test_take_damage_reduces_hp():
    e = Entity("史萊姆", max_hp=20, speed=100)
    assert e.take_damage(6) == 6
    assert e.hp == 14


def test_hp_never_below_zero_and_reports_actual_loss():
    e = Entity("史萊姆", max_hp=5, speed=100)
    assert e.take_damage(99) == 5   # 只損失了 5,不是 99
    assert e.hp == 0
    assert not e.is_alive


def test_invalid_inputs():
    with pytest.raises(ValueError):
        Entity("壞", max_hp=0, speed=100)
    with pytest.raises(ValueError):
        Entity("壞", max_hp=10, speed=0)
    with pytest.raises(ValueError):
        Entity("史萊姆", max_hp=10, speed=100).take_damage(-1)
