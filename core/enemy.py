"""敵人 = 有招式循環的 Entity。意圖 = 下一個要用的招式。"""
from dataclasses import dataclass, field

from core.card import Card
from core.entity import Entity


@dataclass
class Enemy(Entity):
    # 繼承的 hp 是 init=False 且沒有預設值,所以子類別新增的欄位都必須給預設值
    attack: Card | None = None                       # 單招敵人的簡便寫法
    moves: list[Card] = field(default_factory=list)  # 招式清單,依序循環
    _move_index: int = field(default=0, init=False, repr=False)

    def __post_init__(self) -> None:
        super().__post_init__()
        self.moves = list(self.moves)
        # 只給 attack 沒給 moves:等同「只有一招的循環」,舊寫法不用改
        if not self.moves and self.attack is not None:
            self.moves = [self.attack]

    @property
    def intent(self) -> Card | None:
        """下一次行動會用的招式;沒有招式回傳 None。"""
        if not self.moves:
            return None
        return self.moves[self._move_index % len(self.moves)]

    def advance_move(self) -> None:
        """行動完畢後前進到下一招(循環)。沒有招式時什麼都不做。"""
        if self.moves:
            self._move_index = (self._move_index + 1) % len(self.moves)
