"""效果執行。每種效果 type 對應一個處理函式。"""


def _damage(effect: dict, source, target) -> None:
    target.take_damage(effect["value"])


def _heal(effect: dict, source, target) -> None:
    target.heal(effect["value"])


# 新增效果類型 = 寫一個函式 + 在這裡登記一行
EFFECT_HANDLERS = {
    "damage": _damage,
    "heal": _heal,
}


def _resolve_target(effect: dict, source, target):
    """效果可用選填的 "target" 欄位指定作用對象:
    省略 = 作用在出牌時選的目標;"self" = 作用在出牌者自己。"""
    which = effect.get("target")
    if which is None:
        return target
    if which == "self":
        return source
    raise ValueError(f"未知的效果目標:{which}")


def apply_effect(effect: dict, source, target) -> None:
    handler = EFFECT_HANDLERS.get(effect["type"])
    if handler is None:
        raise ValueError(f"未知的效果類型:{effect['type']}")
    handler(effect, source, _resolve_target(effect, source, target))


def apply_card_effects(card, source, target) -> None:
    """依序執行卡牌上的所有效果。能量扣除、手牌移動由 Battle 負責。"""
    for effect in card.effects:
        apply_effect(effect, source, target)
