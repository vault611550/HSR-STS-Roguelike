# PROGRESS.md

> 最後更新:2026-12-14
> 目前階段:MVP 2 接近完成(拉條、敵人意圖、狀態效果皆完成);剩 JSON 資料化

## 一、專案摘要

HSR 行動條 × STS 牌組構築的文字版 Roguelike。純 Python,核心與介面分離,目前以 Colab 開發,套件管理使用 uv。採用方案 A(單主角 + 時間軸)。可在 Colab 實際玩一場(玩家 vs 史萊姆 + 哥布林):CLI 顯示行動順序、敵人意圖、狀態層數;卡牌帶時間成本(推條)、拉條、中毒、易傷、虛弱。

## 二、MVP 進度

| 階段 | 目標 | 狀態 | 完成日期 |
|---|---|---|---|
| MVP 1 | 玩家 vs 2 隻不同速度敵人,timeline 決定順序,約 10 張卡 | ✅ 完成(已 merge) | 2026-12-09 |
| MVP 2 | 時間延遲卡、拉條/推條、敵人意圖、狀態效果、JSON 資料化 | 🔄 進行中(剩 JSON 化) | - |
| MVP 3 | 完整 run:地圖、獎勵選牌、牌組成長 | ⬜ 未開始 | - |
| MVP 4 | 存檔/讀檔、遺物、Boss、事件系統 | ⬜ 未開始 | - |
| MVP 5 | 平衡性模擬(AI 自動對戰統計) | ⬜ 未開始 | - |
| MVP 6 | pygame 桌面 UI + PyInstaller 打包 | ⬜ 未開始 | - |

MVP 2 子項目:

| 子項目 | 狀態 |
|---|---|
| Timeline 預覽行動順序(peek_order / preview_order / CLI 顯示) | ✅ |
| 浮點處理(改用 Fraction) | ✅ |
| 卡牌時間成本:delay(推條)效果,重擊 +30% | ✅ |
| 拉條(advance)、每回合最多一次拉條、疾走 | ✅ |
| 敵人意圖(招式循環)、狼、CLI 顯示意圖 | ✅ |
| 狀態效果(中毒、易傷、虛弱)、淬毒 / 破甲 / 震懾、哥布林威嚇 | ✅ |
| 卡牌與敵人資料改為 JSON | ⬜ 下一步 |

狀態圖示:⬜ 未開始 / 🔄 進行中 / ✅ 完成

## 三、目前檔案結構

```
project/
├── core/
│   ├── __init__.py      # 空檔
│   ├── card.py          # Card(frozen dataclass,from_dict)
│   ├── content.py       # 10 種卡牌資料、起始牌組(10 張)、make_slime / make_goblin / make_wolf
│   ├── deck.py          # Deck(抽牌堆 / 手牌 / 棄牌堆,洗牌用傳入的 Random)
│   ├── enemy.py         # Enemy(Entity 子類別;moves 招式循環、intent、advance_move)
│   ├── entity.py        # Entity(take_damage、heal、is_alive、statuses 與 get/add/reduce_status)
│   ├── statuses.py      # 狀態規則:modify_damage、start_of_action、end_of_action
│   ├── battle.py        # Battle(step / run、preview_order、can_play、play_card、enemy_act、use_card)
│   ├── effects.py       # EFFECT_HANDLERS(damage、heal、status、delay、advance)、target 解析、上限
│   ├── policies.py      # greedy_policy(用 can_play 判斷)
│   ├── targeting.py     # needs_target
│   └── timeline.py      # Timeline(Fraction;add / remove / delay / advance / next_actor / peek_order)
├── data/                # 空資料夾(Git 尚未追蹤,放入第一個 JSON 後才會進版控)
├── ui/
│   ├── __init__.py      # 空檔
│   └── cli.py           # 文字戰鬥(行動順序、意圖、狀態、結束回合確認)
├── tests/               # 34 個測試檔,共 179 個測試
│   ├── 時間軸:test_timeline(5) test_timeline_peek(7) test_timeline_delay(5) test_timeline_advance(3)
│   ├── 單位與效果:test_entity(4) test_heal(6) test_effects(4) test_delay_effect(6) test_advance_effect(5)
│   │              test_status(8) test_status_effect(8) test_weak(8)
│   ├── 戰鬥:test_battle(6) test_battle_cards(8) test_battle_run(5) test_battle_preview(6)
│   │          test_battle_advance_rule(5) test_battle_status(6)
│   ├── 敵人與內容:test_enemy(5) test_enemy_intent(5) test_wolf(4) test_goblin_intimidate(6)
│   │              test_content(5) test_content_delay(3) test_content_advance(3) test_content_status(5)
│   └── 其他:test_deck(7) test_policies(3) test_targeting(4)
│           test_cli(12) test_cli_order(2) test_cli_advance(1) test_cli_intent(6) test_cli_status(3)
├── pyproject.toml       # uv 管理,pytest 為 dev 依賴,含 pytest 設定
├── uv.lock              # 需 commit
├── .gitignore
├── README.md            # 未建立
└── PROGRESS.md
```

## 四、已實作的關鍵介面

```python
# core/timeline.py(內部 speed / remaining / now 皆為 Fraction)
BASE_DISTANCE = 10000; MAX_DELAY_PERCENT = 100; MAX_ADVANCE_PERCENT = 100   # Timeline 層絕對上限
class Timeline:
    now: Fraction
    def add(self, entity, speed) -> None: ...        # speed<=0 或重複 -> ValueError;float 以 Fraction(str(x)) 轉換
    def remove(self, entity) -> None: ...
    def delay(self, entity, percent) -> None: ...    # 推條:remaining += 完整距離 × percent%;0<percent<=100
    def advance(self, entity, percent) -> None: ...  # 拉條:remaining -= 完整距離 × percent%,下限夾在 0;0<percent<=100
    def next_actor(self): ...                        # 空軸 -> IndexError;平手依加入順序
    def peek_order(self, n) -> list: ...             # [(預計時間, 單位)],在副本上模擬;與 next_actor 共用 _advance

# core/entity.py
@dataclass
class Entity:
    name: str; max_hp: int; speed: float
    hp: int                                          # init=False
    statuses: dict[str, int]                         # init=False;狀態名 -> 層數,歸零即移除
    is_alive: bool                                   # property
    def take_damage(self, amount) -> int             # 回傳實際損失量
    def heal(self, amount) -> int                    # 回傳實際回復量;死者 -> ValueError
    def get_status(self, name) -> int
    def add_status(self, name, amount) -> None       # 層數相加;amount<=0 -> ValueError
    def reduce_status(self, name, amount=1) -> None  # 歸零移除;沒有該狀態則不動作

# core/enemy.py
@dataclass
class Enemy(Entity):
    attack: Card | None = None                       # 單招簡便寫法;沒給 moves 時等同單招循環
    moves: list[Card]                                # 招式清單,依序循環
    intent: Card | None                              # property:下一招
    def advance_move(self) -> None                   # 行動成功後才前進

# core/statuses.py
POISON = "poison"; VULNERABLE = "vulnerable"; WEAK = "weak"; KNOWN_STATUSES
def modify_damage(amount, source, target) -> int     # 先算攻擊者虛弱(x3//4),再算目標易傷(x3//2),各自捨去
def start_of_action(unit) -> int                     # 中毒:扣「層數」點血、層數-1;直接扣血不經 modify_damage
def end_of_action(unit) -> None                      # 易傷、虛弱層數各 -1

# core/card.py
@dataclass(frozen=True)
class Card:
    name: str; cost: int; effects: list[dict]
    @classmethod
    def from_dict(cls, data) -> "Card"

# core/effects.py
SELF_DELAY_MAX = 100; OTHER_DELAY_MAX = 50; SELF_ADVANCE_MAX = 50
EFFECT_HANDLERS: dict    # damage / heal / status / delay / advance;簽名 (effect, source, target, battle)
# status 效果:{"type": "status", "name": "poison|vulnerable|weak", "value": N}
# 效果可帶選填 "target": "self"(作用在出牌者),由 apply_effect 統一解析
# advance 只能作用在自己(target: self),否則 ValueError
def apply_effect(effect, source, target, battle=None) -> None
def apply_card_effects(card, source, target, battle=None) -> None   # delay / advance 需要 battle

# core/deck.py
class Deck:
    draw_pile, hand, discard_pile: list
    def __init__(self, cards, rng: random.Random)
    def draw(self, n) -> list; def play(self, card) -> None; def discard_hand(self) -> None

# core/battle.py
HAND_SIZE = 5; DEFAULT_ENERGY = 3; MAX_ACTIONS = 1000; PREVIEW_MIN = 5; PREVIEW_LIMIT = 10
class BattleResult(Enum): ONGOING / WON / LOST
class Battle:
    def __init__(self, player, enemies, deck=None, max_energy=3, hand_size=5)
    result: BattleResult                             # property,即時計算
    energy: int
    last_poison_loss: int                            # 最近一次 step 開始時行動者的中毒損失(給 UI)
    def next_actor(self)
    def preview_order(self, min_count=5, limit=10) -> list   # 到下次玩家行動為止(含),至少 min_count、最多 limit
    def step(self, policy)                           # 行動開始結算中毒 -> 行動 -> 行動結束結算易傷/虛弱;死於中毒者不行動
    def run(self, policy, max_actions=1000) -> BattleResult
    def start_player_turn(self) -> list              # 能量回滿、拉條額度重設、抽牌
    def end_player_turn(self) -> None
    def can_play(self, card) -> bool                 # 在手牌、能量夠、沒違反每回合一次拉條;CLI 與策略共用
    def play_card(self, card, target) -> None        # 玩家用:先全部檢查再改狀態
    def enemy_act(self, enemy) -> None               # 用 enemy.intent,成功後才 advance_move
    def use_card(self, card, source, target) -> None # 底層:執行效果並處理死亡

# policy 介面:policy(battle) -> (card, target) 或 None(結束回合)
# core/policies.py:greedy_policy(battle)
# core/targeting.py:needs_target(card)
# core/content.py:CARD_DATA、CARDS、STARTER_DECK、make_starter_deck()、make_slime() / make_goblin() / make_wolf()

# ui/cli.py
def play(seed=None, input_fn=input, print_fn=print) -> BattleResult
def make_human_policy(input_fn=input, print_fn=print)
def format_unit / format_status / format_order / format_card / format_move
def format_intents / format_enemy_action / format_poison
```

## 五、目前內容(數值速查)

- 起始牌組(10 張):打擊 2、小刀 1、連擊 1、重擊 1、包紮 1、回復 1、淬毒 1、破甲 1、震懾 1
- 不在起始牌組:猛攻(費 3、24 傷害)、疾走(費 1、提前自己 30%)
- 重擊:費 2、14 傷害 + 自己延後 30%;淬毒:中毒 4;破甲:易傷 2;震懾:虛弱 2
- 史萊姆:速度 60、血 30、撞擊 6
- 哥布林:速度 110、血 18、循環 匕首 4 → 威嚇(玩家虛弱 2)
- 狼:速度 90、血 24、循環 咬 5 → 咬 5 → 嚎叫(玩家延後 20%);目前只用測試與臨時試玩,`play()` 的組合仍是史萊姆 + 哥布林
- 玩家:血 80、速度 100、能量 3、手牌 5

## 六、已定案的設計決策

| 日期 | 決策 | 理由 |
|---|---|---|
| 2026-12-07 | 採用方案 A:單主角 + 時間軸 | 實作最簡單,機制最有特色 |
| 2026-12-07 | 行動距離 = 10000 / speed | 與 HSR 一致 |
| 2026-12-07 | 隨機一律用 random.Random(seed) | 可重現,利於測試與模擬 |
| 2026-12-07 | core/ 內不得出現 print / input | 核心與介面分離 |
| 2026-12-07 | 套件管理用 uv;pytest 設定寫在 pyproject.toml | 依賴鎖定、設定集中 |
| 2026-12-07 | Timeline 用「剩餘行動值 + 線性 min()」,不用 heapq | 拉條/推條需原地修改值;單位數 <10 |
| 2026-12-07 | 平手規則 = 加入順序;Timeline 以 `is` 比較單位;Timeline 不依賴 Entity | 可重現、同名敵人可區分、可獨立測試 |
| 2026-12-08 | Card 只是資料(frozen),執行邏輯在 effects.py;效果以 EFFECT_HANDLERS 登記 | 資料驅動;新增效果 = 寫函式 + 登記一行 |
| 2026-12-08 | effects 簽名保留 source;take_damage / heal 回傳實際變化量 | 日後力量加成、MVP 5 統計 |
| 2026-12-09 | 功能分支 + PR 流程,main 不直接 commit | 保持 main 可執行、測試全過 |
| 2026-12-09 | 抽牌規則第一版 = 按行動抽(A):每次輪到玩家抽 5 張、能量回滿 | 最像 STS;加入拉條後手感正常,是否改按時間抽(B)仍待後續評估 |
| 2026-12-09 | 能量存在 Battle;玩家 `play_card` 與底層 `use_card` 分開;所有檢查在改狀態前完成 | 職責分離,失敗不扣能量 |
| 2026-12-09 | Battle.result 用 property 即時計算 | 避免狀態不同步 |
| 2026-12-09 | 敵人 = `Enemy(Entity)` 子類別,招式是 Card | 招式也是資料 |
| 2026-12-09 | 戰鬥迴圈 `step(policy)` + `run(policy)`;`run` 有 max_actions | 測試、CLI、模擬共用;防無限戰鬥第一道防線 |
| 2026-12-09 | 效果可帶 `"target": "self"`;敵人工廠函式、卡牌用 dict 常數 | 解析一份;Enemy 可變不可共用 |
| 2026-12-09 | CLI 的 input / print 可注入;結束回合有可出牌時需 y 確認(UI 層) | 可假輸入測試;避免手滑 |
| 2026-12-10 | peek_order 在副本上模擬,與 next_actor 共用 `_advance` | 預覽與實際永遠一致 |
| 2026-12-10 | 預覽規則:到下一次玩家行動為止(含),至少 5、最多 10;CLI 只顯示名字 | 資訊精簡;敵人多時再調 LIMIT |
| 2026-12-10 | Timeline 全面用 Fraction,float 以 `Fraction(str(x))` 轉換 | 平手判斷精確 |
| 2026-12-10 | 推條 = remaining 增加、拉條 = 減少,百分比以目標「完整行動距離」為基準 | 與 HSR 一致,數值好預測 |
| 2026-12-10 | delay 分兩層:Timeline 守 0<p≤100;自己 ≤100%、別人 ≤50% 在 effects.py | Timeline 不認識 Entity |
| 2026-12-10 | 時間成本 = 帶 `target: self` 的 delay 效果;handler 簽名加 battle 參數 | Card 結構不變 |
| 2026-12-10 | 重擊:14 傷害 + 自己延後 30% | 第一張帶時間成本的牌 |
| 2026-12-11 | 拉條單次上限:自己 50%(之後可評估放寬 100%);advance 只能作用在自己;remaining 夾在 0 | 拉條比推條危險;避免時間倒退 |
| 2026-12-11 | 連續行動防護先做「玩家每回合最多一次拉條」(`_advance_used` 旗標) | 目前只有玩家能拉條;連續行動上限留待敵人有拉條時做 |
| 2026-12-11 | `Battle.can_play` 集中「手牌/能量/拉條限制」規則,CLI 與 greedy_policy 共用 | 規則只有一份 |
| 2026-12-11 | 疾走(費 1、提前 30%)進 CARDS 但不進起始牌組 | 不影響既有勝利測試 |
| 2026-12-12 | 意圖:`Enemy.moves` 循環 + `intent`;`enemy_act` 成功後才 `advance_move`;只給 attack 時等同單招循環 | 預告與實際一致;日後隨機選招(C)再擴充 |
| 2026-12-12 | CLI 排版 3:戰場資訊(狀態 / 順序 / 意圖)與能量手牌之間空一行;意圖只預告每隻敵人下一次行動 | 使用者偏好;敵人變多後再評估是否過長 |
| 2026-12-12 | 新增狼(咬、咬、嚎叫:延後玩家 20%) | 驗證敵人對玩家用時間操作 |
| 2026-12-13 | 狀態存 `Entity.statuses: dict[str,int]`(層數相加);持續以「持有者行動次數」計 | 簡單;之後必要再改成狀態物件 |
| 2026-12-13 | 中毒:行動開始扣「層數」點、層數-1,直接扣血不受易傷/虛弱影響;中毒致死者不行動 | 與 STS 一致 |
| 2026-12-13 | 易傷 x1.5(受到)、虛弱 x0.75(造成),行動結束層數 -1;先算攻擊者虛弱再算目標易傷,各自無條件捨去 | 規則清楚;連擊逐段捨去的偏低是已知取捨 |
| 2026-12-13 | 狀態修正放 `modify_damage`(statuses.py),damage handler 呼叫它 | 狀態規則集中 |
| 2026-12-13 | 新增測試用卡牌時,先放進起始牌組並移除重複/已驗證的舊卡(保持 10 張),方便觀察連動 | 使用者偏好 |
| 2026-12-13 | 玩家被施加狀態的測試改放在哥布林(威嚇),不另開敵人 | 方便在 play() 直接試玩 |

## 七、待辦事項

### 下一步(最多 3 項)
- [ ] 發 PR 並 merge `feature/status-effects`(若尚未做),同步 main
- [ ] JSON 資料化(建議分支 `feature/json-data`):開始前先問三件事 ——(1) JSON 檔怎麼切(cards.json / enemies.json 或每張一檔)、(2) 載入時驗證範圍(效果類型、數值範圍、狀態名、target 值)、(3) 敵人招式在 JSON 內嵌或引用卡牌名稱
- [ ] JSON 化完成後,MVP 2 結束,準備 MVP 3

### 之後
- [ ] 玩家中毒 / 被施狀態的 CLI 訊息(等有敵人對玩家施毒時做)
- [ ] 同名敵人在預覽中的編號顯示(史萊姆A / B)
- [ ] 連續行動上限(等敵人也有拉條效果時)
- [ ] 隨機選招的意圖(選項 C)

### 暫緩(想做但不屬於目前 MVP)
- [ ] 小隊制(方案 B / C)
- [ ] 格擋(block)、力量加成
- [ ] 消耗(exhaust)、保留(retain)等卡牌關鍵字
- [ ] 狀態改為物件(狀態存放選項 B)、拉條上限放寬到 100%

## 八、已知問題 / 風險

| 問題 | 嚴重度 | 備註 |
|---|---|---|
| 敵人也有拉條時可能無限回合 | 中 | 目前只有玩家能拉條且每回合一次;run() 的 max_actions 為兜底 |
| 數值平衡未調整 | 低 | 敵人偏弱,重擊延後、疾走、狀態牌的取捨無法評估;待更多敵人或 MVP 5 模擬 |
| greedy_policy 不懂狀態、時間成本,也不判斷血量已滿別出包紮 | 低 | MVP 5 前升級策略 |
| 連擊逐段捨去,在易傷 / 虛弱下總傷害偏低 | 低 | 已知取捨 |
| 一張卡多效果時,中途出錯會留下前面的效果 | 低 | 只會因卡牌資料寫錯;JSON 化時在載入階段驗證 |
| 預覽中同名敵人分不出誰是誰 | 低 | 目前內容沒有同名敵人 |
| 排版 3 在敵人多時畫面可能過長 | 低 | 敵人變多後再評估 |
| Entity.speed 與 Timeline 內 speed 可能不同步 | 低 | 加速/減速時處理 |
| Colab 改程式後重玩 CLI 會跑到舊版模組 | 低 | 重啟 runtime;pytest 在新子行程跑,不受影響 |
| `%%writefile` 貼片段會整份覆蓋、清空原檔 | 低 | 曾導致 battle.py 殘缺;改檔給完整檔案,commit 前先確認測試全綠 |
| Colab session 斷線 / 閒置 runtime 重置 | 低 | 每個小步驟完成即 commit / push;重置後走啟動流程並 `git switch` 回功能分支 |

## 九、測試狀態

- 34 個測試檔 / 179 個測試全過(執行:`uv run pytest`)
- 已覆蓋:Timeline(peek、delay、advance、Fraction 精確平手)、Entity(heal、狀態)、effects(target: self、delay / advance 上限、status)、狀態規則(中毒、易傷、虛弱)、Deck、Battle(行動順序、勝負、能量手牌、step / run、preview_order、每回合一次拉條、狀態結算)、Enemy(意圖循環)、狼、哥布林威嚇、policies、content(20 個 seed 勝利測試)、targeting、CLI(假輸入走完整戰鬥、順序 / 意圖 / 狀態顯示)
- 尚未覆蓋:JSON 載入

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
- 回報慣例:測試只貼最後一行(例如 `179 passed`),git 輸出正常時不貼,有異常再貼
- 程式碼區塊慣例:`%%writefile` 區塊第一行前加 `# `(讓對話中顯示 Python 顏色),貼進 Colab 執行前要自行去除
- 新增測試用卡牌:先放進起始牌組並移除重複 / 已驗證的卡(保持 10 張),方便觀察連動
- Colab 注意事項:
  - `!` 只作用於單行,多行 heredoc 要用 `%%bash`;建立檔案用 `%%writefile 路徑`(追加用 `-a`,只執行一次)
  - `%%writefile` 是整份覆蓋,改檔要貼完整檔案(小改動可用 `sed -i`)
  - git 的進度訊息寫到 stderr,Colab 會顯示成紅字,不代表錯誤
  - 改了程式後重玩 CLI,要重啟 runtime(執行階段 → 重新啟動工作階段)
  - 不要把含 token 的輸出或 `project/` 資料夾分享出去
- 實際玩一場:`from ui.cli import play; play()`(`play(seed=1)` 可重現同一副洗牌)
- 想試玩狼或疾走:臨時組 Battle 與牌組(`play()` 固定為史萊姆 + 哥布林、起始牌組)
- GitHub token:Fine-grained,只授權此 repo,Contents = Read and write,90 天到期(約 2027-03 初)後重新產生
- Git 流程:功能分支 + PR(`feature/`、`fix/`、`docs/`、`refactor/` + 簡短英文);commit 前綴 `feat:` / `fix:` / `test:` / `docs:` / `refactor:` / `chore:`
- 固定 seed(除錯用):CLI 的 `play(seed=...)`;測試中常用 0

## 十一、本次對話交接(每次收尾時填寫)

- 目前分支:`feature/status-effects`(程式碼已 push,179 測試全過;PROGRESS.md 更新後 push 到同一分支)。**PR 尚未確認發出 / merge**。MVP 1、拉條、敵人意圖都已 merge 到 main。
- 這次完成了:拉條(Timeline.advance、advance 效果、每回合一次、can_play、疾走);敵人意圖(moves 循環、intent、CLI 顯示、排版 3)與狼;狀態效果(中毒、易傷、虛弱、status 效果、淬毒 / 破甲 / 震懾、哥布林威嚇、CLI 狀態顯示);測試從 103 增至 179,全過
- 卡住或不確定的地方:無
- 下次對話想從哪裡開始:先完成 PR merge 並同步 main;再開 `feature/json-data`,先回答 JSON 化的三個設計問題(檔案切法、驗證範圍、敵人招式引用方式)
