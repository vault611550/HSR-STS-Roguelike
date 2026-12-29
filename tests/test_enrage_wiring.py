import random

from core.content import MAP_DATA, make_encounter
from core.policies import greedy_policy
from core.run import Run
from core.simulation import simulate_run
from ui.cli import play_run

TIMED_MAP = [[{"type": "elite", "encounter": "easy", "time_limit": 123}]]


def test_start_battle_passes_enrage_time():
    run, rng = Run(), random.Random(0)
    battle = run.start_battle(make_encounter("easy"), rng, enrage_time=500)
    assert battle.enrage_time == 500
    assert run.start_battle(make_encounter("easy"), rng).enrage_time is None


def test_simulate_run_uses_node_time_limit(monkeypatch):
    monkeypatch.setitem(MAP_DATA, "timed", TIMED_MAP)
    limits = []
    simulate_run(seed=0, map_name="timed",
                 on_battle=lambda node_type, battle: limits.append(battle.enrage_time))
    assert limits == [123]


def test_play_run_uses_node_time_limit(monkeypatch):
    monkeypatch.setitem(MAP_DATA, "timed", TIMED_MAP)
    limits = set()

    def policy(battle):
        limits.add(battle.enrage_time)
        return greedy_policy(battle)

    play_run(seed=0, map_name="timed", policy=policy, print_fn=lambda *a: None)
    assert limits == {123}
