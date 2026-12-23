"""出牌評分(純邏輯)。smart_policy 用;只看玩家看得到的資訊,不改變任何狀態。"""
from core.statuses import modify_damage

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
