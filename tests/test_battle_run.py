import random
import pytest
from core.battle import Battle, BattleResult
from core.card import Card
from core.deck import Deck
from core.enemy import Enemy
from core.entity import Entity
from core.policies import greedy_policy

BITE = Card("咬", 0, [{"type": "damage", "value": 5}])
IDLE = Card("摸魚", 0, [{"type": "damage", "value": 0}])


def strikes(n):
    return [Card("打擊", 1, [{"type": "damage", "value": 6}]) for _ in range(n)]


def make_battle(player_hp=80, player_speed=100, enemy_hp=20, enemy_speed=50,
                enemy_attack=BITE, seed=0):
    player = Entity("你", player_hp, player_speed)
    enemy = Enemy("史萊姆", enemy_hp, enemy_speed, attack=enemy_attack)
    deck = Deck(strikes(10), random.Random(seed))
    return Battle(player, [enemy], deck=deck), player, enemy


def test_step_returns_actors_in_timeline_order():
    battle, player, enemy = make_battle()
    skip = lambda b: None   # 玩家回合直接結束
    assert battle.step(skip) is player
    assert battle.step(skip) is player   # 100 時平手,玩家先
    assert battle.step(skip) is enemy
    assert battle.deck.hand == []        # 迴圈有負責棄牌


def test_run_can_win():
    battle, player, enemy = make_battle()
    assert battle.run(greedy_policy) is BattleResult.WON
    assert not enemy.is_alive
    assert player.is_alive


def test_run_can_lose():
    battle, player, enemy = make_battle(
        player_hp=5, player_speed=100, enemy_hp=1000, enemy_speed=100)
    assert battle.run(greedy_policy) is BattleResult.LOST
    assert not player.is_alive


def test_run_stops_at_max_actions():
    # 雙方都打不死對方 -> 不會無限迴圈
    battle, _, _ = make_battle(enemy_attack=IDLE)
    with pytest.raises(RuntimeError):
        battle.run(lambda b: None, max_actions=50)


def test_same_seed_gives_same_battle():
    def final_hp(seed):
        battle, player, enemy = make_battle(seed=seed)
        battle.run(greedy_policy)
        return player.hp, enemy.hp, battle.timeline.now
    assert final_hp(7) == final_hp(7)
