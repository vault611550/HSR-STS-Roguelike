import json

import pytest

from core.events import KNOWN_EVENTS
from core.loader import load_relics


def write(tmp_path, data):
    path = tmp_path / "relics.json"
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return path


def make_relic(**overrides):
    data = {
        "name": "測試遺物",
        "trigger": "battle_start",
        "effects": [{"type": "heal", "value": 2, "target": "self"}],
    }
    data.update(overrides)
    return {data["name"]: data}


def test_real_file_loads_three_relics():
    relics = load_relics()
    assert set(relics) == {"懷錶", "小紅珠", "嗜血之牙"}


def test_real_relics_have_valid_triggers_and_matching_keys():
    for key, relic in load_relics().items():
        assert key == relic["name"]
        assert relic["trigger"] in KNOWN_EVENTS


def test_valid_relic_loads(tmp_path):
    relics = load_relics(write(tmp_path, make_relic()))
    assert relics["測試遺物"]["trigger"] == "battle_start"


def test_unknown_field_raises(tmp_path):
    with pytest.raises(ValueError):
        load_relics(write(tmp_path, make_relic(colour="red")))


def test_unknown_trigger_raises(tmp_path):
    with pytest.raises(ValueError):
        load_relics(write(tmp_path, make_relic(trigger="typo_event")))


def test_missing_trigger_raises(tmp_path):
    data = make_relic()
    del data["測試遺物"]["trigger"]
    with pytest.raises(ValueError):
        load_relics(write(tmp_path, data))


def test_key_must_equal_name(tmp_path):
    data = {"別的名字": make_relic()["測試遺物"]}
    with pytest.raises(ValueError):
        load_relics(write(tmp_path, data))


def test_empty_name_raises(tmp_path):
    data = {"": make_relic(name="")[""]}
    with pytest.raises(ValueError):
        load_relics(write(tmp_path, data))


def test_empty_effects_raises(tmp_path):
    with pytest.raises(ValueError):
        load_relics(write(tmp_path, make_relic(effects=[])))


def test_effects_not_a_list_raises(tmp_path):
    with pytest.raises(ValueError):
        load_relics(write(tmp_path, make_relic(effects={"type": "heal"})))


def test_effect_without_target_raises_and_names_relic(tmp_path):
    data = make_relic(effects=[{"type": "heal", "value": 2}])
    with pytest.raises(ValueError, match="測試遺物"):
        load_relics(write(tmp_path, data))


def test_effect_limits_still_checked(tmp_path):
    # 沿用 validate_effect:拉條上限 50
    data = make_relic(effects=[{"type": "advance", "value": 999, "target": "self"}])
    with pytest.raises(ValueError):
        load_relics(write(tmp_path, data))


def test_invalid_json_raises(tmp_path):
    path = tmp_path / "relics.json"
    path.write_text("{ not json", encoding="utf-8")
    with pytest.raises(ValueError):
        load_relics(path)


def test_top_level_must_be_object(tmp_path):
    with pytest.raises(ValueError):
        load_relics(write(tmp_path, []))
