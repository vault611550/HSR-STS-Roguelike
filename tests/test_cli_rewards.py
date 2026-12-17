import random
from core.content import MAP_DATA
from core.policies import greedy_policy
from core.run import Run
from ui.cli import _choose_reward, play_run


def silent(*args):
    pass


def scripted(*answers):
    it = iter(answers)
    return lambda prompt="": next(it)


def test_choose_reward_takes_the_selected_card():
    expected = Run().offer_rewards(random.Random(0))
    run = Run()
    name = _choose_reward(run, random.Random(0), scripted("2"), silent)
    assert name == expected[1]
    assert run.deck[-1] == expected[1] and len(run.deck) == 11


def test_choose_reward_zero_skips():
    run = Run()
    assert _choose_reward(run, random.Random(0), scripted("0"), silent) is None
    assert len(run.deck) == 10 and run.reward_offer == []


def test_choose_reward_rejects_invalid_input_then_retries():
    lines = []
    run = Run()
    _choose_reward(run, random.Random(0), scripted("x", "9", "1"), lines.append)
    assert "無效的編號" in lines
    assert len(run.deck) == 11


def test_reward_offered_after_each_win_except_the_last(monkeypatch):
    battle = {"type": "battle", "encounter": "easy"}
    monkeypatch.setitem(MAP_DATA, "test", [[battle], [battle]])
    lines = []
    run = play_run(seed=0, map_name="test",
                   input_fn=lambda prompt="": "1", print_fn=lines.append,
                   policy=greedy_policy)
    assert run.battles_won == 2
    assert len(run.deck) == 11   # 只有第一場後拿到獎勵
    assert sum(1 for line in lines if line.startswith("戰鬥獎勵")) == 1
    assert lines[-1].startswith("通關")
