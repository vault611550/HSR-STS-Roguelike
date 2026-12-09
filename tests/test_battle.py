import pytest
from core.battle import Battle, BattleResult
from core.card import Card
from core.entity import Entity

NUKE = Card("重擊", 1, [{"type": "damage", "value": 99}])


def make_battle():
    player = Entity("你", 80, 100)
    slow = Entity("史萊姆", 20, 50)
    fast = Entity("哥布林", 15, 80)
    return Battle(player, [slow, fast]), player, slow, fast


def test_actor_order_follows_speed():
    battle, player, slow, fast = make_battle()
    # 行動距離:你 100、哥布林 125、史萊姆 200
    assert battle.next_actor() is player
    assert battle.next_actor() is fast


def test_killed_enemy_leaves_timeline():
    battle, player, slow, fast = make_battle()
    battle.use_card(NUKE, player, fast)
    actors = [battle.next_actor() for _ in range(6)]
    assert not any(a is fast for a in actors)
    assert any(a is slow for a in actors)


def test_same_name_enemies_are_distinguished():
    player = Entity("你", 80, 100)
    s1 = Entity("史萊姆", 20, 50)
    s2 = Entity("史萊姆", 20, 50)   # 與 s1 的欄位完全相同
    battle = Battle(player, [s1, s2])
    battle.use_card(NUKE, player, s1)
    actors = [battle.next_actor() for _ in range(4)]
    assert any(a is s2 for a in actors)
    assert not any(a is s1 for a in actors)


def test_win_when_all_enemies_dead():
    battle, player, slow, fast = make_battle()
    assert battle.result is BattleResult.ONGOING
    battle.use_card(NUKE, player, slow)
    assert battle.result is BattleResult.ONGOING
    battle.use_card(NUKE, player, fast)
    assert battle.result is BattleResult.WON
    with pytest.raises(RuntimeError):
        battle.next_actor()


def test_lose_when_player_dead():
    battle, player, slow, fast = make_battle()
    battle.use_card(NUKE, slow, player)   # 敵人打玩家
    assert battle.result is BattleResult.LOST
    with pytest.raises(RuntimeError):
        battle.next_actor()


def test_invalid_use_card():
    battle, player, slow, fast = make_battle()
    battle.use_card(NUKE, player, fast)
    with pytest.raises(ValueError):
        battle.use_card(NUKE, player, fast)   # 目標已死亡
    with pytest.raises(ValueError):
        battle.use_card(NUKE, fast, player)   # 出牌者已死亡
