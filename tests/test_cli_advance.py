import random
from core.battle import Battle
from core.card import Card
from core.deck import Deck
from core.enemy import Enemy
from core.entity import Entity
from ui.cli import make_human_policy


def scripted(*answers):
    it = iter(answers)
    return lambda prompt="": next(it)


def test_second_advance_is_rejected_in_cli_and_not_counted_as_playable():
    cards = [Card("疾走", 1, [{"type": "advance", "value": 30, "target": "self"}])
             for _ in range(2)]
    battle = Battle(Entity("你", 80, 100), [Enemy("史萊姆", 30, 60)],
                    deck=Deck(cards, random.Random(0)), hand_size=2)
    battle.start_player_turn()
    battle.play_card(battle.deck.hand[0], battle.enemies[0])
    lines = []
    # 選剩下那張疾走 -> 被拒絕;再輸入 0 -> 沒有可出的牌,不需確認直接結束
    assert make_human_policy(scripted("1", "0"), lines.append)(battle) is None
    assert "本回合已使用過拉條" in lines
