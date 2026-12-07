
# core/timeline.py
"""行動條(純邏輯):決定誰下一個行動。core/ 內不得有 print / input。"""
from dataclasses import dataclass

BASE_DISTANCE = 10000  # 行動距離 = 10000 / speed(與 HSR 一致)


@dataclass
class _Entry:
    entity: object      # 任何物件皆可,Timeline 不依賴 Entity 類別
    speed: float
    remaining: float    # 距離下次行動還剩多少「行動值」


class Timeline:
    def __init__(self) -> None:
        self._entries: list[_Entry] = []   # 依加入順序排列,用來決定平手時誰先
        self.now: float = 0.0              # 戰鬥已經過的時間

    def add(self, entity, speed: float) -> None:
        """加入單位,第一次行動前的距離 = 10000 / speed。"""
        if speed <= 0:
            raise ValueError("speed 必須大於 0")
        if self._find(entity) is not None:
            raise ValueError("該單位已在時間軸上")
        self._entries.append(_Entry(entity, speed, BASE_DISTANCE / speed))

    def remove(self, entity) -> None:
        """移除單位(例如敵人死亡)。"""
        entry = self._find(entity)
        if entry is None:
            raise ValueError("該單位不在時間軸上")
        self._entries.remove(entry)

    def next_actor(self):
        """推進時間到下一個行動者,回傳該單位,並重設其行動距離。"""
        if not self._entries:
            raise IndexError("時間軸是空的")
        # min() 遇到相同值會回傳第一個 -> 平手時依加入順序,結果可重現
        actor = min(self._entries, key=lambda e: e.remaining)
        elapsed = actor.remaining
        for e in self._entries:
            e.remaining -= elapsed
        self.now += elapsed
        actor.remaining = BASE_DISTANCE / actor.speed
        return actor.entity

    def _find(self, entity):
        for e in self._entries:
            if e.entity is entity:
                return e
        return None
