
# PROGRESS.md

> 最後更新:2026-12-10
> 目前階段:MVP 2 進行中(已完成預覽行動順序、推條 delay、重擊時間成本;下一步拉條與連續行動上限)

## 一、專案摘要

HSR 行動條 × STS 牌組構築的文字版 Roguelike。純 Python,核心與介面分離,目前以 Colab 開發,套件管理使用 uv。目前採用方案 A(單主角 + 時間軸)。可在 Colab 實際玩一場(玩家 vs 史萊姆 + 哥布林),CLI 會顯示接下來的行動順序,重擊帶有「自己延後 30%」的時間成本。

## 二、MVP 進度

| 階段 | 目標 | 狀態 | 完成日期 |
|---|---|---|---|
| MVP 1 | 玩家 vs 2 隻不同速度敵人,timeline 決定順序,約 10 張卡 | ✅ 完成(已 merge) | 2026-12-09 |
| MVP 2 | 時間延遲卡、拉條/推條、敵人意圖、狀態效果、JSON 資料化 | 🔄 進行中 | - |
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
| 拉條(advance)與連續行動上限 | ⬜ 下一步 |
| 敵人意圖 | ⬜ |
| 狀態效果(易傷、虛弱、中毒) | ⬜ |
| 卡牌與敵人資料改為 JSON | ⬜ |

狀態圖示:⬜ 未開始 / 🔄 進行中 / ✅ 完成

## 三、目前檔案結構

```
project/
├── core/
│   ├── __init__.py      # 已完成(空檔)
│   ├── card.py          # 已完成:Card(frozen dataclass,from_dict)
│   ├── content.py       # 已完成:7 種卡牌資料(重擊帶 delay)、起始牌組(10 張)、make_slime / make_goblin
│   ├── deck.py          # 已完成:Deck(抽牌堆 / 手牌 / 棄牌堆,洗牌用傳入的 Random)
│   ├── enemy.py         # 已完成:Enemy(Entity 子類別,多 attack 欄位)
│   ├── entity.py        # 已完成:Entity(take_damage、heal、is_alive)
│   ├── battle.py        # 已完成:Battle(step / run、preview_order、玩家回合、play_card、enemy_act、use_card)
│   ├── effects.py       # 已完成:EFFECT_HANDLERS(damage、heal、delay)、target 解析、delay 上限
│   ├── policies.py      # 已完成:greedy_policy
│   ├── targeting.py     # 已完成:needs_target
│   └── timeline.py      # 已完成:Timeline(Fraction 運算;add / remove / delay / next_actor / peek_order)
├── data/                # 空資料夾(Git 尚未追蹤,放入第一個 JSON 後才會進版控)
├── ui/
│   ├── __init__.py      # 已完成(空檔)
│   └── cli.py           # 已完成:文字戰鬥(顯示行動順序、延後百分比、結束回合確認)
├── tests/               # 19 個測試檔,共 103 個測試
│   ├── test_timeline.py(5)        test_timeline_peek.py(7)    test_timeline_delay.py(5)
│   ├── test_entity.py(4)          test_heal.py(6)             test_effects.py(4)
│   ├── test_delay_effect.py(6)    test_deck.py(7)             test_battle.py(6)
│   ├── test_battle_cards.py(8)    test_battle_run.py(5)       test_battle_preview.py(6)
│   ├── test_enemy.py(5)           test_policies.py(3)         test_content.py(5)
│   ├── test_content_delay.py(3)   test_targeting.py(4)        test_cli.py(12)
│   └── test_cli_order.py(2)
├── pyproject.toml       # 已完成(uv 管理,pytest 為 dev 依賴,含 pytest 設定)
├── uv.lock              # 已完成(需 commit)
├── .gitignore           # 已完成
├── README.md            # 未建立
└── PROGRESS.md
```

## 四、已實作的關鍵介面

```python
# core/timeline.py(內部 speed / remaining / now 皆為 Fraction)
BASE_DISTANCE = 10000
MAX_DELAY_PERCENT = 100                               # Timeline 層絕對上限
class Timeline:
    now: Fraction
    def add(self, entity, speed) -> None: ...         # speed<=0 或重複 -> ValueError;float 以 Fraction(str(x)) 轉換
    def remove(self, entity) -> None: ...             # 不在軸上 -> ValueError
    def delay(self, entity, percent) -> None: ...     # 推條:remaining += 完整距離 × percent%;0<percent<=100,否則 ValueError
    def next_actor(self): ...                         # 空軸 -> IndexError;平手依加入順序
    def peek_order(self, n) -> list: ...              # [(預計時間, 單位)],在副本上模擬,不改狀態;與 next_actor 共用 _advance

# core/entity.py
@dataclass
class Entity:
    name: str; max_hp: int; speed: float
    hp: int                                      # init=False
    is_alive: bool                               # property
    def take_damage(self, amount: int) -> int:   # 回傳實際損失量
    def heal(self, amount: int) -> int:          # 回傳實際回復量;不超過 max_hp;死者 -> ValueError

# core/enemy.py
@dataclass
class Enemy(Entity):
    attack: Card | None = None

# core/card.py
@dataclass(frozen=True)
class Card:
    name: str; cost: int; effects: list[dict]
    @classmethod
    def from_dict(cls, data: dict) -> "Card": ...

# core/effects.py
SELF_DELAY_MAX = 100; OTHER_DELAY_MAX = 50       # delay 效果上限(%),依對象分開
EFFECT_HANDLERS: dict                            # "damage"、"heal"、"delay";handler 簽名 (effect, source, target, battle)
# 效果可帶選填 "target": "self"(作用在出牌者),由 apply_effect 統一解析
def apply_effect(effect, source, target, battle=None) -> None: ...
def apply_card_effects(card, source, target, battle=None) -> None: ...   # delay 需要 battle,否則 ValueError

# core/deck.py
class Deck:
    draw_pile, hand, discard_pile: list
    def __init__(self, cards, rng: random.Random)
    def draw(self, n) -> list         # 抽牌堆空則洗回棄牌堆;兩堆皆空則抽到哪算哪
    def play(self, card) -> None      # 手牌 -> 棄牌堆(以 is 比對)
    def discard_hand(self) -> None

# core/battle.py
HAND_SIZE = 5; DEFAULT_ENERGY = 3; MAX_ACTIONS = 1000
PREVIEW_MIN = 5; PREVIEW_LIMIT = 10
class BattleResult(Enum): ONGOING / WON / LOST
class Battle:
    def __init__(self, player, enemies, deck=None, max_energy=3, hand_size=5)
    result: BattleResult                                  # property,即時計算
    energy: int
    def next_actor(self): ...
    def preview_order(self, min_count=5, limit=10) -> list   # [(時間, 單位)];到下次玩家行動為止(含),至少 min_count、最多 limit;戰鬥結束回傳 []
    def step(self, policy): ...                           # 執行一個行動者的完整回合,回傳該行動者
    def run(self, policy, max_actions=1000) -> BattleResult   # 超過上限 -> RuntimeError
    def start_player_turn(self) -> list                   # 能量回滿、抽 5 張
    def end_player_turn(self) -> None                     # 棄手牌、能量歸零
    def play_card(self, card, target) -> None             # 玩家用:檢查手牌/目標/能量後才改狀態
    def enemy_act(self, enemy) -> None                    # 敵人用固定 attack 打玩家
    def use_card(self, card, source, target) -> None      # 底層:執行效果(傳入 self 給效果)並處理死亡

# policy 介面(玩家與自動策略共用):policy(battle) -> (card, target) 或 None(結束回合)
# core/policies.py:greedy_policy(battle)
# core/targeting.py:needs_target(card) -> bool
# core/content.py:CARDS、STARTER_DECK、make_starter_deck()、make_slime()、make_goblin()

# ui/cli.py
def play(seed=None, input_fn=input, print_fn=print) -> BattleResult
def make_human_policy(input_fn=input, print_fn=print)
def format_status(battle) / format_order(battle) / format_card(card)
```

規劃中、尚未實作(MVP 2):

```python
    # Timeline
    def advance(self, entity, percent) -> None: ...   # 拉條:remaining 減少,下限夾在 0;與 delay 對稱
```

## 五、已定案的設計決策

| 日期 | 決策 | 理由 |
|---|---|---|
| 2026-12-07 | 採用方案 A:單主角 + 時間軸 | 實作最簡單,機制最有特色 |
| 2026-12-07 | 行動距離 = 10000 / speed | 與 HSR 一致 |
| 2026-12-07 | 隨機一律用 random.Random(seed) | 可重現,利於測試與模擬 |
| 2026-12-07 | core/ 內不得出現 print / input | 核心與介面分離,利於轉桌面版 |
| 2026-12-07 | 套件管理改用 uv(pyproject.toml + uv.lock) | 依賴鎖定、dev 依賴分離,利於日後打包 |
| 2026-12-07 | pytest 設定寫在 pyproject.toml(pythonpath = ["."]) | 取代空 conftest.py,設定集中 |
| 2026-12-07 | Timeline 用「剩餘行動值 + 線性 min()」,不用 heapq | 拉條/推條需原地修改值;單位數 <10 效能足夠;介面日後可換 |
| 2026-12-07 | 平手規則 = 加入順序 | 可重現、測試穩定 |
| 2026-12-07 | Timeline 以 `is` 比較單位 | 之後會有同名的多隻敵人 |
| 2026-12-07 | Timeline 不依賴 Entity 類別(視為不透明物件) | 可獨立測試 |
| 2026-12-08 | Card 只是資料(frozen dataclass),執行邏輯放 effects.py | 資料驅動;升級用「建立新 Card」 |
| 2026-12-08 | 效果以 EFFECT_HANDLERS 字典登記,不用 if/elif | 新增效果 = 寫函式 + 登記一行 |
| 2026-12-08 | effects 函式簽名保留 source 參數 | 日後加力量加成等不必改所有簽名;heal 的 `target: self` 已用到 |
| 2026-12-08 | take_damage / heal 回傳實際變化量 | MVP 5 統計、吸血類效果需區分打出量與實際量 |
| 2026-12-08 | Entity.speed 與 Timeline.add 的 speed 暫時重複,由呼叫端傳入 | 維持 Timeline 不認識 Entity;MVP 2 做加速/減速時再檢視 |
| 2026-12-09 | 採用「功能分支 + PR」流程,main 不直接 commit | 保持 main 可執行、測試全過 |
| 2026-12-09 | 抽牌規則第一版 = 按行動抽(A):每次輪到玩家抽 5 張、能量回滿 | 最像 STS、好實作;MVP 2 後視手感再評估改按時間抽(B) |
| 2026-12-09 | 能量存在 Battle,不放進 Entity | 能量是戰鬥規則,不是單位屬性 |
| 2026-12-09 | 玩家出牌 `play_card`(檢查+扣能量)與底層 `use_card`(只執行效果)分開 | 職責分離;敵人行動直接用 use_card;所有檢查在改狀態前完成,失敗不扣能量 |
| 2026-12-09 | Battle.result 用 property 即時計算 | 避免狀態不同步;玩家與敵人同時死亡判玩家失敗 |
| 2026-12-09 | 敵人 = `Enemy(Entity)` 子類別,攻擊是一張 Card | 招式也是資料;日後意圖、AI 只擴充 Enemy |
| 2026-12-09 | 戰鬥迴圈用 `step(policy)` + `run(policy)`,policy 為外部傳入函式 | 測試、CLI、MVP 5 模擬共用同一迴圈;end_player_turn 由迴圈負責 |
| 2026-12-09 | `run` 有 max_actions 上限(1000) | 無限戰鬥的第一道防線 |
| 2026-12-09 | 效果可帶選填 `"target": "self"`,由 apply_effect 統一解析 | 解析只有一份,新效果自動支援 |
| 2026-12-09 | 內容(卡牌、敵人)先用 Python 常數,敵人用工廠函式、卡牌資料用 dict | Enemy 可變不可共用;MVP 2 改讀 JSON 只改 content.py |
| 2026-12-09 | needs_target 放 core/targeting.py | 是遊戲規則,CLI 與未來 pygame 共用 |
| 2026-12-09 | CLI 的 input / print 做成可注入參數 | 可用假輸入測試完整流程 |
| 2026-12-09 | 有可出牌卻結束回合時,human_policy 要求 y 確認;確認邏輯放 UI 層 | 只有明確輸入 y 才結束,避免手滑;自動策略不受影響 |
| 2026-12-09 | 敵人行動輸出前空一行 | 排版,方便閱讀 |
| 2026-12-10 | Timeline.peek_order 回傳 `[(時間, 單位)]`,在副本上模擬,與 next_actor 共用 `_advance` | 預覽與實際永遠一致(有專門測試);預覽無副作用 |
| 2026-12-10 | 行動順序預覽規則:顯示到下一次玩家行動為止(含),至少 5 次、最多 10 次(PREVIEW_MIN / PREVIEW_LIMIT) | 玩家看得到下次輪到自己前的所有行動,又避免一行過長;敵人太多時再調 LIMIT |
| 2026-12-10 | CLI 預覽只顯示名字(不顯示時間) | 資訊精簡;之後有需要再顯示(core 已提供時間) |
| 2026-12-10 | 浮點處理:Timeline 內部 speed / remaining / now 全部用 Fraction;float 以 `Fraction(str(x))` 轉換 | 平手判斷精確,「平手 = 加入順序」永遠成立;UI 顯示時轉 float |
| 2026-12-10 | 推條(delay)= remaining 增加,百分比以目標「完整行動距離」為基準;拉條(advance)= remaining 減少 | 與 HSR 一致;不受目前進度影響,數值好預測 |
| 2026-12-10 | delay 範圍分兩層:Timeline 只守 0 < percent ≤ 100;自己延後上限 100%、推條別人上限 50% 由 effects.py 判斷 | Timeline 不認識 Entity,分不出自己或別人;規則放在知道 source / target 的地方 |
| 2026-12-10 | 時間成本 = 帶 `target: self` 的 delay 效果,不新增 Card 欄位 | 沿用資料驅動,Card 結構不變 |
| 2026-12-10 | effect handler 簽名改為 `(effect, source, target, battle)`,apply_* 多選填 `battle=None`,Battle.use_card 傳入 self | delay 需操作 timeline;damage / heal 不受影響;沒給 battle 的 delay 丟 ValueError;若效果需要更多資訊再改傳 context 物件 |
| 2026-12-10 | 重擊:14 傷害 + 自己延後 30% | 第一張帶時間成本的牌;平衡待更多敵人後再評估 |
| - | 拉條單次上限(自己 50% 或 100%;建議 50%) | **待定**,下次開始時再問 |
| - | 連續行動防護(A 連續行動上限 / B 每回合最多一次拉條 / C 兩者;建議 B) | **待定**,下次開始時再問 |
| - | 是否加「疾走」(費 1、拉自己 30%)進 CARDS 且不放進起始牌組(建議是) | **待定**,下次開始時再問 |
| - | 抽牌規則是否改為按時間(B) | **待評估**,加入拉條後依手感決定 |

## 六、待辦事項

### 下一步(最多 3 項)
- [ ] 下次開始時,先重新詢問上方三項「待定」決策(拉條上限、連續行動防護、疾走),再實作 Timeline.advance 與 advance 效果
- [ ] 決定本分支(peek + delay)是否先發 PR(建議先發 PR 並 merge,拉條另開新分支)
- [ ] 敵人意圖顯示

### 之後
- [ ] 狀態效果(易傷、虛弱、中毒)
- [ ] 卡牌與敵人資料改為 JSON(data/),載入時驗證卡牌資料
- [ ] 同名敵人在預覽中的編號顯示(史萊姆A / B)

### 暫緩(想做但不屬於目前 MVP)
- [ ] 小隊制(方案 B / C)
- [ ] 格擋(block)、力量加成(待有對應卡牌時再加)
- [ ] 消耗(exhaust)、保留(retain)等卡牌關鍵字

## 七、已知問題 / 風險

| 問題 | 嚴重度 | 備註 |
|---|---|---|
| 拉條連動可能造成無限回合 | 高 | 尚未有拉條,實作拉條前必須先定防護;run() 的 max_actions 只是兜底 |
| 行動頻率不固定,抽牌節奏可能不順 | 中 | 目前採按行動抽;加入拉條後再評估 |
| 預覽中同名敵人分不出誰是誰 | 中 | 目前內容沒有同名敵人;做多隻同種敵人時要編號 |
| 敵人意圖尚未顯示 | 中 | MVP 2 待辦 |
| 數值平衡未調整 | 低 | 史萊姆、哥布林太弱,即使被推條 30% 仍輕鬆獲勝,重擊的取捨無法評估;待更多敵人或 MVP 5 模擬 |
| greedy_policy 不判斷「血量已滿就別出包紮」,也不懂延後成本 | 低 | MVP 5 前升級策略 |
| 一張卡多個效果時,中途出錯會留下前面的效果 | 低 | 只會發生在卡牌資料寫錯;JSON 化時在載入階段驗證 |
| Entity.speed 與 Timeline 內 speed 可能不同步 | 低 | 加速/減速時處理 |
| Colab 改程式後重玩 CLI 會跑到舊版模組 | 低 | 重啟 runtime 或 importlib.reload;pytest 在新子行程跑,不受影響 |
| `%%writefile` 貼片段會整份覆蓋、清空原檔 | 低 | 曾導致 battle.py 被覆蓋殘缺;改檔一律給完整檔案,commit 前先確認測試全綠 |
| Colab session 斷線遺失未 push 的進度 | 低 | 每個小步驟完成即 commit / push |

(已解決:浮點誤差,已改用 Fraction。)

## 八、測試狀態

- 19 個測試檔 / 103 個測試全過(執行:`uv run pytest`)
- 已覆蓋:Timeline(含 peek_order、delay、Fraction 精確平手)、Entity(含 heal)、effects(含 target: self、delay 上限)、Deck、Battle(行動順序、死亡移除、勝負、能量與手牌、step / run、max_actions、preview_order)、Enemy、policies、content(含 20 個 seed 的勝利測試、重擊延後)、targeting、CLI(假輸入走完整場戰鬥、行動順序顯示)
- 尚未覆蓋:拉條(尚未實作)、狀態效果、JSON 載入

## 九、環境與流程備忘

- Repo:https://github.com/vault611550/HSR-STS-Roguelike
- Colab 啟動步驟(token 存於 Colab Secrets 的 `GITHUB_TOKEN`,Notebook access 需開啟):
  1. Python 儲存格:取得 token,組網址 `https://{user}:{token}@github.com/{user}/HSR-STS-Roguelike.git`,clone 為 `project`
  2. `%cd project`
  3. `!git config user.name ...` 與 `!git config user.email ...`(每個新 session 都要)
  4. `!pip install -q uv`
  5. `!uv sync`
  6. `!uv run pytest`
  - 接續未完成的功能要先 `!git switch 分支名`(clone 後通常在 main)
- **commit 前流程(每次都要把 test、status、commit、push 分成不同儲存格,各自確認後再往下)**:
  1. `!uv run pytest`:確認全綠
  2. `!git status`:確認只有預期的檔案
  3. `!git add -A` + `!git commit -m "..."`
  4. `!git push`
- 回報慣例:測試只貼最後一行(例如 `103 passed`),git 輸出正常時不貼,有異常再貼
- Colab 注意事項:
  - `!` 只作用於單行,多行 heredoc 要用 `%%bash`;建立檔案用 `%%writefile 路徑`(追加用 `-a`,只執行一次)
  - `%%writefile` 是整份覆蓋,改檔要貼完整檔案
  - git 的進度訊息寫到 stderr,Colab 會顯示成紅字,不代表錯誤
  - 改了程式後重玩 CLI,要重啟 runtime(執行階段 → 重新啟動工作階段)或 `importlib.reload`
  - 不要把含 token 的輸出或 `project/` 資料夾分享出去
- 實際玩一場:`from ui.cli import play; play()`(`play(seed=1)` 可重現同一副洗牌)
- GitHub token:Fine-grained,只授權此 repo,Contents = Read and write,建議 90 天到期(約 2027-03 初)後重新產生
- Git 流程:功能分支 + PR(`feature/`、`fix/`、`docs/`、`refactor/` + 簡短英文);commit 前綴 `feat:` / `fix:` / `test:` / `docs:` / `refactor:` / `chore:`
- 固定 seed(除錯用):CLI 的 `play(seed=...)`;測試中常用 0

## 十、本次對話交接(每次收尾時填寫)

- 目前分支:`feature/timeline-peek`(程式碼已 push;PROGRESS.md 更新後 push 到同一分支,**尚未發 PR、尚未 merge**)。MVP 1 已 merge 到 main。
- 這次完成了:完成 MVP 1 的 PR merge;Timeline.peek_order;Battle.preview_order 與 CLI 顯示接下來的行動順序(至少 5 次、到下次玩家行動為止,上限 10);Timeline 全面改用 Fraction;Timeline.delay(推條)與 delay 效果(自己 ≤100%、他人 ≤50%);effect handler 加入 battle 參數;重擊加入自己延後 30%,CLI 顯示延後百分比;測試從 74 增至 103,全過
- 卡住或不確定的地方:無。曾因舊測試寫死效果集合造成 1 個失敗,已改成檢查「用到的效果皆有登記 handler」
- 下次對話想從哪裡開始:先重新詢問三項拉條相關決策(單次上限、連續行動防護、是否加疾走);並決定本分支是否先發 PR(建議先發 PR 並 merge,再另開 `feature/advance` 做拉條)
