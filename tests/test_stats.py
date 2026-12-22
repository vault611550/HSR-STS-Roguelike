import pytest

from core.run import PLAYER_MAX_HP
from core.simulation import prefer_elite, simulate_run
from core.stats import (RunRecord, record_run, simulate_batch, summarize)


def do_nothing(battle):
    return None  # 永遠結束回合,必定戰死


def test_record_matches_simulate_run():
    record = record_run(0, route_policy=prefer_elite)
    run = simulate_run(seed=0, route_policy=prefer_elite)
    assert (record.cleared, record.final_hp) == (run.is_cleared, run.hp)
    assert record.layer_hp[0] == PLAYER_MAX_HP
    assert len(record.layer_hp) == len(record.path)
    assert "elite" in record.path


def test_batch_is_reproducible():
    records = simulate_batch(3)
    assert [r.seed for r in records] == [0, 1, 2]
    assert records == simulate_batch(3)


def test_death_is_recorded_at_first_layer():
    summary = summarize(simulate_batch(2, policy=do_nothing))
    assert summary["deaths"] == {(0, "battle"): 2}
    assert summary["cleared"] == 0
    assert summary["hp_mean"] is None


def test_summarize_numbers():
    records = [
        RunRecord(0, True, 40, [80, 60], ["battle", "boss"]),
        RunRecord(1, True, 20, [80, 40], ["battle", "boss"]),
        RunRecord(2, False, 0, [80], ["battle"]),
    ]
    summary = summarize(records)
    assert summary["clear_rate"] == pytest.approx(2 / 3)
    assert (summary["hp_mean"], summary["hp_median"]) == (30, 30)
    assert (summary["hp_p10"], summary["hp_min"]) == (20, 20)
    assert summary["deaths"] == {(0, "battle"): 1}
    assert summary["layer_hp"] == [(80, 3), (50, 2)]


def test_batch_error_reports_seed():
    def broken(battle):
        raise RuntimeError("壞掉了")

    with pytest.raises(RuntimeError, match="seed=0"):
        simulate_batch(1, policy=broken)


def test_empty_input_rejected():
    with pytest.raises(ValueError):
        simulate_batch(0)
    with pytest.raises(ValueError):
        summarize([])
