"""Operator, 2026-11-29: look human. Ordinary Replies minutes apart, the watched
author's Reply keeps its short gap, and only a stable share of parents is liked."""
from datetime import datetime, timedelta

import pytest

from src.core import account
from src.guards import action_guard, reply_parent_like
from tests.helpers import TORONTO, clock

NOW = datetime(2026, 11, 29, 12, tzinfo=TORONTO)
WATCHED = "https://x.com/watched/status/2125000000000000001"
ORDINARY = "https://x.com/someone/status/2125000000000000002"


@pytest.fixture(autouse=True)
def human(monkeypatch, settings_override, memory_ledger):
    clock(monkeypatch, NOW)
    settings_override(REPLY_CURATED_MODE=True, REPLY_BROAD_DISCOVERY=True, REPLY_INVITED_ONLY=True,
                      MIN_SECONDS_BETWEEN_REPLIES=120, REPLY_JITTER_SECONDS=180, MAX_REPLIES_PER_DAY=200)
    monkeypatch.setattr(account, "watched_url", lambda url: url == WATCHED)
    memory_ledger.append(action_guard.REPLY, "https://x.com/a/status/2124000000000000000", False,
                         NOW - timedelta(seconds=30))


def test_ordinary_reply_waits_minutes_after_the_last_reply():
    wait = action_guard.seconds_until_allowed(action_guard.REPLY, ORDINARY)
    assert 90 <= wait <= 270
    assert action_guard.too_soon(action_guard.REPLY, ORDINARY)
    assert not action_guard.can_post(action_guard.REPLY, target=ORDINARY)[0]


def test_watched_reply_keeps_its_eight_second_gap():
    assert action_guard.seconds_until_allowed(action_guard.REPLY, WATCHED) == 0
    assert not action_guard.too_soon(action_guard.REPLY, WATCHED)


def test_untargeted_spacing_stays_the_ordinary_one():
    assert action_guard.seconds_until_allowed(action_guard.REPLY) >= 90


@pytest.mark.parametrize("share,expected", [(1.0, 1.0), (0.0, 0.0)])
def test_like_share_bounds(settings_override, share, expected):
    settings_override(REPLY_PARENT_LIKE_SHARE=share)
    urls = [f"https://x.com/a/status/{2125000000000000000 + n}" for n in range(50)]
    assert sum(map(reply_parent_like.wanted, urls)) / 50 == expected


def test_eighty_percent_of_parents_are_liked_and_the_draw_is_stable(settings_override):
    settings_override(REPLY_PARENT_LIKE_SHARE=0.8)
    urls = [f"https://x.com/a/status/{2125000000000000000 + n * 7919}" for n in range(2000)]
    share = sum(map(reply_parent_like.wanted, urls)) / len(urls)
    assert 0.76 <= share <= 0.84
    assert [reply_parent_like.wanted(u) for u in urls[:50]] == [reply_parent_like.wanted(u) for u in urls[:50]]
