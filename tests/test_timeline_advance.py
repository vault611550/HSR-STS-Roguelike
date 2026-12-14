import pytest
from core.timeline import Timeline


def test_advance_subtracts_percent_of_full_distance():
    tl = Timeline()
    tl.add("A", 100)   # 完整距離 100
    tl.add("B", 50)    # 完整距離 200
    tl.next_actor()    # now=100,A 重設為 100,B 剩 100
    tl.advance("A", 30)   # A: 100 -> 70
    assert tl.peek_order(3) == [(170, "A"), (200, "B"), (270, "A")]


def test_advance_is_clamped_at_zero():
    tl = Timeline()
    tl.add("A", 100)
    tl.add("B", 50)
    tl.next_actor()       # now=100,B 剩 100(完整距離 200)
    tl.advance("B", 100)  # 100 - 200 < 0 -> 夾在 0,不會倒退
    assert tl.peek_order(2) == [(100, "B"), (200, "A")]


def test_advance_invalid_inputs():
    tl = Timeline()
    tl.add("A", 100)
    for bad in (0, -10, 101):
        with pytest.raises(ValueError):
            tl.advance("A", bad)
    with pytest.raises(ValueError):
        tl.advance("不存在", 10)
