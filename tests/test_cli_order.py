import random
from core.battle import Battle
from core.card import Card
from core.deck import Deck
from core.enemy import Enemy
from core.entity import Entity
from ui.cli import format_order, make_human_policy

STRIKE = Card("打擊", 1, [{"type": "damage", "value": 6}])


def scripted(*answers):
    it = iter(answers)
    return lambda prompt="": next(it)


def make_turn():
    player = Entity("你", 80, 100)
    enemies = [Enemy("史萊姆", 30, 60), Enemy("哥布林", 18, 110)]
    battle = Battle(player, enemies, deck=Deck([STRIKE], random.Random(0)))
    battle.start_player_turn()
    return battle


def test_format_order_lists_names_with_arrows():
    text = format_order(make_turn())
    assert text.startswith("接下來:")
    assert text.count("→") >= 4   # 至少 5 個行動


def test_policy_prints_order_line_each_prompt():
    lines = []
    make_human_policy(scripted("0", "y"), lines.append)(make_turn())
    assert any(line.startswith("接下來:") for line in lines)
