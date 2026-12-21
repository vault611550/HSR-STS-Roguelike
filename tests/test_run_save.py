# """Run.to_dict:序列化成純資料。"""
import json
import random

from core.run import SAVE_VERSION, Run

EXPECTED_KEYS = {
    "version", "max_hp", "speed", "deck", "post_battle_heal_percent",
    "map_name", "relics", "hp", "battles_won", "node_index", "reward_offer",
}


def test_to_dict_has_all_fields_and_version():
    data = Run().to_dict()
    assert set(data) == EXPECTED_KEYS
    assert data["version"] == SAVE_VERSION


def test_to_dict_default_values():
    data = Run().to_dict()
    assert data["hp"] == data["max_hp"] == 80
    assert len(data["deck"]) == 10
    assert data["map_name"] == "act1"
    assert data["node_index"] == 0
    assert data["battles_won"] == 0
    assert data["relics"] == []
    assert data["reward_offer"] == []


def test_to_dict_reflects_current_state():
    run = Run()
    rng = random.Random(0)
    run.hp = 50
    run.battles_won = 2
    run.node_index = 3
    relic = run.grant_relic(rng)
    offer = run.offer_rewards(rng)
    data = run.to_dict()
    assert data["hp"] == 50
    assert data["battles_won"] == 2
    assert data["node_index"] == 3
    assert data["relics"] == [relic]
    assert data["reward_offer"] == offer   # 待處理的獎勵也要存得下去


def test_to_dict_returns_copies_of_lists():
    run = Run()
    run.offer_rewards(random.Random(0))
    data = run.to_dict()
    data["deck"].append("不存在的卡")
    data["relics"].append("不存在的遺物")
    data["reward_offer"].clear()
    assert "不存在的卡" not in run.deck
    assert run.relics == []
    assert len(run.reward_offer) == 3


def test_to_dict_is_json_serializable():
    run = Run()
    run.offer_rewards(random.Random(0))
    data = run.to_dict()
    assert json.loads(json.dumps(data)) == data   # 中文卡名也能來回轉換
