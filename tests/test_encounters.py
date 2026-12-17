import json
import pytest
from core.content import ENCOUNTER_DATA, ENEMY_DATA, make_encounter
from core.enemy import Enemy
from core.loader import load_encounters

ENEMIES = {"slime": {}, "goblin": {}}


def write(tmp_path, obj):
    path = tmp_path / "encounters.json"
    path.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")
    return path


def test_real_encounters_reference_existing_enemies():
    assert set(ENCOUNTER_DATA) == {"easy", "wolf_goblin", "trio", "boss_wolf_king"}
    for ids in ENCOUNTER_DATA.values():
        assert set(ids) <= set(ENEMY_DATA)


def test_make_encounter_returns_fresh_enemies_in_order():
    a, b = make_encounter("easy"), make_encounter("easy")
    assert [e.name for e in a] == ["史萊姆", "哥布林"]
    assert all(isinstance(e, Enemy) for e in a)
    assert a[0] is not b[0]
    a[0].take_damage(10)
    assert b[0].hp == b[0].max_hp


def test_make_encounter_unknown_name_raises():
    with pytest.raises(ValueError):
        make_encounter("不存在")


def test_valid_encounter_loads(tmp_path):
    raw = load_encounters(ENEMIES, write(tmp_path, {"x": ["slime", "goblin"]}))
    assert raw["x"] == ["slime", "goblin"]


@pytest.mark.parametrize("ids", [["nope"], [], ["slime", "slime"], "slime"])
def test_invalid_encounter_is_rejected(tmp_path, ids):
    with pytest.raises(ValueError):
        load_encounters(ENEMIES, write(tmp_path, {"x": ids}))
