from core.content import MAP_DATA
from core.stats import BattleRecord, RunRecord, record_run, summarize
from ui.stats_report import format_summary


def test_record_run_keeps_enrage_level(monkeypatch):
    node = {"type": "elite", "encounter": "easy", "time_limit": 1}
    monkeypatch.setitem(MAP_DATA, "timed", [[node]])
    record = record_run(0, map_name="timed")
    assert record.battles[0].enrage_level > 0


def test_enrage_rate_and_report():
    battles = [BattleRecord("battle", 3, 10, 0, 300.0),
               BattleRecord("elite", 5, 20, 0, 500.0),
               BattleRecord("elite", 8, 40, 0, 800.0, 2)]
    summary = summarize([RunRecord(0, True, 50, [80], ["elite"], battles)])
    assert summary["by_type"]["elite"]["enrage_rate"] == 0.5
    lines = format_summary("x", summary).splitlines()
    assert lines[-1].endswith("(超時 50.0%)")
    assert "超時" not in lines[-2]
