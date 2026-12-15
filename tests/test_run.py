import random
import pytest
from core.battle import BattleResult
from core.content import CARD_DATA, make_encounter
from core.policies import greedy_policy
from core.run import Run


def rng():
    return random.Random(0)


def start(run):
    return run.start_battle(make_encounter("easy"), rng())


def win_quickly(run, player_damage=0):
    """不實際打,直接讓敵人全死;可指定玩家受到多少傷害。"""
    battle = start(run)
    for enemy in battle.enemies:
        enemy.take_damage(999)
    if player_damage:
        battle.player.take_damage(player_damage)
    return battle


def test_defaults_use_starter_deck():
    run = Run()
    assert (run.hp, run.max_hp, run.battles_won) == (80, 80, 0)
    assert len(run.deck) == 10
    assert run.post_battle_heal_percent == 0
    assert not run.is_over


def test_invalid_settings():
    for kwargs in ({"max_hp": 0}, {"speed": 0}, {"deck": []},
                   {"deck": ["不存在"]}, {"post_battle_heal_percent": -1},
                   {"post_battle_heal_percent": 101}):
        with pytest.raises(ValueError):
            Run(**kwargs)


def test_make_player_uses_current_hp():
    run = Run()
    run.hp = 33
    player = run.make_player()
    assert (player.hp, player.max_hp) == (33, 80)


def test_make_deck_creates_independent_cards():
    run = Run(deck=["打擊", "打擊", "打擊"])
    cards = run.make_deck(rng()).draw_pile
    assert [c.name for c in cards] == ["打擊"] * 3
    assert len({id(c) for c in cards}) == 3
    assert run.deck == ["打擊", "打擊", "打擊"]   # Run 仍只存卡名


def test_win_carries_hp_back_to_run():
    run = Run()
    battle = start(run)
    assert battle.run(greedy_policy) is BattleResult.WON
    assert run.finish_battle(battle) is BattleResult.WON
    assert run.hp == battle.player.hp
    assert run.battles_won == 1


def test_next_battle_starts_with_carried_hp():
    run = Run()
    run.finish_battle(win_quickly(run, player_damage=20))
    assert run.hp == 60
    assert start(run).player.hp == 60


def test_lost_battle_ends_run():
    run = Run(max_hp=1)
    battle = start(run)   # 哥布林速度 110,先出手,一擊致命
    assert battle.run(greedy_policy) is BattleResult.LOST
    run.finish_battle(battle)
    assert run.hp == 0 and run.is_over
    assert run.battles_won == 0


def test_post_battle_heal():
    run = Run(post_battle_heal_percent=10)
    run.finish_battle(win_quickly(run, player_damage=30))
    assert run.hp == 50 + 8        # 80 * 10 // 100 = 8


def test_post_battle_heal_is_capped_at_max_hp():
    run = Run(post_battle_heal_percent=100)
    run.finish_battle(win_quickly(run, player_damage=10))
    assert run.hp == 80


def test_statuses_do_not_carry_over():
    run = Run()
    battle = win_quickly(run)
    battle.player.add_status("poison", 3)
    run.finish_battle(battle)
    assert run.make_player().statuses == {}


def test_cannot_start_battle_when_over():
    run = Run()
    run.hp = 0
    with pytest.raises(RuntimeError):
        start(run)


def test_finish_ongoing_battle_raises():
    run = Run()
    with pytest.raises(RuntimeError):
        run.finish_battle(start(run))


def test_battles_won_counts():
    run = Run()
    run.finish_battle(win_quickly(run))
    run.finish_battle(win_quickly(run))
    assert run.battles_won == 2
