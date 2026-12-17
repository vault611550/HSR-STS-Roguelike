import json

import pytest

from core.loader import load_encounters, load_enemies, load_maps

# 測試用的最小遭遇表(load_maps 只需要知道名稱存不存在)
ENCOUNTERS = {"easy": ["slime"]}
BATTLE = {"type": "battle", "encounter": "easy"}


def test_default_map_loads():
    encounters = load_encounters(load_enemies())
    assert "act1" in load_maps(encounters)


def test_default_map_has_choice_layer():
    encounters = load_encounters(load_enemies())
    layers = load_maps(encounters)["act1"]
    assert [node["type"] for node in layers[2]] == ["rest", "elite"]


@pytest.mark.parametrize(
    "data",
    [
        [],                                   # 最外層不是物件
        {"m": []},                            # 空地圖
        {"m": {}},                            # 地圖不是清單
        {"m": [[]]},                          # 空的層
        {"m": [[BATTLE, BATTLE, BATTLE]]},    # 超過 2 個節點
        {"m": [BATTLE]},                      # 層不是清單
        {"m": [["battle"]]},                  # 節點不是物件
        {"m": [[{"type": "shop"}]]},          # 未知類型
        {"m": [[{"type": "battle"}]]},        # 缺 encounter
        {"m": [[{"type": "battle", "encounter": "dragon"}]]},  # 遭遇不存在
        {"m": [[{"type": "rest", "encounter": "easy"}], [BATTLE]]},  # 休息帶遭遇
        {"m": [[{**BATTLE, "x": 1}]]},        # 未知欄位
        {"m": [[{"type": "rest"}]]},          # 最後一層是休息
    ],
)
def test_bad_map_raises(tmp_path, data):
    path = tmp_path / "maps.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError):
        load_maps(ENCOUNTERS, path)
