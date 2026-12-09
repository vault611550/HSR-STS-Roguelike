import random
from core.battle import Battle, BattleResult
from core.card import Card
from core.deck import Deck
from core.enemy import Enemy
from core.entity import Entity
from ui.cli import format_status, make_human_policy, play

STRIKE = Card("打擊", 1, [{"type": "damage", "value": 6}])
BANDAGE = Card("包紮", 1, [{"type": "heal", "value": 6, "target": "self"}])


def silent(*args):
    pass


def scripted(*answers):
    """假的 input:依序回傳預先寫好的答案;若程式多問了,next() 會丟 StopIteration 讓測試失敗。"""
    it = iter(answers)
    return lambda prompt="": next(it)


def make_turn(cards, enemies, max_energy=3):
    player = Entity("你", 80, 100)
    battle = Battle(player, enemies, deck=Deck(cards, random.Random(0)), max_energy=max_energy)
    battle.start_player_turn()
    return battle


def test_format_status_shows_names_and_hp():
    battle = make_turn([STRIKE], [Enemy("史萊姆", 30, 60)])
    text = format_status(battle)
    assert "你(80/80)" in text and "史萊姆(30/30)" in text


def test_zero_ends_turn_after_confirmation():
    battle = make_turn([STRIKE], [Enemy("史萊姆", 30, 60)])
    assert make_human_policy(scripted("0", "y"), silent)(battle) is None


def test_declining_confirmation_returns_to_card_selection():
    battle = make_turn([STRIKE], [Enemy("史萊姆", 30, 60)])
    # 0 -> 確認 n(不結束)-> 回到選牌 -> 0 -> 確認 y
    assert make_human_policy(scripted("0", "n", "0", "y"), silent)(battle) is None


def test_no_confirmation_when_nothing_playable():
    # 費用 2、能量 1:沒有牌打得起,直接結束,不問確認(多問會 StopIteration)
    battle = make_turn([Card("貴", 2, [])], [Enemy("史萊姆", 30, 60)], max_energy=1)
    assert make_human_policy(scripted("0"), silent)(battle) is None


def test_single_enemy_is_chosen_automatically():
    slime = Enemy("史萊姆", 30, 60)
    battle = make_turn([STRIKE], [slime])
    card, target = make_human_policy(scripted("1"), silent)(battle)   # 只回答一次
    assert card is battle.deck.hand[0] and target is slime


def test_target_is_asked_when_multiple_enemies():
    a, b = Enemy("甲", 30, 60), Enemy("乙", 30, 60)
    battle = make_turn([STRIKE], [a, b])
    card, target = make_human_policy(scripted("1", "2"), silent)(battle)
    assert target is b


def test_self_target_card_does_not_ask_for_target():
    a, b = Enemy("甲", 30, 60), Enemy("乙", 30, 60)
    battle = make_turn([BANDAGE], [a, b])
    card, _ = make_human_policy(scripted("1"), silent)(battle)   # 若多問目標會 StopIteration
    assert card is battle.deck.hand[0]


def test_invalid_input_is_rejected_then_retried():
    battle = make_turn([STRIKE], [Enemy("史萊姆", 30, 60)])
    assert make_human_policy(scripted("abc", "9", "0", "y"), silent)(battle) is None


def test_unaffordable_card_is_rejected():
    battle = make_turn([Card("貴", 2, [{"type": "damage", "value": 9}])],
                       [Enemy("史萊姆", 30, 60)], max_energy=1)
    assert make_human_policy(scripted("1", "0"), silent)(battle) is None


def test_cancel_at_target_returns_to_card_selection():
    a, b = Enemy("甲", 30, 60), Enemy("乙", 30, 60)
    battle = make_turn([STRIKE], [a, b])
    assert make_human_policy(scripted("1", "0", "0", "y"), silent)(battle) is None


def fake_input_always_end_turn(prompt=""):
    """選牌時一律結束回合;被問到「確定要結束回合嗎」時回答 y。"""
    return "y" if "確定" in prompt else "0"


def test_play_full_battle_with_scripted_input_can_lose():
    # 玩家永遠結束回合 -> 一定被打死,整個 play() 流程能走完
    result = play(seed=0, input_fn=fake_input_always_end_turn, print_fn=silent)
    assert result is BattleResult.LOST


def test_blank_line_before_every_enemy_action():
    lines = []
    play(seed=0, input_fn=fake_input_always_end_turn, print_fn=lines.append)
    enemy_lines = [i for i, text in enumerate(lines) if "攻擊了你" in text]
    assert enemy_lines   # 確實有敵人行動
    assert all(lines[i - 1] == "" for i in enemy_lines)
