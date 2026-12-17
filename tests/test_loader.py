import json
import pytest
from core.loader import load_cards, load_decks, load_enemies


def write(tmp_path, name, obj):
    path = tmp_path / name
    path.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")
    return path


def card(name="測試", cost=1, effects=None):
    if effects is None:
        effects = [{"type": "damage", "value": 6}]
    return {"name": name, "cost": cost, "effects": effects}


def load_one(tmp_path, data, key="測試"):
    return load_cards(write(tmp_path, "cards.json", {key: data}))


def test_real_data_files_load():
    cards = load_cards()
    decks = load_decks(cards)
    enemies = load_enemies()
    assert len(cards) == 11
    assert sum(decks["starter"].values()) == 10
    assert set(enemies) == {"slime", "goblin", "wolf", "wolf_king"}


BAD_EFFECTS = [
    {"type": "nope", "value": 1},
    {"type": "damage", "value": 0},
    {"type": "damage", "value": -3},
    {"type": "damage", "value": 1.5},
    {"type": "damage", "value": True},
    {"type": "damage", "value": "6"},
    {"type": "status", "name": "burning", "value": 2},
    {"type": "status", "value": 2},
    {"type": "damage", "value": 1, "target": "everyone"},
    {"type": "advance", "value": 20},                    # advance 必須 target: self
    {"type": "advance", "value": 51, "target": "self"},
    {"type": "delay", "value": 101, "target": "self"},
    {"type": "delay", "value": 51},
    {"type": "damage", "value": 1, "name": "poison"},    # 只有 status 能有 name
    {"type": "damage", "value": 1, "colour": "red"},     # 未知欄位
    "damage",                                            # 效果不是物件
]


@pytest.mark.parametrize("effect", BAD_EFFECTS)
def test_invalid_effect_is_rejected(tmp_path, effect):
    with pytest.raises(ValueError):
        load_one(tmp_path, card(effects=[effect]))


def test_boundary_values_are_accepted(tmp_path):
    effects = [
        {"type": "delay", "value": 100, "target": "self"},
        {"type": "delay", "value": 50},
        {"type": "advance", "value": 50, "target": "self"},
        {"type": "status", "name": "poison", "value": 1},
        {"type": "heal", "value": 1, "target": "self"},
    ]
    assert "測試" in load_one(tmp_path, card(effects=effects))


BAD_CARDS = [
    card(cost=-1),
    card(cost=1.5),
    card(cost=True),
    card(effects=[]),
    card(effects="damage"),
    card(name=""),
    {**card(), "rarity": "common"},
    {"name": "測試", "effects": [{"type": "damage", "value": 1}]},   # 缺 cost
]


@pytest.mark.parametrize("data", BAD_CARDS)
def test_invalid_card_is_rejected(tmp_path, data):
    with pytest.raises(ValueError):
        load_one(tmp_path, data)


def test_key_must_match_name(tmp_path):
    with pytest.raises(ValueError):
        load_one(tmp_path, card(name="甲"), key="乙")


def test_invalid_json_file_raises_value_error(tmp_path):
    path = tmp_path / "cards.json"
    path.write_text("{ 壞掉的 json", encoding="utf-8")
    with pytest.raises(ValueError):
        load_cards(path)


def test_top_level_must_be_object(tmp_path):
    with pytest.raises(ValueError):
        load_cards(write(tmp_path, "cards.json", [card()]))


def test_decks_valid(tmp_path):
    cards = {"打擊": card(name="打擊")}
    decks = load_decks(cards, write(tmp_path, "decks.json", {"starter": {"打擊": 2}}))
    assert decks["starter"] == {"打擊": 2}


def test_deck_with_unknown_card_is_rejected(tmp_path):
    with pytest.raises(ValueError):
        load_decks({"打擊": card(name="打擊")},
                   write(tmp_path, "decks.json", {"starter": {"不存在": 1}}))


def test_deck_with_non_positive_count_is_rejected(tmp_path):
    with pytest.raises(ValueError):
        load_decks({"打擊": card(name="打擊")},
                   write(tmp_path, "decks.json", {"starter": {"打擊": 0}}))


def enemy(**over):
    base = {"name": "史萊姆", "max_hp": 30, "speed": 60,
            "moves": [card(name="撞擊", cost=0)]}
    base.update(over)
    return base


def test_enemy_valid(tmp_path):
    enemies = load_enemies(write(tmp_path, "enemies.json", {"slime": enemy()}))
    assert enemies["slime"]["moves"][0]["name"] == "撞擊"


BAD_ENEMIES = [
    {"max_hp": 0},
    {"speed": 0},
    {"moves": []},
    {"moves": [{"name": "壞", "cost": 0, "effects": [{"type": "nope", "value": 1}]}]},
    {"name": ""},
    {"hp": 5},   # 未知欄位
]


@pytest.mark.parametrize("override", BAD_ENEMIES)
def test_invalid_enemy_is_rejected(tmp_path, override):
    with pytest.raises(ValueError):
        load_enemies(write(tmp_path, "enemies.json", {"x": enemy(**override)}))
