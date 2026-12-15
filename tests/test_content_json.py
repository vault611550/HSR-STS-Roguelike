from core.content import (CARDS, STARTER_DECK, make_goblin, make_slime,
                          make_wolf)
from core.loader import load_cards


def test_cards_come_from_json():
    assert set(CARDS) == {"小刀", "打擊", "連擊", "重擊", "猛攻", "包紮",
                          "回復", "疾走", "淬毒", "破甲", "震懾"}


def test_starter_deck_matches_json():
    assert sum(STARTER_DECK.values()) == 10
    assert STARTER_DECK["打擊"] == 2 and STARTER_DECK["震懾"] == 1


def test_enemy_factories_match_data():
    slime, goblin, wolf = make_slime(), make_goblin(), make_wolf()
    assert (slime.name, slime.max_hp, slime.speed) == ("史萊姆", 30, 60)
    assert [m.name for m in goblin.moves] == ["匕首", "威嚇"]
    assert [m.name for m in wolf.moves] == ["咬", "咬", "嚎叫"]


def test_loading_does_not_depend_on_working_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert len(load_cards()) == 11
