import json
import random
import pytest
from core.content import CARD_DATA
from core.loader import load_rewards
from core.run import REWARD_COUNT, Run
from core.content import REWARD_DATA


def write(tmp_path, obj):
    path = tmp_path / "rewards.json"
    path.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")
    return path


def rng(seed=0):
    return random.Random(seed)


# ---- loader ----

def test_real_rewards_file_loads_and_references_existing_cards():
    pools = load_rewards(CARD_DATA)
    assert "common" in pools
    assert set(pools["common"]) <= set(CARD_DATA)


def test_valid_pool_loads(tmp_path):
    cards = {"打擊": {}, "小刀": {}}
    raw = load_rewards(cards, write(tmp_path, {"common": ["打擊", "小刀"]}))
    assert raw["common"] == ["打擊", "小刀"]


@pytest.mark.parametrize("bad", [
    {"common": ["不存在"]},
    {"common": []},
    {"common": ["打擊", "打擊"]},
    {"common": "打擊"},
    ["打擊"],
])
def test_invalid_pool_is_rejected(tmp_path, bad):
    with pytest.raises(ValueError):
        load_rewards({"打擊": {}}, write(tmp_path, bad))


# ---- Run 的獎勵流程 ----

def test_offer_returns_three_distinct_cards_from_pool():
    offer = Run().offer_rewards(rng())
    assert len(offer) == REWARD_COUNT == 3
    assert len(set(offer)) == 3
    assert set(offer) <= set(REWARD_DATA["common"])


def test_same_seed_gives_same_offer():
    assert Run().offer_rewards(rng(5)) == Run().offer_rewards(rng(5))


def test_offer_does_not_change_deck():
    run = Run()
    before = list(run.deck)
    run.offer_rewards(rng())
    assert run.deck == before


def test_take_reward_adds_card_and_clears_offer():
    run = Run()
    offer = run.offer_rewards(rng())
    run.take_reward(offer[1])
    assert len(run.deck) == 11
    assert run.deck[-1] == offer[1]
    assert run.reward_offer == []


def test_take_reward_not_offered_raises_and_keeps_offer():
    run = Run()
    offer = run.offer_rewards(rng())
    outsider = next(n for n in CARD_DATA if n not in offer)
    with pytest.raises(ValueError):
        run.take_reward(outsider)
    assert len(run.deck) == 10
    assert run.reward_offer == offer


def test_take_without_offer_raises():
    with pytest.raises(RuntimeError):
        Run().take_reward("打擊")


def test_cannot_offer_again_while_pending():
    run = Run()
    run.offer_rewards(rng())
    with pytest.raises(RuntimeError):
        run.offer_rewards(rng(1))


def test_skip_clears_offer_without_changing_deck():
    run = Run()
    run.offer_rewards(rng())
    run.skip_reward()
    assert run.reward_offer == [] and len(run.deck) == 10


def test_skip_without_offer_raises():
    with pytest.raises(RuntimeError):
        Run().skip_reward()


def test_can_offer_again_after_skip():
    run = Run()
    run.offer_rewards(rng())
    run.skip_reward()
    assert len(run.offer_rewards(rng(1))) == 3


def test_offer_when_run_is_over_raises():
    run = Run()
    run.hp = 0
    with pytest.raises(RuntimeError):
        run.offer_rewards(rng())


def test_small_pool_gives_what_it_has(monkeypatch):
    monkeypatch.setitem(REWARD_DATA, "tiny", ["打擊", "小刀"])
    assert sorted(Run().offer_rewards(rng(), pool="tiny")) == ["小刀", "打擊"]


def test_unknown_pool_raises():
    with pytest.raises(ValueError):
        Run().offer_rewards(rng(), pool="不存在")


def test_rewarded_card_appears_in_next_battle_deck():
    run = Run()
    offer = run.offer_rewards(rng())
    run.take_reward(offer[0])
    cards = run.make_deck(rng()).draw_pile
    assert len(cards) == 11
    assert offer[0] in {c.name for c in cards}
