import random

from core.content import make_encounter
from core.run import Run
from core.statuses import ENRAGE, WEAK
from ui.cli import (_run_battle, format_enrage, format_intents, format_unit,
                    make_human_policy)


def make_battle(enrage_time=None):
    return Run().start_battle(make_encounter("boss_wolf_king"), random.Random(0),
                              enrage_time=enrage_time)


def show_once(battle, policy, out):
    """呼叫一次 policy(結束回合並確認),回傳這次印出的內容。"""
    out.clear()
    policy(battle)
    return "\n".join(out)


def make_policy(out):
    answers = {"選擇手牌編號:": "0"}
    return make_human_policy(lambda prompt: answers.get(prompt, "y"), out.append)


def test_enraged_unit_and_intent_show_actual_damage():
    battle = make_battle(800)
    enemy = battle.enemies[0]
    enemy.add_status(ENRAGE, 1)
    assert "[狂暴1]" in format_unit(enemy)
    assert format_intents(battle) == ["  狼王 → 撕咬(傷害15)"]
    enemy.add_status(WEAK, 1)
    assert format_intents(battle) == ["  狼王 → 撕咬(傷害11)"]


def test_countdown_shown_from_level_zero():
    battle = make_battle(800)
    battle.timeline.now = 730
    assert format_enrage(battle) == "狂暴 0 級,距離下一級 70"
    out = []
    battle.start_player_turn()
    assert "狂暴 0 級" in show_once(battle, make_policy(out), out)


def test_no_countdown_without_time_limit():
    battle, out = make_battle(), []
    battle.start_player_turn()
    assert "狂暴" not in show_once(battle, make_policy(out), out)


def test_level_up_announced_once():
    battle, out = make_battle(800), []
    battle.timeline.now = 860
    battle.start_player_turn()
    policy = make_policy(out)
    assert "!! 敵人進入狂暴 1 級:傷害 +25%" in show_once(battle, policy, out)
    assert "!!" not in show_once(battle, policy, out)


def test_action_message_uses_damage_before_weak_expires():
    battle, out = make_battle(), []
    enemy = battle.enemies[0]
    enemy.add_status(WEAK, 1)
    _run_battle(battle, lambda b: None, out.append)
    assert any("狼王 使用 撕咬(傷害9)" in line for line in out)
