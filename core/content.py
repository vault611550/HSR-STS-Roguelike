"""遊戲內容(卡牌、起始牌組、敵人)。MVP 2 會改成從 data/ 讀 JSON,只需改這個檔。"""
from core.card import Card
from core.enemy import Enemy

# 卡牌資料(純 dict,與日後的 JSON 格式相同)
CARD_DATA = {
    "小刀":  {"name": "小刀", "cost": 0, "effects": [{"type": "damage", "value": 2}]},
    "打擊":  {"name": "打擊", "cost": 1, "effects": [{"type": "damage", "value": 6}]},
    "連擊":  {"name": "連擊", "cost": 1, "effects": [{"type": "damage", "value": 3},
                                                  {"type": "damage", "value": 3},
                                                  {"type": "damage", "value": 3}]},
    # 重擊:高傷害,但自己的下次行動延後 30%(時間成本)
    "重擊":  {"name": "重擊", "cost": 2, "effects": [{"type": "damage", "value": 14},
                                                  {"type": "delay", "value": 30, "target": "self"}]},
    "猛攻":  {"name": "猛攻", "cost": 3, "effects": [{"type": "damage", "value": 24}]},
    "包紮":  {"name": "包紮", "cost": 1, "effects": [{"type": "heal", "value": 6, "target": "self"}]},
    "回復":  {"name": "回復", "cost": 2, "effects": [{"type": "heal", "value": 12, "target": "self"}]},
    # 疾走:純戰術牌,自己的下次行動提前 30%(每回合限用一次拉條);不在起始牌組
    "疾走":  {"name": "疾走", "cost": 1, "effects": [{"type": "advance", "value": 30, "target": "self"}]},
    # 淬毒:對目標施加中毒 4(行動開始時受 4、3、2、1 點傷害)
    "淬毒":  {"name": "淬毒", "cost": 1, "effects": [{"type": "status", "name": "poison", "value": 4}]},
    # 破甲:對目標施加易傷 2(目標行動 2 次內,受到的傷害 x1.5)
    "破甲":  {"name": "破甲", "cost": 1, "effects": [{"type": "status", "name": "vulnerable", "value": 2}]},
    # 震懾:對目標施加虛弱 2(目標行動 2 次內,造成的傷害 x0.75)
    "震懾":  {"name": "震懾", "cost": 1, "effects": [{"type": "status", "name": "weak", "value": 2}]},
}

# Card 是 frozen,可以安全共用
CARDS = {name: Card.from_dict(data) for name, data in CARD_DATA.items()}

# 起始牌組內容(共 10 張)。
# 測試新卡時,先放進起始牌組並拿掉重複的舊卡(打擊、小刀),方便試玩與觀察連動;
# 「猛攻」「疾走」暫時不放。
STARTER_DECK = {"打擊": 2, "小刀": 1, "連擊": 1, "重擊": 1,
                "包紮": 1, "回復": 1, "淬毒": 1, "破甲": 1, "震懾": 1}


def make_starter_deck() -> list[Card]:
    """每張牌都建立獨立物件(Deck 以 is 辨識手牌)。"""
    return [Card.from_dict(CARD_DATA[name])
            for name, count in STARTER_DECK.items()
            for _ in range(count)]


# 敵人招式
SLIME_ATTACK = Card("撞擊", 0, [{"type": "damage", "value": 6}])
GOBLIN_ATTACK = Card("匕首", 0, [{"type": "damage", "value": 4}])
# 威嚇:沒有 "target" 欄位 = 作用在被攻擊的對象(玩家),對玩家施加虛弱 2
GOBLIN_INTIMIDATE = Card("威嚇", 0, [{"type": "status", "name": "weak", "value": 2}])
WOLF_BITE = Card("咬", 0, [{"type": "damage", "value": 5}])
# 嚎叫:沒有 "target" 欄位 = 作用在被攻擊的對象(玩家),屬於「推條別人」,上限 50%
WOLF_HOWL = Card("嚎叫", 0, [{"type": "delay", "value": 20}])


def make_slime() -> Enemy:
    """慢而肉:速度 60,血量 30,每次 6 傷害。"""
    return Enemy("史萊姆", 30, 60, attack=SLIME_ATTACK)


def make_goblin() -> Enemy:
    """快而脆:速度 110,血量 18。招式循環:匕首 4、威嚇(玩家虛弱 2)。
    比玩家(速度 100)還快,會搶先出手。"""
    return Enemy("哥布林", 18, 110, moves=[GOBLIN_ATTACK, GOBLIN_INTIMIDATE])


def make_wolf() -> Enemy:
    """速度 90,血量 24。招式循環:咬 5、咬 5、嚎叫(玩家下次行動延後 20%)。"""
    return Enemy("狼", 24, 90, moves=[WOLF_BITE, WOLF_BITE, WOLF_HOWL])
