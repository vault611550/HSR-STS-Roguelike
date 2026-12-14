import pytest
from core.timeline import Timeline


def make_timeline():
    tl = Timeline()
    tl.add("你", 100)
    tl.add("哥布林", 110)
    tl.add("史萊姆", 60)
    return tl


def test_peek_matches_actual_next_actor():
    # 最重要的一個測試:預覽必須和實際執行完全一致(含時間)
    tl = make_timeline()
    preview = tl.peek_order(12)
    actual = []
    for _ in range(12):
        actor = tl.next_actor()
        actual.append((tl.now, actor))
    assert preview == actual


def test_peek_does_not_change_state():
    tl = make_timeline()
    before_now = tl.now
    first = tl.peek_order(5)
    second = tl.peek_order(5)
    assert first == second          # 連續預覽結果相同
    assert tl.now == before_now     # 時間沒被推進
    assert tl.next_actor() == first[0][1]


def test_peek_includes_times():
    tl = Timeline()
    tl.add("A", 100)   # 距離 100
    tl.add("B", 50)    # 距離 200
    assert tl.peek_order(3) == [(100, "A"), (200, "A"), (200, "B")]


def test_peek_tie_uses_insertion_order():
    tl = Timeline()
    tl.add("先加入", 100)
    tl.add("後加入", 100)
    assert [a for _, a in tl.peek_order(4)] == ["先加入", "後加入", "先加入", "後加入"]


def test_peek_starts_from_current_time():
    tl = Timeline()
    tl.add("A", 100)
    tl.next_actor()                 # now = 100
    assert tl.peek_order(1) == [(200, "A")]


def test_peek_zero_returns_empty_list():
    assert make_timeline().peek_order(0) == []
    assert Timeline().peek_order(0) == []


def test_peek_invalid_inputs():
    with pytest.raises(ValueError):
        make_timeline().peek_order(-1)
    with pytest.raises(IndexError):
        Timeline().peek_order(1)
