import json

import pytest

from core.content import MAP_DATA
from core.loader import load_maps

ENCOUNTERS = {"e": ["slime"]}
BATTLE = {"type": "battle", "encounter": "e"}


def load(tmp_path, layers):
    path = tmp_path / "maps.json"
    path.write_text(json.dumps({"test": layers}), encoding="utf-8")
    return load_maps(ENCOUNTERS, path)


@pytest.mark.parametrize("node_type", ["elite", "boss"])
def test_time_limit_allowed_on_elite_and_boss(tmp_path, node_type):
    node = {"type": node_type, "encounter": "e", "time_limit": 500}
    assert load(tmp_path, [[node]])["test"][0][0]["time_limit"] == 500


@pytest.mark.parametrize("node", [
    {"type": "battle", "encounter": "e", "time_limit": 500},
    {"type": "rest", "time_limit": 500},
    {"type": "elite", "encounter": "e", "time_limit": 0},
    {"type": "elite", "encounter": "e", "time_limit": -1},
    {"type": "elite", "encounter": "e", "time_limit": 1.5},
    {"type": "elite", "encounter": "e", "time_limit": True},
])
def test_bad_time_limit(tmp_path, node):
    with pytest.raises(ValueError, match="time_limit"):
        load(tmp_path, [[node], [BATTLE]])


def test_act1_time_limits():
    limits = {node["type"]: node.get("time_limit")
              for layer in MAP_DATA["act1"] for node in layer}
    assert limits == {"battle": None, "rest": None, "elite": 650, "boss": 800}
