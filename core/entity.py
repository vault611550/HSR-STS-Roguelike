"""單位(玩家與敵人共用)。純邏輯,不得有 print / input。"""
from dataclasses import dataclass, field


@dataclass
class Entity:
    name: str
    max_hp: int
    speed: float
    hp: int = field(init=False)  # 由 max_hp 決定,不讓外部傳入

    def __post_init__(self) -> None:
        if self.max_hp <= 0:
            raise ValueError("max_hp 必須大於 0")
        if self.speed <= 0:
            raise ValueError("speed 必須大於 0")
        self.hp = self.max_hp

    @property
    def is_alive(self) -> bool:
        return self.hp > 0

    def take_damage(self, amount: int) -> int:
        """受傷,血量最低為 0。回傳實際損失的血量(之後做傷害統計會用到)。"""
        if amount < 0:
            raise ValueError("傷害不能是負數")
        lost = min(amount, self.hp)
        self.hp -= lost
        return lost
