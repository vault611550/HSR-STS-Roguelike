"""效果執行。每種效果 type 對應一個處理函式。"""
from core.statuses import KNOWN_STATUSES, modify_damage

# delay 效果的上限(單位:%,基準是目標的完整行動距離)
SELF_DELAY_MAX = 100    # 自己延後(出強牌的時間成本)
OTHER_DELAY_MAX = 50    # 推條別人(避免把敵人鎖死)
# advance 效果的上限(目前只能拉自己)
SELF_ADVANCE_MAX = 50   # 拉條比推條危險,保守一點;之後可評估放寬到 100


def _damage(effect: dict, source, target, battle) -> None:
    target.take_damage(modify_damage(effect["value"], source, target))


def _heal(effect: dict, source, target, battle) -> None:
    target.heal(effect["value"])


def _status(effect: dict, source, target, battle) -> None:
    """施加狀態(中毒、易傷...)。層數會與既有的相加。"""
    name = effect["name"]
    if name not in KNOWN_STATUSES:
        raise ValueError(f"未知的狀態:{name}")
    value = effect["value"]
    if value <= 0:
        raise ValueError(f"status 的 value 必須大於 0,收到 {value}")
    target.add_status(name, value)


def _delay(effect: dict, source, target, battle) -> None:
    """推條:延後 target 的下次行動。作用在自己與作用在別人的上限不同。"""
    if battle is None:
        raise ValueError("delay 效果需要 battle(要操作行動條)")
    percent = effect["value"]
    limit = SELF_DELAY_MAX if target is source else OTHER_DELAY_MAX
    if not 0 < percent <= limit:
        raise ValueError(f"delay 的 value 必須在 0 到 {limit} 之間(不含 0),收到 {percent}")
    battle.timeline.delay(target, percent)


def _advance(effect: dict, source, target, battle) -> None:
    """拉條:提前 target 的下次行動。目前沒有隊友,只允許作用在自己。"""
    if battle is None:
        raise ValueError("advance 效果需要 battle(要操作行動條)")
    if target is not source:
        raise ValueError('advance 目前只能作用在自己(請加上 "target": "self")')
    percent = effect["value"]
    if not 0 < percent <= SELF_ADVANCE_MAX:
        raise ValueError(
            f"advance 的 value 必須在 0 到 {SELF_ADVANCE_MAX} 之間(不含 0),收到 {percent}")
    battle.timeline.advance(target, percent)


# 新增效果類型 = 寫一個函式 + 在這裡登記一行
EFFECT_HANDLERS = {
    "damage": _damage,
    "heal": _heal,
    "status": _status,
    "delay": _delay,
    "advance": _advance,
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
    battle 只有操作行動條的效果(如 delay、advance)才需要。"""
    for effect in card.effects:
        apply_effect(effect, source, target, battle)
