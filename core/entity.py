"""單位(玩家與敵人共用)。純邏輯,不得有 print / input。"""
from dataclasses import dataclass, field


@dataclass
class Entity:
    name: str
    max_hp: int
    speed: float
    hp: int = field(init=False)  # 由 max_hp 決定,不讓外部傳入
    # 狀態名 -> 層數。層數歸零就從字典移除
    statuses: dict[str, int] = field(default_factory=dict, init=False)
    # 累計實際扣血與回血量(模擬統計用);每場戰鬥新建玩家,自然歸零
    damage_taken: int = field(default=0, init=False, compare=False)
    healed: int = field(default=0, init=False, compare=False)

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
        self.damage_taken += lost
        return lost

    def heal(self, amount: int) -> int:
        """回血,不超過 max_hp。回傳實際回復量(與 take_damage 對稱)。
        已死亡的單位不能被治療(不做復活)。"""
        if amount < 0:
            raise ValueError("治療量不能是負數")
        if not self.is_alive:
            raise ValueError("已死亡的單位不能被治療")
        restored = min(amount, self.max_hp - self.hp)
        self.hp += restored
        self.healed += restored
        return restored

    # ---- 狀態 ----

    def get_status(self, name: str) -> int:
        return self.statuses.get(name, 0)

    def add_status(self, name: str, amount: int) -> None:
        """增加層數(已有就相加)。amount 必須 > 0。"""
        if amount <= 0:
            raise ValueError("狀態層數必須大於 0")
        self.statuses[name] = self.statuses.get(name, 0) + amount

    def reduce_status(self, name: str, amount: int = 1) -> None:
        """減少層數,歸零就移除。沒有這個狀態時什麼都不做。"""
        if name not in self.statuses:
            return
        left = self.statuses[name] - amount
        if left > 0:
            self.statuses[name] = left
        else:
            del self.statuses[name]
