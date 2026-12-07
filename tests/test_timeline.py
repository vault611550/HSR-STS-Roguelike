
# tests/test_timeline.py
import pytest
from core.timeline import Timeline


def run_until(tl, limit):
    """持續取得行動者,回傳 limit 時間內(含)的 (時間, 行動者) 列表。"""
    events = []
    while True:
        actor = tl.next_actor()
        if tl.now > limit:
            break
        events.append((tl.now, actor))
    return events


def test_faster_unit_acts_first():
    tl = Timeline()
    tl.add("慢", 50)
    tl.add("快", 100)
    assert tl.next_actor() == "快"


def test_action_counts_in_200_time_units():
    # 速度 100 的距離 100、速度 50 的距離 200 -> 200 單位時間內行動 2 次與 1 次
    tl = Timeline()
    tl.add("A", 100)
    tl.add("B", 50)
    events = run_until(tl, 200)
    actors = [a for _, a in events]
    assert actors.count("A") == 2
    assert actors.count("B") == 1


def test_tie_broken_by_insertion_order():
    tl = Timeline()
    tl.add("先加入", 100)
    tl.add("後加入", 100)
    assert [tl.next_actor() for _ in range(4)] == ["先加入", "後加入", "先加入", "後加入"]


def test_remove_unit():
    tl = Timeline()
    tl.add("A", 100)
    tl.add("B", 50)
    tl.remove("A")
    assert tl.next_actor() == "B"


def test_invalid_inputs():
    tl = Timeline()
    with pytest.raises(ValueError):
        tl.add("A", 0)
    tl.add("A", 100)
    with pytest.raises(ValueError):
        tl.add("A", 100)
    with pytest.raises(IndexError):
        Timeline().next_actor()
