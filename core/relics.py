"""遺物執行(純邏輯):把遺物資料接到事件匯流排上。core/ 內不得有 print / input。

遺物 = {"name", "trigger", "effects"}(見 data/relics.json)。
觸發時用既有的 apply_effect 執行效果,所以新增遺物只改資料。
這個模組只認識「有 player / events / trigger_log 的 battle」,不認識 Run。
"""
from core.effects import apply_effect


def _make_handler(battle, relic):
    """為一個遺物建立事件 handler;用函式包起來,避免迴圈變數被後面的遺物蓋掉。"""
    def handler(event, payload):
        # 玩家已死就不觸發:heal 對死者會丟 ValueError,先檢查比 try/except 吞錯清楚
        if not battle.player.is_alive:
            return
        for effect in relic["effects"]:
            # 遺物沒有被選的目標,載入時已強制 "target": "self",
            # 所以 source 與 target 都傳玩家,_resolve_target 會回傳 source
            apply_effect(effect, battle.player, battle.player, battle)
        battle.trigger_log.append(relic["name"])   # 給 UI 顯示,見 Battle.trigger_log
    return handler


def attach_relics(battle, relics) -> None:
    """讓 battle 的玩家持有這些遺物:依序訂閱各自的 trigger。
    relics 是遺物資料 dict 的清單(同一事件的觸發順序 = 清單順序)。"""
    for relic in relics:
        battle.events.subscribe(relic["trigger"], _make_handler(battle, relic))
