"""效果執行。每種效果 type 對應一個處理函式。"""


def _damage(effect: dict, source, target) -> None:
    target.take_damage(effect["value"])


# 新增效果類型 = 寫一個函式 + 在這裡登記一行
EFFECT_HANDLERS = {
    "damage": _damage,
}


def apply_effect(effect: dict, source, target) -> None:
    handler = EFFECT_HANDLERS.get(effect["type"])
    if handler is None:
        raise ValueError(f"未知的效果類型:{effect['type']}")
    handler(effect, source, target)


def apply_card_effects(card, source, target) -> None:
    """依序執行卡牌上的所有效果。能量扣除、手牌移動由未來的 Battle 負責。"""
    for effect in card.effects:
        apply_effect(effect, source, target)
