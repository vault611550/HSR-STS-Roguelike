"""遊戲內容。資料放在 data/*.json,這裡只負責載入並組成遊戲物件。"""
from core.card import Card
from core.enemy import Enemy
from core.loader import (load_cards, load_decks, load_encounters,
                         load_enemies, load_maps, load_relic_pools,
                         load_relics, load_rewards)

# 卡牌資料(純 dict,載入時已驗證)
CARD_DATA = load_cards()

# Card 是 frozen,可以安全共用
CARDS = {name: Card.from_dict(data) for name, data in CARD_DATA.items()}

# 起始牌組內容(共 10 張)。
# 測試新卡時,先放進起始牌組並拿掉重複的舊卡,方便試玩與觀察連動
STARTER_DECK = load_decks(CARD_DATA)["starter"]

# 獎勵池:{池名: [卡名, ...]},目前只有 common
REWARD_DATA = load_rewards(CARD_DATA)

ENEMY_DATA = load_enemies()
ENCOUNTER_DATA = load_encounters(ENEMY_DATA)

# 地圖:{地圖名: [層, ...]},每層是節點 dict 的清單
MAP_DATA = load_maps(ENCOUNTER_DATA)

# 遺物:{遺物名: {"name", "trigger", "effects"}}(載入時已驗證)
RELIC_DATA = load_relics()

# 遺物池:{池名: [遺物名, ...]},目前只有 elite
RELIC_POOL_DATA = load_relic_pools(RELIC_DATA)


def make_starter_deck() -> list[Card]:
    """每張牌都建立獨立物件(Deck 以 is 辨識手牌)。"""
    return [Card.from_dict(CARD_DATA[name])
            for name, count in STARTER_DECK.items()
            for _ in range(count)]


def _moves(key: str) -> list[Card]:
    return [Card.from_dict(m) for m in ENEMY_DATA[key]["moves"]]


def make_enemy(key: str) -> Enemy:
    """Enemy 有可變的 hp,每次都建立新物件,不可共用。"""
    data = ENEMY_DATA[key]
    return Enemy(data["name"], data["max_hp"], data["speed"], moves=_moves(key))


def make_encounter(name: str) -> list[Enemy]:
    """依遭遇名稱建立一組全新的敵人(順序 = 平手時的行動順序)。"""
    if name not in ENCOUNTER_DATA:
        raise ValueError(f"未知的遭遇:{name!r}")
    return [make_enemy(key) for key in ENCOUNTER_DATA[name]]


# 敵人招式(測試與舊程式用這些名稱)
SLIME_ATTACK = _moves("slime")[0]        # 撞擊
GOBLIN_ATTACK = _moves("goblin")[0]      # 匕首
GOBLIN_INTIMIDATE = _moves("goblin")[1]  # 威嚇:對玩家施加虛弱 2
WOLF_BITE = _moves("wolf")[0]            # 咬
WOLF_HOWL = _moves("wolf")[2]            # 嚎叫:沒有 target 欄位 = 作用在玩家,屬於「推條別人」


def make_slime() -> Enemy:
    """慢而肉:速度 60,血量 30,每次 6 傷害。"""
    return make_enemy("slime")


def make_goblin() -> Enemy:
    """快而脆:速度 110,血量 18。招式循環:匕首 4、威嚇(玩家虛弱 2)。"""
    return make_enemy("goblin")


def make_wolf() -> Enemy:
    """速度 90,血量 24。招式循環:咬 5、咬 5、嚎叫(玩家下次行動延後 20%)。"""
    return make_enemy("wolf")
