import random
from core.battle import Battle
from core.card import Card
from core.content import make_goblin, make_slime, make_wolf, CARDS, SLIME_ATTACK, WOLF_BITE, WOLF_HOWL
from core.deck import Deck
from core.entity import Entity
from ui.cli import (format_enemy_action, format_intents, format_move,
                    make_human_policy, play)

STRIKE = Card("打擊", 1, [{"type": "damage", "value": 6}])


def scripted(*answers):
    it = iter(answers)
    return lambda prompt="": next(it)


def make_turn(enemies):
    player = Entity("你", 80, 100)
    battle = Battle(player, enemies, deck=Deck([STRIKE], random.Random(0)))
    battle.start_player_turn()
    return battle


def test_format_move():
    assert format_move(SLIME_ATTACK) == "撞擊(傷害6)"
    assert format_move(WOLF_HOWL) == "嚎叫(延後20%)"


def test_format_intents_one_line_per_enemy():
    battle = make_turn([make_slime(), make_wolf()])
    assert format_intents(battle) == ["  史萊姆 → 撞擊(傷害6)", "  狼 → 咬(傷害5)"]


def test_dead_enemy_has_no_intent_line():
    slime, goblin = make_slime(), make_goblin()
    battle = make_turn([slime, goblin])
    slime.take_damage(999)
    assert format_intents(battle) == ["  哥布林 → 匕首(傷害4)"]


def test_blank_line_separates_battlefield_and_hand():
    lines = []
    make_human_policy(scripted("0", "y"), lines.append)(make_turn([make_slime()]))
    energy_index = lines.index("能量 3/3")
    assert lines[energy_index - 1] == ""
    assert any(line.startswith("  史萊姆 →") for line in lines[:energy_index])


def test_format_enemy_action_with_and_without_loss():
    wolf = make_wolf()
    assert format_enemy_action(wolf, WOLF_BITE, 5) == "狼 使用 咬(傷害5),你損失 5 血"
    assert format_enemy_action(wolf, WOLF_HOWL, 0) == "狼 使用 嚎叫(延後20%)"


def fake_input_always_end_turn(prompt=""):
    return "y" if "確定" in prompt else "0"


def test_play_prints_move_name_and_loss():
    lines = []
    play(seed=0, input_fn=fake_input_always_end_turn, print_fn=lines.append)
    # 哥布林速度 110,第一個行動
    assert "哥布林 使用 匕首(傷害4),你損失 4 血" in lines
