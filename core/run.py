"""一趟 run(純邏輯):跨戰鬥保留玩家血量與牌組。core/ 內不得有 print / input。

Run 只存「純資料」(血量、卡名清單、遺物名清單、地圖進度),每場戰鬥才建立 Entity 與 Card 物件:
狀態不會殘留到下一場,MVP 4 存檔也只需序列化這些資料。"""
import random
from dataclasses import dataclass, field

from core.battle import Battle, BattleResult
from core.card import Card
from core.content import (CARD_DATA, MAP_DATA, RELIC_DATA, RELIC_POOL_DATA,
                          REWARD_DATA, STARTER_DECK)
from core.deck import Deck
from core.entity import Entity
from core.relics import attach_relics

PLAYER_MAX_HP = 80
PLAYER_SPEED = 100
REWARD_COUNT = 3   # 每次獎勵提供幾張(3 選 1)
DEFAULT_MAP = "act1"
REST_HEAL_PERCENT = 30   # 休息回復的血量比例(%)
SAVE_VERSION = 1   # 存檔格式版本;日後改格式時遞增,讀檔時據此判斷能否支援


def starter_deck_names() -> list[str]:
    """起始牌組的卡名清單(依 decks.json 展開張數)。"""
    return [name for name, count in STARTER_DECK.items() for _ in range(count)]


@dataclass
class Run:
    max_hp: int = PLAYER_MAX_HP
    speed: int = PLAYER_SPEED
    deck: list[str] = field(default_factory=starter_deck_names)   # 卡名清單
    post_battle_heal_percent: int = 0   # 戰後回血比例(%,之後由難度設定決定)
    map_name: str = DEFAULT_MAP
    relics: list[str] = field(default_factory=list)   # 遺物名清單(只存名字,比照卡牌)
    hp: int = field(init=False)
    battles_won: int = field(default=0, init=False)
    node_index: int = field(default=0, init=False)   # 目前在第幾層(從 0 起算)
    # 目前等待玩家處理的獎勵選項(卡名);空清單 = 沒有待處理的獎勵
    reward_offer: list[str] = field(default_factory=list, init=False)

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
        if self.map_name not in MAP_DATA:
            raise ValueError(f"未知的地圖:{self.map_name!r}")
        for name in self.relics:
            if name not in RELIC_DATA:
                raise ValueError(f"持有未知的遺物:{name!r}")
        if len(set(self.relics)) != len(self.relics):
            raise ValueError("遺物不能重複")   # 比照 STS:同一個遺物只會拿到一次
        self.deck = list(self.deck)   # 複製,不與外部共用同一份清單
        self.relics = list(self.relics)
        self.hp = self.max_hp

    @property
    def is_over(self) -> bool:
        return self.hp <= 0

    # ---- 地圖進度 ----

    @property
    def is_cleared(self) -> bool:
        """所有層都走完 = 通關。"""
        return self.node_index >= len(MAP_DATA[self.map_name])

    def current_choices(self) -> list[dict]:
        """目前這層可選的節點。回傳複本,避免呼叫端改到共用的地圖資料。"""
        if self.is_cleared:
            raise RuntimeError("地圖已經走完")
        return [dict(node) for node in MAP_DATA[self.map_name][self.node_index]]

    def advance_node(self) -> None:
        """目前節點處理完畢,前進到下一層。"""
        if self.is_over:
            raise RuntimeError("這趟 run 已經結束")
        if self.is_cleared:
            raise RuntimeError("地圖已經走完")
        if self.reward_offer:
            raise RuntimeError("獎勵尚未處理")
        self.node_index += 1

    def rest(self) -> int:
        """在休息節點回血並前進到下一層,回傳實際回復量。
        回血與前進綁在一起,同一個休息點才不能重複使用。"""
        if self.is_over:
            raise RuntimeError("這趟 run 已經結束")
        if self.reward_offer:
            raise RuntimeError("獎勵尚未處理")
        if not any(node["type"] == "rest" for node in self.current_choices()):
            raise RuntimeError("目前這層沒有休息節點")
        heal = self.max_hp * REST_HEAL_PERCENT // 100
        restored = min(heal, self.max_hp - self.hp)
        self.hp += restored
        self.advance_node()
        return restored

    # ---- 戰鬥 ----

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
        battle = Battle(self.make_player(), enemies, deck=self.make_deck(rng))
        # 每場戰鬥重新訂閱:遺物的觸發狀態只存在這場 battle 的事件匯流排裡,不殘留到下一場
        attach_relics(battle, [RELIC_DATA[name] for name in self.relics])
        return battle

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

    # ---- 獎勵選牌 ----

    def offer_rewards(self, rng: random.Random, pool: str = "common") -> list[str]:
        """從獎勵池均勻隨機抽 REWARD_COUNT 張(同一次不重複;池子不足就有幾張給幾張)。
        上一份獎勵還沒處理時不能再抽,否則玩家可以一直重抽。"""
        if self.is_over:
            raise RuntimeError("這趟 run 已經結束")
        if self.reward_offer:
            raise RuntimeError("上一份獎勵尚未處理")
        if pool not in REWARD_DATA:
            raise ValueError(f"未知的獎勵池:{pool!r}")
        names = REWARD_DATA[pool]
        self.reward_offer = rng.sample(names, min(REWARD_COUNT, len(names)))
        return list(self.reward_offer)

    def take_reward(self, name: str) -> None:
        """選一張加入牌組。只接受剛提供的選項。"""
        if not self.reward_offer:
            raise RuntimeError("目前沒有待處理的獎勵")
        if name not in self.reward_offer:
            raise ValueError(f"{name!r} 不在這次的獎勵選項中")
        self.deck.append(name)
        self.reward_offer = []

    def skip_reward(self) -> None:
        """跳過這次獎勵(避免稀釋牌組)。"""
        if not self.reward_offer:
            raise RuntimeError("目前沒有待處理的獎勵")
        self.reward_offer = []

    # ---- 遺物獎勵 ----

    def grant_relic(self, rng: random.Random, pool: str = "elite") -> str | None:
        """從遺物池隨機給 1 個還沒擁有的遺物,直接加入 relics 並回傳名稱。
        池內的遺物都已擁有時回傳 None。第一版沒有「待處理」狀態,遺物變多後再升級成 3 選 1。"""
        if self.is_over:
            raise RuntimeError("這趟 run 已經結束")
        if pool not in RELIC_POOL_DATA:
            raise ValueError(f"未知的遺物池:{pool!r}")
        candidates = [name for name in RELIC_POOL_DATA[pool] if name not in self.relics]
        if not candidates:
            return None
        name = rng.choice(candidates)
        self.relics.append(name)
        return name

    # ---- 存檔 ----

    def to_dict(self) -> dict:
        """轉成可直接 json.dumps 的純資料 dict(含 version)。
        list 一律複製,呼叫端修改回傳值不會影響這個 Run。"""
        return {
            "version": SAVE_VERSION,
            "max_hp": self.max_hp,
            "speed": self.speed,
            "deck": list(self.deck),
            "post_battle_heal_percent": self.post_battle_heal_percent,
            "map_name": self.map_name,
            "relics": list(self.relics),
            "hp": self.hp,
            "battles_won": self.battles_won,
            "node_index": self.node_index,
            "reward_offer": list(self.reward_offer),
        }
