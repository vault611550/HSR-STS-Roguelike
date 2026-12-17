import random

import pytest

from core.run import Run


def at_rest_layer(hp=40):
    """前進到第 3 層(有休息節點),並指定目前血量"""
    run = Run()
    run.advance_node()
    run.advance_node()
    run.hp = hp
    return run


def test_rest_heals_and_advances():
    run = at_rest_layer(40)
    assert run.rest() == 24          # 80 * 30 // 100
    assert (run.hp, run.node_index) == (64, 3)


def test_rest_is_capped_at_max_hp():
    run = at_rest_layer(70)
    assert run.rest() == 10
    assert run.hp == 80


def test_cannot_rest_twice():
    run = at_rest_layer()
    run.rest()
    with pytest.raises(RuntimeError):
        run.rest()


def test_cannot_rest_without_rest_node():
    run = Run()
    run.hp = 40
    with pytest.raises(RuntimeError):
        run.rest()
    assert (run.hp, run.node_index) == (40, 0)


@pytest.mark.parametrize("blocker", ["over", "reward"])
def test_blocked_rest_changes_nothing(blocker):
    run = at_rest_layer()
    if blocker == "over":
        run.hp = 0
    else:
        run.offer_rewards(random.Random(0))
    before = (run.hp, run.node_index)
    with pytest.raises(RuntimeError):
        run.rest()
    assert (run.hp, run.node_index) == before
