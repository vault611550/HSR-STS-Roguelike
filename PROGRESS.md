# PROGRESS.md
 
> 最後更新:2026-12-17
> 目前階段:MVP 3 已完成;下一步 MVP 4(存檔/讀檔、遺物、Boss、事件系統)
 
## 一、專案摘要
 
HSR 行動條 × STS 牌組構築的文字版 Roguelike。純 Python,核心與介面分離,目前以 Colab 開發,套件管理使用 uv。採用方案 A(單主角 + 時間軸)。可在 Colab 打一趟 run(`play_run()`:4 層地圖含戰鬥 / 休息 / 精英、血量跨場保留、勝利後 3 選 1 獎勵選牌、牌組成長)或單場戰鬥(`play()`):CLI 顯示行動順序、敵人意圖、狀態層數;卡牌帶時間成本(推條)、拉條、中毒、易傷、虛弱。卡牌、敵人、牌組、遭遇、獎勵池、地圖資料都在 `data/*.json`,載入時驗證。
 
## 二、MVP 進度
 
| 階段 | 目標 | 狀態 | 完成日期 |
|---|---|---|---|
| MVP 1 | 玩家 vs 2 隻不同速度敵人,timeline 決定順序,約 10 張卡 | ✅ 完成 | 2026-12-09 |
| MVP 2 | 時間延遲卡、拉條/推條、敵人意圖、狀態效果、JSON 資料化 | ✅ 完成 | 2026-12-15 |
| MVP 3 | 完整 run:地圖、獎勵選牌、牌組成長 | ✅ 完成 | 2026-12-17 |
| MVP 4 | 存檔/讀檔、遺物、Boss、事件系統 | ⬜ 未開始 | - |
| MVP 5 | 平衡性模擬(AI 自動對戰統計) | ⬜ 未開始 | - |
| MVP 6 | pygame 桌面 UI + PyInstaller 打包 | ⬜ 未開始 | - |
 
MVP 3 子項目:
 
| 子項目 | 狀態 |
|---|---|
| 3-1 Run 骨架(跨戰鬥血量與牌組)、遭遇資料、`play_run` 連續戰鬥 | ✅ |
| 3-2 獎勵選牌(3 選 1、可跳過、rewards.json) | ✅ |
| 3-3 地圖(戰鬥 / 休息 / 精英節點、二選一路線;Boss 留 MVP 4) | ✅ |
 
狀態圖示:⬜ 未開始 / 🔄 進行中 / ✅ 完成
 
## 三、目前檔案結構
 
```
project/
├── core/
│   ├── __init__.py      # 空檔
│   ├── card.py          # Card(frozen dataclass,from_dict)
│   ├── content.py       # 從 JSON 載入:CARD_DATA、CARDS、STARTER_DECK、REWARD_DATA、ENEMY_DATA、ENCOUNTER_DATA、MAP_DATA、make_starter_deck / make_enemy / make_encounter / make_slime / make_goblin / make_wolf
│   ├── loader.py        # JSON 載入與驗證:load_cards / load_decks / load_enemies / load_encounters / load_rewards / load_maps
│   ├── deck.py          # Deck(抽牌堆 / 手牌 / 棄牌堆,洗牌用傳入的 Random)
│   ├── enemy.py         # Enemy(Entity 子類別;moves 招式循環、intent、advance_move)
│   ├── entity.py        # Entity(take_damage、heal、is_alive、statuses 與 get/add/reduce_status)
│   ├── statuses.py      # 狀態規則:modify_damage、start_of_action、end_of_action
│   ├── battle.py        # Battle(step / run、preview_order、can_play、play_card、enemy_act、use_card)
│   ├── effects.py       # EFFECT_HANDLERS(damage、heal、status、delay、advance)、target 解析、上限
│   ├── policies.py      # greedy_policy(用 can_play 判斷)
│   ├── targeting.py     # needs_target
│   ├── run.py           # Run(純資料:hp / max_hp / speed / 卡名清單 / reward_offer / map_name / node_index;advance_node / rest;start_battle / finish_battle / offer_rewards / take_reward / skip_reward)
│   └── timeline.py      # Timeline(Fraction;add / remove / delay / advance / next_actor / peek_order)
├── data/
│   ├── cards.json       # 11 張卡牌
│   ├── decks.json       # starter 起始牌組(10 張)
│   ├── enemies.json     # slime / goblin / wolf(招式內嵌)
│   ├── encounters.json  # easy / wolf_goblin / trio
│   ├── rewards.json     # common 池(全部 11 張卡)
│   └── maps.json        # act1(4 層,第 3 層休息 / 精英二選一)
├── ui/
│   ├── __init__.py      # 空檔
│   └── cli.py           # play()、play_run()、_run_battle、_choose_reward、_choose_node、format_map、format_node、human policy、各種 format_*
├── tests/               # 45 個測試檔,共 306 個測試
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
 
# core/loader.py(錯誤一律 ValueError 並指出哪張卡、哪個欄位;未知欄位也報錯)
DATA_DIR                                             # 以模組位置計算,不依賴工作目錄
def validate_effect(effect, where) / validate_card(data, where)
def load_cards(path=None) -> dict                    # key 必須等於 name
def load_decks(cards, path=None) -> dict
def load_enemies(path=None) -> dict
def load_encounters(enemies, path=None) -> dict      # 敵人 id 需存在,同一遭遇不可重複同種
def load_rewards(cards, path=None) -> dict           # 池非空、卡名存在、池內不重複
 
def load_maps(encounters, path=None) -> dict         # 每層 1~2 節點;battle/elite 需有存在的遭遇;最後一層不可休息
 
# core/content.py
def make_starter_deck() -> list[Card]
def make_enemy(key) -> Enemy; make_encounter(name) -> list[Enemy]
# REWARD_DATA: {池名: [卡名]};MAP_DATA: {地圖名: [層[節點]]}
 
# core/run.py
PLAYER_MAX_HP = 80; PLAYER_SPEED = 100; REWARD_COUNT = 3; DEFAULT_MAP = "act1"; REST_HEAL_PERCENT = 30
@dataclass
class Run:
    max_hp; speed; deck: list[str]                   # 卡名清單
    post_battle_heal_percent: int = 0                # 戰後回血 %,整數捨去,不超過 max_hp
    hp: int; battles_won: int
    reward_offer: list[str]                          # 待處理的獎勵選項;空 = 沒有
    map_name: str = "act1"; node_index: int          # 地圖進度
    is_over / is_cleared: bool                       # property
    def current_choices(self) -> list[dict]          # 回傳複本
    def advance_node(self) -> None                   # 戰鬥節點由呼叫端呼叫;獎勵未處理不可前進
    def rest(self) -> int                            # 回血並前進,回傳實際回復量
    def make_player(self) -> Entity                  # 每場新建,血量取自 Run
    def make_deck(self, rng) -> Deck                 # 由卡名建立獨立 Card
    def start_battle(self, enemies, rng) -> Battle   # run 已結束 -> RuntimeError
    def finish_battle(self, battle) -> BattleResult  # 勝:血量帶回 + 回血;敗:hp=0
    def offer_rewards(self, rng, pool="common") -> list[str]   # 均勻隨機不重複 3 張;未處理不能重抽
    def take_reward(self, name) -> None              # 只接受剛提供的選項,加入牌組
    def skip_reward(self) -> None
 
# core/battle.py
HAND_SIZE = 5; DEFAULT_ENERGY = 3; MAX_ACTIONS = 1000; PREVIEW_MIN = 5; PREVIEW_LIMIT = 10
class Battle:
    def __init__(self, player, enemies, deck=None, max_energy=3, hand_size=5)
    result; energy; last_poison_loss
    def preview_order / step / run / start_player_turn / end_player_turn
    def can_play / play_card / enemy_act / use_card
 
# core/deck.py:Deck(cards, rng).draw / play / discard_hand
# policy 介面:policy(battle) -> (card, target) 或 None;core/policies.py:greedy_policy
# core/targeting.py:needs_target(card)
 
# ui/cli.py
def play(seed=None, input_fn=input, print_fn=print) -> BattleResult
def play_run(seed=None, map_name="act1", input_fn=input, print_fn=print, policy=None) -> Run
    # 照地圖走;二選一時用 input_fn 選路線;勝利(最後一層除外)後 3 選 1;policy 只管戰鬥出牌
def make_human_policy(input_fn=input, print_fn=print)
def format_unit / format_status / format_order / format_card / format_move / format_intents / format_enemy_action / format_poison / format_map / format_node
```
 
## 五、目前內容(數值速查)
 
- 起始牌組(10 張):打擊 2、小刀 1、連擊 1、重擊 1、包紮 1、回復 1、淬毒 1、破甲 1、震懾 1
- 獎勵池 common:全部 11 張(含猛攻、疾走)
- 猛攻:費 3、24 傷害;疾走:費 1、提前自己 30%
- 重擊:費 2、14 傷害 + 自己延後 30%;淬毒:中毒 4;破甲:易傷 2;震懾:虛弱 2
- 史萊姆:速度 60、血 30、撞擊 6
- 哥布林:速度 110、血 18、循環 匕首 4 → 威嚇(玩家虛弱 2)
- 狼:速度 90、血 24、循環 咬 5 → 咬 5 → 嚎叫(玩家延後 20%)
- 遭遇:easy(史萊姆、哥布林)、wolf_goblin(狼、哥布林)、trio(史萊姆、哥布林、狼)
- 地圖 act1:easy → wolf_goblin → [休息 / 精英 trio] → wolf_goblin;休息回 30%(24 血)
- 玩家:血 80、速度 100、能量 3、手牌 5;戰後回血預設 0%
- 試玩:`play_run(seed=1)` 通關,剩 42/80 血,牌組 12 張
 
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
 
## 七、待辦事項
 
### 下一步(最多 3 項)
- [ ] **開新對話**再開始 MVP 4,貼上第十一節的「新對話交接訊息」
- [ ] 討論 MVP 4 的拆分與順序(存檔/讀檔、遺物、Boss、事件系統)
- [ ] 第一個子項目開分支並列出設計問題
 
### 之後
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
| 數值平衡未調整 | 低 | 敵人偏弱,greedy_policy 兩條路線各 200 場全通關(走休息平均剩約 74 血、精英約 43);待更多敵人、難度設定或 MVP 5 模擬 |
| 獎勵池目前全卡均勻抽,可抽到已有的卡 | 低 | 卡牌擴充後加稀有度與加權 |
| greedy_policy 不懂狀態、時間成本,也不判斷血量已滿別出包紮 | 低 | MVP 5 前升級策略 |
| 連擊逐段捨去,在易傷 / 虛弱下總傷害偏低 | 低 | 已知取捨 |
| 預覽中同名敵人分不出誰是誰 | 低 | 遭遇已限制不可同名 |
| 排版 3 在敵人多時畫面可能過長 | 低 | 敵人變多後再評估 |
| Entity.speed 與 Timeline 內 speed 可能不同步 | 低 | 加速/減速時處理 |
| PyInstaller 打包時 data/ 資料檔需額外處理 | 低 | MVP 6 |
| Colab 改程式後重玩 CLI 會跑到舊版模組 | 低 | 重啟 runtime;pytest 在新子行程跑 |
| `%%writefile` 貼片段會整份覆蓋、清空原檔 | 低 | 改檔給完整檔案;追加用 `-a` 且只執行一次;commit 前先確認測試全綠 |
| Colab session 斷線 / runtime 重置 | 低 | 每個小步驟完成即 commit / push;重置後走啟動流程並 `git switch` 回功能分支 |
 
## 九、測試狀態
 
- 45 個測試檔 / 306 個測試全過(執行:`uv run pytest`)
- 已覆蓋:Timeline、Entity、effects、狀態規則、Deck、Battle、Enemy、狼、哥布林威嚇、policies、content、targeting、CLI(含 play_run、獎勵選牌)、loader(各種壞資料,含 rewards)、遭遇、地圖(載入驗證、進度、休息、CLI 選路)、Run(血量跨場、回血、輸了結束、狀態不殘留、獎勵流程)
- 尚未覆蓋:存檔、遺物、Boss、事件(尚未實作)
 
## 十、環境與流程備忘
 
- Repo:https://github.com/vault611550/HSR-STS-Roguelike
- Colab 啟動步驟(token 存於 Colab Secrets 的 `GITHUB_TOKEN`,Notebook access 需開啟):
  1. Python 儲存格:取得 token,組網址 `https://{user}:{token}@github.com/{user}/HSR-STS-Roguelike.git`,clone 為 `project`
  2. `%cd project`
  3. `!git config user.name ...` 與 `!git config user.email ...`(每個新 session 都要)
  4. `!pip install -q uv`
  5. `!uv sync`
  6. `!uv run pytest`
  - 接續未完成的功能要先 `!git switch 分支名`(clone 後通常在 main;已 merge 並刪除的分支不存在)
- **commit 前流程(每次都要把 test、status、commit、push 分成不同儲存格,各自確認後再往下)**:
  1. `!uv run pytest`:確認全綠
  2. `!git status`:確認只有預期的檔案
  3. `!git add -A` + `!git commit -m "..."`
  4. `!git push`
- 回報慣例:測試只貼最後一行(例如 `272 passed`),git 輸出正常時不貼,有異常再貼
- 程式碼區塊慣例:`%%writefile` 區塊第一行前加 `# `(讓對話中顯示 Python 顏色),貼進 Colab 執行前要自行去除
- 新增測試用卡牌:先放進起始牌組並移除重複 / 已驗證的卡(保持 10 張),方便觀察連動
- PROGRESS.md 目前由使用者直接在 main 更新(已知與「main 不直接 commit」有出入,push 被拒再改走 docs/ 分支)
- **新對話規則**:每個 MVP 開始前、或重要進度開始前(例如 MVP 內的大功能),使用者會開啟新對話。Claude 要在適當時機(功能 merge 後、準備進入下一個 MVP / 重要進度前)主動提醒,並提供「新對話交接訊息」(見第十一節格式)。devlog.md 由使用者在其他對話處理,本對話不處理
- Colab 注意事項:
  - `!` 只作用於單行,多行 heredoc 要用 `%%bash`;建立檔案用 `%%writefile 路徑`(追加用 `-a`,只執行一次)
  - `%%writefile` 是整份覆蓋,改檔要貼完整檔案(小改動可用 `sed -i`)
  - git 的進度訊息寫到 stderr,Colab 會顯示成紅字,不代表錯誤
  - 改了程式後重玩 CLI,要重啟 runtime(執行階段 → 重新啟動工作階段)
  - 不要把含 token 的輸出或 `project/` 資料夾分享出去
- 實際玩一場:`from ui.cli import play; play()`;一趟 run:`from ui.cli import play_run; play_run(seed=1)`(固定 seed 可重現)
- 想試玩狼或疾走:臨時組 Battle 與牌組
- GitHub token:Fine-grained,只授權此 repo,Contents = Read and write,90 天到期(約 2027-03 初)後重新產生
- Git 流程:功能分支 + PR(`feature/`、`fix/`、`docs/`、`refactor/` + 簡短英文);commit 前綴 `feat:` / `fix:` / `test:` / `docs:` / `refactor:` / `chore:`
- 固定 seed(除錯用):`play(seed=...)`、`play_run(seed=...)`;測試中常用 0
 
## 十一、本次對話交接(每次收尾時填寫)
 
- 目前分支:`feature/map`(已 push;**發 PR 並 merge 後**回到 main)
- 這次完成了:3-3 地圖(maps.json、load_maps、Run 進度與 rest、CLI 選路);測試 272 → 306,全過;試玩通關。MVP 3 完成
- 卡住或不確定的地方:無
- 下次對話想從哪裡開始:**開新對話**,規劃 MVP 4
 
### 新對話交接訊息(開新對話時整段貼給 Claude)
 
```
我們在做 HSR 行動條 × STS 牌組構築的文字版 Roguelike(純 Python、Colab + uv、功能分支 + PR 流程)。
請先讀取 Project 中的 PROGRESS.md(內含完整設計決策、介面、流程備忘),再用一兩句話確認目前階段與下一步。
 
目前進度:MVP 1~3 已完成,306 個測試全過。
下一步:MVP 4(存檔/讀檔、遺物、Boss、事件系統)。請先提出子項目拆分、順序與取捨,等我決定後再開分支寫程式。
 
請遵守:
- 回答用繁體中文,程式碼註解繁體中文、變數函式名英文
- 一次只推進一個小步驟,給完整檔案(%%writefile 會整份覆蓋;追加用 -a 且只執行一次)
- %%writefile 區塊第一行前加 `# `(我貼進 Colab 前會自行去除)
- commit 前把 test、status、commit、push 分成不同儲存格
- 我回報測試時只貼最後一行(如 `306 passed`),git 輸出正常時不貼
- 設計有多種方案時列選項、取捨與建議,由我決定
- devlog.md 由我在其他對話處理,這個對話不用管
- PROGRESS.md 我會直接在 main 更新
```
 
