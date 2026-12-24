"""卡牌 = 資料。只描述「是什麼」,不負責「怎麼執行」(執行在 effects.py)。"""
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Card:
    name: str
    cost: int
    effects: list[dict] = field(default_factory=list)
    exhaust: bool = False   # 消耗:打出後本場戰鬥不再回到牌組

    @classmethod
    def from_dict(cls, data: dict) -> "Card":
        """從字典建立,MVP 2 改成讀 JSON 時直接沿用。"""
        return cls(
            name=data["name"],
            cost=data["cost"],
            effects=list(data.get("effects", [])),
            exhaust=data.get("exhaust", False),
        )
