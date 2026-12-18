from core.content import make_encounter


def test_boss_encounter_is_single_wolf_king():
    enemies = make_encounter("boss_wolf_king")
    assert [(e.name, e.max_hp, e.speed) for e in enemies] == [("狼王", 112, 80)]


def test_wolf_king_move_cycle():
    king = make_encounter("boss_wolf_king")[0]
    names = []
    for _ in range(5):
        names.append(king.intent.name)
        king.advance_move()
    # 第 5 招回到循環開頭
    assert names == ["撕咬", "震天嚎叫", "撕咬", "猛撲", "撕咬"]
