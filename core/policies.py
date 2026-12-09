"""自動出牌策略。policy(battle) -> (card, target) 或 None(結束回合)。純邏輯。"""


def greedy_policy(battle):
    """出手牌中負擔得起的最便宜一張,攻擊血量最低的存活敵人。"""
    affordable = [c for c in battle.deck.hand if c.cost <= battle.energy]
    if not affordable:
        return None
    alive = [e for e in battle.enemies if e.is_alive]
    if not alive:
        return None
    card = min(affordable, key=lambda c: c.cost)   # 同費用取手牌中最前面的
    target = min(alive, key=lambda e: e.hp)        # 同血量取列表中最前面的
    return card, target
