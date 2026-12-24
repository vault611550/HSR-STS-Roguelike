"""5-4b:指標的彙總與報表。"""
from core.stats import BattleRecord, RunRecord, summarize
from ui.stats_report import format_summary

# BattleRecord(類型, 回合, 受到傷害, 回血, 時間)
RECORDS = [
    RunRecord(0, True, 40, [80, 60], ["battle", "boss"],
              [BattleRecord("battle", 4, 20, 2, 400.0),
               BattleRecord("boss", 10, 30, 8, 1000.0)]),
    RunRecord(1, False, 0, [80], ["battle"],
              [BattleRecord("battle", 8, 80, 0, 800.0)]),
]


def test_totals_only_count_cleared_runs():
    totals = summarize(RECORDS)["totals"]
    assert totals == {"turns": 14, "damage_taken": 50, "healed": 10, "time": 1400.0}


def test_by_type_includes_lost_battles():
    by_type = summarize(RECORDS)["by_type"]
    assert list(by_type) == ["battle", "boss"]
    assert by_type["battle"]["count"] == 2
    assert by_type["battle"]["turns"] == 6
    assert by_type["battle"]["time_p90"] == 800.0


def test_totals_is_none_when_nobody_cleared():
    assert summarize(RECORDS[1:])["totals"] is None


def test_report_shows_metrics():
    text = format_summary("測試", summarize(RECORDS))
    assert "整趟平均:回合 14.0 / 受到傷害 50.0 / 回血 10.0 / 時間 1400" in text
    assert "戰鬥(2場):回合 6.0" in text
    assert "(時間 P90 1000)" in text
