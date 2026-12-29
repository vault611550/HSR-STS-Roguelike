"""批次模擬與統計(純邏輯)。MVP 5 的平衡分析用。"""
import statistics
from collections import Counter
from dataclasses import dataclass, field

from core.policies import greedy_policy
from core.run import DEFAULT_MAP, PLAYER_MAX_HP
from core.simulation import prefer_rest, simulate_run, take_random


@dataclass
class BattleRecord:
    """一場戰鬥的紀錄。time = 戰鬥結束時的 timeline.now。"""
    node_type: str
    turns: int
    damage_taken: int
    healed: int
    time: float
    enrage_level: int = 0   # 結束時的狂暴等級,0 = 沒超時


@dataclass
class RunRecord:
    """一場模擬的紀錄。layer_hp[i] / path[i] = 第 i 層(從 0 起算)進入時的血量 / 選的節點類型。"""
    seed: int
    cleared: bool
    final_hp: int
    layer_hp: list[int]
    path: list[str]
    battles: list[BattleRecord] = field(default_factory=list)


def record_run(seed, map_name=DEFAULT_MAP, policy=greedy_policy,
               route_policy=prefer_rest, reward_policy=take_random,
               relics=None, deck=None, max_hp=PLAYER_MAX_HP) -> RunRecord:
    """跑一場並記錄。路線策略每層會被呼叫一次,包一層就能記下血量與選擇。"""
    layer_hp, path, battles = [], [], []

    def recording_route(run, choices):
        node = route_policy(run, choices)
        layer_hp.append(run.hp)
        path.append(node["type"])
        return node

    def record_battle(node_type, battle):
        player = battle.player
        battles.append(BattleRecord(node_type, battle.player_turns,
                                    player.damage_taken, player.healed,
                                    float(battle.timeline.now),
                                    battle.enrage_level))

    run = simulate_run(seed=seed, map_name=map_name, policy=policy,
                       route_policy=recording_route,
                       reward_policy=reward_policy, relics=relics,
                       deck=deck, max_hp=max_hp, on_battle=record_battle)
    return RunRecord(seed, run.is_cleared, run.hp, layer_hp, path, battles)


def simulate_batch(count, **options) -> list[RunRecord]:
    """用 seed 0 ~ count-1 跑多場;options 原樣傳給 record_run。"""
    if count <= 0:
        raise ValueError("場數必須大於 0")
    records = []
    for seed in range(count):
        try:
            records.append(record_run(seed, **options))
        except RuntimeError as e:
            # 例如撞到行動上限:附上 seed 才能重現,不默默略過
            raise RuntimeError(f"seed={seed} 模擬失敗:{e}") from e
    return records


def summarize(records) -> dict:
    """彙總多場紀錄。剩血只算通關場次;沒有人通關時為 None。
    hp_p10:剩血由低到高排序後,位於 10% 位置的值(最差 10% 的分界)。"""
    if not records:
        raise ValueError("沒有任何紀錄")
    hps = sorted(r.final_hp for r in records if r.cleared)
    # 死亡位置:(層索引, 節點類型) -> 場數
    deaths = Counter((len(r.path) - 1, r.path[-1])
                     for r in records if not r.cleared)
    # 每層的平均進入血量,只含活著走到該層的場次
    layer_hp = []
    for i in range(max(len(r.layer_hp) for r in records)):
        values = [r.layer_hp[i] for r in records if i < len(r.layer_hp)]
        layer_hp.append((statistics.mean(values), len(values)))
    return {
        "runs": len(records),
        "cleared": len(hps),
        "clear_rate": len(hps) / len(records),
        "hp_mean": statistics.mean(hps) if hps else None,
        "hp_median": statistics.median(hps) if hps else None,
        "hp_p10": hps[len(hps) // 10] if hps else None,
        "hp_min": hps[0] if hps else None,
        "deaths": dict(sorted(deaths.items())),
        "layer_hp": layer_hp,
        "totals": total_metrics(records),
        "by_type": metrics_by_type(records),
    }


BATTLE_METRICS = ("turns", "damage_taken", "healed", "time")


def total_metrics(records) -> dict | None:
    """整趟總和的平均。比照剩血,只算通關場次;沒有人通關時為 None。"""
    cleared = [r for r in records if r.cleared]
    if not cleared:
        return None
    return {key: statistics.mean(sum(getattr(b, key) for b in r.battles)
                                 for r in cleared)
            for key in BATTLE_METRICS}


def metrics_by_type(records) -> dict:
    """每場戰鬥的平均,按節點類型分組;包含所有打過的戰鬥(含打輸)。
    time_p90:時間由短到長排序後,位於 90% 位置的值。"""
    result = {}
    for node_type in ("battle", "elite", "boss"):
        battles = [b for r in records for b in r.battles if b.node_type == node_type]
        if not battles:
            continue
        stats = {key: statistics.mean(getattr(b, key) for b in battles)
                 for key in BATTLE_METRICS}
        times = sorted(b.time for b in battles)
        stats["time_p90"] = times[len(times) * 9 // 10]
        stats["count"] = len(battles)
        stats["enrage_rate"] = sum(b.enrage_level > 0 for b in battles) / len(battles)
        result[node_type] = stats
    return result
