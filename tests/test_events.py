import pytest

from core.events import (
    BATTLE_START,
    ENEMY_DIED,
    KNOWN_EVENTS,
    PLAYER_TURN_START,
    EventBus,
)


def test_known_events():
    assert KNOWN_EVENTS == (BATTLE_START, PLAYER_TURN_START, ENEMY_DIED)


def test_emit_calls_handler_with_event_and_payload():
    bus = EventBus()
    calls = []
    bus.subscribe(ENEMY_DIED, lambda event, payload: calls.append((event, payload)))
    bus.emit(ENEMY_DIED, enemy="slime")
    assert calls == [(ENEMY_DIED, {"enemy": "slime"})]


def test_handlers_run_in_subscription_order():
    bus = EventBus()
    order = []
    bus.subscribe(BATTLE_START, lambda e, p: order.append("a"))
    bus.subscribe(BATTLE_START, lambda e, p: order.append("b"))
    bus.emit(BATTLE_START)
    assert order == ["a", "b"]


def test_only_matching_event_is_handled():
    bus = EventBus()
    calls = []
    bus.subscribe(BATTLE_START, lambda e, p: calls.append(e))
    bus.emit(PLAYER_TURN_START)
    assert calls == []


def test_emit_without_handlers_is_fine():
    EventBus().emit(BATTLE_START)


def test_subscribe_unknown_event_raises():
    with pytest.raises(ValueError):
        EventBus().subscribe("typo_event", lambda e, p: None)


def test_emit_unknown_event_raises():
    with pytest.raises(ValueError):
        EventBus().emit("typo_event")


def test_events_emitted_inside_handler_are_ignored():
    bus = EventBus()
    calls = []

    def on_turn_start(event, payload):
        calls.append("turn_start")
        bus.emit(ENEMY_DIED)  # 重入:應被忽略

    bus.subscribe(PLAYER_TURN_START, on_turn_start)
    bus.subscribe(ENEMY_DIED, lambda e, p: calls.append("died"))
    bus.emit(PLAYER_TURN_START)
    assert calls == ["turn_start"]


def test_dispatching_flag_resets_after_normal_emit():
    bus = EventBus()
    calls = []
    bus.subscribe(BATTLE_START, lambda e, p: calls.append(1))
    bus.emit(BATTLE_START)
    bus.emit(BATTLE_START)
    assert calls == [1, 1]


def test_dispatching_flag_resets_after_handler_error():
    bus = EventBus()
    calls = []

    def bad(event, payload):
        raise RuntimeError("boom")

    bus.subscribe(BATTLE_START, bad)
    bus.subscribe(ENEMY_DIED, lambda e, p: calls.append("died"))
    with pytest.raises(RuntimeError):
        bus.emit(BATTLE_START)
    bus.emit(ENEMY_DIED)  # 例外之後匯流排仍可用
    assert calls == ["died"]


def test_buses_are_independent():
    a, b = EventBus(), EventBus()
    calls = []
    a.subscribe(BATTLE_START, lambda e, p: calls.append("a"))
    b.emit(BATTLE_START)
    assert calls == []
