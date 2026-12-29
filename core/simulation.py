"""不經 UI 自動跑完一趟 run(純邏輯)。MVP 5 的平衡模擬用。

三種決定都以函式傳入:
    policy(battle) -> (card, target) 或 None          戰鬥出牌
    route_policy(run, choices) -> node                選路線
    reward_policy(run, offer, rng) -> 卡名 或 None    選獎勵(None = 跳過)
"""
import random

from core.battle import BattleResult
from core.content import make_encounter
from core.policies import greedy_policy
from core.run import DEFAULT_MAP, PLAYER_MAX_HP, Run, starter_deck_names


# ---- 路線策略 ----

def _prefer(choices, node_type):
    """有指定類型的節點就選它,沒有就選第一個。"""
    return next((n for n in choices if n["type"] == node_type), choices[0])


def prefer_rest(run, choices):
    return _prefer(choices, "rest")


def prefer_elite(run, choices):
    return _prefer(choices, "elite")


# ---- 獎勵策略 ----

def take_random(run, offer, rng):
    return rng.choice(offer)


def skip_all(run, offer, rng):
    return None


# ---- 模擬 ----

def simulate_run(seed=None, map_name=DEFAULT_MAP, policy=greedy_policy,
                 route_policy=prefer_rest, reward_policy=take_random,
                 relics=None, deck=None, max_hp=PLAYER_MAX_HP,
                 on_battle=None) -> Run:
    """自動跑完一趟 run,回傳結束後的 Run(通關或死亡)。
    rng 只給遊戲本身(洗牌、獎勵、遺物);獎勵策略另用 policy_rng,
    策略裡的隨機才不會打亂遊戲的亂數順序。
    死亡時 node_index 停在倒下的那一層(從 0 起算)。
    deck = 起始牌組的卡名清單(None = 正式起始牌組);max_hp = 血量上限。
    on_battle(node_type, battle):每場戰鬥打完(含打輸)呼叫一次,給統計用。"""
    rng = random.Random(seed)
    policy_rng = random.Random(None if seed is None else f"policy-{seed}")
    run = Run(max_hp=max_hp, map_name=map_name, relics=relics or [],
              deck=starter_deck_names() if deck is None else deck)

    while not run.is_cleared:
        choices = run.current_choices()
        node = route_policy(run, choices)
        if node not in choices:
            raise ValueError(f"路線策略選了不存在的節點:{node!r}")
        if node["type"] == "rest":
            run.rest()
            continue

        battle = run.start_battle(make_encounter(node["encounter"]), rng,
                                  enrage_time=node.get("time_limit"))
        battle.run(policy)
        if on_battle is not None:
            on_battle(node["type"], battle)
        result, _ = run.settle_battle(battle, node["type"], rng)
        if result is BattleResult.LOST:
            break
        if not run.is_cleared:   # 最後一層不給獎勵
            offer = run.offer_rewards(rng)
            choice = reward_policy(run, offer, policy_rng)
            if choice is None:
                run.skip_reward()
            else:
                run.take_reward(choice)
    return run
