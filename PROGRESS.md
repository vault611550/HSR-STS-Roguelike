# PROGRESS.md
 
> 最後更新:2026-12-18
> 目前階段:MVP 4 進行中;4-1 Boss、4-2 遺物與事件匯流排已 merge(PR #10),4-3 遺物取得進行中(分支 `feature/relic-reward`,程式已寫完,待確認最後一步測試、跑精英 vs 休息模擬、發 PR),下一步 4-4(存檔 / 讀檔)

## 一、專案摘要
 
HSR 行動條 × STS 牌組構築的文字版 Roguelike。純 Python,核心與介面分離,目前以 Colab 開發,套件管理使用 uv。採用方案 A(單主角 + 時間軸)。可在 Colab 打一趟 run(`play_run()`:6 層地圖含戰鬥 / 休息 / 精英 / Boss、血量跨場保留、勝利後 3 選 1 獎勵選牌、牌組成長)或單場戰鬥(`play()`):CLI 顯示行動順序、敵人意圖、狀態層數;卡牌帶時間成本(推條)、拉條、中毒、易傷、虛弱。卡牌、敵人、牌組、遭遇、獎勵池、地圖、遺物、遺物池資料都在 `data/*.json`,載入時驗證。戰鬥內有事件匯流排(`battle_start` / `player_turn_start` / `enemy_died`),遺物 = 資料(觸發事件 + 效果),`Run.relics` 持有遺物名,CLI 會顯示遺物觸發。**打贏精英會從 elite 遺物池隨機獲得 1 個未擁有的遺物(先遺物、後卡牌獎勵)**;`play_run(relics=[...])` 仍可指定起始遺物試玩。

## 二、MVP 進度
 
| 階段 | 目標 | 狀態 | 完成日期 |
|---|---|---|---|
| MVP 1 | 玩家 vs 2 隻不同速度敵人,timeline 決定順序,約 10 張卡 | ✅ 完成 | 2026-12-09 |
| MVP 2 | 時間延遲卡、拉條/推條、敵人意圖、狀態效果、JSON 資料化 | ✅ 完成 | 2026-12-15 |
| MVP 3 | 完整 run:地圖、獎勵選牌、牌組成長 | ✅ 完成 | 2026-12-17 |
| MVP 4 | Boss、遺物(含內部觸發機制)、存檔/讀檔 | 🔄 進行中 | - |
| MVP 5 | 平衡性模擬(AI 自動對戰統計) | ⬜ 未開始 | - |
| MVP 6 | pygame 桌面 UI + PyInstaller 打包 | ⬜ 未開始 | - |
 
MVP 4 子項目(依序):
 
| 子項目 | 狀態 |
|---|---|
| 4-1 Boss(boss 節點、狼王、6 層地圖) | ✅ 完成 |
| 4-2 內部觸發機制 + 2~3 個遺物 | ✅ 完成(PR #10 已 merge) |
| 4-3 遺物取得(打贏精英拿遺物) | 🔄 進行中(資料、載入、`grant_relic`、CLI 接線已寫完;待確認最後一步測試、跑模擬、發 PR) |
| 4-4 存檔/讀檔(`Run` 轉 JSON,節點之間存) | ⬜ |
 
狀態圖示:⬜ 未開始 / 🔄 進行中 / ✅ 完成
 
## 三、目前檔案結構
 
```
project/
├── core/
│   ├── __init__.py      # 空檔
│   ├── card.py          # Card(frozen dataclass,from_dict)
│   ├── content.py       # 從 JSON 載入:CARD_DATA、CARDS、STARTER_DECK、REWARD_DATA、ENEMY_DATA、ENCOUNTER_DATA、MAP_DATA、RELIC_DATA、RELIC_POOL_DATA、make_starter_deck / make_enemy / make_encounter / make_slime / make_goblin / make_wolf
│   ├── loader.py        # JSON 載入與驗證:load_cards / load_decks / load_enemies / load_encounters / load_rewards / load_maps / load_relics / load_relic_pools
│   ├── deck.py          # Deck(抽牌堆 / 手牌 / 棄牌堆,洗牌用傳入的 Random)
│   ├── enemy.py         # Enemy(Entity 子類別;moves 招式循環、intent、advance_move)
│   ├── entity.py        # Entity(take_damage、heal、is_alive、statuses 與 get/add/reduce_status)
│   ├── statuses.py      # 狀態規則:modify_damage、start_of_action、end_of_action
│   ├── battle.py        # Battle(step / run、preview_order、can_play、play_card、enemy_act、use_card、events、trigger_log)
│   ├── effects.py       # EFFECT_HANDLERS(damage、heal、status、delay、advance)、target 解析、上限
│   ├── events.py        # EventBus(subscribe / emit,事件名稱常數,重入保護)
│   ├── policies.py      # greedy_policy(用 can_play 判斷)
│   ├── relics.py        # attach_relics(把遺物資料接到 battle.events)
│   ├── targeting.py     # needs_target
│   ├── run.py           # Run(純資料:hp / max_hp / speed / 卡名清單 / 遺物名清單 / reward_offer / map_name / node_index;grant_relic)
│   └── timeline.py      # Timeline(Fraction;add / remove / delay / advance / next_actor / peek_order)
├── data/
│   ├── cards.json       # 11 張卡牌
│   ├── decks.json       # starter 起始牌組(10 張)
│   ├── enemies.json     # slime / goblin / wolf / wolf_king(招式內嵌)
│   ├── encounters.json  # easy / wolf_goblin / trio / boss_wolf_king
│   ├── rewards.json     # common 池(全部 11 張卡)
│   ├── maps.json        # act1(6 層,第 3 層休息 / 精英二選一,第 5 層休息,第 6 層 Boss)
│   ├── relics.json      # 懷錶 / 小紅珠 / 嗜血之牙(trigger + effects)
│   └── relic_pools.json # elite 池(目前 = 全部 3 個遺物)
├── ui/
│   ├── __init__.py      # 空檔
│   └── cli.py           # play()、play_run()、_run_battle、_choose_reward、_choose_node、format_map、format_node、format_trigger、format_relics、human policy、各種 format_*
├── tests/               # 56 個測試檔,預期共 413 個測試(406 已確認,最後 7 個待確認)
├── pyproject.toml       # uv 管理,pytest 為 dev 依賴,含 pytest 設定
├── uv.lock              # 需 commit
├── .gitignore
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
def modify_damage(amount, source, target) -> int     # 先虛弱(x3//4)再易傷(x3//2),各自捨去
def start_of_action(unit) -> int                     # 中毒
def end_of_action(unit) -> None                      # 易傷、虛弱 -1
 
# core/card.py
@dataclass(frozen=True)
class Card:
    name; cost; effects: list[dict]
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
def validate_effect(effect, where) / validate_card(data, where)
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
    def start_battle(self, enemies, rng) -> Battle   # run 已結束 -> RuntimeError;建立 Battle 後 attach_relics(每場重新訂閱,不殘留)
    def finish_battle(self, battle) -> BattleResult  # 勝:血量帶回 + 回血;敗:hp=0
    def offer_rewards(self, rng, pool="common") -> list[str]   # 均勻隨機不重複 3 張;未處理不能重抽
    def take_reward(self, name) -> None              # 只接受剛提供的選項,加入牌組
    def skip_reward(self) -> None
    def grant_relic(self, rng, pool="elite") -> str | None
        # 從池中排除已擁有的遺物後 rng.choice 抽 1 個,直接加入 relics 並回傳名稱;池內都已擁有 -> None
        # run 已結束 -> RuntimeError;池名不存在 -> ValueError(失敗時 relics 不變);沒有「待處理」狀態
 
# core/battle.py
HAND_SIZE = 5; DEFAULT_ENERGY = 3; MAX_ACTIONS = 1000; PREVIEW_MIN = 5; PREVIEW_LIMIT = 10
class Battle:
    def __init__(self, player, enemies, deck=None, max_energy=3, hand_size=5)
    result; energy; last_poison_loss
    events: EventBus                                 # 遺物(日後也可以是敵人)在這裡訂閱
    trigger_log: list[str]                           # 最近一次 step 觸發的遺物名;每次 step 開頭清空(給 UI 顯示)
    # 事件發出點:BATTLE_START = 第一次 step、next_actor 之前;PLAYER_TURN_START = start_player_turn 抽牌與能量回滿之後;
    #             ENEMY_DIED = _remove_dead 每個新死亡的敵人一次(含中毒致死),玩家死亡不發
    def preview_order / step / run / start_player_turn / end_player_turn
    def can_play / play_card / enemy_act / use_card
 
# core/deck.py:Deck(cards, rng).draw / play / discard_hand
# policy 介面:policy(battle) -> (card, target) 或 None;core/policies.py:greedy_policy
# core/targeting.py:needs_target(card)
 
# ui/cli.py
def play(seed=None, input_fn=input, print_fn=print) -> BattleResult
def play_run(seed=None, map_name="act1", input_fn=input, print_fn=print, policy=None, relics=None) -> Run
    # 照地圖走;二選一時用 input_fn 選路線;勝利(最後一層除外)後 3 選 1;policy 只管戰鬥出牌
    # relics = 起始遺物名清單(試玩與測試用);有遺物時開頭印「遺物:...」,戰鬥中每次觸發印「遺物觸發:名稱」
    # elite 節點勝利後(在 advance_node 與卡牌獎勵之前)呼叫 run.grant_relic(rng),印「獲得遺物:名稱」或「沒有可拿的遺物」
def make_human_policy(input_fn=input, print_fn=print)
def format_unit / format_status / format_order / format_card / format_move / format_intents / format_enemy_action / format_poison / format_map / format_node / format_trigger / format_relics
# NODE_LABELS: battle 戰鬥 / elite 精英 / rest 休息 / boss Boss
```
 
## 五、目前內容(數值速查)
 
- 起始牌組(10 張):打擊 2、小刀 1、連擊 1、重擊 1、包紮 1、回復 1、淬毒 1、破甲 1、震懾 1
- 獎勵池 common:全部 11 張(含猛攻、疾走)
- 猛攻:費 3、24 傷害;疾走:費 1、提前自己 30%
- 重擊:費 2、14 傷害 + 自己延後 30%;淬毒:中毒 4;破甲:易傷 2;震懾:虛弱 2
- 史萊姆:速度 60、血 30、撞擊 6
- 哥布林:速度 110、血 18、循環 匕首 4 → 威嚇(玩家虛弱 2)
- 狼:速度 90、血 24、循環 咬 5 → 咬 5 → 嚎叫(玩家延後 20%)
- 狼王(Boss):速度 80、血 112、循環 撕咬 12 → 震天嚎叫(玩家延後 30% + 虛弱 1)→ 撕咬 12 → 猛撲 20
- 遭遇:easy(史萊姆、哥布林)、wolf_goblin(狼、哥布林)、trio(史萊姆、哥布林、狼)、boss_wolf_king(狼王)
- 地圖 act1:easy → wolf_goblin → [休息 / 精英 trio] → wolf_goblin → 休息 → Boss;休息回 30%(24 血)
- 玩家:血 80、速度 100、能量 3、手牌 5;戰後回血預設 0%
- 遺物(`data/relics.json`,效果一律作用在自己):
  - 懷錶:`battle_start`,自己拉條 30%
  - 小紅珠(暫名):`player_turn_start`,回復自己 2 血
  - 嗜血之牙(暫名):`enemy_died`,回復自己 3 血
- 遺物池(`data/relic_pools.json`):elite = 懷錶、小紅珠、嗜血之牙(打贏 act1 第 3 層精英時隨機給 1 個未擁有的)
- 模擬(greedy_policy,各 200 場整趟,有獎勵就拿):休息路線 200/200 通關、平均剩約 46 血(最低 11);精英路線 196/200、平均剩約 32(最低 3)
- 遺物模擬(greedy_policy,隨機拿獎勵,各 200 場,2026-12-18;**這是「一開始就持有遺物」的情況,不是精英掉落**;平均剩血,休息路線 / 精英路線):無遺物 44.4 / 32.5(精英路線 6 場死在 Boss);懷錶 47.1 / 38.2;**小紅珠 57.9 / 58.6**;嗜血之牙 47.4 / 47.6;三個全有 62.7 / 62.7。小紅珠明顯最強(每回合觸發,累積量比休息節點還多),目前維持現狀(選項 A),日後可改成有條件觸發(選項 C)
- **尚未做**:4-3 完成後的「精英掉落」模擬(精英路線拿到遺物 vs 休息路線,看精英是否變得明顯強於休息;只有精英路線能拿到遺物,且遺物只在第 3 層之後的戰鬥生效)
 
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
| 2026-12-18 | 4-3 先維持小紅珠現狀,不改數值;4-3 完成後跑一次精英掉落模擬,看精英路線是否因遺物明顯強於休息,再決定要不要動,統一平衡留到 MVP 5 | 避免擴大範圍;遺物取得後一趟 run 只拿到少數遺物,實際影響較小 |
| 2026-12-18 | 程式碼區塊一律標註語言(` ```python `、` ```json `、` ```bash `)以便醒目提示 | 先前漏標導致沒有語法上色(使用者發現) |
| 2026-12-18 | 修改既有檔案的少量行一律用 `sed`(含 `{}` 的用 `%%bash`);新增整段多行方法用 `cat >> 檔案 <<'EOF'` 追加;sed 改完要用 `grep` 或 `git diff` 確認(找不到目標不會報錯) | 使用者偏好;避免 `%%writefile` 整份覆蓋改壞檔案 |
 
## 七、待辦事項
 
### 下一步(最多 3 項)
- [ ] 確認 `feature/relic-reward` 最後一步(`play_run` 精英掉落 + `tests/test_cli_relic_reward.py`)已執行:`uv run pytest` 預期 **413 passed**,再 commit(`feat: grant relic after elite battle in play_run`)/ push;先 `git diff ui/cli.py` 確認 sed 兩處都有改到
- [ ] 實際試玩 `play_run(seed=1)` 走精英路線,確認手感;再跑一次性的模擬腳本(不進 repo):比較精英路線(拿遺物)與休息路線的通關率與平均剩血,結果記入第五節,再決定要不要動數值
- [ ] 4-3 收尾:PROGRESS.md 與程式碼同一個 PR(`feature/relic-reward`),發 PR、merge、同步 main、刪分支;之後**開新對話**做 4-4(存檔 / 讀檔),先列設計問題與取捨

### 之後
- [ ] 遺物變多後,獲得方式升級成 3 選 1(要加 `Run.relic_offer` 或類似的待處理欄位,比照 `reward_offer`)
- [ ] 遺物來源擴充(其他節點、商店等)與精英/休息取捨的調整
- [ ] 獎勵順序可自由選擇或暫時跳過(遺物與卡牌獎勵並存時)
- [ ] 藥水系統 / 主動遺物(暫稱 4-5);要先決定:藥水算不算時間成本與拉條規則、`policy` 介面如何擴充(新的回傳形式,最好在 MVP 5 模擬前定案)、`Run.potions` 格數上限與取得方式、是否只限玩家回合使用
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
- [ ] 消耗(exhaust)、保留(retain)等卡牌關鍵字
- [ ] 狀態改為物件、拉條上限放寬到 100%
- [ ] JSON 改每項一檔、敵人招式改引用
 
## 八、已知問題 / 風險
 
| 問題 | 嚴重度 | 備註 |
|---|---|---|
| 敵人也有拉條時可能無限回合 | 中 | 目前只有玩家能拉條且每回合一次;run() 的 max_actions 為兜底 |
| 精英路線可能因遺物掉落而比休息路線更賺 | 中 | 精英掉落後,拿到小紅珠的精英路線可能讓二選一失去取捨;先維持現狀,4-3 收尾前跑精英掉落模擬確認,再決定是否調整 |
| 數值平衡未調整 | 低 | 普通敵人偏弱;Boss 對 greedy_policy 已有壓力(見第五節),待手動試玩或 MVP 5 模擬 |
| 小紅珠明顯強於其他遺物 | 低 | 模擬見第五節;目前維持現狀,日後改有條件觸發(選項 C)或在 MVP 5 統一調整;一趟 run 只會拿到少數遺物,實際影響較小 |
| 回合開始類遺物可能繞過「每回合一次拉條」 | 低 | 事件匯流排已有重入保護,但遺物的 advance 效果不經過 `play_card`,不受 `_advance_used` 限制;目前回合開始遺物只有回血,新增時避開 `advance` |
| 遺物觸發訊息在整個 `step` 結束後才印 | 低 | 玩家回合的訊息出現在出牌之後、「你的回合結束」之前;`trigger_log` 的取捨,必要時改 `on_trigger` 回呼 |
| 精英節點出現在最後一層時仍會給遺物 | 低 | 目前正式地圖最後一層是 Boss,不會發生;若日後地圖最後一層可放精英,要決定是否略過 |
| 讀檔後亂數結果可能不一致 | 低 | `rng` 在 `play_run` 不在 `Run`;4-4 決定存狀態或依節點推 seed |
| 獎勵池目前全卡均勻抽,可抽到已有的卡 | 低 | 卡牌擴充後加稀有度與加權 |
| greedy_policy 不懂狀態、時間成本,也不判斷血量已滿別出包紮 | 低 | MVP 5 前升級策略 |
| 連擊逐段捨去,在易傷 / 虛弱下總傷害偏低 | 低 | 已知取捨 |
| 預覽中同名敵人分不出誰是誰 | 低 | 遭遇已限制不可同名 |
| 排版 3 在敵人多時畫面可能過長 | 低 | 敵人變多後再評估 |
| Entity.speed 與 Timeline 內 speed 可能不同步 | 低 | 加速/減速時處理 |
| PyInstaller 打包時 data/ 資料檔需額外處理 | 低 | MVP 6 |
| Colab 改程式後重玩 CLI 會跑到舊版模組 | 低 | 重啟 runtime;pytest 在新子行程跑 |
| `%%writefile` 貼片段會整份覆蓋、清空原檔 | 低 | 改既有檔案用 `sed`(或給完整檔案);追加用 `-a` / `cat >>` 且只執行一次;commit 前先確認測試全綠 |
| `sed` 找不到目標不會報錯 | 低 | 改完用 `grep` 或 `git diff` 確認每一處都有改到 |
| Colab session 斷線 / runtime 重置 | 低 | 每個小步驟完成即 commit / push;重置後走啟動流程並 `git switch` 回功能分支 |
| repo 內的 PROGRESS.md 可能落後於 Project 版本 | 低 | 曾發生:repo 停在 MVP 3 版本;每次更新後記得 commit / push,並同步上傳到 Project |
 
## 九、測試狀態
 
- 預期 56 個測試檔 / 413 個測試全過(執行:`uv run pytest`);**已確認 406 passed**(到 `grant_relic` 為止),最後新增的 `test_cli_relic_reward.py`(7 個)在 Claude 的本機環境驗證過 413 passed,**使用者尚未在 Colab 回報結果**
- 已覆蓋:Timeline、Entity、effects、狀態規則、Deck、Battle、Enemy、狼、哥布林威嚇、policies、content、targeting、CLI(含 play_run、獎勵選牌、遺物觸發訊息、精英遺物掉落)、loader(各種壞資料,含遺物、遺物池)、遭遇、地圖(載入驗證、進度、休息、CLI 選路、boss 節點)、狼王資料與招式循環、Run(含遺物持有、每場獨立訂閱、`grant_relic`)、事件匯流排(含重入保護)、遺物接線(假 battle 與真實 Battle + 真實遺物資料端到端)、戰鬥事件發出點(含中毒致死)
- 尚未覆蓋:存檔
 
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
  4. `!git push`
- **commit message 一律用英文**,前綴 `feat:` / `fix:` / `test:` / `docs:` / `refactor:` / `chore:`
- 回報慣例:測試只貼最後一行,git 輸出正常時不貼,有異常再貼
- 程式碼區塊慣例:`%%writefile` 區塊第一行前加 `# `,貼進 Colab 執行前自行去除
- 新增測試用卡牌:先放進起始牌組並移除重複 / 已驗證的卡(保持 10 張)
- PROGRESS.md:功能完成時放進同一個功能分支與 PR;已 merge 後的更新才直接在 main 或走 docs/ 分支(push 被拒再改走 docs/ 分支)。每次更新後同步上傳到 Project
- **新對話規則**:每個 MVP 開始前、或重要進度開始前,使用者會開啟新對話。Claude 要在適當時機主動提醒,並提供「新對話交接訊息」(見第十一節)。devlog.md 由使用者在其他對話處理
- Colab 注意事項:
  - 建立檔案用 `%%writefile 路徑`(追加用 `-a`,只執行一次)
  - `%%writefile` 是整份覆蓋,改檔小改動用 `sed -i`,大改動貼完整檔案
  - git 的進度訊息寫到 stderr,Colab 顯示成紅字不代表錯誤
  - 改了程式後重玩 CLI,要重啟 runtime
  - 不要把含 token 的輸出或 `project/` 資料夾分享出去
- 實際玩一場:`from ui.cli import play; play()`;一趟 run:`from ui.cli import play_run; play_run(seed=1)`;帶遺物試玩:`play_run(seed=1, relics=["懷錶", "小紅珠"])`;走精英路線(第 3 層選 2)可拿到遺物
- 想試玩疾走:臨時組 Battle 與牌組
- GitHub token:Fine-grained,只授權此 repo,Contents = Read and write,90 天到期(約 2027-03 初)後重新產生
- Git 流程:功能分支 + PR(`feature/`、`fix/`、`docs/`、`refactor/` + 簡短英文)
- 固定 seed(除錯用):`play(seed=...)`、`play_run(seed=...)`;測試中常用 0
 
## 十一、本次對話交接
 
- 目前分支:`feature/relic-reward`(**尚未發 PR / merge**;4-2 的 `feature/relic-trigger` 已 merge 為 PR #10)
- 這次完成了:4-3 的程式部分。`data/relic_pools.json` 與 `load_relic_pools`(398 passed,已 push)、`content.py` 的 `RELIC_POOL_DATA` 與 `Run.grant_relic`(406 passed,已 push)、`play_run` 在 elite 勝利後呼叫 `grant_relic` 並印「獲得遺物」(先遺物、後卡牌)與 `tests/test_cli_relic_reward.py`(Claude 本機驗證 413 passed,**使用者還沒回報 Colab 結果、也還沒 commit**);4-3 設計問題 1~8 全部定案(見第六節)
- 卡住或不確定的地方:最後一步的 sed 兩處是否都改到、413 是否全過,待使用者確認;精英掉落對平衡的影響還沒模擬
- 下次對話想從哪裡開始:先完成上面「下一步」三項(確認並 commit 最後一步、試玩 + 模擬、PROGRESS.md 與 PR),4-3 merge 後再開新對話做 4-4
 
### 新對話交接訊息(4-3 merge 後,開新對話時整段貼給 Claude)
 
```
我們在做 HSR 行動條 × STS 牌組構築的文字版 Roguelike(純 Python、Colab + uv、功能分支 + PR 流程)。
請先讀取 Project 中的 PROGRESS.md(內含完整設計決策、介面、流程備忘),再用一兩句話確認目前階段與下一步。
 
目前進度:MVP 1~3 與 4-1 Boss、4-2 遺物與事件匯流排、4-3 遺物取得(精英掉落)已完成,413 個測試全過。
下一步:4-4 存檔/讀檔(Run 轉 JSON,節點之間存)。請先列出設計問題與取捨,等我決定後再開分支寫程式。
 
請遵守:
- 回答用繁體中文,程式碼註解繁體中文、變數函式名英文;commit message 用英文
- 程式碼區塊一律標註語言(python / json / bash)
- 一次只推進一個小步驟;改既有檔案用 sed(含 {} 的用 %%bash),整段新方法用 cat >> 追加,新檔案用 %%writefile;改完要提醒我用 grep / git diff 確認
- %%writefile 區塊第一行前加 `# `(我貼進 Colab 前會自行去除)
- 指令都在 Colab 儲存格執行;多行或含 {} 的指令用 %%bash
- commit 前把 test、status、commit、push 分成不同儲存格
- 我回報測試時只貼最後一行,git 輸出正常時不貼
- 設計有多種方案時列選項、取捨與建議,由我決定
- repo 可自行 clone 查看(注意 repo 內的 PROGRESS.md 可能比 Project 版本舊,以 Project 版本為準);devlog.md 由我在其他對話處理
- 功能完成時,PROGRESS.md 先給完整檔案,和程式碼進同一個 PR
```
