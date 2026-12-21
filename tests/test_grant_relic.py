import random

import pytest

from core.content import RELIC_POOL_DATA
from core.run import Run

POOL = RELIC_POOL_DATA["elite"]


def test_grant_relic_adds_to_relics():
    run = Run()
    name = run.grant_relic(random.Random(0))
    assert name in POOL
    assert run.relics == [name]


def test_grant_relic_skips_owned():
    run = Run(relics=POOL[:2])
    name = run.grant_relic(random.Random(0))
    assert name == POOL[2]
    assert sorted(run.relics) == sorted(POOL)


def test_grant_relic_never_duplicates():
    run = Run()
    rng = random.Random(1)
    for _ in range(len(POOL)):
        assert run.grant_relic(rng) is not None
    assert len(set(run.relics)) == len(run.relics) == len(POOL)


def test_grant_relic_returns_none_when_pool_exhausted():
    run = Run(relics=list(POOL))
    assert run.grant_relic(random.Random(0)) is None
    assert run.relics == POOL


def test_grant_relic_same_seed_is_reproducible():
    a, b = Run(), Run()
    assert a.grant_relic(random.Random(7)) == b.grant_relic(random.Random(7))


def test_grant_relic_unknown_pool_raises():
    run = Run()
    with pytest.raises(ValueError, match="nope"):
        run.grant_relic(random.Random(0), pool="nope")
    assert run.relics == []


def test_grant_relic_when_run_over_raises():
    run = Run()
    run.hp = 0
    with pytest.raises(RuntimeError):
        run.grant_relic(random.Random(0))
    assert run.relics == []


def test_grant_relic_does_not_share_pool_list():
    run = Run()
    run.grant_relic(random.Random(0))
    assert len(RELIC_POOL_DATA["elite"]) == len(POOL)
