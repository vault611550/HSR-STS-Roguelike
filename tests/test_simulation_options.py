import pytest

from core.simulation import simulate_run, skip_all
from core.stats import simulate_batch


def test_custom_deck_is_used():
    deck = ["打擊"] * 10
    assert simulate_run(0, deck=deck, reward_policy=skip_all).deck == deck


def test_custom_deck_is_not_modified():
    deck = ["打擊"] * 10
    simulate_run(0, deck=deck)    # 預設會隨機拿獎勵牌
    assert deck == ["打擊"] * 10


def test_empty_deck_is_rejected():
    with pytest.raises(ValueError):
        simulate_run(0, deck=[])    # 空清單不可默默換成起始牌組


def test_batch_passes_max_hp():
    records = simulate_batch(2, max_hp=60)
    assert [r.layer_hp[0] for r in records] == [60, 60]
