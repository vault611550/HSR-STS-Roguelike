"""save_run / load_run:檔案讀寫。"""
import json
import random

import pytest

from core import savegame
from core.content import MAP_DATA
from core.run import Run
from core.savegame import load_run, save_run


def test_roundtrip_with_progress_relic_and_pending_reward(tmp_path):
    run = Run()
    rng = random.Random(0)
    run.hp = 37
    run.battles_won = 3
    run.node_index = 4
    run.grant_relic(rng)
    run.offer_rewards(rng)
    path = tmp_path / "run.json"
    save_run(run, path)
    assert load_run(path) == run


def test_accepts_str_path(tmp_path):
    path = str(tmp_path / "run.json")
    run = Run()
    save_run(run, path)
    assert load_run(path) == run


def test_save_creates_missing_parent_folders(tmp_path):
    path = tmp_path / "saves" / "slot1" / "run.json"
    save_run(Run(), path)
    assert path.exists()


def test_save_overwrites_existing_file(tmp_path):
    path = tmp_path / "run.json"
    save_run(Run(), path)
    newer = Run()
    newer.hp = 12
    save_run(newer, path)
    assert load_run(path).hp == 12


def test_file_is_readable_utf8_without_escapes(tmp_path):
    path = tmp_path / "run.json"
    save_run(Run(), path)
    text = path.read_text(encoding="utf-8")
    assert "打擊" in text          # 中文卡名直接可讀
    assert "\\u" not in text
    assert json.loads(text)["version"] == 1


def test_no_temp_file_left_after_save(tmp_path):
    save_run(Run(), tmp_path / "run.json")
    assert [p.name for p in tmp_path.iterdir()] == ["run.json"]


def test_cleared_run_can_be_saved_and_loaded(tmp_path):
    run = Run()
    run.node_index = len(MAP_DATA["act1"])
    path = tmp_path / "run.json"
    save_run(run, path)
    assert load_run(path).is_cleared


# ---- 不能存的情況 ----

def test_dead_run_cannot_be_saved(tmp_path):
    run = Run()
    run.hp = 0
    path = tmp_path / "saves" / "run.json"
    with pytest.raises(RuntimeError, match="結束"):
        save_run(run, path)
    assert not path.parent.exists()   # 連資料夾都不該建立


def test_dead_run_does_not_touch_existing_save(tmp_path):
    path = tmp_path / "run.json"
    good = Run()
    save_run(good, path)
    dead = Run()
    dead.hp = 0
    with pytest.raises(RuntimeError):
        save_run(dead, path)
    assert load_run(path) == good


def test_failed_write_keeps_old_save_and_removes_temp(tmp_path, monkeypatch):
    path = tmp_path / "run.json"
    old = Run()
    save_run(old, path)

    def boom(*args, **kwargs):
        raise OSError("disk full")

    monkeypatch.setattr(savegame.json, "dump", boom)
    with pytest.raises(OSError, match="disk full"):
        save_run(Run(), path)
    monkeypatch.undo()

    assert load_run(path) == old                      # 舊存檔沒被破壞
    assert [p.name for p in tmp_path.iterdir()] == ["run.json"]   # 暫存檔已清掉


# ---- 讀檔錯誤 ----

def test_load_missing_file_raises_file_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_run(tmp_path / "nope.json")


def test_load_invalid_json_raises_value_error_with_file_name(tmp_path):
    path = tmp_path / "run.json"
    path.write_text("{ not json", encoding="utf-8")
    with pytest.raises(ValueError, match="run.json"):
        load_run(path)


def test_load_empty_file_raises_value_error(tmp_path):
    path = tmp_path / "run.json"
    path.write_text("", encoding="utf-8")
    with pytest.raises(ValueError, match="run.json"):
        load_run(path)


def test_load_non_utf8_file_raises_value_error(tmp_path):
    path = tmp_path / "run.json"
    path.write_bytes(b"\xff\xfe\x00bad")
    with pytest.raises(ValueError, match="run.json"):
        load_run(path)


def test_load_invalid_content_raises_value_error_with_file_name(tmp_path):
    path = tmp_path / "run.json"
    data = Run().to_dict()
    data["version"] = 99
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError, match="run.json.*版本"):
        load_run(path)
