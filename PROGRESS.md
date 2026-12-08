# PROGRESS.md
 
> 最後更新:2026-12-08
> 目前階段:MVP 1(進行中,已完成 Timeline、Entity、Card、damage 效果,下一步 Battle 主迴圈)
 
## 一、專案摘要
 
HSR 行動條 × STS 牌組構築的文字版 Roguelike。純 Python,核心與介面分離,目前以 Colab 開發,套件管理使用 uv。目前採用方案 A(單主角 + 時間軸)。
 
## 二、MVP 進度
 
| 階段 | 目標 | 狀態 | 完成日期 |
|---|---|---|---|
| MVP 1 | 玩家 vs 2 隻不同速度敵人,timeline 決定順序,約 10 張卡 | 🔄 進行中 | - |
| MVP 2 | 時間延遲卡、拉條/推條、敵人意圖、狀態效果、JSON 資料化 | ⬜ 未開始 | - |
| MVP 3 | 完整 run:地圖、獎勵選牌、牌組成長 | ⬜ 未開始 | - |
| MVP 4 | 存檔/讀檔、遺物、Boss、事件系統 | ⬜ 未開始 | - |
| MVP 5 | 平衡性模擬(AI 自動對戰統計) | ⬜ 未開始 | - |
| MVP 6 | pygame 桌面 UI + PyInstaller 打包 | ⬜ 未開始 | - |
 
狀態圖示:⬜ 未開始 / 🔄 進行中 / ✅ 完成
 
## 三、目前檔案結構
 
```
project/
├── core/
│   ├── __init__.py      # 已完成(空檔,使 core 成為套件)
│   ├── card.py          # 已完成:Card(frozen dataclass,from_dict)
│   ├── entity.py        # 已完成:Entity(name / max_hp / speed / hp、take_damage、is_alive)
│   ├── battle.py        # 未建立
│   ├── effects.py       # 已完成:EFFECT_HANDLERS、apply_effect、apply_card_effects(目前只有 damage)
│   └── timeline.py      # 已完成:Timeline(add / remove / next_actor)、_Entry
├── data/                # 已建立(空資料夾,Git 尚未追蹤,放入第一個 JSON 後才會進版控)
├── ui/
│   ├── __init__.py      # 已完成(空檔)
│   └── cli.py           # 未建立
├── tests/
│   ├── test_timeline.py # 已完成:5 個測試
│   ├── test_entity.py   # 已完成:4 個測試
│   └── test_effects.py  # 已完成:4 個測試
├── pyproject.toml       # 已完成(uv 管理,pytest 為 dev 依賴,含 pytest 設定)
├── uv.lock              # 已完成(自動產生,需 commit)
├── .gitignore           # 已完成
├── README.md            # 未建立
└── PROGRESS.md
```
 
## 四、已實作的關鍵介面
 
```python
# core/timeline.py
BASE_DISTANCE = 10000
 
class Timeline:
    now: float                                   # 戰鬥已經過的時間
    def add(self, entity, speed: float) -> None: ...      # speed<=0 或重複加入 -> ValueError
    def remove(self, entity) -> None: ...                 # 不在軸上 -> ValueError
    def next_actor(self):                                 # 空軸 -> IndexError
        """推進時間,回傳下一個行動者並重設其距離;平手依加入順序"""
 
# core/entity.py
@dataclass
class Entity:
    name: str; max_hp: int; speed: float
    hp: int                                      # init=False,由 max_hp 決定
    is_alive: bool                               # property
    def take_damage(self, amount: int) -> int:   # 回傳實際損失血量;負數 -> ValueError
 
# core/card.py
@dataclass(frozen=True)
class Card:
    name: str; cost: int; effects: list[dict]
    @classmethod
    def from_dict(cls, data: dict) -> "Card": ...
 
# core/effects.py
EFFECT_HANDLERS: dict                            # type -> 處理函式(目前只有 "damage")
def apply_effect(effect: dict, source, target) -> None: ...   # 未知 type -> ValueError
def apply_card_effects(card, source, target) -> None: ...     # 依序執行所有效果
```
 
規劃中、尚未實作(拉條/推條,MVP 2):
 
```python
    def delay(self, entity, percent: float) -> None: ...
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
| 2026-12-07 | Timeline 用「剩餘行動值 + 線性 min()」,不用 heapq | 拉條/推條需原地修改值,heap 不支援;單位數 <10 效能足夠;介面日後可換 |
| 2026-12-07 | 平手規則 = 加入順序 | 可重現、測試穩定 |
| 2026-12-07 | Timeline 以 `is` 比較單位 | 之後會有同名的多隻敵人 |
| 2026-12-07 | Timeline 不依賴 Entity 類別(視為不透明物件) | 可獨立測試 |
| 2026-12-08 | Card 只是資料(frozen dataclass),執行邏輯放 effects.py | 資料驅動;卡牌定義不應在戰鬥中被改;升級用「建立新 Card」 |
| 2026-12-08 | 效果以 EFFECT_HANDLERS 字典登記,不用 if/elif | 新增效果 = 寫函式 + 登記一行 |
| 2026-12-08 | effects 函式簽名保留 source 參數(目前未使用) | 日後加「力量加成」等不必改所有簽名 |
| 2026-12-08 | take_damage 回傳實際損失血量 | MVP 5 統計、吸血類效果需區分打出傷害與實際扣血 |
| 2026-12-08 | Entity.speed 與 Timeline.add 的 speed 暫時重複,由呼叫端傳入 | 維持 Timeline 不認識 Entity;MVP 2 做加速/減速時再檢視 |
| - | 抽牌規則(按行動 / 按時間) | **待定**,Battle 最小版時決定第一版 |
| - | 拉條上限(單次幅度、連續行動次數) | **待定**,MVP 2 引入拉條時決定 |
| - | 浮點處理(Fraction 或容差) | **待定**,MVP 2 做拉條時決定 |
 
## 六、待辦事項
 
### 下一步(最多 3 項)
- [ ] Battle 主迴圈最小版(timeline.next_actor → 判斷行動者 → 執行)
- [ ] 決定抽牌規則第一版(按行動 / 按時間)
- [ ] 測試:戰鬥可分出勝負(敵人全滅 / 玩家死亡)
 
### 之後
- [ ] 能量與手牌、牌組(抽牌堆 / 棄牌堆)
- [ ] 約 10 張卡牌與 2 種敵人(速度不同)
- [ ] ui/cli.py 可玩的文字戰鬥
 
### 暫緩(想做但不屬於目前 MVP)
- [ ] 小隊制(方案 B / C)
- [ ] 格擋(block)、力量加成(待有對應卡牌時再加)
 
## 七、已知問題 / 風險
 
| 問題 | 嚴重度 | 備註 |
|---|---|---|
| 拉條連動可能造成無限回合 | 中 | MVP 2 前需決定上限 |
| 行動頻率不固定,抽牌節奏未定 | 中 | Battle 最小版時決定第一版 |
| 浮點誤差(如 10000/70 累減)可能影響平手判斷 | 中 | 目前測試只用 100 / 50;MVP 2 前決定用 Fraction 或容差 |
| Entity.speed 與 Timeline 內 speed 可能不同步 | 低 | MVP 2 加速/減速時處理 |
| 文字介面資訊過載 | 低 | 時間軸用單行簡化顯示 |
| Colab session 斷線遺失未 push 的進度 | 低 | 每個小步驟完成即 commit / push |
 
## 八、測試狀態
 
- 測試檔數量 / 通過情況:3 個測試檔 / 預期 13 個測試全過(Timeline 5 + Entity 4 + effects 4;執行:`uv run pytest -v`)
- 已覆蓋:Timeline 行動順序與平手、Entity 受傷與血量下限與非法輸入、打擊使敵人少 6 血、多效果依序執行、未知效果類型報錯、Card.from_dict
- 尚未覆蓋的核心邏輯:Battle
 
## 九、環境與流程備忘
 
- Repo:https://github.com/<你的帳號>/hsr-sts-roguelike(請自行填入)
- Colab 啟動步驟(token 存於 Colab Secrets 的 `GITHUB_TOKEN`,Notebook access 需開啟):
  1. Python 儲存格:取得 token,組網址 `https://{user}:{token}@github.com/{user}/hsr-sts-roguelike.git`,clone 為 `project`
  2. `%cd project`
  3. `!git config user.name ...` 與 `!git config user.email ...`(每個新 session 都要)
  4. `!pip install -q uv`
  5. `!uv sync`
  6. `!uv run pytest`
- Colab 注意事項:
  - `!` 只作用於單行,多行 heredoc 要用 `%%bash`;建立檔案用 `%%writefile 路徑`(追加用 `-a`,只執行一次)
  - push 用 `!git push -u origin HEAD`
  - 不要把含 token 的輸出或 `project/` 資料夾分享出去
- GitHub token:Fine-grained,只授權此 repo,Contents = Read and write,建議 90 天到期(約 2027-03 初)後重新產生
- 固定 seed(除錯用):(待定)
 
## 十、本次對話交接(每次收尾時填寫)
 
- 這次完成了:實作 core/entity.py、core/card.py、core/effects.py(damage 效果);新增 test_entity.py(4)與 test_effects.py(4),含「打擊使敵人少 6 血」
- 卡住或不確定的地方:無(提醒:若尚未回報,請確認 13 個測試是否全過)
- 下次對話想從哪裡開始:Battle 主迴圈最小版,並決定抽牌規則第一版
