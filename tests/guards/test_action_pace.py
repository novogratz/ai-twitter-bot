"""2026-12-16, Benoit: "space likes and comments like a real person we got flag as a bot"."""
import pytest

from src.guards import action_pace
from src.x import account_hold, page_loads

_REAL_WAIT, _REAL_LOOK = action_pace.wait, account_hold.look


@pytest.fixture
def clock(monkeypatch):
    now = {"t": 2_000_000.0}
    monkeypatch.setattr(action_pace.time, "time", lambda: now["t"])
    monkeypatch.setattr(action_pace.time, "sleep", lambda s: now.__setitem__("t", now["t"] + s))
    monkeypatch.setattr(action_pace.action_guard, "last_write", lambda kind: None)
    return now


def test_every_kind_of_action_shares_one_gap(clock):
    _REAL_WAIT("LIKE", "1")
    for tag, key in (("REPLY", "2"), ("REPOST", "3"), ("LIKE", "4"), ("FOLLOW", "someone")):
        before = clock["t"]
        _REAL_WAIT(tag, key)
        assert 60 <= clock["t"] - before <= 181
        action_pace.done(tag, key)


def test_a_like_then_a_reply_on_the_same_post_is_one_visit(clock):
    _REAL_WAIT("LIKE", "1")
    before = clock["t"]
    _REAL_WAIT("REPLY", "1")
    assert 6 <= clock["t"] - before <= 21


def test_the_gap_survives_a_restart(clock, monkeypatch):
    from datetime import datetime, timezone
    last = datetime.fromtimestamp(clock["t"] - 5, timezone.utc)
    monkeypatch.setattr(action_pace.action_guard, "last_write", lambda kind: last)
    before = clock["t"]
    _REAL_WAIT("LIKE", "9")
    assert clock["t"] - before >= 54


def test_a_login_page_stops_everything_but_a_post_never_does(monkeypatch):
    tabs = [(1, "https://x.com/someone/status/1?text=account/access", True)]
    monkeypatch.setattr("src.x.safari._front_tabs", lambda: tabs)
    assert _REAL_LOOK() == "" and page_loads.take("https://x.com/home")
    tabs.append((2, "https://x.com/account/access?lang=en", False))
    assert _REAL_LOOK() == "https://x.com/account/access"
    assert not page_loads.take("https://x.com/home")


def test_an_action_held_up_behind_another_waits_a_full_gap_again(clock):
    turn = _REAL_WAIT("REPLY", "1")
    assert action_pace.mine(turn)
    action_pace.done("LIKE", "2")          # a like that held Safari went out meanwhile
    assert not action_pace.mine(turn)
    before = clock["t"]
    assert action_pace.mine(_REAL_WAIT("REPLY", "1"))
    assert clock["t"] - before >= 60


def test_a_turn_that_pressed_nothing_does_not_restart_the_clock(clock):
    """2026-12-16, 18:05: "Already reposted" three times in a row, a minute each, and no Reply."""
    _REAL_WAIT("LIKE", "1")
    action_pace.done("LIKE", "1")
    clock["t"] += 200
    turn = _REAL_WAIT("REPOST", "2")          # the gap is long over: let through at once
    action_pace.spared(turn)                  # the post was already reposted
    before = clock["t"]
    _REAL_WAIT("REPLY", "3")
    assert clock["t"] - before < 1            # the Reply does not wait for a repost that never happened
    action_pace.done("REPLY", "3")
    before = clock["t"]
    _REAL_WAIT("LIKE", "4")
    assert clock["t"] - before >= 60          # a real action still starts a full gap
