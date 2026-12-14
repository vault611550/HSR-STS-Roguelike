import random
from core.battle import Battle, BattleResult
from core.content import make_starter_deck, make_wolf
from core.deck import Deck
from core.entity import Entity
from core.policies import greedy_policy


def test_wolf_stats_and_move_cycle():
    wolf = make_wolf()
    assert (wolf.name, wolf.max_hp, wolf.speed) == ("狼", 24, 90)
    assert [m.name for m in wolf.moves] == ["咬", "咬", "嚎叫"]


def test_wolf_cycle_damages_then_howl_does_not():
    player = Entity("你", 80, 100)
    wolf = make_wolf()
    battle = Battle(player, [wolf])
    battle.enemy_act(wolf)
    battle.enemy_act(wolf)
    assert player.hp == 70      # 兩次咬
    battle.enemy_act(wolf)      # 嚎叫
    assert player.hp == 70      # 嚎叫不扣血
    assert wolf.intent.name == "咬"   # 循環回第一招


def test_howl_delays_the_player():
    player = Entity("你", 80, 100)
    wolf = make_wolf()
    battle = Battle(player, [wolf])
    battle.next_actor()             # 玩家先動:now=100,玩家剩 100,狼剩 100/9
    wolf.advance_move()
    wolf.advance_move()             # 下一招是嚎叫
    assert wolf.intent.name == "嚎叫"
    battle.enemy_act(wolf)          # 玩家 20% × 100 = 20:100 -> 120
    order = battle.timeline.peek_order(3)
    assert [u.name for _, u in order] == ["狼", "你", "狼"]
    assert order[1][0] == 220       # now(100) + 120


def test_greedy_policy_beats_a_lone_wolf():
    for seed in range(20):
        player = Entity("你", 80, 100)
        battle = Battle(player, [make_wolf()],
                        deck=Deck(make_starter_deck(), random.Random(seed)))
        assert battle.run(greedy_policy) is BattleResult.WON, f"seed={seed}"
