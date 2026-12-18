"""事件匯流排(Observer 模式)。

純邏輯,不認識 Battle、遺物或敵人。
訂閱者是 handler(event, payload) 函式,依訂閱順序執行。
"""

BATTLE_START = "battle_start"            # 戰鬥開始
PLAYER_TURN_START = "player_turn_start"  # 玩家回合開始(抽牌、能量回滿之後)
ENEMY_DIED = "enemy_died"                # 敵人死亡(含死於中毒)

KNOWN_EVENTS = (BATTLE_START, PLAYER_TURN_START, ENEMY_DIED)


def _check_event(event):
    """事件名稱必須已登記,擋掉打錯字。"""
    if event not in KNOWN_EVENTS:
        raise ValueError(f"未知的事件:{event!r}")


class EventBus:
    def __init__(self):
        self._handlers = {name: [] for name in KNOWN_EVENTS}
        # 重入保護:處理事件期間發出的事件一律忽略,避免無限連鎖
        self._dispatching = False

    def subscribe(self, event, handler):
        """訂閱事件;handler(event, payload) 依訂閱順序執行。"""
        _check_event(event)
        self._handlers[event].append(handler)

    def emit(self, event, **payload):
        """發出事件,payload 以關鍵字參數傳入。"""
        _check_event(event)
        if self._dispatching:
            return
        self._dispatching = True
        try:
            # 複製一份清單,避免 handler 內訂閱而改到正在走訪的清單
            for handler in list(self._handlers[event]):
                handler(event, payload)
        finally:
            # handler 丟例外時也要復原,否則之後的事件全部失效
            self._dispatching = False
