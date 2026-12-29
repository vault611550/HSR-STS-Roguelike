"""資料載入與驗證(純邏輯,不 print / input)。
資料只在這裡進入系統:格式錯誤一律在載入時丟 ValueError,並指出哪張卡、哪個欄位。
core/effects.py 的執行期檢查仍保留,作為第二道防線。"""
import json
from pathlib import Path

from core.effects import (EFFECT_HANDLERS, OTHER_DELAY_MAX, SELF_ADVANCE_MAX,
                          SELF_DELAY_MAX)
from core.events import KNOWN_EVENTS
from core.statuses import KNOWN_STATUSES

# 以模組檔案位置計算,不依賴工作目錄
DATA_DIR = Path(__file__).resolve().parent.parent / "data"

_CARD_KEYS = {"name", "cost", "effects", "exhaust"}
_EFFECT_KEYS = {"type", "value", "name", "target"}
_ENEMY_KEYS = {"name", "max_hp", "speed", "moves"}


def _is_int(x) -> bool:
    return isinstance(x, int) and not isinstance(x, bool)   # True 不算整數


def _is_number(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def _read_json(path):
    path = Path(path)
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        raise ValueError(f"{path.name} 不是合法的 JSON:{e}") from e


def _require_object(data, where: str) -> dict:
    if not isinstance(data, dict):
        raise ValueError(f"{where}:必須是物件")
    return data


def _check_keys(data: dict, allowed: set, where: str) -> None:
    unknown = set(data) - allowed
    if unknown:
        raise ValueError(f"{where}:未知的欄位 {sorted(unknown)}")


def validate_effect(effect, where: str) -> None:
    """檢查單一效果:類型、數值、狀態名、target,以及依類型的上限。"""
    _require_object(effect, where)
    _check_keys(effect, _EFFECT_KEYS, where)
    etype = effect.get("type")
    if not isinstance(etype, str) or etype not in EFFECT_HANDLERS:
        raise ValueError(f"{where}:未知的效果類型 {etype!r}")
    target = effect.get("target")
    if target not in (None, "self"):
        raise ValueError(f"{where}:target 只能省略或 \"self\",收到 {target!r}")
    value = effect.get("value")
    if not _is_int(value) or value <= 0:
        raise ValueError(f"{where}:value 必須是正整數,收到 {value!r}")

    if etype == "status":
        if effect.get("name") not in KNOWN_STATUSES:
            raise ValueError(f"{where}:未知的狀態 {effect.get('name')!r}")
    elif "name" in effect:
        raise ValueError(f"{where}:只有 status 效果可以有 name")

    limit = None
    if etype == "delay":
        limit = SELF_DELAY_MAX if target == "self" else OTHER_DELAY_MAX
    elif etype == "advance":
        if target != "self":
            raise ValueError(f"{where}:advance 必須是 \"target\": \"self\"")
        limit = SELF_ADVANCE_MAX
    if limit is not None and value > limit:
        raise ValueError(f"{where}:{etype} 的 value 不能超過 {limit},收到 {value}")


def validate_card(data, where: str) -> None:
    """檢查一張卡(或敵人招式):name、cost、effects。"""
    _require_object(data, where)
    _check_keys(data, _CARD_KEYS, where)
    name = data.get("name")
    if not isinstance(name, str) or not name:
        raise ValueError(f"{where}:name 必須是非空字串")
    cost = data.get("cost")
    if not _is_int(cost) or cost < 0:
        raise ValueError(f"{where}:cost 必須是 >= 0 的整數,收到 {cost!r}")
    if not isinstance(data.get("exhaust", False), bool):
        raise ValueError(f"{where}:exhaust 必須是 true 或 false")
    effects = data.get("effects")
    if not isinstance(effects, list) or not effects:
        raise ValueError(f"{where}:effects 必須是非空清單")
    for i, effect in enumerate(effects, 1):
        validate_effect(effect, f"{where} 的第 {i} 個效果")


def load_cards(path=None) -> dict:
    """讀 cards.json。key 必須與卡牌 name 一致。回傳 {卡名: 卡牌資料 dict}。"""
    raw = _require_object(_read_json(path or DATA_DIR / "cards.json"), "cards.json")
    for key, data in raw.items():
        where = f"卡牌 {key!r}"
        validate_card(data, where)
        if data["name"] != key:
            raise ValueError(f"{where}:key 與 name 不一致({data['name']!r})")
    return raw


def load_decks(cards: dict, path=None) -> dict:
    """讀 decks.json。牌組內的卡名必須存在於 cards,張數必須是正整數。"""
    raw = _require_object(_read_json(path or DATA_DIR / "decks.json"), "decks.json")
    for deck_name, contents in raw.items():
        where = f"牌組 {deck_name!r}"
        _require_object(contents, where)
        for card_name, count in contents.items():
            if card_name not in cards:
                raise ValueError(f"{where}:找不到卡牌 {card_name!r}")
            if not _is_int(count) or count <= 0:
                raise ValueError(f"{where}:{card_name!r} 的張數必須是正整數,收到 {count!r}")
    return raw


def load_enemies(path=None) -> dict:
    """讀 enemies.json。招式內嵌,格式與卡牌相同。回傳 {id: 敵人資料 dict}。"""
    raw = _require_object(_read_json(path or DATA_DIR / "enemies.json"), "enemies.json")
    for key, data in raw.items():
        where = f"敵人 {key!r}"
        _require_object(data, where)
        _check_keys(data, _ENEMY_KEYS, where)
        name = data.get("name")
        if not isinstance(name, str) or not name:
            raise ValueError(f"{where}:name 必須是非空字串")
        if not _is_int(data.get("max_hp")) or data["max_hp"] <= 0:
            raise ValueError(f"{where}:max_hp 必須是正整數")
        if not _is_number(data.get("speed")) or data["speed"] <= 0:
            raise ValueError(f"{where}:speed 必須大於 0")
        moves = data.get("moves")
        if not isinstance(moves, list) or not moves:
            raise ValueError(f"{where}:moves 必須是非空清單")
        for i, move in enumerate(moves, 1):
            if isinstance(move, dict) and "exhaust" in move:   # 敵人沒有牌組
                raise ValueError(f"{where} 的第 {i} 個招式:敵人招式不能有 exhaust")
            validate_card(move, f"{where} 的第 {i} 個招式")
    return raw


def load_encounters(enemies: dict, path=None) -> dict:
    """讀 encounters.json。每個遭遇是敵人 id 的清單:
    id 必須存在於 enemies,且同一遭遇內不可重複(同名敵人編號顯示做好後再放寬)。"""
    raw = _require_object(_read_json(path or DATA_DIR / "encounters.json"),
                          "encounters.json")
    for name, ids in raw.items():
        where = f"遭遇 {name!r}"
        if not isinstance(ids, list) or not ids:
            raise ValueError(f"{where}:必須是非空的敵人 id 清單")
        seen = set()
        for enemy_id in ids:
            if not isinstance(enemy_id, str) or enemy_id not in enemies:
                raise ValueError(f"{where}:找不到敵人 {enemy_id!r}")
            if enemy_id in seen:
                raise ValueError(f"{where}:敵人 {enemy_id!r} 重複出現")
            seen.add(enemy_id)
    return raw


def load_rewards(cards: dict, path=None) -> dict:
    """讀 rewards.json。每個池是卡名清單:非空、卡名必須存在於 cards、池內不可重複。"""
    raw = _require_object(_read_json(path or DATA_DIR / "rewards.json"),
                          "rewards.json")
    for pool_name, names in raw.items():
        where = f"獎勵池 {pool_name!r}"
        if not isinstance(names, list) or not names:
            raise ValueError(f"{where}:必須是非空的卡名清單")
        seen = set()
        for name in names:
            if not isinstance(name, str) or name not in cards:
                raise ValueError(f"{where}:找不到卡牌 {name!r}")
            if name in seen:
                raise ValueError(f"{where}:卡牌 {name!r} 重複出現")
            seen.add(name)
    return raw


# ---------- 地圖 ----------
NODE_TYPES = ("battle", "elite", "rest", "boss")
TIMED_NODE_TYPES = ("elite", "boss")  # 可以設定 time_limit(超時狂暴)的節點
MAX_CHOICES = 2  # 每層最多幾個節點可選


def _validate_node(node, encounters, where) -> None:
    """檢查單一地圖節點"""
    _require_object(node, where)
    node_type = node.get("type")
    if node_type not in NODE_TYPES:
        raise ValueError(f"{where}: 未知的節點類型 {node_type!r}")

    # 休息節點沒有遭遇,多寫 encounter 視為打錯資料
    if node_type == "rest":
        _check_keys(node, {"type"}, where)
        return

    allowed = {"type", "encounter"}
    if node_type in TIMED_NODE_TYPES:
        allowed.add("time_limit")
    _check_keys(node, allowed, where)
    encounter = node.get("encounter")
    if not isinstance(encounter, str) or encounter not in encounters:
        raise ValueError(f"{where}: 不存在的遭遇 {encounter!r}")
    if "time_limit" in node:
        limit = node["time_limit"]
        if not _is_int(limit) or limit <= 0:
            raise ValueError(f"{where}: time_limit 必須是正整數")


def load_maps(encounters, path=None) -> dict:
    """回傳 {地圖名: [層, ...]},每層是節點 dict 的清單"""
    path = DATA_DIR / "maps.json" if path is None else path
    maps = _require_object(_read_json(path), "maps.json")

    for name, layers in maps.items():
        if not isinstance(layers, list) or not layers:
            raise ValueError(f"地圖 {name}: 必須是非空清單")

        for i, layer in enumerate(layers):
            where = f"地圖 {name} 第 {i + 1} 層"
            if not isinstance(layer, list) or not 1 <= len(layer) <= MAX_CHOICES:
                raise ValueError(f"{where}: 節點數必須是 1~{MAX_CHOICES}")
            for node in layer:
                _validate_node(node, encounters, where)

            # Boss 只能單獨放在最後一層
            has_boss = any(node["type"] == "boss" for node in layer)
            if has_boss and (len(layer) != 1 or i != len(layers) - 1):
                raise ValueError(f"{where}: boss 只能單獨放在最後一層")

        # 通關條件是打贏最後一場,所以最後一層不能休息
        if any(node["type"] == "rest" for node in layers[-1]):
            raise ValueError(f"地圖 {name}: 最後一層不可有休息節點")

    return maps


_RELIC_KEYS = {"name", "trigger", "effects"}  # 遺物允許的欄位


def load_relics(path=None):
    """載入並驗證遺物資料,回傳 {遺物名: 遺物資料 dict}。"""
    path = Path(path) if path is not None else DATA_DIR / "relics.json"
    raw = _require_object(_read_json(path), path.name)
    relics = {}
    for key, data in raw.items():
        where = f"遺物 {key!r}"
        _require_object(data, where)
        _check_keys(data, _RELIC_KEYS, where)

        name = data.get("name")
        if not isinstance(name, str) or not name:
            raise ValueError(f"{where}:name 必須是非空字串")
        if key != name:
            raise ValueError(f"{where}:key 必須等於 name({name!r})")

        # trigger 清單只有一份,來自 events.py
        if data.get("trigger") not in KNOWN_EVENTS:
            raise ValueError(
                f"{where}:trigger 必須是 {list(KNOWN_EVENTS)} 之一"
            )

        effects = data.get("effects")
        if not isinstance(effects, list) or not effects:
            raise ValueError(f"{where}:effects 必須是非空清單")
        for i, effect in enumerate(effects):
            effect_where = f"{where} effects[{i}]"
            validate_effect(effect, effect_where)
            # 遺物觸發時沒有被選的目標,一律要作用在自己
            if effect.get("target") != "self":
                raise ValueError(f'{effect_where}:遺物效果必須有 "target": "self"')

        relics[key] = data
    return relics


def load_relic_pools(relics, path=None):
    """載入遺物池,回傳 {池名: [遺物名]}。

    relics 是 load_relics() 的結果,用來確認池內的遺物名稱都存在。
    """
    if path is None:
        path = DATA_DIR / "relic_pools.json"
    data = _require_object(_read_json(path), "relic_pools.json")

    pools = {}
    for pool_name, names in data.items():
        where = f"relic_pools.json 的池 {pool_name!r}"
        if not isinstance(names, list) or not names:
            raise ValueError(f"{where} 必須是非空清單")
        seen = set()
        for name in names:
            if not isinstance(name, str) or name not in relics:
                raise ValueError(f"{where} 有不存在的遺物:{name!r}")
            if name in seen:
                raise ValueError(f"{where} 有重複的遺物:{name!r}")
            seen.add(name)
        pools[pool_name] = list(names)  # 複製,不與讀入的資料共用
    return pools
