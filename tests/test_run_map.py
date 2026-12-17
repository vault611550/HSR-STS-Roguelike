import random

import pytest

from core.run import Run


def test_new_run_starts_at_first_layer():
    run = Run()
    assert (run.map_name, run.node_index) == ("act1", 0)
    assert run.current_choices() == [{"type": "battle", "encounter": "easy"}]
    assert not run.is_cleared


def test_unknown_map_raises():
    with pytest.raises(ValueError):
        Run(map_name="不存在")


def test_third_layer_offers_two_choices():
    run = Run()
    run.advance_node()
    run.advance_node()
    assert [n["type"] for n in run.current_choices()] == ["rest", "elite"]


def test_choices_are_copies():
    run = Run()
    run.current_choices()[0]["type"] = "rest"
    assert run.current_choices()[0]["type"] == "battle"


def test_advance_until_cleared():
    run = Run()
    for _ in range(4):
        assert not run.is_cleared
        run.advance_node()
    assert run.is_cleared


def test_cleared_run_rejects_map_actions():
    run = Run()
    for _ in range(4):
        run.advance_node()
    with pytest.raises(RuntimeError):
        run.current_choices()
    with pytest.raises(RuntimeError):
        run.advance_node()


def test_cannot_advance_when_over():
    run = Run()
    run.hp = 0
    with pytest.raises(RuntimeError):
        run.advance_node()


def test_cannot_advance_with_pending_reward():
    run = Run()
    run.offer_rewards(random.Random(0))
    with pytest.raises(RuntimeError):
        run.advance_node()
    run.skip_reward()
    run.advance_node()
    assert run.node_index == 1
