import json

import pytest

from core.content import MAP_DATA
from core.loader import load_maps

# 測試用的假遭遇:load_maps 只需要知道名稱存在
ENCOUNTERS = {"easy": ["slime"], "boss": ["slime"]}

BATTLE = {"type": "battle", "encounter": "easy"}
BOSS = {"type": "boss", "encounter": "boss"}


def write_map(tmp_path, layers):
    path = tmp_path / "maps.json"
    path.write_text(json.dumps({"test": layers}), encoding="utf-8")
    return path


def test_boss_alone_in_last_layer(tmp_path):
    path = write_map(tmp_path, [[BATTLE], [BOSS]])
    maps = load_maps(ENCOUNTERS, path)
    assert maps["test"][-1][0]["type"] == "boss"


@pytest.mark.parametrize("layers", [
    [[BOSS], [BATTLE]],          # Boss 不在最後一層
    [[BATTLE], [BOSS, BATTLE]],  # Boss 與其他節點二選一
    [[BATTLE], [{"type": "boss", "encounter": "nope"}]],  # 遭遇不存在
])
def test_invalid_boss_node(tmp_path, layers):
    path = write_map(tmp_path, layers)
    with pytest.raises(ValueError):
        load_maps(ENCOUNTERS, path)

def test_act1_ends_with_rest_then_boss():
    layers = MAP_DATA["act1"]
    assert [n["type"] for n in layers[-2]] == ["rest"]
    assert [n["type"] for n in layers[-1]] == ["boss"]
