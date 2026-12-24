"""5-4b:模擬器的每場戰鬥紀錄。"""
from core.simulation import prefer_elite, simulate_run
from core.stats import record_run


def test_one_record_per_battle_layer():
    record = record_run(0, route_policy=prefer_elite)
    assert [b.node_type for b in record.battles] == [t for t in record.path if t != "rest"]
    assert all(b.turns > 0 and b.time > 0 for b in record.battles)


def test_hp_adds_up_across_each_battle():
    record = record_run(0, route_policy=prefer_elite)
    hp_after = record.layer_hp[1:] + [record.final_hp]
    battles = iter(record.battles)
    for before, after, node_type in zip(record.layer_hp, hp_after, record.path):
        if node_type != "rest":
            b = next(battles)
            assert before - b.damage_taken + b.healed == after


def test_lost_battle_is_recorded():
    record = record_run(0, policy=lambda battle: None)
    assert not record.cleared
    assert len(record.battles) == 1
    assert record.battles[0].damage_taken == 80


def test_callback_does_not_change_result():
    calls = []
    with_callback = simulate_run(seed=0, on_battle=lambda t, b: calls.append(t))
    assert calls
    assert with_callback.hp == simulate_run(seed=0).hp
