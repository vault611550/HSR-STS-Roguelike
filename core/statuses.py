"""狀態效果規則(純邏輯)。狀態資料存在 Entity.statuses,這裡只放「規則」。"""

POISON = "poison"          # 中毒:行動開始時受「層數」點傷害,層數 -1
VULNERABLE = "vulnerable"  # 易傷:受到的傷害 x1.5,行動結束時層數 -1
KNOWN_STATUSES = (POISON, VULNERABLE)


def modify_damage(amount: int, source, target) -> int:
    """依雙方狀態修正傷害(無條件捨去)。source 目前未使用,日後虛弱、力量會用到。"""
    if target.get_status(VULNERABLE) > 0:
        return amount * 3 // 2
    return amount


def start_of_action(unit) -> int:
    """單位行動開始時結算。回傳中毒實際損失的血量。
    中毒是直接扣血,不經過 modify_damage(不受易傷影響)。"""
    stacks = unit.get_status(POISON)
    if stacks <= 0:
        return 0
    lost = unit.take_damage(stacks)
    unit.reduce_status(POISON)
    return lost


def end_of_action(unit) -> None:
    """單位行動結束時結算:易傷層數 -1。"""
    unit.reduce_status(VULNERABLE)
