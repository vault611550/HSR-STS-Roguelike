"""出牌時是否需要玩家選目標(純邏輯,CLI 與未來的 pygame 共用)。"""


def needs_target(card) -> bool:
    """只要有任何一個效果不是 "target": "self",就需要選目標。
    全部效果都作用在自己(如包紮)或沒有效果 -> 不需要。"""
    return any(effect.get("target") != "self" for effect in card.effects)
