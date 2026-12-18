import random

from core.battle import Battle, BattleResult
from core.card import Card
from core.content import make_enemy
from core.deck import Deck
from core.enemy import Enemy
from core.entity import Entity
from core.events import BATTLE_START, ENEMY_DIED, PLAYER_TURN_START
from core.loader import load_relics
from core.relics import attach_relics

HIT = Card("打", 0, [{"type": "damage", "value": 5}])
KILL = Card("斬", 0, [{"type": "damage", "value": 999}])


def skip(battle):
    return None


def make_battle(enemies=None, cards=()):
    player = Entity("你", 80, 100)
    enemies = enemies or [Enemy("史萊姆", 100, 50, attack=HIT)]
    battle = Battle(player, enemies, deck=Deck(list(cards), random.Random(0)))
    return battle, player, enemies


def record(battle, *events):
    calls = []
    for event in events:
        battle.events.subscribe(event, lambda e, p: calls.append((e, p)))
    return calls


def test_new_battle_has_event_bus_and_empty_log():
    battle, _, _ = make_battle()
    assert battle.trigger_log == []
    battle.events.emit(BATTLE_START)   # 不丟例外即可


def test_construction_does_not_emit_battle_start():
    battle, _, _ = make_battle()
    calls = record(battle, BATTLE_START)
    assert calls == []


def test_battle_start_emitted_once_on_first_step():
    battle, _, _ = make_battle()
    calls = record(battle, BATTLE_START)
    battle.step(skip)
    battle.step(skip)
    battle.step(skip)
    assert [e for e, _ in calls] == [BATTLE_START]


def test_battle_start_emitted_before_time_advances():
    battle, _, _ = make_battle()
    seen = []
    battle.events.subscribe(BATTLE_START, lambda e, p: seen.append(battle.timeline.now))
    battle.step(skip)
    assert seen == [0]


def test_step_on_finished_battle_does_not_emit():
    battle, player, _ = make_battle()
    player.take_damage(80)
    calls = record(battle, BATTLE_START)
    try:
        battle.step(skip)
    except RuntimeError:
        pass
    assert calls == []


def test_player_turn_start_emitted_after_draw_and_energy():
    battle, _, _ = make_battle(cards=[HIT] * 6)
    seen = []
    battle.events.subscribe(
        PLAYER_TURN_START,
        lambda e, p: seen.append((len(battle.deck.hand), battle.energy)),
    )
    battle.start_player_turn()
    assert seen == [(5, 3)]


def test_player_turn_start_emitted_each_player_turn_but_not_enemy_turn():
    battle, player, enemy = make_battle()
    calls = record(battle, PLAYER_TURN_START)
    actors = [battle.step(skip) for _ in range(4)]   # 玩家、玩家、敵人、玩家
    assert actors == [player, player, enemy[0], player]
    assert len(calls) == 3


def test_enemy_died_emitted_with_enemy_payload():
    battle, player, enemies = make_battle(
        enemies=[Enemy("甲", 10, 50, attack=HIT), Enemy("乙", 10, 40, attack=HIT)],
        cards=[KILL],
    )
    calls = record(battle, ENEMY_DIED)
    battle.start_player_turn()
    battle.play_card(KILL, enemies[0])
    assert len(calls) == 1
    assert calls[0][1]["enemy"] is enemies[0]


def test_enemy_died_emitted_only_once_per_enemy():
    battle, player, enemies = make_battle(
        enemies=[Enemy("甲", 10, 50, attack=HIT), Enemy("乙", 10, 40, attack=HIT)],
        cards=[KILL, HIT],
    )
    calls = record(battle, ENEMY_DIED)
    battle.start_player_turn()
    battle.play_card(KILL, enemies[0])
    battle.play_card(HIT, enemies[1])   # 觸發 _remove_dead 再跑一次,甲不能重複發
    assert len(calls) == 1


def test_enemy_died_emitted_for_poison_death():
    battle, player, enemies = make_battle(
        enemies=[Enemy("甲", 3, 50, attack=HIT), Enemy("乙", 100, 40, attack=HIT)]
    )
    enemies[0].add_status("poison", 5)
    calls = record(battle, ENEMY_DIED)
    while not calls:
        battle.step(skip)
    assert calls[0][1]["enemy"] is enemies[0]
    assert not enemies[0].is_alive


def test_enemy_died_not_emitted_for_player_death():
    battle, player, enemies = make_battle(
        enemies=[Enemy("甲", 100, 200, attack=Card("重", 0, [{"type": "damage", "value": 999}]))]
    )
    calls = record(battle, ENEMY_DIED)
    while battle.result is BattleResult.ONGOING:
        battle.step(skip)
    assert battle.result is BattleResult.LOST
    assert calls == []


def test_trigger_log_resets_each_step():
    battle, player, _ = make_battle()
    relics = load_relics()
    attach_relics(battle, [relics["懷錶"]])
    battle.step(skip)
    assert battle.trigger_log == ["懷錶"]
    battle.step(skip)
    assert battle.trigger_log == []


# ---- 用真實遺物資料做端到端 ----

def test_pocket_watch_lets_player_beat_faster_goblin():
    relics = load_relics()
    goblin = make_enemy("goblin")   # 速度 110,平常比玩家(100)先動
    battle = Battle(Entity("你", 80, 100), [goblin], deck=Deck([], random.Random(0)))
    attach_relics(battle, [relics["懷錶"]])
    assert battle.step(skip) is battle.player


def test_without_pocket_watch_goblin_acts_first():
    goblin = make_enemy("goblin")
    battle = Battle(Entity("你", 80, 100), [goblin], deck=Deck([], random.Random(0)))
    assert battle.step(skip) is goblin


def test_red_bead_heals_at_player_turn_start():
    relics = load_relics()
    battle, player, _ = make_battle()
    player.take_damage(10)
    attach_relics(battle, [relics["小紅珠"]])
    battle.step(skip)
    assert player.hp == 72
    assert battle.trigger_log == ["小紅珠"]


def test_bloodthirst_fang_heals_on_kill():
    relics = load_relics()
    battle, player, enemies = make_battle(
        enemies=[Enemy("甲", 10, 50, attack=HIT), Enemy("乙", 10, 40, attack=HIT)],
        cards=[KILL],
    )
    player.take_damage(10)
    attach_relics(battle, [relics["嗜血之牙"]])
    battle.start_player_turn()
    battle.play_card(KILL, enemies[0])
    assert player.hp == 73
    assert battle.trigger_log == ["嗜血之牙"]


def test_bloodthirst_fang_heals_on_poison_kill():
    relics = load_relics()
    battle, player, enemies = make_battle(
        enemies=[Enemy("甲", 3, 50, attack=HIT), Enemy("乙", 100, 40, attack=HIT)]
    )
    player.take_damage(10)
    enemies[0].add_status("poison", 5)
    attach_relics(battle, [relics["嗜血之牙"]])
    while enemies[0].is_alive:
        battle.step(skip)
    assert player.hp == 73


def test_full_battle_with_all_relics_stays_consistent():
    from core.policies import greedy_policy
    from core.content import make_starter_deck
    relics = list(load_relics().values())
    for seed in range(20):
        enemies = [make_enemy("slime"), make_enemy("goblin")]
        battle = Battle(Entity("你", 80, 100), enemies,
                        deck=Deck(make_starter_deck(), random.Random(seed)))
        attach_relics(battle, relics)
        battle.run(greedy_policy)
        assert battle.result is not BattleResult.ONGOING
