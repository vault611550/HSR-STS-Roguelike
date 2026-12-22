import pytest

from core.policies import greedy_policy
from core.run import starter_deck_names
from core.simulation import (prefer_elite, prefer_rest, simulate_run,
                             skip_all, take_random)
from ui.cli import play_run


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_run_ends(seed):
    run = simulate_run(seed)
    assert run.is_cleared or run.is_over
    assert run.reward_offer == []


def test_same_seed_same_result():
    assert simulate_run(7).to_dict() == simulate_run(7).to_dict()


@pytest.mark.parametrize("seed", [0, 1, 2])
@pytest.mark.parametrize("route_policy, route_input",
                         [(prefer_rest, "1"), (prefer_elite, "2")])
def test_matches_play_run(seed, route_policy, route_input):
    """同 seed、同樣的選擇,模擬結果要和 CLI 完全一致。"""
    def input_fn(prompt):
        return "0" if "獎勵" in prompt else route_input

    expected = play_run(seed=seed, policy=greedy_policy, input_fn=input_fn,
                        print_fn=lambda *args: None)
    actual = simulate_run(seed, route_policy=route_policy,
                          reward_policy=skip_all)
    assert actual.to_dict() == expected.to_dict()


def test_skip_all_keeps_starter_deck():
    assert simulate_run(0, reward_policy=skip_all).deck == starter_deck_names()


def test_take_random_grows_deck():
    run = simulate_run(0, reward_policy=take_random)
    assert len(run.deck) > len(starter_deck_names())


def test_starting_relics():
    assert "懷錶" in simulate_run(0, relics=["懷錶"]).relics


def test_loss_stops_at_death_floor():
    def do_nothing(battle):
        return None

    run = simulate_run(0, policy=do_nothing)
    assert run.is_over
    assert not run.is_cleared
    assert run.battles_won == 0
    assert run.node_index == 0


def test_invalid_route_raises():
    with pytest.raises(ValueError):
        simulate_run(0, route_policy=lambda run, choices: {"type": "rest"})
