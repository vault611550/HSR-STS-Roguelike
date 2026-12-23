from core.stats import RunRecord, summarize
from ui.stats_report import COMBOS, format_summary, main, report


def test_format_summary_with_deaths():
    records = [
        RunRecord(0, True, 40, [80, 60], ["battle", "boss"]),
        RunRecord(1, False, 0, [80], ["battle"]),
    ]
    text = format_summary("測試", summarize(records))
    assert "通關率:50.0%(1/2)" in text
    assert "平均 40.0 / 中位數 40 / P10 40 / 最低 40" in text
    assert "1層 80.0 → 2層 60.0(1場)" in text
    assert "死亡位置:第1層戰鬥 1場" in text


def test_format_summary_nobody_cleared():
    records = [RunRecord(0, False, 0, [80], ["battle"])]
    text = format_summary("測試", summarize(records))
    assert "通關剩血:無" in text


def test_report_prints_every_combo():
    output = []
    report(2, print_fn=output.append)
    text = "\n".join(output)
    assert "每組 2 場" in text
    for name, _, _ in COMBOS:
        assert f"【{name}】" in text


def test_main_reads_count(capsys):
    main(["1"])
    assert "每組 1 場" in capsys.readouterr().out


def test_report_compares_both_policies():
    output = []
    report(1, print_fn=output.append)
    text = "\n".join(output)
    assert "戰鬥策略:greedy_policy" in text
    assert "戰鬥策略:smart_policy" in text
