"""戰鬥(純邏輯):把 Timeline、單位、牌組、卡牌效果串起來。core/ 內不得有 print / input。"""
from enum import Enum

from core.effects import apply_card_effects
from core.timeline import Timeline

HAND_SIZE = 5       # 規則 A:每次輪到玩家抽 5 張
DEFAULT_ENERGY = 3  # 每次輪到玩家能量回滿


class BattleResult(Enum):
    ONGOING = "進行中"
    WON = "勝利"
    LOST = "失敗"


class Battle:
    def __init__(self, player, enemies, deck=None,
                 max_energy: int = DEFAULT_ENERGY, hand_size: int = HAND_SIZE) -> None:
        if not enemies:
            raise ValueError("至少需要一隻敵人")
        if max_energy < 0 or hand_size < 0:
            raise ValueError("max_energy 與 hand_size 不能是負數")
        self.player = player
        self.enemies = list(enemies)
        self.deck = deck              # 只有玩家有牌組;None 代表不使用手牌系統
        self.max_energy = max_energy
        self.hand_size = hand_size
        self.energy = 0               # 能量是戰鬥規則,不放進 Entity
        self.timeline = Timeline()
        # 加入順序 = 平手時的行動順序:玩家先、敵人依列表順序
        self.timeline.add(player, player.speed)
        for enemy in self.enemies:
            self.timeline.add(enemy, enemy.speed)
        # 已從時間軸移除的單位。用 id() 記錄,不用 ==,
        # 因為兩隻同名同血量的史萊姆在 dataclass 的 == 下會被視為相等
        self._removed: set[int] = set()

    @property
    def result(self) -> BattleResult:
        if not self.player.is_alive:
            return BattleResult.LOST
        if not any(e.is_alive for e in self.enemies):
            return BattleResult.WON
        return BattleResult.ONGOING

    def next_actor(self):
        """推進時間,回傳下一個行動者。戰鬥結束後不能再推進。"""
        self._require_ongoing()
        return self.timeline.next_actor()

    # ---- 玩家回合 ----

    def start_player_turn(self) -> list:
        """輪到玩家時呼叫:能量回滿、抽牌。回傳這次抽到的牌。"""
        self._require_ongoing()
        self._require_deck()
        self.energy = self.max_energy
        return self.deck.draw(self.hand_size)

    def end_player_turn(self) -> None:
        """玩家回合結束:棄掉剩餘手牌,能量歸零。"""
        self._require_ongoing()
        self._require_deck()
        self.deck.discard_hand()
        self.energy = 0

    def play_card(self, card, target) -> None:
        """玩家出牌:檢查手牌與能量,扣能量、牌進棄牌堆,最後執行效果。
        所有檢查都在改動狀態之前完成,失敗時不會扣到能量。"""
        self._require_ongoing()
        self._require_deck()
        if not any(c is card for c in self.deck.hand):
            raise ValueError("手牌中沒有這張牌")
        if not target.is_alive:
            raise ValueError("目標已死亡")
        if card.cost > self.energy:
            raise ValueError("能量不足")
        self.energy -= card.cost
        self.deck.play(card)
        self.use_card(card, self.player, target)   # 重用底層

    # ---- 敵人回合 ----

    def enemy_act(self, enemy) -> None:
        """敵人行動:用固定攻擊牌打玩家。不花能量、不看手牌,直接走底層 use_card。"""
        self._require_ongoing()
        if not any(enemy is e for e in self.enemies):
            raise ValueError("不是這場戰鬥的敵人")
        attack = getattr(enemy, "attack", None)
        if attack is None:
            raise ValueError("這個敵人沒有攻擊牌")
        self.use_card(attack, enemy, self.player)

    # ---- 底層 ----

    def use_card(self, card, source, target) -> None:
        """底層:直接執行卡牌效果,並把死亡的單位移出時間軸。
        不管手牌與能量(玩家請用 play_card;敵人行動可直接用這個)。"""
        self._require_ongoing()
        if not source.is_alive:
            raise ValueError("已死亡的單位不能出牌")
        if not target.is_alive:
            raise ValueError("目標已死亡")
        apply_card_effects(card, source, target)
        self._remove_dead()

    def _require_ongoing(self) -> None:
        if self.result is not BattleResult.ONGOING:
            raise RuntimeError("戰鬥已結束")

    def _require_deck(self) -> None:
        if self.deck is None:
            raise RuntimeError("這場戰鬥沒有牌組")

    def _remove_dead(self) -> None:
        for unit in [self.player, *self.enemies]:
            if not unit.is_alive and id(unit) not in self._removed:
                self.timeline.remove(unit)
                self._removed.add(id(unit))
