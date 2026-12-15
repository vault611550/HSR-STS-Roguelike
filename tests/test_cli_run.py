from core.battle import BattleResult
from ui.cli import play, play_run


def silent(*args):
    pass


def fake_input_always_end_turn(prompt=""):
    """選牌時一律結束回合;被問到確認時回答 y。"""
    return "y" if "確定" in prompt else "0"


def test_run_ends_when_player_dies_in_first_battle():
    lines = []
    run = play_run(seed=0, encounters=["easy", "trio"],
                   input_fn=fake_input_always_end_turn, print_fn=lines.append)
    assert run.is_over and run.battles_won == 0
    assert any("第 1/2 場" in line for line in lines)
    assert not any("第 2/2 場" in line for line in lines)   # 第二場沒開打
    assert any(line.startswith("Run 結束") for line in lines)


def test_play_still_works_and_prints_result():
    lines = []
    result = play(seed=0, input_fn=fake_input_always_end_turn, print_fn=lines.append)
    assert result is BattleResult.LOST
    assert lines[-1] == "戰鬥結果:失敗"


def test_run_with_no_encounters_is_an_immediate_clear():
    lines = []
    run = play_run(seed=0, encounters=[], input_fn=silent, print_fn=lines.append)
    assert run.battles_won == 0 and not run.is_over
    assert lines[-1].startswith("通關")


def test_same_seed_gives_same_output():
    def output(seed):
        lines = []
        play_run(seed=seed, encounters=["easy"],
                 input_fn=fake_input_always_end_turn, print_fn=lines.append)
        return lines
    assert output(3) == output(3)
