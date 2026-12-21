"""delete_save:run 結束時清掉存檔。"""
import pytest

from core.run import Run
from core.savegame import delete_save, load_run, save_run


def test_delete_removes_the_save_file(tmp_path):
    path = tmp_path / "run.json"
    save_run(Run(), path)
    delete_save(path)
    assert not path.exists()
    with pytest.raises(FileNotFoundError):
        load_run(path)


def test_delete_missing_file_is_not_an_error(tmp_path):
    delete_save(tmp_path / "nope.json")   # 不應丟例外


def test_delete_missing_folder_is_not_an_error(tmp_path):
    delete_save(tmp_path / "no_such_folder" / "run.json")


def test_delete_accepts_str_path(tmp_path):
    path = tmp_path / "run.json"
    save_run(Run(), path)
    delete_save(str(path))
    assert not path.exists()


def test_delete_keeps_folder_and_other_files(tmp_path):
    path = tmp_path / "run.json"
    other = tmp_path / "slot2.json"
    save_run(Run(), path)
    save_run(Run(), other)
    delete_save(path)
    assert tmp_path.exists()
    assert other.exists()
