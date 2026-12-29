"""批次模擬報表:跑預設的比較組合並印出統計。
執行:uv run python -m ui.stats_report [場數]"""
import sys

from core.planner import smart_policy
from core.policies import greedy_policy
from core.simulation import prefer_elite, prefer_rest, skip_all, take_random
from core.stats import simulate_batch, summarize
from ui.cli import NODE_LABELS

DEFAULT_COUNT = 2000

# 預設比較組合:(名稱, 路線策略, 獎勵策略)
COMBOS = [
    ("偏休息 + 隨機拿牌", prefer_rest, take_random),
    ("偏休息 + 全部跳過", prefer_rest, skip_all),
    ("偏精英 + 隨機拿牌", prefer_elite, take_random),
    ("偏精英 + 全部跳過", prefer_elite, skip_all),
]

# 要比較的戰鬥策略:(名稱, 函式)
POLICIES = [
    ("greedy_policy", greedy_policy),
    ("smart_policy", smart_policy),
]


def _format_metrics(m) -> str:
    return (f"回合 {m['turns']:.1f} / 受到傷害 {m['damage_taken']:.1f}"
            f" / 回血 {m['healed']:.1f} / 時間 {m['time']:.0f}")


def format_summary(name, summary) -> str:
    """把 summarize 的結果排成文字。不做欄位對齊,避免中文字寬在 Colab 跑版。"""
    lines = [
        f"【{name}】",
        f"通關率:{summary['clear_rate']:.1%}({summary['cleared']}/{summary['runs']})",
    ]
    if summary["cleared"]:
        lines.append(
            f"通關剩血:平均 {summary['hp_mean']:.1f} / 中位數 {summary['hp_median']:g}"
            f" / P10 {summary['hp_p10']} / 最低 {summary['hp_min']}")
    else:
        lines.append("通關剩血:無")
    # 到達場數少於總場數時才標註,提醒平均值只含活下來的場次
    layers = []
    for i, (mean, count) in enumerate(summary["layer_hp"], start=1):
        note = f"({count}場)" if count < summary["runs"] else ""
        layers.append(f"{i}層 {mean:.1f}{note}")
    lines.append("進入各層血量:" + " → ".join(layers))
    deaths = [f"第{i + 1}層{NODE_LABELS[node]} {count}場"
              for (i, node), count in summary["deaths"].items()]
    lines.append("死亡位置:" + ("、".join(deaths) or "無"))
    totals = summary["totals"]
    if totals:
        lines.append(f"整趟平均:{_format_metrics(totals)}")
    for node, stats in summary["by_type"].items():
        # 只有精英 / Boss 有時限
        enrage = f"(超時 {stats['enrage_rate']:.1%})" if node != "battle" else ""
        lines.append(f"{NODE_LABELS[node]}({stats['count']}場):{_format_metrics(stats)}"
                     f"(時間 P90 {stats['time_p90']:.0f}){enrage}")
    return "\n".join(lines)


def report(count=DEFAULT_COUNT, print_fn=print) -> None:
    """每種戰鬥策略 x 每個組合,都用同一批 seed(0 ~ count-1)各跑 count 場。"""
    print_fn(f"每組 {count} 場")
    for policy_name, policy in POLICIES:
        print_fn("")
        print_fn(f"===== 戰鬥策略:{policy_name} =====")
        for name, route_policy, reward_policy in COMBOS:
            records = simulate_batch(count, policy=policy,
                                     route_policy=route_policy,
                                     reward_policy=reward_policy)
            print_fn("")
            print_fn(format_summary(name, summarize(records)))


def main(argv=None) -> None:
    args = sys.argv[1:] if argv is None else argv
    report(int(args[0]) if args else DEFAULT_COUNT)


if __name__ == "__main__":
    main()
