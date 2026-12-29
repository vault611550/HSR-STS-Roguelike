"""狀態效果規則(純邏輯)。狀態資料存在 Entity.statuses,這裡只放「規則」。"""

POISON = "poison"          # 中毒:行動開始時受「層數」點傷害,層數 -1
VULNERABLE = "vulnerable"  # 易傷:受到的傷害 x1.5,行動結束時層數 -1
WEAK = "weak"              # 虛弱:造成的傷害 x0.75,行動結束時層數 -1
KNOWN_STATUSES = (POISON, VULNERABLE, WEAK)

# 狂暴:超時後敵人每級傷害 +25%。由 Battle 施加,刻意不放進 KNOWN_STATUSES,卡牌資料不能使用
ENRAGE = "enrage"
ENRAGE_PERCENT = 25


def modify_damage(amount: int, source, target) -> int:
    """依雙方狀態修正傷害,每一步各自無條件捨去。
    先算攻擊者的虛弱,再算目標的易傷。"""
    # 狂暴最先算(0 層時數值不變)
    amount = amount * (100 + ENRAGE_PERCENT * source.get_status(ENRAGE)) // 100
    if source.get_status(WEAK) > 0:
        amount = amount * 3 // 4
    if target.get_status(VULNERABLE) > 0:
        amount = amount * 3 // 2
    return amount


def start_of_action(unit) -> int:
    """單位行動開始時結算。回傳中毒實際損失的血量。
    中毒是直接扣血,不經過 modify_damage(不受易傷、虛弱影響)。"""
    stacks = unit.get_status(POISON)
    if stacks <= 0:
        return 0
    lost = unit.take_damage(stacks)
    unit.reduce_status(POISON)
    return lost


def end_of_action(unit) -> None:
    """單位行動結束時結算:易傷、虛弱層數各 -1。"""
    unit.reduce_status(VULNERABLE)
    unit.reduce_status(WEAK)
