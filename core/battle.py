"""戰鬥(純邏輯):把 Timeline、單位、牌組、卡牌效果串起來。core/ 內不得有 print / input。"""
from enum import Enum

from core.effects import apply_card_effects
from core.events import BATTLE_START, ENEMY_DIED, PLAYER_TURN_START, EventBus
from core.statuses import ENRAGE, end_of_action, start_of_action
from core.timeline import Timeline

HAND_SIZE = 5       # 規則 A:每次輪到玩家抽 5 張
DEFAULT_ENERGY = 3  # 每次輪到玩家能量回滿
MAX_ACTIONS = 1000  # run() 的行動上限,防止無限戰鬥
PREVIEW_MIN = 5     # 行動順序預覽:至少顯示幾次行動
PREVIEW_LIMIT = 10  # 行動順序預覽:最多顯示幾次(避免一行過長)
ENRAGE_INTERVAL = 100  # 超時後每經過多少時間再升一級


def _has_advance(card) -> bool:
    """這張牌是否帶拉條效果(受「每回合一次」限制)。"""
    return any(effect["type"] == "advance" for effect in card.effects)


class BattleResult(Enum):
    ONGOING = "進行中"
    WON = "勝利"
    LOST = "失敗"


class Battle:
    def __init__(self, player, enemies, deck=None,
                 max_energy: int = DEFAULT_ENERGY, hand_size: int = HAND_SIZE,
                 enrage_time: int | None = None) -> None:
        if not enemies:
            raise ValueError("至少需要一隻敵人")
        if max_energy < 0 or hand_size < 0:
            raise ValueError("max_energy 與 hand_size 不能是負數")
        if enrage_time is not None and enrage_time <= 0:
            raise ValueError("enrage_time 必須大於 0")
        self.player = player
        self.enemies = list(enemies)
        self.deck = deck              # 只有玩家有牌組;None 代表不使用手牌系統
        self.max_energy = max_energy
        self.hand_size = hand_size
        self.energy = 0               # 能量是戰鬥規則,不放進 Entity
        self._advance_used = False    # 本回合是否已用過拉條(防連續行動)
        self.last_poison_loss = 0     # 最近一次 step 開始時,行動者因中毒損失的血量(給 UI 顯示)
        self.player_turns = 0         # 玩家回合數(模擬統計用)
        self.enrage_time = enrage_time   # None = 這場戰鬥沒有時限
        self.enrage_level = 0
        self.events = EventBus()      # 事件匯流排:遺物(日後也可以是敵人)在這裡訂閱
        self.trigger_log: list[str] = []   # 最近一次 step 內觸發的遺物名(給 UI 顯示),每次 step 開頭清空
        self._started = False         # battle_start 是否已發出(第一次 step 時發)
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

    def preview_order(self, min_count: int = PREVIEW_MIN,
                      limit: int = PREVIEW_LIMIT) -> list:
        """預覽接下來的行動,回傳 [(預計時間, 單位), ...],不改變戰鬥狀態。
        規則:顯示到「下一次玩家行動」為止(含玩家),但至少 min_count 次;
        最多 limit 次(玩家太久才行動時截斷)。戰鬥結束回傳空清單。"""
        if min_count < 0 or limit < min_count:
            raise ValueError("需要 0 <= min_count <= limit")
        if self.result is not BattleResult.ONGOING:
            return []
        upcoming = self.timeline.peek_order(limit)
        for i, (_, unit) in enumerate(upcoming):
            if unit is self.player:
                return upcoming[:max(min_count, i + 1)]
        return upcoming   # limit 次內玩家都沒行動 -> 全部顯示(已被 limit 截斷)

    # ---- 戰鬥迴圈 ----

    def step(self, policy):
        """執行「一個行動者」的完整回合,回傳該行動者(UI 可據此更新畫面)。
        流程:行動開始的狀態結算(中毒)-> 行動 -> 行動結束的狀態結算(易傷)。
        行動者若死於中毒,就不行動。
        policy(battle) -> (card, target) 或 None(None = 結束回合)。"""
        self._require_ongoing()
        self.trigger_log = []   # 每次 step 重新記錄,UI 讀到的就是這一步觸發的遺物
        if not self._started:
            # 第一次行動前發出;放在 next_actor 之前,開場拉條才會影響誰先動
            self._started = True
            self.events.emit(BATTLE_START)
        actor = self.next_actor()
        self.last_poison_loss = self._start_of_action(actor)
        if self.result is not BattleResult.ONGOING or not actor.is_alive:
            return actor
        if actor is self.player:
            self.start_player_turn()
            while self.result is BattleResult.ONGOING:
                choice = policy(self)
                if choice is None:
                    break
                card, target = choice
                self.play_card(card, target)
            # 迴圈負責收尾,UI 不會漏呼叫 end_player_turn;戰鬥已結束就不用棄牌
            if self.result is BattleResult.ONGOING:
                self.end_player_turn()
        else:
            self.enemy_act(actor)
        if self.result is BattleResult.ONGOING:
            end_of_action(actor)
        return actor

    def run(self, policy, max_actions: int = MAX_ACTIONS) -> BattleResult:
        """一路跑到分出勝負。超過 max_actions 個行動仍未結束 -> RuntimeError。"""
        actions = 0
        while self.result is BattleResult.ONGOING:
            if actions >= max_actions:
                raise RuntimeError(f"超過 {max_actions} 個行動仍未分出勝負")
            self.step(policy)
            actions += 1
        return self.result

    def _start_of_action(self, actor) -> int:
        """行動開始的狀態結算;有人因此死亡就移出時間軸。回傳中毒損失的血量。"""
        lost = start_of_action(actor)
        self._remove_dead()
        return lost

    # ---- 玩家回合 ----

    def start_player_turn(self) -> list:
        """輪到玩家時呼叫:能量回滿、拉條額度重設、抽牌。回傳這次抽到的牌。"""
        self._require_ongoing()
        self._require_deck()
        self.energy = self.max_energy
        self.player_turns += 1
        self._update_enrage()   # 只在玩家回合開始時升級,回合中意圖不會突然變動
        self._advance_used = False
        drawn = self.deck.draw(self.hand_size)
        self.events.emit(PLAYER_TURN_START)   # 抽牌、能量回滿之後
        return drawn

    def end_player_turn(self) -> None:
        """玩家回合結束:棄掉剩餘手牌,能量歸零。"""
        self._require_ongoing()
        self._require_deck()
        self.deck.discard_hand()
        self.energy = 0

    def can_play(self, card) -> bool:
        """這張牌現在能不能出(手牌、能量、拉條限制)。
        CLI 與自動策略共用,避免選了不合法的牌。目標是否存活由呼叫端選擇。"""
        if self.deck is None or self.result is not BattleResult.ONGOING:
            return False
        if not any(c is card for c in self.deck.hand):
            return False
        if card.cost > self.energy:
            return False
        if _has_advance(card) and self._advance_used:
            return False
        return True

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
        if _has_advance(card) and self._advance_used:
            raise ValueError("本回合已使用過拉條")
        self.energy -= card.cost
        self.deck.play(card)
        self.use_card(card, self.player, target)   # 重用底層
        if _has_advance(card):
            self._advance_used = True

    # ---- 敵人回合 ----

    def enemy_act(self, enemy) -> None:
        """敵人行動:使用目前的意圖(下一招)打玩家,成功後才前進到下一招。
        不花能量、不看手牌,直接走底層 use_card。"""
        self._require_ongoing()
        if not any(enemy is e for e in self.enemies):
            raise ValueError("不是這場戰鬥的敵人")
        move = getattr(enemy, "intent", None)
        if move is None:
            raise ValueError("這個敵人沒有攻擊牌")
        self.use_card(move, enemy, self.player)
        enemy.advance_move()   # 執行成功才前進:預告與實際永遠一致

    # ---- 底層 ----

    def use_card(self, card, source, target) -> None:
        """底層:直接執行卡牌效果,並把死亡的單位移出時間軸。
        不管手牌與能量(玩家請用 play_card;敵人行動可直接用這個)。"""
        self._require_ongoing()
        if not source.is_alive:
            raise ValueError("已死亡的單位不能出牌")
        if not target.is_alive:
            raise ValueError("目標已死亡")
        apply_card_effects(card, source, target, self)   # 傳入 self:delay / advance 要操作行動條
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
                # 每個新死亡的敵人發一次(含死於中毒);玩家死亡不發
                if unit is not self.player:
                    self.events.emit(ENEMY_DIED, enemy=unit)

    # ---- 超時狂暴 ----

    def time_to_next_enrage(self):
        """距離下一級狂暴還有多少時間;沒有時限回傳 None。"""
        if self.enrage_time is None:
            return None
        threshold = self.enrage_time + self.enrage_level * ENRAGE_INTERVAL
        return max(0, threshold - self.timeline.now)

    def _update_enrage(self) -> None:
        """依目前時間更新狂暴等級,並套到存活的敵人身上。"""
        if self.enrage_time is None or self.timeline.now < self.enrage_time:
            return
        self.enrage_level = 1 + int((self.timeline.now - self.enrage_time) // ENRAGE_INTERVAL)
        for enemy in self.enemies:
            gain = self.enrage_level - enemy.get_status(ENRAGE)
            if enemy.is_alive and gain > 0:
                enemy.add_status(ENRAGE, gain)
