"""組合挑選(純邏輯):找出本回合能量內總分最高的出法。"""
from itertools import combinations, product

from core.scoring import raw_damage, raw_heal, score_damage_heal
from core.targeting import needs_target


def _evaluate(plan, battle, enemies):
    """plan = [(card, target)]。回傳 (分數, 集火指標),不改變戰鬥狀態。"""
    player = battle.player
    damage = [0] * len(enemies)
    heal = 0
    for card, target in plan:
        heal += raw_heal(card)
        for i, enemy in enumerate(enemies):
            if enemy is target:
                damage[i] += raw_damage(card, player, enemy)
    score = score_damage_heal(0, heal, 0, player.max_hp - player.hp)
    score += sum(score_damage_heal(d, 0, e.hp, 0) for d, e in zip(damage, enemies))
    # 同分時:剩餘血量越集中(平方和越大)代表越集火血少的敵人
    focus = sum(max(e.hp - d, 0) ** 2 for d, e in zip(damage, enemies))
    return score, focus


def best_plan(battle) -> list:
    """列舉所有「能量內的牌組合 x 目標分配」,回傳最好的 [(card, target)]。
    空清單 = 沒有任何出法值得出。"""
    enemies = [e for e in battle.enemies if e.is_alive]
    if not enemies:
        return []
    cards = [c for c in battle.deck.hand if battle.can_play(c)]
    best, best_key = [], None
    for size in range(len(cards) + 1):
        for combo in combinations(cards, size):
            cost = sum(c.cost for c in combo)
            if cost > battle.energy:
                continue
            # 不用選目標的牌只有一種分配(照介面仍要給一個存活敵人)
            choices = [enemies if needs_target(c) else enemies[:1] for c in combo]
            for targets in product(*choices):
                plan = list(zip(combo, targets))
                score, focus = _evaluate(plan, battle, enemies)
                key = (score, focus, -cost, -size)   # 再同分:省能量、少出牌
                if best_key is None or key > best_key:
                    best, best_key = plan, key
    return best


def smart_policy(battle):
    """policy 介面:每次重新規劃,只出計畫中的一張;先攻擊再治療。"""
    plan = best_plan(battle)
    if not plan:
        return None
    return max(plan, key=lambda p: raw_damage(p[0], battle.player, p[1]) > 0)
