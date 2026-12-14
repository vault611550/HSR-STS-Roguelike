import random
from core.battle import Battle, BattleResult
from core.card import Card
from core.deck import Deck
from core.enemy import Enemy
from core.entity import Entity

HIT = Card("打", 0, [{"type": "damage", "value": 5}])


def skip(battle):
    return None   # 玩家回合直接結束


def make_battle(enemy_hp=100, player_hp=80):
    # 玩家速度 100、敵人速度 50:行動順序 玩家(100)、玩家(200)、敵人(200)、玩家(300)...
    player = Entity("你", player_hp, 100)
    enemy = Enemy("史萊姆", enemy_hp, 50, attack=HIT)
    battle = Battle(player, [enemy], deck=Deck([], random.Random(0)))
    return battle, player, enemy


def act_until(battle, unit):
    while battle.step(skip) is not unit:
        pass


def test_poison_ticks_at_start_of_enemy_action():
    battle, player, enemy = make_battle()
    enemy.add_status("poison", 3)
    act_until(battle, enemy)
    assert enemy.hp == 97
    assert enemy.get_status("poison") == 2
    assert player.hp == 75               # 毒發之後敵人仍然行動
    assert battle.last_poison_loss == 3


def test_poison_can_kill_enemy_before_it_acts():
    battle, player, enemy = make_battle(enemy_hp=3)
    enemy.add_status("poison", 5)
    act_until(battle, enemy)
    assert not enemy.is_alive
    assert player.hp == 80               # 死者不行動
    assert battle.result is BattleResult.WON


def test_poison_can_kill_player():
    battle, player, enemy = make_battle(player_hp=2)
    player.add_status("poison", 5)
    assert battle.step(skip) is player
    assert not player.is_alive
    assert battle.result is BattleResult.LOST


def test_vulnerable_counts_down_per_enemy_action():
    battle, player, enemy = make_battle()
    enemy.add_status("vulnerable", 2)
    act_until(battle, enemy)
    assert enemy.get_status("vulnerable") == 1
    act_until(battle, enemy)
    assert "vulnerable" not in enemy.statuses


def test_vulnerable_on_player_counts_down_after_player_turn():
    battle, player, enemy = make_battle()
    player.add_status("vulnerable", 1)
    assert battle.step(skip) is player
    assert "vulnerable" not in player.statuses


def test_last_poison_loss_is_zero_without_poison():
    battle, player, enemy = make_battle()
    battle.step(skip)
    assert battle.last_poison_loss == 0
