"""5-4b:戰鬥指標計數(受到傷害、回血量、玩家回合數)。"""
import random

from core.battle import Battle
from core.content import make_slime
from core.deck import Deck
from core.entity import Entity


def make_battle() -> Battle:
    return Battle(Entity("你", 80, 100), [make_slime()], deck=Deck([], random.Random(0)))


def test_damage_taken_excludes_overkill():
    unit = Entity("u", 10, 100)
    unit.take_damage(4)
    unit.take_damage(99)
    assert unit.damage_taken == 10


def test_healed_counts_actual_amount_only():
    unit = Entity("u", 10, 100)
    unit.take_damage(3)
    unit.heal(8)
    assert unit.healed == 3


def test_poison_counts_as_damage_taken():
    battle = make_battle()
    battle.player.add_status("poison", 3)
    battle.step(lambda b: None)   # 玩家速度較快,第一個行動
    assert battle.player.damage_taken == 3


def test_player_turns_only_counts_player_actions():
    battle = make_battle()
    assert battle.player_turns == 0
    actors = [battle.step(lambda b: None) for _ in range(5)]
    assert battle.player_turns == sum(a is battle.player for a in actors)
    assert battle.player_turns < 5
