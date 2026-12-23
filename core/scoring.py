"""出牌評分(純邏輯)。smart_policy 用;只看玩家看得到的資訊,不改變任何狀態。"""
from core.statuses import POISON, VULNERABLE, WEAK, modify_damage

# 權重是初始猜測值,之後用批次模擬調整
DAMAGE_WEIGHT = 1.0
HEAL_WEIGHT = 0.8    # 傷害能讓敵人提早倒下,所以治療看得稍低
KILL_BONUS = 8.0     # 擊殺會讓敵人少行動,額外加分


def raw_damage(card, source, target) -> int:
    """這張牌打在 target 上的傷害(含虛弱、易傷,不考慮剩餘血量)。
    逐段呼叫 modify_damage,捨去方式才會和實際結算一致。"""
    return sum(modify_damage(e["value"], source, target)
               for e in card.effects
               if e["type"] == "damage" and e.get("target") != "self")


def raw_heal(card) -> int:
    """這張牌對自己的治療量(不考慮血量上限)。"""
    return sum(e["value"] for e in card.effects
               if e["type"] == "heal" and e.get("target") == "self")


def score_damage_heal(damage, heal, target_hp, missing_hp) -> float:
    """傷害只算到目標剩餘血量、治療只算到缺少的血量,溢出的部分不給分。
    血量由呼叫端傳入,組合評分時才能傳「前面幾張打完後的剩餘值」。"""
    score = DAMAGE_WEIGHT * min(damage, target_hp)
    score += HEAL_WEIGHT * min(heal, missing_hp)
    if target_hp > 0 and damage >= target_hp:
        score += KILL_BONUS
    return score


POISON_WEIGHT = 0.8        # 中毒要等敵人行動才扣血,打折
PREVENT_WEIGHT = 0.8       # 虛弱少受的傷害,比照治療
LATER_STACK_VALUE = 1.0    # 看不到的未來行動 / 回合,每層給固定估值


def added_stacks(plan, target, name) -> int:
    """這個出法會讓 target 多幾層 name。plan = [(card, target)]。"""
    return sum(e["value"] for card, t in plan if t is target
               for e in card.effects
               if e["type"] == "status" and e["name"] == name
               and e.get("target") != "self")


def _poison_total(stacks) -> int:
    """中毒 n 層一路扣完的總傷害:n + (n-1) + ... + 1。"""
    return stacks * (stacks + 1) // 2


def score_status(plan, enemy, player, hp_left) -> float:
    """對 enemy 上狀態的價值。hp_left = 本回合直接傷害後的剩餘血量,死了就沒有價值。"""
    if hp_left <= 0:
        return 0.0
    score = 0.0

    poison = added_stacks(plan, enemy, POISON)
    if poison:
        old = enemy.get_status(POISON)
        gain = (min(_poison_total(old + poison), hp_left)
                - min(_poison_total(old), hp_left))
        score += POISON_WEIGHT * gain

    weak = added_stacks(plan, enemy, WEAK)
    if weak:
        # 下一招看得到,能精確算出少受多少;之後的行動用固定估值
        if not enemy.get_status(WEAK) and enemy.intent is not None:
            now = raw_damage(enemy.intent, enemy, player)
            score += PREVENT_WEIGHT * (now - now * 3 // 4)
            weak -= 1
        score += LATER_STACK_VALUE * weak

    # 本回合的加成算在傷害裡,這裡只算「之後的回合」
    score += LATER_STACK_VALUE * added_stacks(plan, enemy, VULNERABLE)
    return score
