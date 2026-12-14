from core.content import make_slime
from ui.cli import format_poison, format_unit


def test_format_unit_shows_statuses_in_fixed_order():
    slime = make_slime()
    assert format_unit(slime) == "史萊姆(30/30)"
    slime.add_status("vulnerable", 2)    # 先加易傷,顯示仍是中毒在前
    slime.add_status("poison", 4)
    assert format_unit(slime) == "史萊姆(30/30)[中毒4 易傷2]"


def test_format_poison_message():
    slime = make_slime()
    assert format_poison(slime, 3) == "史萊姆 中毒,損失 3 血"


def test_format_poison_message_when_unit_dies():
    slime = make_slime()
    slime.take_damage(999)
    assert format_poison(slime, 3) == "史萊姆 中毒,損失 3 血,倒下了"
