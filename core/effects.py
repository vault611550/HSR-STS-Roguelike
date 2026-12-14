"""效果執行。每種效果 type 對應一個處理函式。"""

# delay 效果的上限(單位:%,基準是目標的完整行動距離)
SELF_DELAY_MAX = 100    # 自己延後(出強牌的時間成本)
OTHER_DELAY_MAX = 50    # 推條別人(避免把敵人鎖死)


def _damage(effect: dict, source, target, battle) -> None:
    target.take_damage(effect["value"])


def _heal(effect: dict, source, target, battle) -> None:
    target.heal(effect["value"])


def _delay(effect: dict, source, target, battle) -> None:
    """推條:延後 target 的下次行動。作用在自己與作用在別人的上限不同。"""
    if battle is None:
        raise ValueError("delay 效果需要 battle(要操作行動條)")
    percent = effect["value"]
    limit = SELF_DELAY_MAX if target is source else OTHER_DELAY_MAX
    if not 0 < percent <= limit:
        raise ValueError(f"delay 的 value 必須在 0 到 {limit} 之間(不含 0),收到 {percent}")
    battle.timeline.delay(target, percent)


# 新增效果類型 = 寫一個函式 + 在這裡登記一行
EFFECT_HANDLERS = {
    "damage": _damage,
    "heal": _heal,
    "delay": _delay,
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


def apply_effect(effect: dict, source, target, battle=None) -> None:
    handler = EFFECT_HANDLERS.get(effect["type"])
    if handler is None:
        raise ValueError(f"未知的效果類型:{effect['type']}")
    handler(effect, source, _resolve_target(effect, source, target), battle)


def apply_card_effects(card, source, target, battle=None) -> None:
    """依序執行卡牌上的所有效果。能量扣除、手牌移動由 Battle 負責。
    battle 只有操作行動條的效果(如 delay)才需要。"""
    for effect in card.effects:
        apply_effect(effect, source, target, battle)
