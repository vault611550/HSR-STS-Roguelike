# """Run.from_dict:還原與驗證。"""
import json
import random

import pytest

from core.content import MAP_DATA
from core.run import Run

LAYERS = len(MAP_DATA["act1"])


def make_data(**changes):
    data = Run().to_dict()
    data.update(changes)
    return data


# ---- 來回轉換 ----

def test_roundtrip_default_run():
    run = Run()
    assert Run.from_dict(run.to_dict()) == run


def test_roundtrip_with_progress_relic_and_pending_reward():
    run = Run()
    rng = random.Random(0)
    run.hp = 37
    run.battles_won = 3
    run.node_index = 4
    run.grant_relic(rng)
    run.offer_rewards(rng)
    assert Run.from_dict(run.to_dict()) == run


def test_roundtrip_through_json_text():
    run = Run()
    run.offer_rewards(random.Random(1))
    text = json.dumps(run.to_dict(), ensure_ascii=False)
    assert Run.from_dict(json.loads(text)) == run


def test_from_dict_does_not_share_lists_with_data():
    data = make_data(reward_offer=["打擊", "小刀"])
    run = Run.from_dict(data)
    data["deck"].append("連擊")
    data["reward_offer"].clear()
    assert len(run.deck) == 10
    assert run.reward_offer == ["打擊", "小刀"]


def test_node_index_equal_to_layers_means_cleared():
    run = Run.from_dict(make_data(node_index=LAYERS))
    assert run.is_cleared


# ---- 結構錯誤 ----

@pytest.mark.parametrize("bad", [None, [], "run"])
def test_non_dict_is_rejected(bad):
    with pytest.raises(ValueError, match="dict"):
        Run.from_dict(bad)


@pytest.mark.parametrize("version", [0, 2, "1", True])
def test_unsupported_version_is_rejected(version):
    with pytest.raises(ValueError, match="版本"):
        Run.from_dict(make_data(version=version))


def test_unknown_field_is_rejected():
    with pytest.raises(ValueError, match="未知欄位"):
        Run.from_dict(make_data(gold=100))


@pytest.mark.parametrize("key", list(Run().to_dict()))
def test_missing_field_is_rejected(key):
    data = make_data()
    del data[key]
    with pytest.raises(ValueError):
        Run.from_dict(data)


# ---- 型別錯誤(訊息要指出欄位名)----

@pytest.mark.parametrize("key, value", [
    ("max_hp", "80"),
    ("speed", 1.5),
    ("post_battle_heal_percent", True),
    ("hp", True),
    ("hp", 50.5),
    ("battles_won", "0"),
    ("node_index", None),
    ("map_name", 3),
    ("deck", "打擊"),
    ("deck", [1]),
    ("relics", None),
    ("reward_offer", "打擊"),
])
def test_wrong_type_is_rejected(key, value):
    with pytest.raises(ValueError, match=key):
        Run.from_dict(make_data(**{key: value}))


# ---- 內容錯誤 ----

@pytest.mark.parametrize("key, value", [
    ("max_hp", 0),
    ("speed", 0),
    ("post_battle_heal_percent", 101),
    ("deck", []),
    ("deck", ["不存在的卡"]),
    ("map_name", "nowhere"),
    ("relics", ["不存在的遺物"]),
    ("relics", ["懷錶", "懷錶"]),
    ("hp", 0),            # 已死亡的 run 不能讀回來
    ("hp", 81),           # 超過 max_hp
    ("battles_won", -1),
    ("node_index", -1),
    ("node_index", LAYERS + 1),
    ("reward_offer", ["不存在的卡"]),
    ("reward_offer", ["打擊", "打擊"]),
    ("reward_offer", ["打擊", "小刀", "連擊", "重擊"]),   # 超過 REWARD_COUNT
])
def test_invalid_content_is_rejected(key, value):
    with pytest.raises(ValueError):
        Run.from_dict(make_data(**{key: value}))
