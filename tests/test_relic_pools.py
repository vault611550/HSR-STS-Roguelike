import json

import pytest

from core.loader import load_relic_pools, load_relics

# 假的遺物資料:只需要 key 存在,驗證池時不看內容
FAKE_RELICS = {"甲": {}, "乙": {}}


def write_pools(tmp_path, data):
    path = tmp_path / "relic_pools.json"
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return path


def test_real_data_has_elite_pool():
    pools = load_relic_pools(load_relics())
    assert "elite" in pools


def test_real_data_names_all_exist():
    relics = load_relics()
    for names in load_relic_pools(relics).values():
        for name in names:
            assert name in relics


def test_valid_pools_are_returned(tmp_path):
    path = write_pools(tmp_path, {"elite": ["甲", "乙"], "shop": ["乙"]})
    assert load_relic_pools(FAKE_RELICS, path) == {
        "elite": ["甲", "乙"],
        "shop": ["乙"],
    }


def test_empty_pool_raises(tmp_path):
    path = write_pools(tmp_path, {"elite": []})
    with pytest.raises(ValueError, match="elite"):
        load_relic_pools(FAKE_RELICS, path)


def test_pool_not_a_list_raises(tmp_path):
    path = write_pools(tmp_path, {"elite": "甲"})
    with pytest.raises(ValueError, match="elite"):
        load_relic_pools(FAKE_RELICS, path)


def test_unknown_relic_raises(tmp_path):
    path = write_pools(tmp_path, {"elite": ["甲", "不存在"]})
    with pytest.raises(ValueError, match="不存在"):
        load_relic_pools(FAKE_RELICS, path)


def test_non_string_name_raises(tmp_path):
    path = write_pools(tmp_path, {"elite": [1]})
    with pytest.raises(ValueError, match="elite"):
        load_relic_pools(FAKE_RELICS, path)


def test_duplicate_relic_in_pool_raises(tmp_path):
    path = write_pools(tmp_path, {"elite": ["甲", "甲"]})
    with pytest.raises(ValueError, match="重複"):
        load_relic_pools(FAKE_RELICS, path)


def test_top_level_not_object_raises(tmp_path):
    path = write_pools(tmp_path, ["甲"])
    with pytest.raises(ValueError):
        load_relic_pools(FAKE_RELICS, path)


def test_invalid_json_raises(tmp_path):
    path = tmp_path / "relic_pools.json"
    path.write_text("{壞掉的 json", encoding="utf-8")
    with pytest.raises(ValueError):
        load_relic_pools(FAKE_RELICS, path)
