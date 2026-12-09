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
        self.energy = 0               # 能量是戰鬥規則,不放進
