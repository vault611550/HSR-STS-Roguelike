# PROGRESS.md
 
> 最後更新:2026-12-29
> 目前階段:MVP 5 進行中;5-4d 精英 / Boss 超時狂暴完成(分支 `feature/enrage`,634 passed,等待發 PR);下一步:5-4e 強度分析

## 一、專案摘要
 
HSR 行動條 × STS 牌組構築的文字版 Roguelike。純 Python,核心與介面分離,目前以 Colab 開發,套件管理使用 uv。採用方案 A(單主角 + 時間軸)。可在 Colab 打一趟 run(`play_run()`:6 層地圖含戰鬥 / 休息 / 精英 / Boss、血量跨場保留、勝利後 3 選 1 獎勵選牌、牌組成長)或單場戰鬥(`play()`):CLI 顯示行動順序、敵人意圖、狀態層數;卡牌帶時間成本(推條)、拉條、中毒、易傷、虛弱;回復、包紮帶「消耗」(打出後本場戰鬥不再回到牌組)。卡牌、敵人、牌組、遭遇、獎勵池、地圖、遺物、遺物池資料都在 `data/*.json`,載入時驗證。戰鬥內有事件匯流排(`battle_start` / `player_turn_start` / `enemy_died`),遺物 = 資料(觸發事件 + 效果),`Run.relics` 持有遺物名,CLI 會顯示遺物觸發。打贏精英會從 elite 遺物池隨機獲得 1 個未擁有的遺物(先遺物、後卡牌獎勵);`play_run(relics=[...])` 仍可指定起始遺物試玩。**可存檔 / 讀檔:`play_run(save_path=...)` 在每個節點之間(選路線之前)自動存成 JSON,`play_run(run=load_run(path), save_path=path)` 從存檔接續;run 結束(死亡或通關)時刪除存檔(permadeath)。** **可用 `core/simulation.py` 的 `simulate_run()` 不經 UI 自動跑完一趟 run(MVP 5 平衡模擬用)。** **精英 / Boss 戰有時限(`data/maps.json` 的 `time_limit`):超時後敵人狂暴,傷害逐級提高,CLI 顯示倒數、升級提示與實際意圖傷害。** **`uv run python -m ui.stats_report [場數]` 批次模擬:`greedy_policy` 與 `smart_policy` × 四種組合,印出統計。**

## 二、MVP 進度
 
| 階段 | 目標 | 狀態 | 完成日期 |
|---|---|---|---|
| MVP 1 | 玩家 vs 2 隻不同速度敵人,timeline 決定順序,約 10 張卡 | ✅ 完成 | 2026-12-09 |
| MVP 2 | 時間延遲卡、拉條/推條、敵人意圖、狀態效果、JSON 資料化 | ✅ 完成 | 2026-12-15 |
| MVP 3 | 完整 run:地圖、獎勵選牌、牌組成長 | ✅ 完成 | 2026-12-17 |
| MVP 4 | Boss、遺物(含內部觸發機制)、存檔/讀檔 | ✅ 完成(藥水 / 主動遺物延後) | 2026-12-21 |
| MVP 5 | 平衡性模擬(AI 自動對戰統計) | 🔄 進行中 | - |
| MVP 6 | pygame 桌面 UI + PyInstaller 打包 | ⬜ 未開始 | - |
 
MVP 4 子項目(依序):
 
| 子項目 | 狀態 |
|---|---|
| 4-1 Boss(boss 節點、狼王、6 層地圖) | ✅ 完成 |
| 4-2 內部觸發機制 + 2~3 個遺物 | ✅ 完成(PR #10 已 merge) |
| 4-3 遺物取得(打贏精英拿遺物) | ✅ 完成(已 merge) |
| 4-4a 存檔核心(`Run.to_dict` / `from_dict`、`core/savegame.py`) | ✅ 完成(已 merge) |
| 4-4b 存檔接上 CLI(`play_run` 的 `save_path` 與 `run` 參數、`delete_save`) | ✅ 完成(PR #13 已 merge,Colab 手動試玩通關、存檔接續確認) |
| 4-5 藥水 / 主動遺物 | ⏸ 延後(pygame UI 開工前補) |

MVP 5 子項目(依序):

| 子項目 | 狀態 |
|---|---|
| 5-1 整趟模擬(`Run.settle_battle`、`simulate_run`、路線 / 獎勵策略) | ✅ 完成(PR #14 已 merge) |
| 5-2 批次統計(`core/stats.py`、`ui/stats_report.py`) | ✅ 完成(PR #15 已 merge) |
| 5-3 升級戰鬥策略(`core/scoring.py`、`core/planner.py`:`smart_policy`) | ✅ 完成(PR #16 已 merge) |
| 5-4a 分析工具(禁牌、自訂牌組與血量上限) | ✅ 完成(PR #17 已 merge) |
| 5-4b 新指標(受到傷害、玩家回合數、戰鬥中回血、戰鬥時間) | ✅ 完成(PR #18 已 merge) |
| 5-4c 回血牌加「消耗」(含 `smart_policy` 溢出扣分) | ✅ 完成(PR #19 已 merge) |
| 5-4d 精英 / Boss 戰超時後敵人變強(狂暴) | ✅ 完成(`feature/enrage`,待 merge) |
| 5-4e 強度分析(卡牌、遺物、精英 vs 休息) | ⬜ 未開始 |
| 5-5 數值調整(`data/*.json`) | ⬜ 未開始 |
 
狀態圖示:⬜ 未開始 / 🔄 進行中 / ✅ 完成
 
## 三、目前檔案結構
 
```
project/
├── core/
│   ├── __init__.py      # 空檔
│   ├── card.py          # Card(frozen dataclass,from_dict,exhaust)
│   ├── content.py       # 從 JSON 載入:CARD_DATA、CARDS、STARTER_DECK、REWARD_DATA、ENEMY_DATA、ENCOUNTER_DATA、MAP_DATA、RELIC_DATA、RELIC_POOL_DATA、make_starter_deck / make_enemy / make_encounter / make_slime / make_goblin / make_wolf
│   ├── loader.py        # JSON 載入與驗證:load_cards / load_decks / load_enemies / load_encounters / load_rewards / load_maps / load_relics / load_relic_pools
│   ├── deck.py          # Deck(抽牌堆 / 手牌 / 棄牌堆 / 消耗堆,洗牌用傳入的 Random)
│   ├── enemy.py         # Enemy(Entity 子類別;moves 招式循環、intent、advance_move)
│   ├── entity.py        # Entity(take_damage、heal、is_alive、statuses 與 get/add/reduce_status)
│   ├── statuses.py      # 狀態規則:modify_damage、start_of_action、end_of_action
│   ├── battle.py        # Battle(step / run、preview_order、can_play、play_card、enemy_act、use_card、events、trigger_log)
│   ├── effects.py       # EFFECT_HANDLERS(damage、heal、status、delay、advance)、target 解析、上限
│   ├── events.py        # EventBus(subscribe / emit,事件名稱常數,重入保護)
│   ├── policies.py      # greedy_policy(用 can_play 判斷;保留作比較基準)
│   ├── scoring.py       # 出牌評分:傷害、治療、狀態、時間成本(純函式,權重常數)
│   ├── planner.py       # best_plan / smart_policy(列舉能量內的組合 × 目標)
│   ├── relics.py        # attach_relics(把遺物資料接到 battle.events)
│   ├── targeting.py     # needs_target
│   ├── run.py           # Run(純資料:hp / max_hp / speed / 卡名清單 / 遺物名清單 / reward_offer / map_name / node_index;grant_relic;to_dict / from_dict;SAVE_VERSION)
│   ├── savegame.py      # save_run / load_run / delete_save(存檔檔案讀寫;路徑由呼叫端傳入)
│   ├── simulation.py    # simulate_run(不經 UI 跑完一趟);路線策略 prefer_rest / prefer_elite;獎勵策略 take_random / skip_all
│   ├── stats.py         # RunRecord、record_run、simulate_batch、summarize(批次模擬與彙總)
│   └── timeline.py      # Timeline(Fraction;add / remove / delay / advance / next_actor / peek_order)
├── data/
│   ├── cards.json       # 11 張卡牌
│   ├── decks.json       # starter 起始牌組(10 張)
│   ├── enemies.json     # slime / goblin / wolf / wolf_king(招式內嵌)
│   ├── encounters.json  # easy / wolf_goblin / trio / boss_wolf_king
│   ├── rewards.json     # common 池(全部 11 張卡)
│   ├── maps.json        # act1(6 層,第 3 層休息 / 精英二選一,第 5 層休息,第 6 層 Boss;精英 / Boss 有 time_limit)
│   ├── relics.json      # 懷錶 / 小紅珠 / 嗜血之牙(trigger + effects)
│   └── relic_pools.json # elite 池(目前 = 全部 3 個遺物)
├── saves/               # 遊戲存檔(.gitignore 已排除,不進版控)
├── ui/
│   ├── __init__.py      # 空檔
│   ├── cli.py           # play()、play_run()、_run_battle、_choose_reward、_choose_node、_start_run、_autosave、_clear_save、format_map、format_node、format_trigger、format_relics、format_resume、human policy、各種 format_*
│   └── stats_report.py  # 批次報表:COMBOS、POLICIES、format_summary、report、main
├── tests/               # 84 個測試檔,634 個測試(全過,Colab 已確認)
├── pyproject.toml       # uv 管理,pytest 為 dev 依賴,含 pytest 設定
├── uv.lock              # 需 commit
├── .gitignore           # 含 saves/
├── README.md            # 未建立
└── PROGRESS.md
```
 
## 四、已實作的關鍵介面
 
```python
# core/timeline.py(內部 speed / remaining / now 皆為 Fraction)
BASE_DISTANCE = 10000; MAX_DELAY_PERCENT = 100; MAX_ADVANCE_PERCENT = 100
class Timeline:
    now: Fraction
    def add(self, entity, speed) -> None
    def remove(self, entity) -> None
    def delay(self, entity, percent) -> None         # 推條:remaining += 完整距離 × percent%;0<percent<=100
    def advance(self, entity, percent) -> None       # 拉條:下限夾在 0;0<percent<=100
    def next_actor(self)                             # 空軸 -> IndexError;平手依加入順序
    def peek_order(self, n) -> list                  # [(預計時間, 單位)],在副本上模擬
 
# core/entity.py
@dataclass
class Entity:
    name; max_hp; speed
    hp: int                                          # init=False
    statuses: dict[str, int]                         # init=False;歸零即移除
    damage_taken: int; healed: int                   # init=False、compare=False;累計實際扣血 / 回血(統計用)
    is_alive: bool                                   # property
    def take_damage(self, amount) -> int
    def heal(self, amount) -> int                    # 死者 -> ValueError
    def get_status / add_status / reduce_status
 
# core/enemy.py
@dataclass
class Enemy(Entity):
    attack: Card | None = None; moves: list[Card]
    intent: Card | None                              # property:下一招
    def advance_move(self) -> None
 
# core/statuses.py
POISON / VULNERABLE / WEAK; KNOWN_STATUSES
ENRAGE = "enrage"; ENRAGE_PERCENT = 25             # 狂暴;刻意不在 KNOWN_STATUSES,資料檔不能施加
def modify_damage(amount, source, target) -> int     # 先狂暴(x(100+25×層)//100)、再虛弱(x3//4)、再易傷(x3//2),各自捨去
def start_of_action(unit) -> int                     # 中毒
def end_of_action(unit) -> None                      # 易傷、虛弱 -1
 
# core/card.py
@dataclass(frozen=True)
class Card:
    name; cost; effects: list[dict]
    exhaust: bool = False                            # 消耗:打出後移出本場戰鬥;資料省略 = False
    @classmethod
    def from_dict(cls, data) -> "Card"
 
# core/effects.py
SELF_DELAY_MAX = 100; OTHER_DELAY_MAX = 50; SELF_ADVANCE_MAX = 50
EFFECT_HANDLERS: dict    # damage / heal / status / delay / advance;簽名 (effect, source, target, battle)
def apply_effect(effect, source, target, battle=None)
def apply_card_effects(card, source, target, battle=None)
 
# core/events.py(純邏輯,不認識 Battle / 遺物 / 敵人)
BATTLE_START / PLAYER_TURN_START / ENEMY_DIED; KNOWN_EVENTS
class EventBus:
    def subscribe(self, event, handler)              # handler(event, payload);未知事件名 -> ValueError
    def emit(self, event, **payload)                 # 依訂閱順序執行;處理事件期間再 emit 的事件一律忽略(重入保護),例外時旗標也會復原
 
# core/relics.py
def attach_relics(battle, relics) -> None            # relics = 遺物資料 dict 清單;依序訂閱各自的 trigger
    # handler:玩家已死不觸發;對 battle.player 以 apply_effect 執行效果(source = target = 玩家);再把遺物名加進 battle.trigger_log
 
# core/loader.py(錯誤一律 ValueError 並指出哪張卡、哪個欄位;未知欄位也報錯)
DATA_DIR                                             # 以模組位置計算,不依賴工作目錄
NODE_TYPES = ("battle", "elite", "rest", "boss"); MAX_CHOICES = 2
TIMED_NODE_TYPES = ("elite", "boss")                 # 只有這兩類可寫 time_limit(正整數,選填)
def validate_effect(effect, where) / validate_card(data, where)   # exhaust 可省略,有寫必須是 bool;敵人招式不可有 exhaust(load_enemies)
def load_cards(path=None) -> dict                    # key 必須等於 name
def load_decks(cards, path=None) -> dict
def load_enemies(path=None) -> dict
def load_encounters(enemies, path=None) -> dict      # 敵人 id 需存在,同一遭遇不可重複同種
def load_rewards(cards, path=None) -> dict           # 池非空、卡名存在、池內不重複
def load_maps(encounters, path=None) -> dict         # 每層 1~2 節點;非休息節點需有存在的遭遇;最後一層不可休息;boss 只能單獨放在最後一層
def load_relics(path=None) -> dict                   # key 必須等於 name;trigger 必須在 KNOWN_EVENTS;effects 非空,每個效果過 validate_effect 且一律要 "target": "self"
def load_relic_pools(relics, path=None) -> dict      # {池名: [遺物名]};池非空清單、遺物名需存在於 relics、池內不重複(比照 load_rewards)
 
# core/content.py
def make_starter_deck() -> list[Card]
def make_enemy(key) -> Enemy; make_encounter(name) -> list[Enemy]
# REWARD_DATA: {池名: [卡名]};MAP_DATA: {地圖名: [層[節點]]};RELIC_DATA: {遺物名: {name, trigger, effects}}
# RELIC_POOL_DATA: {池名: [遺物名]},目前只有 elite
 
# core/run.py
PLAYER_MAX_HP = 80; PLAYER_SPEED = 100; REWARD_COUNT = 3; DEFAULT_MAP = "act1"; REST_HEAL_PERCENT = 30
SAVE_VERSION = 1                                     # 存檔格式版本;日後改格式時遞增
@dataclass
class Run:
    max_hp; speed; deck: list[str]                   # 卡名清單
    post_battle_heal_percent: int = 0                # 戰後回血 %,整數捨去,不超過 max_hp
    hp: int; battles_won: int
    reward_offer: list[str]                          # 待處理的獎勵選項;空 = 沒有
    map_name: str = "act1"; node_index: int          # 地圖進度
    relics: list[str]                                # 遺物名清單;名字必須存在、不可重複;建構時複製
    is_over / is_cleared: bool                       # property
    def current_choices(self) -> list[dict]          # 回傳複本
    def advance_node(self) -> None                   # 戰鬥節點由呼叫端呼叫;獎勵未處理不可前進
    def rest(self) -> int                            # 回血並前進,回傳實際回復量
    def make_player(self) -> Entity                  # 每場新建,血量取自 Run
    def make_deck(self, rng) -> Deck                 # 由卡名建立獨立 Card
    def start_battle(self, enemies, rng, enrage_time=None) -> Battle   # run 已結束 -> RuntimeError;建立 Battle 後 attach_relics(每場重新訂閱,不殘留)
        # enrage_time 由呼叫端傳入 node.get("time_limit")
    def finish_battle(self, battle) -> BattleResult  # 勝:血量帶回 + 回血;敗:hp=0
    def settle_battle(self, battle, node_type, rng) -> tuple[BattleResult, str | None]
        # 戰鬥節點打完後的結算(CLI 與模擬器共用):finish_battle -> 精英 grant_relic -> advance_node
        # 回傳 (結果, 遺物名或 None);打輸不給遺物、不前進;獎勵選牌由呼叫端在結算後處理
        # run 已結束 / 獎勵未處理 -> RuntimeError;目前層沒有該類型戰鬥節點(含 "rest")-> ValueError;戰鬥未結束 -> RuntimeError;失敗時 Run 不變
    def offer_rewards(self, rng, pool="common") -> list[str]   # 均勻隨機不重複 3 張;未處理不能重抽
    def take_reward(self, name) -> None              # 只接受剛提供的選項,加入牌組
    def skip_reward(self) -> None
    def grant_relic(self, rng, pool="elite") -> str | None
        # 從池中排除已擁有的遺物後 rng.choice 抽 1 個,直接加入 relics 並回傳名稱;池內都已擁有 -> None
        # run 已結束 -> RuntimeError;池名不存在 -> ValueError(失敗時 relics 不變);沒有「待處理」狀態
    def to_dict(self) -> dict                        # 純資料(可直接 json.dumps),含 version 與全部欄位;list 一律複製
    @classmethod
    def from_dict(cls, data) -> Run
        # 壞資料一律 ValueError 並指出欄位:版本不符 / 非 dict / 未知或缺少欄位 / 型別錯誤(bool 不算整數)
        # 內容:max_hp、speed、卡名、遺物名、地圖名等交給 __post_init__;hp 必須 1<=hp<=max_hp(已死亡的 run 不讀回);
        #       battles_won>=0;0<=node_index<=層數(等於層數 = 已通關);reward_offer 卡名存在、不重複、<=REWARD_COUNT(不驗證屬於哪個池)
        # init=False 的欄位在建構後以 setattr 設回,全部驗證完才賦值;reward_offer 複製,不與傳入的 dict 共用
 
# core/savegame.py(純邏輯,沒有 print / input;路徑由呼叫端傳入,str 或 Path 皆可)
def save_run(run, path) -> None
    # run.is_over -> RuntimeError(不建資料夾、不動舊檔);自動建立缺少的上層資料夾
    # 原子寫入:先寫同資料夾的 .tmp 再 os.replace;失敗時清掉暫存檔、舊存檔不變;JSON:utf-8、ensure_ascii=False、indent=2
def load_run(path) -> Run
    # 檔案不存在 -> FileNotFoundError(與「存檔壞了」分開);JSON 損壞 / 空檔 / 非 UTF-8 / 內容不合法 -> ValueError,訊息帶檔名
def delete_save(path) -> None                        # 檔案不存在不算錯誤(missing_ok);只刪檔案,不動資料夾

# core/simulation.py(純邏輯)
def simulate_run(seed=None, map_name=DEFAULT_MAP, policy=greedy_policy,
                 route_policy=prefer_rest, reward_policy=take_random, relics=None,
                 deck=None, max_hp=PLAYER_MAX_HP, on_battle=None) -> Run    # deck = 起始卡名清單,None = 正式起始牌組
    # on_battle(node_type, battle):每場戰鬥打完(含打輸)、settle_battle 之前呼叫
    # 回傳結束後的 Run;死亡時 node_index 停在倒下的那一層(從 0 起算)
    # 遊戲用 Random(seed)(洗牌、獎勵、遺物);獎勵策略用獨立的 policy_rng
    # 同 seed、同樣選擇時結果與 play_run 一致(有測試);路線策略回傳不存在的節點 -> ValueError
# route_policy(run, choices) -> node;reward_policy(run, offer, rng) -> 卡名 或 None(跳過)
def prefer_rest(run, choices) / prefer_elite(run, choices)   # 沒有指定類型就選第一個
def take_random(run, offer, rng) / skip_all(run, offer, rng)
 
# core/stats.py(純邏輯)
@dataclass
class BattleRecord:
    node_type: str; turns: int; damage_taken: int; healed: int; time: float    # time = 結束時的 timeline.now
    enrage_level: int = 0                            # 結束時的狂暴等級,0 = 沒超時
@dataclass
class RunRecord:
    seed; cleared; final_hp
    layer_hp: list[int]; path: list[str]             # 進入各層時的血量 / 選的節點類型
    battles: list[BattleRecord]                      # 預設空清單
def record_run(seed, map_name, policy, route_policy, reward_policy, relics, deck, max_hp) -> RunRecord
    # 包一層 route_policy 記血量與路線,用 on_battle 收集每場戰鬥
def simulate_batch(count, **options) -> list[RunRecord]   # seed 0~count-1;count<=0 -> ValueError;RuntimeError 會附上 seed 再丟出
def summarize(records) -> dict                       # 空清單 -> ValueError
    # runs / cleared / clear_rate / hp_mean / hp_median / hp_p10 / hp_min(只算通關;無人通關為 None)
    # deaths {(層索引, 節點類型): 場數};layer_hp [(平均血量, 到達場數)]
    # totals = total_metrics(records);by_type = metrics_by_type(records)
def total_metrics(records) -> dict | None           # 整趟總和的平均(turns / damage_taken / healed / time),只算通關
def metrics_by_type(records) -> dict                # {battle / elite / boss: 每場平均 + time_p90 + count + enrage_rate},含打輸的戰鬥

# ui/stats_report.py(執行:uv run python -m ui.stats_report [場數])
DEFAULT_COUNT = 2000; COMBOS                          # 偏休息 / 偏精英 × 隨機拿牌 / 全部跳過
POLICIES                                              # greedy_policy / smart_policy;每種策略跑全部 COMBOS
def format_summary(name, summary) -> str             # 精英 / Boss 行尾附「超時 x%」
def report(count=2000, print_fn=print) -> None
def main(argv=None) -> None

# core/scoring.py(純函式,不改變狀態;權重皆為模組常數)
DAMAGE_WEIGHT = 1.0; HEAL_WEIGHT = 0.8; KILL_BONUS = 8.0
POISON_WEIGHT = 0.8; PREVENT_WEIGHT = 0.8; LATER_STACK_VALUE = 1.0
TEMPO_WEIGHT = 0.4; LATER_ACTION_DAMAGE = 5
def raw_damage(card, source, target) -> int          # 含虛弱、易傷,逐段計算,不考慮剩餘血量
def raw_heal(card) -> int
EXHAUST_HEAL_THRESHOLD = 0.5                         # 0<=x<1;有效回血比例要超過此值才值得打消耗型回血牌;0 = 不扣分
def score_exhaust_waste(plan, missing_hp) -> float   # 消耗型回血溢出扣分(<=0),權重 = HEAL_WEIGHT × x/(1-x);超出範圍 -> ValueError
def score_damage_heal(damage, heal, target_hp, missing_hp) -> float   # 溢出不給分;擊殺加分
def added_stacks(plan, target, name) -> int          # plan = [(card, target)]
def score_status(plan, enemy, player, hp_left) -> float   # 中毒 / 虛弱 / 易傷(之後回合)
def time_shift(plan) -> int                          # 自己延後 % 為正、拉條為負
def score_timing(shift, order, player, enemies) -> float  # 基本節奏代價 + 插隊敵人造成的傷害

# core/planner.py
def best_plan(battle, banned=frozenset()) -> list    # 能量內組合 × 目標分配中總分最高者;空 = 不出牌;banned = 不准出的卡名
    # 同分依序:集火血少的敵人、省能量、少出牌;每回合最多一張拉條
def smart_policy(battle, banned=frozenset())         # policy 介面(用 functools.partial 帶 banned);每次重新規劃,易傷 -> 攻擊 -> 其他
    # 只看手牌、能量、意圖、行動順序、狀態,不看抽牌堆;simulate_run 預設仍是 greedy_policy

# core/battle.py
HAND_SIZE = 5; DEFAULT_ENERGY = 3; MAX_ACTIONS = 1000; PREVIEW_MIN = 5; PREVIEW_LIMIT = 10; ENRAGE_INTERVAL = 100
class Battle:
    def __init__(self, player, enemies, deck=None, max_energy=3, hand_size=5, enrage_time=None)   # enrage_time <= 0 -> ValueError
    enrage_time; enrage_level: int
    def time_to_next_enrage(self)                    # 沒有時限 -> None;下限 0
        # 等級只在玩家回合開始(start_player_turn)更新:now >= 時限 -> 1 + (now - 時限) // 100,套到存活敵人
    result; energy; last_poison_loss
    player_turns: int                                # 玩家回合數(start_player_turn 時 +1)
    events: EventBus                                 # 遺物(日後也可以是敵人)在這裡訂閱
    trigger_log: list[str]                           # 最近一次 step 觸發的遺物名;每次 step 開頭清空(給 UI 顯示)
    # 事件發出點:BATTLE_START = 第一次 step、next_actor 之前;PLAYER_TURN_START = start_player_turn 抽牌與能量回滿之後;
    #             ENEMY_DIED = _remove_dead 每個新死亡的敵人一次(含中毒致死),玩家死亡不發
    def preview_order / step / run / start_player_turn / end_player_turn
    def can_play / play_card / enemy_act / use_card
 
# core/deck.py:Deck(cards, rng).draw / play / discard_hand;exhaust_pile
    # play:card.exhaust 的牌進 exhaust_pile(不再洗回),其他進棄牌堆;沒打出的消耗牌回合結束照常進棄牌堆
    # 每場戰鬥建新的 Deck,下一場自然恢復
# policy 介面:policy(battle) -> (card, target) 或 None;core/policies.py:greedy_policy
# core/targeting.py:needs_target(card)
 
# ui/cli.py
def play(seed=None, input_fn=input, print_fn=print) -> BattleResult
def play_run(seed=None, map_name="act1", input_fn=input, print_fn=print, policy=None, relics=None, save_path=None, run=None) -> Run
    # 照地圖走;二選一時用 input_fn 選路線;勝利(最後一層除外)後 3 選 1;policy 只管戰鬥出牌
    # relics = 起始遺物名清單(試玩與測試用);有遺物時開頭印「遺物:...」,戰鬥中每次觸發印「遺物觸發:名稱」
    # elite 節點勝利後(在 advance_node 與卡牌獎勵之前)呼叫 run.grant_relic(rng),印「獲得遺物:名稱」或「沒有可拿的遺物」
    # 戰後結算(帶回血量、精英給遺物、前進)呼叫 run.settle_battle;CLI 只負責印訊息與選獎勵
    # save_path:有給才存檔。存檔點 = while 迴圈最開頭(節點之間、選路線之前;此時獎勵已處理完,reward_offer 必為空;開局第 0 層也會存;通關後不再存)
    #           存檔是靜默的(沒有訊息);run 結束(打輸 / 通關)時 delete_save;存檔或刪檔遇到 OSError 只印警告、不中斷遊戲,其他例外照常往上丟
    # run:從既有的 Run 接續(例如 load_run 讀回來的);直接修改並回傳同一個物件;地圖用 run.map_name(忽略 map_name 參數);
    #     接續時印一行 format_resume(「繼續存檔:第 N/總層數 層,血量 X/Y」),然後(有遺物時)印遺物;亂數用新的 seed
    #     不合法組合在開打前丟 ValueError(沒有任何輸出、沒有存檔):run 與 relics 同時給 / run 已結束 / run.reward_offer 非空
def _start_run(map_name, relics, run) -> Run         # 新 run 或接續既有 run 的驗證與準備
def format_resume(run) -> str
# format_enrage(battle):「狂暴 N 級,距離下一級 X」,只在有時限的戰鬥顯示(0 級也顯示);升級時 human policy 提示一次
# format_move(card, source=None, target=None):有給 source 時顯示實際傷害;format_enemy_action(..., move_text=None):招式文字在行動前算好
# format_card:消耗牌後面加 " [消耗]"(手牌與獎勵選牌都看得到;format_move 不受影響)
def make_human_policy(input_fn=input, print_fn=print)
def format_unit / format_status / format_order / format_card / format_move / format_intents / format_enemy_action / format_poison / format_map / format_node / format_trigger / format_relics
# NODE_LABELS: battle 戰鬥 / elite 精英 / rest 休息 / boss Boss
```
 
## 五、目前內容(數值速查)
 
- 起始牌組(10 張):打擊 2、小刀 1、連擊 1、重擊 1、包紮 1、回復 1、淬毒 1、破甲 1、震懾 1
- 獎勵池 common:全部 11 張(含猛攻、疾走)
- 猛攻:費 3、24 傷害;疾走:費 1、提前自己 30%
- 包紮:費 1、回復 6、消耗;回復:費 2、回復 12、消耗
- 重擊:費 2、14 傷害 + 自己延後 30%;淬毒:中毒 4;破甲:易傷 2;震懾:虛弱 2
- 史萊姆:速度 60、血 30、撞擊 6
- 哥布林:速度 110、血 18、循環 匕首 4 → 威嚇(玩家虛弱 2)
- 狼:速度 90、血 24、循環 咬 5 → 咬 5 → 嚎叫(玩家延後 20%)
- 狼王(Boss):速度 80、血 112、循環 撕咬 12 → 震天嚎叫(玩家延後 30% + 虛弱 1)→ 撕咬 12 → 猛撲 20
- 遭遇:easy(史萊姆、哥布林)、wolf_goblin(狼、哥布林)、trio(史萊姆、哥布林、狼)、boss_wolf_king(狼王)
- 地圖 act1:easy → wolf_goblin → [休息 / 精英 trio] → wolf_goblin → 休息 → Boss;休息回 30%(24 血)
- 超時狂暴:精英時限 650、Boss 800;超時後的第一個玩家回合升 1 級,之後每 100 時間再升 1 級;每級敵人傷害 +25%(線性、無上限);一般戰鬥沒有時限
- 玩家:血 80、速度 100、能量 3、手牌 5;戰後回血預設 0%
- 遺物(`data/relics.json`,效果一律作用在自己):
  - 懷錶:`battle_start`,自己拉條 30%
  - 小紅珠(暫名):`player_turn_start`,回復自己 2 血
  - 嗜血之牙(暫名):`enemy_died`,回復自己 3 血
- 遺物池(`data/relic_pools.json`):elite = 懷錶、小紅珠、嗜血之牙(打贏 act1 第 3 層精英時隨機給 1 個未擁有的)
- 存檔:JSON,版本 `SAVE_VERSION = 1`,欄位 = `Run.to_dict()` 的 11 個鍵(version、max_hp、speed、deck、post_battle_heal_percent、map_name、relics、hp、battles_won、node_index、reward_offer);範例路徑 `saves/run.json`
- 早期模擬(greedy_policy,各 200 場整趟,有獎勵就拿):休息路線 200/200 通關、平均剩約 46 血(最低 11);精英路線 196/200、平均剩約 32(最低 3)
- 遺物模擬(greedy_policy,隨機拿獎勵,各 200 場,2026-12-18;**這是「一開始就持有遺物」的情況,不是精英掉落**;平均剩血,休息路線 / 精英路線):無遺物 44.4 / 32.5(精英路線 6 場死在 Boss);懷錶 47.1 / 38.2;**小紅珠 57.9 / 58.6**;嗜血之牙 47.4 / 47.6;三個全有 62.7 / 62.7。小紅珠明顯最強(每回合觸發,累積量比休息節點還多),目前維持現狀(選項 A),日後可改成有條件觸發(選項 C)
- **5-2 批次統計(2026-12-22,greedy_policy,各 2000 場,精英會掉遺物,無起始遺物;目前的基準數字)**:

| 組合 | 通關 | 平均剩血 | 中位數 | P10 | 最低 |
|---|---|---|---|---|---|
| 休息 + 隨機拿牌 | 2000/2000 | 45.4 | 45 | 35 | 10 |
| 休息 + 全部跳過 | 2000/2000 | 48.1 | 47 | 41 | 24 |
| 精英 + 隨機拿牌 | 1985/2000 | 42.9 | 43 | 23 | 1 |
| 精英 + 全部跳過 | 2000/2000 | 47.7 | 48 | 32 | 11 |

  - 精英 + 拿牌的死亡:第 4 層 1 場、Boss 14 場,其他組合沒有死亡
  - 休息路線第 3 層前平均 68.3 血,休息回 24 血會超過上限 80,有回血浪費
- **5-3 批次統計(2026-12-23,各 2000 場,精英會掉遺物,無起始遺物,Colab 已確認;之後的比較以 `smart_policy` 為準)**:通關剩血「平均 / P10 / 最低」

| 組合 | greedy_policy | smart_policy | smart 通關 |
|---|---|---|---|
| 休息 + 隨機拿牌 | 45.4 / 35 / 10 | 49.2 / 36 / 24 | 2000/2000 |
| 休息 + 全部跳過 | 48.1 / 41 / 24 | 48.3 / 36 / 24 | 2000/2000 |
| 精英 + 隨機拿牌 | 42.9 / 23 / 1 | 51.8 / 36 / 10 | 2000/2000 |
| 精英 + 全部跳過 | 47.7 / 32 / 11 | 52.8 / 41 / 22 | 2000/2000 |

- 5-3 調整過程(各 500 場,seed 0~499):
  - 只加傷害 / 治療 / 狀態、重擊延後不扣分時,輸給 greedy(平均 29~40)
  - 上述版本禁出重擊:平均 51.7 / 52.2 / 54.7 / 56.9(依上表組合順序),比目前的 `smart_policy` 高
  - `TEMPO_WEIGHT` 0 / 0.2 / 0.4 / 0.6 的「精英 + 跳過」平均:30.1 / 44.7 / 53.1 / 53.8
- **5-4a 禁牌檢查(2026-12-23,`smart_policy`,500 場,休息 + 全部跳過,平均剩血)**:基準 48.2;禁出 回復 39.9 / 震懾 45.7 / 包紮 46.5 / 小刀 50.6 / 重擊 52.2 / 淬毒 54.6 / 連擊 58.9 / 打擊 61.6 / 破甲 61.6
- 以下 5-2 ~ 5-4b 的數字都是**回血牌加消耗之前**量的(含禁牌檢查),僅作歷史對照
- **拖戰回血漏洞**:回復、包紮隨洗牌一直回到手上,戰鬥沒有時限。整趟平均(回合數 / 戰鬥中回血 / 受到傷害):基準 17.3 / 41.6 / 87.8;禁打擊 22.2 / 82.0 / 109.8。所以「通關剩血」獎勵拖戰,**禁牌後剩血上升不代表 AI 用錯牌,也不代表該牌弱**;5-2、5-3 的剩血數字同樣受影響
- **5-4b 基準:修漏洞前(2026-12-24,各 2000 場,精英會掉遺物,無起始遺物,Colab 已確認)**;通關剩血見上面 5-3 的表(數字相同)

整趟平均(只算通關):回合 / 受到傷害 / 回血 / 時間

| 組合 | greedy_policy | smart_policy |
|---|---|---|
| 休息 + 隨機拿牌 | 22.3 / 100.3 / 46.7 / 2319 | 17.5 / 88.5 / 41.6 / 1808 |
| 休息 + 全部跳過 | 21.4 / 93.9 / 44.6 / 2250 | 17.3 / 88.1 / 42.0 / 1808 |
| 精英 + 隨機拿牌 | 29.6 / 137.0 / 78.2 / 3035 | 23.1 / 118.5 / 74.4 / 2350 |
| 精英 + 全部跳過 | 28.2 / 128.6 / 73.2 / 2932 | 22.8 / 119.3 / 76.0 / 2355 |

`smart_policy` 各類戰鬥每場平均:回合 / 受到傷害 / 回血 / 時間(時間 P90)

| 組合 | 一般 | 精英 | Boss |
|---|---|---|---|
| 休息 + 隨機拿牌 | 3.6 / 12.9 / 7.5 / 364(420) | - | 6.9 / 49.9 / 19.1 / 716(875) |
| 休息 + 全部跳過 | 3.5 / 12.7 / 7.9 / 365(420) | - | 6.7 / 49.9 / 18.2 / 712(860) |
| 精英 + 隨機拿牌 | 3.6 / 12.9 / 10.5 / 360(420) | 5.6 / 31.9 / 19.6 / 572(700) | 6.8 / 48.0 / 23.4 / 697(870) |
| 精英 + 全部跳過 | 3.5 / 12.8 / 10.8 / 360(420) | 5.5 / 32.1 / 19.9 / 573(630) | 6.7 / 48.6 / 23.8 / 703(830) |

- 觀察:精英路線整趟回血(約 75)遠多於休息路線(約 42),多打一場戰鬥與精英遺物都可能有關,尚未拆開驗證;比較路線時不能只看剩血
- **5-4c 基準:回血牌消耗後(2026-12-24,各 2000 場,精英會掉遺物,無起始遺物,Colab 已確認;目前的基準數字)**

通關剩血「平均 / P10 / 最低」(括號為通關數,未標 = 2000/2000)

| 組合 | greedy_policy | smart_policy |
|---|---|---|
| 休息 + 隨機拿牌 | 37.1 / 30 / 3 | 45.1 / 36 / 24 |
| 休息 + 全部跳過 | 37.9 / 33 / 17 | 42.8 / 35 / 27 |
| 精英 + 隨機拿牌 | 23.5 / 8 / 1(1775) | 46.6 / 32 / 1 |
| 精英 + 全部跳過 | 21.2 / 8 / 1(1953) | 45.2 / 34 / 5 |

整趟平均(只算通關):回合 / 受到傷害 / 回血 / 時間

| 組合 | greedy_policy | smart_policy |
|---|---|---|
| 休息 + 隨機拿牌 | 21.2 / 95.0 / 22.9 / 2196 | 17.1 / 86.0 / 32.1 / 1755 |
| 休息 + 全部跳過 | 20.2 / 89.8 / 18.9 / 2106 | 16.8 / 86.5 / 31.0 / 1751 |
| 精英 + 隨機拿牌 | 27.9 / 128.5 / 48.0 / 2849 | 22.5 / 115.4 / 62.3 / 2283 |
| 精英 + 全部跳過 | 26.3 / 121.9 / 39.1 / 2736 | 21.9 / 116.1 / 60.4 / 2262 |

`smart_policy` 各類戰鬥每場平均:回合 / 受到傷害 / 回血 / 時間(時間 P90)

| 組合 | 一般 | 精英 | Boss |
|---|---|---|---|
| 休息 + 隨機拿牌 | 3.5 / 12.4 / 6.1 / 357(420) | - | 6.6 / 48.7 / 13.7 / 683(790) |
| 休息 + 全部跳過 | 3.5 / 12.3 / 6.2 / 358(420) | - | 6.4 / 49.5 / 12.3 / 678(730) |
| 精英 + 隨機拿牌 | 3.5 / 12.6 / 9.6 / 355(420) | 5.4 / 30.4 / 14.4 / 546(630) | 6.6 / 47.1 / 19.2 / 671(790) |
| 精英 + 全部跳過 | 3.5 / 12.7 / 9.5 / 354(420) | 5.2 / 30.7 / 13.8 / 539(620) | 6.4 / 47.3 / 18.0 / 661(730) |

- 只改規則、AI 未調整時(smart,平均剩血,依上表順序):45.0 / 42.8 / 47.0 / 45.4;加上溢出扣分後幾乎不變,難度變化主要來自消耗規則
- 門檻 0 / 0.25 / 0.5 / 0.75(smart,各 500 場):平均剩血差距在 1 以內,回血隨門檻提高略降
- 和 5-4b 基準比(smart):平均剩血少約 4~8、戰鬥中回血少約 16~26%,回合與時間只小幅下降,通關率仍全 100%
- 精英路線回血(約 60)仍遠多於休息路線(約 31);可能與多一場戰鬥、精英遺物有關,尚未拆開驗證
- **5-4d 基準:超時狂暴後(2026-12-29,各 2000 場,精英會掉遺物,無起始遺物,Colab 已確認;目前的基準數字)**

通關剩血「平均 / P10 / 最低」(括號為通關數,未標 = 2000/2000)

| 組合 | greedy_policy | smart_policy |
|---|---|---|
| 休息 + 隨機拿牌 | 36.7 / 30 / 2(1989) | 45.0 / 36 / 24 |
| 休息 + 全部跳過 | 37.8 / 33 / 8 | 42.8 / 35 / 27 |
| 精英 + 隨機拿牌 | 23.5 / 8 / 1(1733) | 46.6 / 32 / 1 |
| 精英 + 全部跳過 | 21.2 / 8 / 1(1953) | 45.2 / 34 / 5 |

超時比例(精英 / Boss)

| 組合 | greedy_policy | smart_policy |
|---|---|---|
| 休息 + 隨機拿牌 | - / 51.5% | - / 9.7% |
| 休息 + 全部跳過 | - / 20.9% | - / 0.7% |
| 精英 + 隨機拿牌 | 60.7% / 47.0% | 4.6% / 9.2% |
| 精英 + 全部跳過 | 37.6% / 16.7% | 0.4% / 0.7% |

- `smart_policy` 和 5-4c 基準幾乎相同(正常打不太受影響);打得慢的 `greedy_policy` 超時多、死亡略增
- AI 不會刻意拖戰,「故意拖」的情況模擬量不到,靠傷害線性成長保證
- 時限維持 650 / 800,5-5 與其他數值一起評估
- **已略過**:4-3 的「精英掉落」模擬(2026-12-21 決定):手動試玩精英路線沒有明顯問題,完整平衡等所有功能完善後統一測試(MVP 5)
 
## 六、已定案的設計決策
 
| 日期 | 決策 | 理由 |
|---|---|---|
| 2026-12-07 | 採用方案 A:單主角 + 時間軸 | 實作最簡單,機制最有特色 |
| 2026-12-07 | 行動距離 = 10000 / speed | 與 HSR 一致 |
| 2026-12-07 | 隨機一律用 random.Random(seed) | 可重現,利於測試與模擬 |
| 2026-12-07 | core/ 內不得出現 print / input | 核心與介面分離 |
| 2026-12-07 | 套件管理用 uv;pytest 設定寫在 pyproject.toml | 依賴鎖定、設定集中 |
| 2026-12-07 | Timeline 用「剩餘行動值 + 線性 min()」,不用 heapq | 拉條/推條需原地修改值;單位數 <10 |
| 2026-12-07 | 平手規則 = 加入順序;Timeline 以 `is` 比較單位;不依賴 Entity | 可重現、同名敵人可區分、可獨立測試 |
| 2026-12-08 | Card 只是資料(frozen),執行邏輯在 effects.py;效果以 EFFECT_HANDLERS 登記 | 資料驅動;新增效果 = 寫函式 + 登記一行 |
| 2026-12-08 | effects 簽名保留 source;take_damage / heal 回傳實際變化量 | 日後力量加成、MVP 5 統計 |
| 2026-12-09 | 功能分支 + PR 流程,main 不直接 commit | 保持 main 可執行、測試全過 |
| 2026-12-09 | 抽牌規則第一版 = 按行動抽(A):每次輪到玩家抽 5 張、能量回滿 | 最像 STS;是否改按時間抽(B)仍待評估 |
| 2026-12-09 | 能量存在 Battle;`play_card` 與底層 `use_card` 分開;檢查在改狀態前完成 | 職責分離,失敗不扣能量 |
| 2026-12-09 | Battle.result 用 property 即時計算 | 避免狀態不同步 |
| 2026-12-09 | 敵人 = `Enemy(Entity)` 子類別,招式是 Card | 招式也是資料 |
| 2026-12-09 | 戰鬥迴圈 `step(policy)` + `run(policy)`;`run` 有 max_actions | 測試、CLI、模擬共用 |
| 2026-12-09 | 效果可帶 `"target": "self"`;敵人用工廠函式 | 解析一份;Enemy 可變不可共用 |
| 2026-12-09 | CLI 的 input / print 可注入;結束回合有可出牌時需 y 確認(UI 層) | 可假輸入測試;避免手滑 |
| 2026-12-10 | peek_order 在副本上模擬,與 next_actor 共用 `_advance` | 預覽與實際永遠一致 |
| 2026-12-10 | 預覽規則:到下一次玩家行動為止(含),至少 5、最多 10;CLI 只顯示名字 | 資訊精簡 |
| 2026-12-10 | Timeline 全面用 Fraction,float 以 `Fraction(str(x))` 轉換 | 平手判斷精確 |
| 2026-12-10 | 推條 = remaining 增加、拉條 = 減少,百分比以目標「完整行動距離」為基準 | 與 HSR 一致 |
| 2026-12-10 | delay 分兩層:Timeline 守 0<p≤100;自己 ≤100%、別人 ≤50% 在 effects.py | Timeline 不認識 Entity |
| 2026-12-10 | 時間成本 = 帶 `target: self` 的 delay 效果;handler 簽名加 battle 參數 | Card 結構不變 |
| 2026-12-10 | 重擊:14 傷害 + 自己延後 30% | 第一張帶時間成本的牌 |
| 2026-12-11 | 拉條單次上限:自己 50%(之後可評估放寬 100%);advance 只能作用在自己;remaining 夾在 0 | 避免時間倒退 |
| 2026-12-11 | 連續行動防護先做「玩家每回合最多一次拉條」;連續行動上限留待敵人有拉條時 | 目前只有玩家能拉條 |
| 2026-12-11 | `Battle.can_play` 集中出牌規則,CLI 與 greedy_policy 共用 | 規則只有一份 |
| 2026-12-11 | 疾走進 CARDS 但不進起始牌組 | 不影響既有勝利測試 |
| 2026-12-12 | 意圖:`Enemy.moves` 循環 + `intent`;`enemy_act` 成功後才 `advance_move` | 預告與實際一致;日後隨機選招(C)再擴充 |
| 2026-12-12 | CLI 排版 3:戰場資訊與能量手牌之間空一行;意圖只預告每隻敵人下一次行動 | 使用者偏好;敵人變多後再評估 |
| 2026-12-12 | 新增狼 | 驗證敵人對玩家用時間操作 |
| 2026-12-13 | 狀態存 `Entity.statuses`(層數相加);持續以「持有者行動次數」計 | 簡單;之後必要再改成狀態物件 |
| 2026-12-13 | 中毒行動開始扣層數點、層數-1,不受易傷/虛弱影響;中毒致死者不行動 | 與 STS 一致 |
| 2026-12-13 | 易傷 x1.5、虛弱 x0.75,行動結束 -1;先虛弱再易傷,各自捨去 | 規則清楚;連擊逐段捨去偏低是已知取捨 |
| 2026-12-13 | 狀態修正放 `modify_damage`(statuses.py) | 狀態規則集中 |
| 2026-12-13 | 新增測試用卡牌時,先放進起始牌組並移除重複/已驗證的舊卡(保持 10 張) | 使用者偏好 |
| 2026-12-13 | 玩家被施加狀態的測試放在哥布林(威嚇) | 方便在 play() 直接試玩 |
| 2026-12-15 | JSON 切成 cards.json / enemies.json / decks.json(之後視情況改每項一檔);敵人招式內嵌(之後有共用需求再改引用) | 目前數量少 |
| 2026-12-15 | loader 全面驗證(結構、效果類型、數值、狀態名、target、上限、引用、未知欄位);上限常數從 effects.py 匯入;effects.py 執行期檢查保留 | 載入時擋壞資料,解決多效果中途出錯風險 |
| 2026-12-15 | content.py 對外名稱不變,內部改呼叫 loader | CLI 與既有測試不用改 |
| 2026-12-15 | 內容資料維持 JSON,不用 DB;MVP 5 的統計結果才可能用 CSV / SQLite | 內容靜態唯讀,JSON 可 diff、好打包 |
| 2026-12-15 | Run 只存純資料,每場新建 Entity 與 Card;牌組存卡名清單 | 狀態不殘留;MVP 4 存檔直接序列化;升級卡可當另一張卡(如「打擊+」) |
| 2026-12-15 | 戰後回血 `post_battle_heal_percent`,預設 0,整數捨去;之後由難度設定填入 | 難度另行討論,結算邏輯不用改 |
| 2026-12-15 | 遭遇放 encounters.json,第一版同一遭遇內不可有同名敵人 | 預覽分不出同名敵人;編號顯示做好後再放寬 |
| 2026-12-15 | Battle 不認識 Run,由呼叫端呼叫 `run.finish_battle` | 上層協調者模式 |
| 2026-12-15 | `_run_battle` 抽出,`play()` 與 `play_run()` 共用 | 避免重複 |
| 2026-12-16 | 獎勵池放 data/rewards.json(目前只有 common,含全部 11 張卡,含起始牌組已有的卡與猛攻、疾走);結構留好分池空間 | 資料驅動;猛攻、疾走不放進池就拿不到 |
| 2026-12-16 | 獎勵 3 選 1、可跳過;均勻隨機、同一次不重複(`rng.sample`),用 Run 共用的 rng;池不足 3 張就有幾張給幾張 | 比照 STS;同 seed 可重現;加權(稀有度)留待卡牌擴充後 |
| 2026-12-16 | 未處理的獎勵存在 `Run.reward_offer`,不能重抽;`take_reward` 只接受剛提供的選項 | 防止重抽;純資料,MVP 4 存檔可直接序列化 |
| 2026-12-16 | 最後一場勝利後不給獎勵 | 已通關 |
| 2026-12-16 | `play_run` 新增選填 `policy`(預設人類操作) | 測試與 MVP 5 模擬可傳自動策略 |
| 2026-12-16 | **工作流程:每個 MVP 或重要進度開始前開啟新對話;舊對話結束前由 Claude 提醒並提供交接訊息** | 對話過長,回顧耗時(使用者決定) |
| 2026-12-17 | 地圖先做「線性 + 二選一」(data/maps.json:地圖 → 層 → 節點),之後擴充成分層分支 | 有取捨可玩,工作量小 |
| 2026-12-17 | 精英與一般戰鬥共用 common 獎勵池,卡牌變多後再分池 | 目前卡牌數量不足 |
| 2026-12-17 | 休息只回 `max_hp * 30 // 100`,不超過上限;之後再考慮其他選項 | 先求簡單 |
| 2026-12-17 | `rest()` 回血與前進綁定;地圖進度存 `map_name` + `node_index` | 防止重複休息;純資料可存檔 |
| 2026-12-18 | MVP 4 順序:Boss → 遺物 → 存檔 | 先有可玩內容;存檔最後做,欄位較穩定 |
| 2026-12-18 | 「事件系統」指程式內部觸發機制;STS 問號節點之後再考慮 | 控制範圍 |
| 2026-12-18 | Boss = 狼王,單獨一隻,純招式循環(半血變招等觸發機制完成後再考慮);不用拉條與中毒 | 突顯行動條玩法;避免無限回合與缺少的 CLI 訊息 |
| 2026-12-18 | 新增 `boss` 節點類型,只能單獨放在最後一層 | 與精英區分(之後遺物掉落、顯示) |
| 2026-12-18 | 地圖 6 層,Boss 前放一層休息 | 比照 STS |
| 2026-12-18 | 狼王血量與傷害比初版草案高約 20~25%,速度與控制效果不變 | 做出普通敵人與 Boss 的差距;避免難度疊乘 |
| 2026-12-18 | commit message 一律用英文 | 使用者決定 |
| 2026-12-18 | 遺物 = 資料(`trigger` + `effects`)+ 事件匯流排,執行沿用 `apply_effect`;不寫成 Python 類別,撐不住的特例再補 | 新增內容只改資料;沿用 effects 與 loader 驗證 |
| 2026-12-18 | `Run.relics` 只存遺物名,不可重複;每場戰鬥重新訂閱,觸發計數不放 `Run` | 比照卡牌,存檔可直接序列化;戰鬥結束自然歸零;比照 STS 同一遺物只拿一次 |
| 2026-12-18 | 第一版事件只有 `battle_start` / `player_turn_start` / `enemy_died`;事件名稱登記在 `KNOWN_EVENTS`,打錯字立刻報錯;`card_played`、`damage_taken` 等有遺物需要再加 | 範圍小;事件只有一個發出點,新增只改一處 |
| 2026-12-18 | 遺物效果一律要 `"target": "self"`(載入時驗證);`all_enemies` 目標留待有需要時再做 | 遺物觸發時沒有被選的目標;避免所有 handler 與驗證跟著改 |
| 2026-12-18 | 事件匯流排內建重入保護(處理事件期間再 emit 的事件忽略),`try/finally` 復原旗標;不綁死遺物,日後敵人也能訂閱 | 防無限連鎖;Boss 半血變招可重用 |
| 2026-12-18 | 玩家已死時遺物不觸發(先檢查 `is_alive`,不靠 try/except) | `heal` 對死者會丟錯;明確比吞例外好 |
| 2026-12-18 | `battle_start` 在第一次 `step` 時自動發(`_started` 旗標),在 `next_actor` 之前;`player_turn_start` 在抽牌與能量回滿之後;`enemy_died` 在 `_remove_dead` 發 | `Battle` 自己保證「第一次行動前一定發」,呼叫端不會忘;開場拉條要能影響誰先動 |
| 2026-12-18 | 遺物觸發記在 `Battle.trigger_log`(每次 `step` 開頭清空),CLI 在 `step` 後印出;不用 `on_trigger` 回呼 | 風格與 `last_poison_loss` 一致,測試簡單;代價是訊息在整步結束後才印 |
| 2026-12-18 | 第一批遺物:懷錶 / 小紅珠 / 嗜血之牙;小紅珠 2 血維持現狀(選項 A),模擬顯示偏強,日後可改成有條件觸發(選項 C) | 遺物取得方式(4-3)未定,現在調數值可能白工;MVP 5 有正式模擬再統一調 |
| 2026-12-18 | `play_run` 新增選填 `relics` 參數(起始遺物,試玩與測試用) | 取得方式在 4-3,在那之前 CLI 否則玩不到遺物;4-3 後仍保留供試玩 |
| 2026-12-18 | 藥水 / 主動遺物不放進 4-2、4-3,另開子項目(暫稱 4-5);主動遺物當成「用不完的藥水」同一套機制 | 範圍控制;藥水本質是「費用 0、用完消失的卡」,可重用 `validate_card` 與 `needs_target` |
| 2026-12-18 | 4-3 遺物來源:只有精英戰勝利掉落,Boss 不掉(通關後沒有下一場可用);後續可再考慮擴充(例如讓精英與休息的取捨更明確) | 先求簡單;精英與休息二選一本來就是風險與報酬的取捨,遺物補上報酬 |
| 2026-12-18 | 4-3 遺物給法:隨機給 1 個、排除已擁有的;遺物變多後再擴充成 3 選 1(比照卡牌獎勵) | 目前只有 3 個遺物,3 選 1 等於全部攤開,沒有意義 |
| 2026-12-18 | 遺物池放 `data/relic_pools.json`(比照 rewards.json,目前只有 elite 池),`load_relic_pools(relics, path=None)` 載入時驗證(池非空、遺物名存在、池內不重複) | 資料驅動;日後分商店池、Boss 池只要加資料;載入時就擋壞資料,`grant_relic` 不用再處理名稱錯誤 |
| 2026-12-18 | 遺物直接加入 `Run.relics`,不設待處理欄位(不新增 `relic_offer`);遺物變多改 3 選 1 時再加 | 現在加是多餘的結構;不擅自擴大範圍 |
| 2026-12-18 | `Run.grant_relic(rng, pool="elite")` 獨立方法,由 `play_run` 在 elite 勝利後呼叫(上層協調者模式);池內都已擁有回傳 `None`(正常情況,CLI 顯示「沒有可拿的遺物」);run 已結束 -> `RuntimeError`(與 `offer_rewards` 一致);池名不存在 -> `ValueError`;失敗時 `relics` 不變 | 與 `offer_rewards` 一致;`finish_battle` 只吃 battle,不好判斷是否精英;池抽完是正常情況不是錯誤,池名打錯才是程式錯誤 |
| 2026-12-18 | 精英勝利後順序:先遺物、後卡牌獎勵;日後再考慮讓玩家自由選擇順序(例如暫時跳過某項獎勵,像 STS 有「獲得卡牌時給金幣」之類遺物時,先拿遺物再拿卡牌較有利) | 目前遺物與卡牌都不足,看不出順序優勢;遺物是精英的獨特獎勵,放前面較有存在感 |
| 2026-12-18 | 4-3 先維持小紅珠現狀,不改數值 | 避免擴大範圍;遺物取得後一趟 run 只拿到少數遺物,實際影響較小 |
| 2026-12-18 | 程式碼區塊一律標註語言(` ```python `、` ```json `、` ```bash `)以便醒目提示 | 先前漏標導致沒有語法上色(使用者發現) |
| 2026-12-18 | 修改既有檔案的少量行一律用 `sed`(含 `{}` 的用 `%%bash`);新增整段多行方法用 `cat >> 檔案 <<'EOF'` 追加;sed 改完要用 `grep` 或 `git diff` 確認(找不到目標不會報錯) | 使用者偏好;避免 `%%writefile` 整份覆蓋改壞檔案 |
| 2026-12-21 | 略過 4-3 的精英掉落模擬;手動試玩沒有明顯問題,完整平衡(精英 vs 休息、小紅珠強度等)等所有功能完善後統一測試(MVP 5) | 現在調數值可能白工;功能(存檔、藥水等)還會影響平衡 |
| 2026-12-21 | 4-4 拆成兩個 PR:4-4a(核心:序列化 + 檔案讀寫)、4-4b(CLI) | 每步可測試,PR 小 |
| 2026-12-21 | 存檔格式:`Run.to_dict()` / `from_dict()`,存全部欄位 + `version`(`SAVE_VERSION = 1`);版本不符直接拒絕,目前沒有遷移機制;不採「只存不能由別處算出的欄位」 | 成本幾乎是零;`version` 是之後最難補的東西;`Run` 全是純資料(2026-12-15 的設計),直接序列化 |
| 2026-12-21 | 存檔時機:只在節點之間存,戰鬥中不存;資料層(`to_dict` / `from_dict`)支援 `reward_offer` 非空,CLI 第一版只在獎勵處理完後存,且不支援從獎勵畫面接續(丟 `ValueError`) | 核心不用改第二次,CLI 不一次做太多;`reward_offer` 本來就是純資料 |
| 2026-12-21 | 亂數:不存 rng,讀檔後用新的 `Random(seed)`(選項 A),結果可能和原本不同;後續考慮升級成選項 C(seed + 依節點推導子 seed,`play_run` 的 rng 不再貫穿整趟) | 最簡單;`getstate()` 太脆弱(與 Python 版本綁定);C 要動 2026-12-16「同一個 rng 貫穿」的設計與既有測試,範圍較大 |
| 2026-12-21 | `from_dict`:先 `__post_init__` 建構、再 `setattr` 設定 `init=False` 欄位(選項 A),不改既有 `Run` 介面;型別檢查先於內容檢查(否則壞資料變 `TypeError`);bool 不算整數;`hp >= 1`(已死亡的 run 不讀回);`node_index` 範圍 0 到層數;`reward_offer` 只驗卡名存在 / 不重複 / 數量,不驗證屬於哪個池(存檔沒存池名,日後分池時壞檔案可能混進別池的卡) | 規則只有一份(卡名等交給 `__post_init__`);壞檔案一律 `ValueError` 並指出欄位(比照 loader) |
| 2026-12-21 | 存檔讀寫放 `core/savegame.py`(純邏輯,路徑由呼叫端傳入),不放 `ui/`;原子寫入(同資料夾 `.tmp` + `os.replace`,失敗清暫存檔、舊檔不變);自動建立上層資料夾;已結束的 run 不能存(`RuntimeError`,避免產生自己讀不回來的檔);檔案不存在 `load_run` 丟 `FileNotFoundError`(與 `ValueError` 的壞檔分開),先不做 `has_save`;不加 `fsync` | pygame 版也要共用;Colab 斷線時不能把舊存檔寫壞;「沒有存檔」與「存檔壞了」是不同情況;斷線不是斷電,`fsync` 沒有實際好處 |
| 2026-12-21 | permadeath:打輸與通關時 `delete_save`(檔案不存在不算錯誤,只刪檔不動資料夾),存檔永遠代表「進行中的 run」;除錯時不傳 `save_path` 即可 | 比照 STS;避免讀到過期存檔,也避免「存檔重讀」 |
| 2026-12-21 | `play_run(save_path=None, run=None)`:存檔點在 while 迴圈最開頭(選路線之前,一處就涵蓋休息與戰鬥兩條路徑,開局也會存);存檔靜默不印訊息、讀檔印一行 `format_resume`;存檔 / 刪檔遇到 `OSError` 只警告不中斷,其他例外照常丟;`run` 與 `relics` 互斥(`ValueError`)、`map_name` 在有 `run` 時忽略(docstring 說明;不改預設值以免動既有介面)、`run.is_over` / `reward_offer` 非空 -> `ValueError`;不合法組合在開打前就丟,沒有輸出也不存檔;`play_run` 直接修改並回傳傳入的 `Run`;「準備 run」抽成 `_start_run` | 資訊精簡;玩家不會因存檔失敗丟掉尚未存的進度,但程式錯誤不被吞掉;驗證集中、可單獨測試 |
| 2026-12-21 | 「繼續」入口(開局詢問繼續 / 新遊戲、`continue_run`)先不做,目前接續靠手動 `play_run(run=load_run(path), save_path=path)`;日後再加 | 先讓存檔機制站穩;範圍控制 |
| 2026-12-22 | MVP 4 收尾:直接進 MVP 5;藥水 / 主動遺物與其他想做的功能延後,在 pygame UI 開工前補,補完後重跑模擬 | MVP 4 原訂目標已達成;模擬工具可重複使用;藥水需要介面,趕在 pygame 畫面定型前加可避免改兩次 |
| 2026-12-22 | 流程規則採方案 2:戰後結算抽成 `Run.settle_battle` 供 CLI 與模擬器共用,兩邊迴圈各自寫;日後(例如 pygame 時)重複太多再考慮方案 3(整個流程抽到 core、用回呼顯示與輸入) | 改動小,容易出錯的規則只有一份 |
| 2026-12-22 | 模擬器的路線 / 獎勵策略以函式傳入(與戰鬥 `policy` 風格一致),內建偏休息 / 偏精英、隨機拿 / 全部跳過;回傳 `Run`,不另設結果類別 | 換策略不用改模擬器;目前 `Run` 的欄位已夠統計用 |
| 2026-12-22 | 獎勵策略使用獨立的 `policy_rng`,遊戲亂數仍是 `Random(seed)` | 策略抽選不多消耗遊戲亂數;同選擇時可與 `play_run` 對照測試 |
| 2026-12-22 | 批次統計項目:通關率、通關剩血(平均 / 中位數 / P10 / 最低)、死亡位置、進入各層血量;後續視情況擴充每場戰鬥細節(回合數、傷害、出牌) | 通關率接近滿分,要靠血量分布才分得出強弱;不用改 `simulate_run` |
| 2026-12-22 | 統計輸出先用文字,後續視情況加 CSV 或 SQLite;彙總放 `core/stats.py`,排版與 `print` 放 `ui/stats_report.py` | 目前只需要看數字;核心與介面分離 |
| 2026-12-22 | 預設比較路線 2 種 × 獎勵 2 種,後續再加起始遺物組合;每組 2000 場(seed 0 起),新增內容需要時再加 | 能看出拿牌是否有幫助;通關率 95% 誤差最多約 ±2.2% |
| 2026-12-22 | 模擬撞到 `RuntimeError`(例如行動上限)直接丟出並附 seed,不略過 | 可重現;默默略過會讓統計失真 |
| 2026-12-23 | 戰鬥策略用評分函式(不採規則優先序或複製 Battle 搜尋) | 依效果類型評分,新卡通常不用改 AI;`deepcopy` 不會複製 closure,遺物 handler 仍指向原 battle |
| 2026-12-23 | 挑牌用組合評分:列舉能量內的牌組合 × 目標分配,每出一張重新規劃 | 能量不保留到下回合;手牌 5 張,列舉量小 |
| 2026-12-23 | 時間成本看行動順序(插隊敵人的傷害),另加節奏扣分 `TEMPO_WEIGHT = 0.4`;新增卡牌後再考慮調整 | 延後會讓之後回合全部後移,只看插隊幾乎沒有改善 |
| 2026-12-23 | AI 只看玩家看得到的資訊,不偷看抽牌堆;看不到的未來行動用固定估值 | 模擬結果才接近真人玩家 |
| 2026-12-23 | 保留 `greedy_policy` 且仍是 `simulate_run` 預設;報表兩種策略並列 | 比較基準;既有測試不受影響 |
 | 2026-12-23 | 卡牌分析用「加一張」+「打擊換成 X」,固定休息 + 全部跳過;指標加壓力測試(較低 max_hp) | 隔離單張牌的影響;通關率已滿分 |
| 2026-12-23 | 指標加「受到傷害」與「玩家回合數」 | 剩血會獎勵拖戰 |
| 2026-12-23 | 回血牌(回復、包紮)加「消耗」(原列暫緩,提前做) | 堵住回血來源,比照 STS |
| 2026-12-23 | 只在精英 / Boss 戰:超時後敵人逐級變強;暫定用 `timeline.now` 計時、畫面顯示倒數;時限由模擬數據決定。與消耗分開兩個 PR | 重要戰鬥不能無限拖;分開做才知道難度變化來自哪一個 |

| 2026-12-24 | 指標在源頭累加:`Entity.take_damage` / `heal` 與 `Battle.start_player_turn`(不用模擬器比血量差) | 所有扣血 / 回血(含中毒、遺物)都走同一入口;同一步又扣又回不會抵銷 |
| 2026-12-24 | 指標 = 回合數、受到傷害、戰鬥中回血、戰鬥時間(`timeline.now`) | 回血就是漏洞本身;時間是 5-4d 定時限的依據,先留修漏洞前數據 |
| 2026-12-24 | 每場戰鬥存一筆 `BattleRecord`,報表列整趟總和(只算通關)與各類戰鬥(含打輸),時間另列 P90;用 `simulate_run(on_battle=...)` 收集 | 5-4d 只針對精英 / Boss,需要分類;定時限看 P90 比平均有用 |
| 2026-12-24 | 消耗用卡牌欄位 `"exhaust": true`(不用效果類型);之後有其他關鍵字再考慮改成 `keywords` 清單;敵人招式不可有 `exhaust` | 消耗是牌的去向,不是對目標的效果;目前只有一個關鍵字 |
| 2026-12-24 | `Deck` 增加 `exhaust_pile`,由 `Deck.play` 依 `card.exhaust` 決定去向;只有打出才消耗 | 規則只有一處、可測試;日後可顯示或回收 |
| 2026-12-24 | `smart_policy` 對消耗型回血的溢出扣分,門檻為常數 `EXHAUST_HEAL_THRESHOLD = 0.5`;`greedy_policy` 不改 | 避免 AI 浪費一次性回血;門檻可調;保留比較基準 |
| 2026-12-29 | 狂暴 = 敵人傷害每級 +25%,線性無上限;不採固定加值或加速;控制效果不變 | 強弱招等比例、難度好估;加速要改 Timeline 速度,且連帶影響中毒、虛弱、推條 |
| 2026-12-29 | 等級只在玩家回合開始時依 `timeline.now` 更新,之後每 100 升一級 | 玩家回合中看到的意圖與實際一致 |
| 2026-12-29 | 時限:精英 650、Boss 800(略高於 5-4c 的時間 P90);放 `data/maps.json` 節點選填欄位 `time_limit`,只限 elite / boss | 正常打超時不到一成;調數值只改資料;放錯節點載入時就報錯 |
| 2026-12-29 | 狂暴用敵人身上的 `enrage` 狀態,在 `modify_damage` 計算,不放進 `KNOWN_STATUSES` | 實際結算與 AI 估算共用一份規則;卡牌資料不能施加 |
| 2026-12-29 | CLI:有時限的戰鬥一直顯示等級與倒數(含 0 級);意圖顯示實際傷害,手牌維持卡面數值 | 玩家不用心算;資訊只多一行 |
 
## 七、待辦事項
 
### 下一步(最多 3 項)
- [ ] 發 5-4d 的 PR(`feature/enrage`)並 merge
- [ ] 5-4e 強度分析(卡牌、遺物、精英 vs 休息)
- [ ] 5-5 數值調整(含狂暴時限 650 / 800 與每級 +25%)
 
### 之後
- [ ] 存檔亂數升級成選項 C(seed + 依節點推導子 seed),讀檔後該節點可重現;要改 `play_run` 的 rng 使用方式與既有測試
- [ ] 存檔多槽位 / 存檔版本遷移(`SAVE_VERSION` 升級時的舊檔處理);從獎勵畫面接續(`reward_offer` 非空)
- [ ] 遺物變多後,獲得方式升級成 3 選 1(要加 `Run.relic_offer` 或類似的待處理欄位,比照 `reward_offer`)
- [ ] 遺物來源擴充(其他節點、商店等)與精英/休息取捨的調整
- [ ] 獎勵順序可自由選擇或暫時跳過(遺物與卡牌獎勵並存時)
- [ ] 藥水系統 / 主動遺物(4-5):**pygame UI 開工前補**,補完重跑模擬;先決定時間成本與拉條規則、`policy` 回傳形式、格數上限與取得方式
- [ ] 小紅珠改成有條件觸發(選項 C,例如血量低於一半才回血),需要遺物資料的「條件」欄位;視實際遊玩與 MVP 5 模擬決定
- [ ] 遺物目標 `all_enemies`(例如戰鬥開始對全體施加易傷),`_resolve_target` 要能回傳多個目標,所有 handler 與 loader 驗證要跟著改
- [ ] 更多事件(`card_played`、`damage_taken` 等),有遺物需要再加;需評估連鎖風險
- [ ] 遺物觸發訊息即時顯示(改成 `on_trigger` 回呼),目前在整個 `step` 結束後才印
- [ ] STS 問號節點(隨機事件房),再決定是否新增
- [ ] Boss 半血變招(敵人訂閱事件;觸發機制已完成,可重用 EventBus)
- [ ] 地圖擴充成分層分支(選項 B)
- [ ] 精英專屬獎勵池(卡牌變多後)
- [ ] 休息節點的其他選項(例如移除卡牌)
- [ ] 難度設定(戰後回血、敵人倍率、起始血量等,另行討論分級)
- [ ] 同名敵人在預覽中的編號顯示(史萊姆A / B),之後放寬遭遇限制
- [ ] 玩家中毒 / 被施狀態的 CLI 訊息(等有敵人對玩家施毒時做)
- [ ] 連續行動上限(等敵人也有拉條效果時)
- [ ] 隨機選招的意圖(選項 C)
- [ ] 獎勵稀有度與加權抽取(卡牌擴充後)
 
### 暫緩(想做但不屬於目前 MVP)
- [ ] 小隊制(方案 B / C)
- [ ] 格擋(block)、力量加成
- [ ] 保留(retain)等其他卡牌關鍵字(加第二個關鍵字時,考慮把 `exhaust` 欄位改成 `keywords` 清單)
- [ ] 狀態改為物件、拉條上限放寬到 100%
- [ ] JSON 改每項一檔、敵人招式改引用
 
## 八、已知問題 / 風險
 
| 問題 | 嚴重度 | 備註 |
|---|---|---|
| 拖戰回血:遺物回血(小紅珠)在一般戰鬥仍可拖戰 | 低 | 精英 / Boss 已有狂暴;一般戰鬥是否需要處理,5-4e 再量 |
| 玩家有易傷時,意圖傷害可能高估 | 低 | 易傷在玩家回合結束就減一層;目前沒有敵人對玩家施加易傷,之後新增時要處理 |
| `smart_policy` 不會預先考慮狂暴升級 | 低 | 只透過目前的敵人狀態看到加成 |
| 敵人也有拉條時可能無限回合 | 中 | 目前只有玩家能拉條且每回合一次;run() 的 max_actions 為兜底 |
| 精英與休息路線的取捨尚未平衡 | 低 | 5-3 模擬:`smart_policy` 下精英路線平均剩血高於休息路線(跟 5-2 的 greedy 結果相反);5-4 分析 |
| 數值平衡未調整 | 低 | 普通敵人偏弱;Boss 對 greedy_policy 已有壓力(見第五節),待手動試玩或 MVP 5 模擬 |
| 小紅珠明顯強於其他遺物 | 低 | 模擬見第五節;目前維持現狀,日後改有條件觸發(選項 C)或在 MVP 5 統一調整;一趟 run 只會拿到少數遺物,實際影響較小 |
| 回合開始類遺物可能繞過「每回合一次拉條」 | 低 | 事件匯流排已有重入保護,但遺物的 advance 效果不經過 `play_card`,不受 `_advance_used` 限制;目前回合開始遺物只有回血,新增時避開 `advance` |
| 遺物觸發訊息在整個 `step` 結束後才印 | 低 | 玩家回合的訊息出現在出牌之後、「你的回合結束」之前;`trigger_log` 的取捨,必要時改 `on_trigger` 回呼 |
| 精英節點出現在最後一層時仍會給遺物 | 低 | 目前正式地圖最後一層是 Boss,不會發生;若日後地圖最後一層可放精英,要決定是否略過 |
| 讀檔後亂數結果與原本不同 | 低 | 已決定先接受(選項 A,2026-12-21):`rng` 在 `play_run` 不在 `Run`,讀檔後洗牌與獎勵會重抽;升級成選項 C 見待辦 |
| 存檔只存 `Run` 純資料:戰鬥中途與獎勵畫面都不能存 / 接續 | 低 | 已決定的範圍(2026-12-21);`reward_offer` 非空的存檔在 `play_run` 會丟 `ValueError`,只可能是手動改檔或日後版本產生 |
| 存檔格式改版時沒有遷移機制 | 低 | `from_dict` 對 `version` 不符的存檔直接 `ValueError`;`Run` 新增欄位時要遞增 `SAVE_VERSION` 並決定舊檔如何處理 |
| 存檔 `saves/` 在 Colab runtime 被回收時會消失 | 低 | Colab 檔案系統不是永久儲存;日後可掛 Google Drive 或在桌面版存使用者資料夾;「重新啟動工作階段」會保留檔案,「中斷連線並刪除」會清掉 |
| 目前沒有「繼續」入口 | 低 | 接續要手動 `play_run(run=load_run(path), save_path=path)`;日後補開局偵測存檔(見待辦) |
| 獎勵池目前全卡均勻抽,可抽到已有的卡 | 低 | 卡牌擴充後加稀有度與加權 |
| 模擬器與 `play_run` 的迴圈是兩份 | 低 | 規則在 `Run`,迴圈順序靠「同 seed 結果一致」的測試把關(只涵蓋偏休息 / 偏精英 + 跳過獎勵);改一邊時要檢查另一邊 |
| 通關率接近滿分,勝率難以分出強弱 | 中 | `smart_policy` 四組皆 100%;看剩血分布;之後可能需要提高難度 |
| 重擊、猛攻強度未知 | 低 | 禁牌結果受拖戰回血影響,漏洞修掉後重測 |
| 各層平均血量只含活到該層的場次 | 低 | 死亡多時平均會偏樂觀,報表會標到達場數 |
| `smart_policy` 只看本回合,權重是估計值 | 低 | `TEMPO_WEIGHT` 用 seed 0~499 調整;時間成本不考慮本回合新上的虛弱,也不考慮遺物;休息 + 跳過的 P10 低於 greedy(36 vs 41) |
| 完整批次報表耗時較久 | 低 | 2 策略 × 4 組 × 2000 場約數分鐘;快速確認可用 `ui.stats_report 200` |
| 連擊逐段捨去,在易傷 / 虛弱下總傷害偏低 | 低 | 已知取捨 |
| 預覽中同名敵人分不出誰是誰 | 低 | 遭遇已限制不可同名 |
| 排版 3 在敵人多時畫面可能過長 | 低 | 敵人變多後再評估 |
| Entity.speed 與 Timeline 內 speed 可能不同步 | 低 | 加速/減速時處理 |
| PyInstaller 打包時 data/ 資料檔需額外處理 | 低 | MVP 6;存檔路徑也要改成使用者資料夾 |
| Colab 改程式後重玩 CLI 會跑到舊版模組 | 低 | 重啟 runtime(「重新啟動工作階段」,檔案保留);pytest 在新子行程跑。2026-12-21 實際遇到:`play_run() got an unexpected keyword argument 'run'` |
| `%%writefile` 貼片段會整份覆蓋、清空原檔 | 低 | 改既有檔案用 `sed`(或給完整檔案);追加用 `-a` / `cat >>` 且只執行一次;commit 前先確認測試全綠 |
| `sed` 找不到目標不會報錯,也可能命中多處 | 低 | 改完用 `grep` 或 `git diff` 確認每一處都有改到、且數量正確;用「泛用錨點」(例如 `^    print_fn("")$`)要先確認整個檔案只有一處符合。2026-12-21 實際遇到:誤插入 2 處 `_clear_save`,靠 `grep -c` 發現 |
| Colab session 斷線 / runtime 重置 | 低 | 每個小步驟完成即 commit / push;重置後走啟動流程並 `git switch` 回功能分支 |
| repo 內的 PROGRESS.md 可能落後於 Project 版本 | 低 | 曾發生:repo 停在 MVP 3 版本;每次更新後記得 commit / push,並同步上傳到 Project |
| main 上的 PROGRESS.md 與功能分支分歧 | 低 | 曾發生(2026-12-21):main 先有 docs commit,分支覆蓋 PROGRESS.md 前要先 `git merge origin/main`,否則 PR 衝突 |
| 新分支第一次 push 會報 `no upstream branch` | 低 | 不是錯誤;第一次用 `!git push -u origin HEAD`,之後直接 `git push` |
 
## 九、測試狀態
 
- 84 個測試檔 / 634 個測試全過(執行:`uv run pytest`),Colab 已確認(2026-12-29)
- 5-4d 新增:狂暴傷害與升級時機、`time_limit` 載入驗證、`Run` / 模擬器 / CLI 接線、倒數與升級提示、實際意圖傷害、超時比例指標
- 尚未記錄 5-4d 的手動試玩結果
- 5-4c 新增:`exhaust` 欄位與載入驗證、消耗堆(不洗回、未打出照常棄置)、資料與 CLI 標示、AI 門檻(預設、可調、非法值)
- 5-4b 新增:傷害 / 回血 / 回合計數、每場紀錄(血量對帳,假設戰後回血 0%)、`on_battle` 不改變結果、彙總與報表
- 5-4a 新增:禁牌(不出指定牌、不改手牌)、自訂起始牌組與血量上限
- 5-1 新增:`settle_battle`(勝 / 敗 / 精英遺物 / 錯誤時狀態不變)、`simulate_run`(可重現、與 `play_run` 一致、策略行為、死亡層數)
- 5-2 新增:`record_run`(與 `simulate_run` 一致)、批次可重現、死亡位置、彙總數值、錯誤附 seed、空輸入、報表格式與四組輸出
- 5-3 新增:評分(傷害、治療、溢出、擊殺)、組合挑選(高費卡、集火、不改狀態)、狀態(易傷先出、中毒上限、虛弱給攻擊高者)、時間成本(插隊、拉條、每回合一張)、報表兩策略並列
- 已覆蓋:Timeline、Entity、effects、狀態規則、Deck、Battle、Enemy、狼、哥布林威嚇、policies、content、targeting、CLI(含 play_run、獎勵選牌、遺物觸發訊息、精英遺物掉落、存檔與接續)、loader(各種壞資料,含遺物、遺物池)、遭遇、地圖(載入驗證、進度、休息、CLI 選路、boss 節點)、狼王資料與招式循環、Run(含遺物持有、每場獨立訂閱、`grant_relic`、`to_dict` / `from_dict` 來回轉換與各種壞資料)、事件匯流排(含重入保護)、遺物接線(假 battle 與真實 Battle + 真實遺物資料端到端)、戰鬥事件發出點(含中毒致死)、savegame(讀寫、原子寫入失敗保留舊檔、壞 JSON / 空檔 / 非 UTF-8、`delete_save`)、play_run 存檔(每節點存檔、選路線前已存、結束刪檔、存檔失敗只警告、非 `OSError` 不被吞掉、存檔不改變輸出)、play_run 接續(狀態接續、不合法組合、斷線後從存檔接續端到端)
- 手動試玩(2026-12-21):`play_run(seed=1, save_path=...)` 打到中途中斷、重啟後 `play_run(run=load_run(...), save_path=...)` 接續並通關,存檔內容與訊息正確
- 尚未覆蓋:Colab 以外環境的存檔路徑(桌面版 / PyInstaller)
 
## 十、環境與流程備忘
 
- Repo:https://github.com/vault611550/HSR-STS-Roguelike (Claude 可自行 clone 查看已 push 的原始碼,不需貼上;**注意 repo 內的 PROGRESS.md 可能比 Project 版本舊**,以 Project 版本為準;功能分支也可 `git switch` 查看)
- Colab 啟動步驟(token 存於 Colab Secrets 的 `GITHUB_TOKEN`,Notebook access 需開啟):
  1. Python 儲存格:取得 token,組網址 `https://{user}:{token}@github.com/{user}/HSR-STS-Roguelike.git`,clone 為 `project`
  2. `%cd project`
  3. `!git config user.name ...` 與 `!git config user.email ...`(每個新 session 都要)
  4. `!pip install -q uv`
  5. `!uv sync`
  6. `!uv run pytest`
  - 接續未完成的功能要先 `!git switch 分支名`(clone 後通常在 main;已 merge 並刪除的分支不存在)
- **指令一律在 Colab 儲存格執行**(不另開終端機):
  - 單行指令用 `!指令`
  - 多行指令用 `%%bash`(必須是儲存格第一行)
  - `!` 指令裡的 `{...}` 會被 Python 當運算式代換,**含大括號的指令(如 sed)一律改用 `%%bash`**;sed 找不到目標不會報錯,改完用 `grep` 或 `git diff` 確認
  - **改既有檔案一律用 `sed`**(使用者偏好);整段新方法用 `cat >> 檔案 <<'EOF'` 追加(只執行一次)
- **程式碼區塊一律標註語言**(python / json / bash),介面才會醒目提示
- **commit 前流程(test、status、commit、push 分成不同儲存格,各自確認後再往下)**:
  1. `!uv run pytest`:確認全綠
  2. `!git status`:確認只有預期的檔案
  3. `!git add -A` + `!git commit -m "..."`
  4. `!git push`(新分支第一次用 `!git push -u origin HEAD`)
- **commit message 一律用英文**,前綴 `feat:` / `fix:` / `test:` / `docs:` / `refactor:` / `chore:`
- 回報慣例:測試只貼最後一行,git 輸出正常時不貼,有異常再貼
- 程式碼區塊慣例:`%%writefile` 區塊第一行前加 `# `,貼進 Colab 執行前自行去除
- 新增測試用卡牌:先放進起始牌組並移除重複 / 已驗證的卡(保持 10 張)
- PROGRESS.md:功能完成時放進同一個功能分支與 PR;已 merge 後的更新才直接在 main 或走 docs/ 分支(push 被拒再改走 docs/ 分支)。**覆蓋 PROGRESS.md 前,先確認 main 有沒有新的 docs commit:`git fetch` 後 `git merge origin/main` 進功能分支。** 每次更新後同步上傳到 Project。若一個功能拆成多個 PR(如 4-4a / 4-4b),前面的 PR 可以不改 PROGRESS.md,最後一個 PR 一次寫入
- **新對話規則**:每個 MVP 開始前、或重要進度開始前,使用者會開啟新對話。Claude 要在適當時機主動提醒,並提供「新對話交接訊息」(見第十一節)。devlog.md 由使用者在其他對話處理
- Colab 注意事項:
  - 建立檔案用 `%%writefile 路徑`(追加用 `-a`,只執行一次)
  - `%%writefile` 是整份覆蓋,改檔小改動用 `sed -i`,大改動貼完整檔案
  - git 的進度訊息寫到 stderr,Colab 顯示成紅字不代表錯誤
  - 改了程式後重玩 CLI,要「重新啟動工作階段」(檔案保留;不要選「中斷連線並刪除執行階段」);重啟後工作目錄會重設,先 `%cd project`
  - 不要把含 token 的輸出或 `project/` 資料夾分享出去
  - `saves/` 已在 `.gitignore`,存檔不會進版控
- 實際玩一場:`from ui.cli import play; play()`;一趟 run:`from ui.cli import play_run; play_run(seed=1)`;帶遺物試玩:`play_run(seed=1, relics=["懷錶", "小紅珠"])`;走精英路線(第 3 層選 2)可拿到遺物
- 存檔試玩:`play_run(seed=1, save_path="saves/run.json")`(打到中途可中斷儲存格);接續:`from core.savegame import load_run; play_run(run=load_run("saves/run.json"), save_path="saves/run.json")`
- 想試玩疾走:臨時組 Battle 與牌組
- 想快速看到狂暴:`Run().start_battle(..., enrage_time=200)` 搭配 `ui.cli._run_battle` 與 `make_human_policy()`
- GitHub token:Fine-grained,只授權此 repo,Contents = Read and write,90 天到期(約 2027-03 初)後重新產生
- Git 流程:功能分支 + PR(`feature/`、`fix/`、`docs/`、`refactor/` + 簡短英文)
- 固定 seed(除錯用):`play(seed=...)`、`play_run(seed=...)`;測試中常用 0
- 模擬一趟:`from core.simulation import simulate_run, prefer_elite; run = simulate_run(seed=0, route_policy=prefer_elite)`
- 批次統計:`!uv run python -m ui.stats_report`(預設每組 2000 場,兩種策略,約數分鐘);快速確認:`!uv run python -m ui.stats_report 200`
 
## 十一、本次對話交接

- 目前分支:`feature/enrage`(5-4d;已 push,尚未發 PR / merge)
- 這次完成了:超時狂暴(核心、地圖資料、接線、CLI 顯示)、超時比例指標、新基準;測試 606 -> 634
- 卡住或不確定的地方:無;時限與加成數值留到 5-5 評估
- 下次從哪裡開始:確認 5-4d 已 merge,做 5-4e(先討論分析方法)

### 新對話交接訊息(5-4d merge 後,開新對話時整段貼給 Claude)

```
我們在做 HSR 行動條 × STS 牌組構築的文字版 Roguelike(純 Python、Colab + uv、功能分支 + PR 流程)。
請先讀取 Project 中的 PROGRESS.md(內含完整設計決策、介面、流程備忘),再用一兩句話確認目前階段與下一步。

目前進度:MVP 5 的 5-1 ~ 5-4d 完成,634 個測試全過;超時狂暴後的基準在第五節。
下一步:5-4e 強度分析(卡牌、遺物、精英 vs 休息)。請先列出分析方法的選項與建議,等我決定後再開分支寫程式。

請遵守:
- 回答用繁體中文,程式碼註解繁體中文、變數函式名英文;commit message 用英文
- 程式碼區塊一律標註語言(python / json / bash)
- 一次只推進一個小步驟;改既有檔案用 sed(含 {} 的用 %%bash),整段新方法用 cat >> 追加,新檔案用 %%writefile;改完要提醒我用 grep / git diff 確認
- %%writefile 區塊第一行前加 `# `(我貼進 Colab 前會自行去除)
- 指令都在 Colab 儲存格執行;commit 前把 test、status、commit、push 分成不同儲存格
- 我回報測試時只貼最後一行,git 輸出正常時不貼
- repo 可自行 clone 查看(以 Project 版 PROGRESS.md 為準);devlog.md 由我在其他對話處理
- 功能完成時,PROGRESS.md 先給完整檔案,和程式碼進同一個 PR
```
