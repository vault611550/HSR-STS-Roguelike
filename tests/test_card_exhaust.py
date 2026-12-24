import json

import pytest

from core.card import Card
from core.loader import load_enemies, validate_card

BASE = {"name": "包紮", "cost": 1,
        "effects": [{"type": "heal", "value": 6, "target": "self"}]}


def test_exhaust_defaults_to_false():
    assert Card.from_dict(BASE).exhaust is False


def test_from_dict_reads_exhaust():
    assert Card.from_dict({**BASE, "exhaust": True}).exhaust is True


@pytest.mark.parametrize("value", [True, False])
def test_loader_accepts_bool(value):
    validate_card({**BASE, "exhaust": value}, "測試卡")


@pytest.mark.parametrize("value", [1, 0, "true", None])
def test_loader_rejects_non_bool(value):
    with pytest.raises(ValueError, match="exhaust"):
        validate_card({**BASE, "exhaust": value}, "測試卡")


def test_enemy_move_cannot_exhaust(tmp_path):
    move = {"name": "撞擊", "cost": 0, "exhaust": True,
            "effects": [{"type": "damage", "value": 6}]}
    data = {"slime": {"name": "史萊姆", "max_hp": 30, "speed": 60, "moves": [move]}}
    path = tmp_path / "enemies.json"
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    with pytest.raises(ValueError, match="exhaust"):
        load_enemies(path)
