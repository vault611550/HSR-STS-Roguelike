"""戰鬥(純邏輯):把 Timeline、單位、卡牌效果串起來。core/ 內不得有 print / input。"""
from enum import Enum

from core.effects import apply_card_effects
from core.timeline import Timeline


class BattleResult(Enum):
    ONGOING = "進行中"
    WON = "勝利"
    LOST = "失敗"


class Battle:
    def __init__(self, player, enemies) -> None:
        if not enemies:
            raise ValueError("至少需要一隻敵人")
        self.player = player
        self.enemies = list(enemies)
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

    def use_card(self, card, source, target) -> None:
        """執行卡牌效果,並把死亡的單位移出時間軸。
        暫不處理能量與手牌(之後加入)。"""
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

    def _remove_dead(self) -> None:
        for unit in [self.player, *self.enemies]:
            if not unit.is_alive and id(unit) not in self._removed:
                self.timeline.remove(unit)
                self._removed.add(id(unit))
