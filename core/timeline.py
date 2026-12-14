"""行動條(純邏輯):決定誰下一個行動。core/ 內不得有 print / input。

所有行動值都用 Fraction 計算,避免 10000/70 這類除不盡的數造成浮點誤差,
讓「平手 = 加入順序」的規則永遠精確成立。"""
from dataclasses import dataclass
from fractions import Fraction

BASE_DISTANCE = 10000     # 行動距離 = 10000 / speed(與 HSR 一致)
MAX_DELAY_PERCENT = 100   # Timeline 層的絕對上限;依對象分開的上限在 effects.py
MAX_ADVANCE_PERCENT = 100


def _to_fraction(x) -> Fraction:
    """int / float / Fraction -> Fraction。float 先轉字串,0.1 就是 1/10,不是二進位近似值。"""
    if isinstance(x, Fraction):
        return x
    if isinstance(x, float):
        return Fraction(str(x))
    return Fraction(x)


def _full_distance(speed: Fraction) -> Fraction:
    """該單位完整的行動距離。"""
    return Fraction(BASE_DISTANCE) / speed


@dataclass
class _Entry:
    entity: object        # 任何物件皆可,Timeline 不依賴 Entity 類別
    speed: Fraction
    remaining: Fraction   # 距離下次行動還剩多少「行動值」


class Timeline:
    def __init__(self) -> None:
        self._entries: list[_Entry] = []   # 依加入順序排列,用來決定平手時誰先
        self.now: Fraction = Fraction(0)   # 戰鬥已經過的時間

    def add(self, entity, speed) -> None:
        """加入單位,第一次行動前的距離 = 10000 / speed。"""
        speed = _to_fraction(speed)
        if speed <= 0:
            raise ValueError("speed 必須大於 0")
        if self._find(entity) is not None:
            raise ValueError("該單位已在時間軸上")
        self._entries.append(_Entry(entity, speed, _full_distance(speed)))

    def remove(self, entity) -> None:
        """移除單位(例如敵人死亡)。"""
        entry = self._find(entity)
        if entry is None:
            raise ValueError("該單位不在時間軸上")
        self._entries.remove(entry)

    def delay(self, entity, percent) -> None:
        """推條:讓單位更晚行動。延後量 = 該單位「完整行動距離」的 percent%。
        percent 必須 0 < percent <= 100。"""
        pct = _to_fraction(percent)
        if not 0 < pct <= MAX_DELAY_PERCENT:
            raise ValueError(f"percent 必須在 0 到 {MAX_DELAY_PERCENT} 之間(不含 0)")
        entry = self._find(entity)
        if entry is None:
            raise ValueError("該單位不在時間軸上")
        entry.remaining += _full_distance(entry.speed) * pct / 100

    def advance(self, entity, percent) -> None:
        """拉條:讓單位更早行動。提前量 = 該單位「完整行動距離」的 percent%。
        remaining 最低夾在 0(立刻可行動),不會變負數、時間不會倒退。
        percent 必須 0 < percent <= 100。"""
        pct = _to_fraction(percent)
        if not 0 < pct <= MAX_ADVANCE_PERCENT:
            raise ValueError(f"percent 必須在 0 到 {MAX_ADVANCE_PERCENT} 之間(不含 0)")
        entry = self._find(entity)
        if entry is None:
            raise ValueError("該單位不在時間軸上")
        entry.remaining = max(Fraction(0),
                              entry.remaining - _full_distance(entry.speed) * pct / 100)

    def next_actor(self):
        """推進時間到下一個行動者,回傳該單位,並重設其行動距離。"""
        if not self._entries:
            raise IndexError("時間軸是空的")
        actor, elapsed = self._advance(self._entries)
        self.now += elapsed
        return actor.entity

    def peek_order(self, n: int) -> list:
        """預覽接下來 n 次行動,回傳 [(預計時間, 單位), ...]。
        在副本上模擬,不改變 Timeline 的任何狀態。
        與 next_actor 共用 _advance,保證預覽與實際一致。"""
        if n < 0:
            raise ValueError("n 不能是負數")
        if n > 0 and not self._entries:
            raise IndexError("時間軸是空的")
        copies = [_Entry(e.entity, e.speed, e.remaining) for e in self._entries]
        now = self.now
        result = []
        for _ in range(n):
            actor, elapsed = self._advance(copies)
            now += elapsed
            result.append((now, actor.entity))
        return result

    @staticmethod
    def _advance(entries: list):
        """對 entries 推進到下一個行動者:扣除經過的行動值、重設行動者距離。
        回傳 (行動者的 entry, 經過的行動值)。會直接修改傳入的 entries。"""
        # min() 遇到相同值會回傳第一個 -> 平手時依加入順序,結果可重現
        actor = min(entries, key=lambda e: e.remaining)
        elapsed = actor.remaining
        for e in entries:
            e.remaining -= elapsed
        actor.remaining = _full_distance(actor.speed)
        return actor, elapsed

    def _find(self, entity):
        for e in self._entries:
            if e.entity is entity:
                return e
        return None
