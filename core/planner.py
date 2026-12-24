"""組合挑選(純邏輯):找出本回合能量內總分最高的出法。"""
import copy
from itertools import combinations, product

from core.battle import PREVIEW_LIMIT
from core.scoring import (added_stacks, raw_damage, raw_heal,
                          score_exhaust_waste,
                          score_damage_heal, score_status, score_timing,
                          time_shift)
from core.statuses import VULNERABLE
from core.targeting import needs_target


def _with_vulnerable(enemy, plan):
    """計畫中會上易傷時,回傳帶易傷的複本來算傷害;原本的敵人不變。"""
    stacks = added_stacks(plan, enemy, VULNERABLE)
    if not stacks:
        return enemy
    preview = copy.copy(enemy)
    preview.statuses = dict(enemy.statuses)
    preview.add_status(VULNERABLE, stacks)
    return preview


def _evaluate(plan, battle, enemies, order):
    """plan = [(card, target)]。回傳 (分數, 集火指標),不改變戰鬥狀態。"""
    player = battle.player
    heal = sum(raw_heal(card) for card, _ in plan)
    score = score_damage_heal(0, heal, 0, player.max_hp - player.hp)
    score += score_exhaust_waste(plan, player.max_hp - player.hp)
    focus = 0
    survivors = []
    for enemy in enemies:
        preview = _with_vulnerable(enemy, plan)
        damage = sum(raw_damage(card, player, preview)
                     for card, target in plan if target is enemy)
        hp_left = max(enemy.hp - damage, 0)
        score += score_damage_heal(damage, 0, enemy.hp, 0)
        score += score_status(plan, enemy, player, hp_left)
        # 同分時:剩餘血量越集中(平方和越大)代表越集火血少的敵人
        focus += hp_left ** 2
        if hp_left:
            survivors.append(enemy)
    if survivors:   # 全滅就沒有下一回合,不用算時間成本
        score += score_timing(time_shift(plan), order, player, survivors)
    return score, focus


def _is_advance(card) -> bool:
    return any(e["type"] == "advance" for e in card.effects)


def best_plan(battle, banned=frozenset()) -> list:
    """列舉所有「能量內的牌組合 x 目標分配」,回傳最好的 [(card, target)]。
    空清單 = 沒有任何出法值得出。
    banned = 不准出的卡名(強度分析的禁牌檢查用)。"""
    enemies = [e for e in battle.enemies if e.is_alive]
    if not enemies:
        return []
    cards = [c for c in battle.deck.hand
             if battle.can_play(c) and c.name not in banned]
    # 固定看滿 10 次行動,延後後插進來的敵人才看得到
    order = battle.preview_order(PREVIEW_LIMIT, PREVIEW_LIMIT)
    best, best_key = [], None
    for size in range(len(cards) + 1):
        for combo in combinations(cards, size):
            cost = sum(c.cost for c in combo)
            if cost > battle.energy:
                continue
            if sum(_is_advance(c) for c in combo) > 1:   # 每回合限用一次拉條
                continue
            # 不用選目標的牌只有一種分配(照介面仍要給一個存活敵人)
            choices = [enemies if needs_target(c) else enemies[:1] for c in combo]
            for targets in product(*choices):
                plan = list(zip(combo, targets))
                score, focus = _evaluate(plan, battle, enemies, order)
                key = (score, focus, -cost, -size)   # 再同分:省能量、少出牌
                if best_key is None or key > best_key:
                    best, best_key = plan, key
    return best


def _priority(battle, play) -> int:
    """出牌順序:易傷 -> 攻擊 -> 其他。"""
    card, target = play
    if added_stacks([play], target, VULNERABLE):
        return 2
    return 1 if raw_damage(card, battle.player, target) > 0 else 0


def smart_policy(battle, banned=frozenset()):
    """policy 介面:每次重新規劃,只出計畫中優先度最高的一張。"""
    plan = best_plan(battle, banned)
    if not plan:
        return None
    return max(plan, key=lambda play: _priority(battle, play))
