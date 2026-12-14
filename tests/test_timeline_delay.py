from fractions import Fraction
import pytest
from core.timeline import Timeline


def test_delay_adds_percent_of_full_distance():
    tl = Timeline()
    tl.add("A", 100)   # 完整距離 100
    tl.add("B", 50)    # 完整距離 200
    tl.delay("A", 30)  # A: 100 -> 130
    assert tl.peek_order(3) == [(130, "A"), (200, "B"), (230, "A")]


def test_delay_is_based_on_full_distance_not_remaining():
    tl = Timeline()
    tl.add("A", 100)
    tl.add("B", 50)
    tl.next_actor()      # now=100,A 重設為 100,B 剩 100(完整距離 200)
    tl.delay("B", 50)    # 50% × 完整距離 200 = 100(不是 剩餘 100 的 50%)-> B 剩 200
    assert tl.peek_order(3) == [(200, "A"), (300, "A"), (300, "B")]


def test_delay_is_exact_for_non_divisible_speed():
    tl = Timeline()
    tl.add("S", 60)      # 完整距離 500/3
    tl.delay("S", 20)    # + 100/3 -> 正好 200
    assert tl.peek_order(1) == [(200, "S")]


def test_ties_are_exact_for_non_divisible_speeds():
    tl = Timeline()
    tl.add("A", 70)      # 1000/7
    tl.add("B", 35)      # 2000/7 = A 的兩倍,第二次行動時剛好平手 -> A 先(加入順序)
    assert tl.peek_order(3) == [
        (Fraction(1000, 7), "A"),
        (Fraction(2000, 7), "A"),
        (Fraction(2000, 7), "B"),
    ]


def test_delay_invalid_inputs():
    tl = Timeline()
    tl.add("A", 100)
    for bad in (0, -10, 101):
        with pytest.raises(ValueError):
            tl.delay("A", bad)
    with pytest.raises(ValueError):
        tl.delay("不存在", 10)
