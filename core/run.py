"""一趟 run(純邏輯):跨戰鬥保留玩家血量與牌組。core/ 內不得有 print / input。

Run 只存「純資料」(血量、卡名清單),每場戰鬥才建立 Entity 與 Card 物件:
狀態不會殘留到下一場,MVP 4 存檔也只需序列化這些資料。"""
import random
from dataclasses import dataclass, field

from core.battle import Battle, BattleResult
from core.card import Card
from core.content import CARD_DATA, STARTER_DECK
from core.deck import Deck
from core.entity import Entity

PLAYER_MAX_HP = 80
PLAYER_SPEED = 100


def starter_deck_names() -> list[str]:
    """起始牌組的卡名清單(依 decks.json 展開張數)。"""
    return [name for name, count in STARTER_DECK.items() for _ in range(count)]


@dataclass
class Run:
    max_hp: int = PLAYER_MAX_HP
    speed: int = PLAYER_SPEED
    deck: list[str] = field(default_factory=starter_deck_names)   # 卡名清單
    post_battle_heal_percent: int = 0   # 戰後回血比例(%,之後由難度設定決定)
    hp: int = field(init=False)
    battles_won: int = field(default=0, init=False)

    def __post_init__(self) -> None:
        if self.max_hp <= 0 or self.speed <= 0:
            raise ValueError("max_hp 與 speed 必須大於 0")
        if not 0 <= self.post_battle_heal_percent <= 100:
            raise ValueError("post_battle_heal_percent 必須在 0 到 100 之間")
        if not self.deck:
            raise ValueError("牌組不能是空的")
        for name in self.deck:
            if name not in CARD_DATA:
                raise ValueError(f"牌組中有未知的卡牌:{name!r}")
        self.deck = list(self.deck)   # 複製,不與外部共用同一份清單
        self.hp = self.max_hp

    @property
    def is_over(self) -> bool:
        return self.hp <= 0

    def make_player(self) -> Entity:
        """每場戰鬥建立全新的玩家 Entity(沒有殘留狀態),血量取自 Run。"""
        player = Entity("你", self.max_hp, self.speed)
        player.hp = self.hp
        return player

    def make_deck(self, rng: random.Random) -> Deck:
        """由卡名清單建立獨立的 Card 物件(Deck 以 is 辨識手牌)。"""
        return Deck([Card.from_dict(CARD_DATA[name]) for name in self.deck], rng)

    def start_battle(self, enemies, rng: random.Random) -> Battle:
        if self.is_over:
            raise RuntimeError("這趟 run 已經結束")
        return Battle(self.make_player(), enemies, deck=self.make_deck(rng))

    def finish_battle(self, battle: Battle) -> BattleResult:
        """戰鬥結束後結算:把玩家血量帶回 Run。
        勝利 -> 套用戰後回血(無條件捨去,不超過 max_hp);失敗 -> run 結束。"""
        result = battle.result
        if result is BattleResult.ONGOING:
            raise RuntimeError("戰鬥尚未結束")
        if result is BattleResult.LOST:
            self.hp = 0
            return result
        heal = self.max_hp * self.post_battle_heal_percent // 100
        self.hp = min(self.max_hp, battle.player.hp + heal)
        self.battles_won += 1
        return result
