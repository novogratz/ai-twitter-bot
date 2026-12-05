"""Operator, 2026-12-04: studio posts keep one post per source for ever, daily ceilings and spacing."""
from datetime import datetime, timedelta

import pytest

from src.guards import creative_store as store

NEWS = "https://x.com/OpenAI/status/2128985771411673205"


@pytest.fixture
def studio(settings_override, monkeypatch):
    settings_override(CREATIVE_ENABLED=True, CREATIVE_IMAGINE_PER_DAY=2, CREATIVE_NEWS_PER_DAY=1,
                      CREATIVE_WATCH_PER_DAY=1, CREATIVE_MAX_POSTS_PER_DAY=3, CREATIVE_MIN_GAP_MINUTES=40,
                      CREATIVE_WATCH_GAP_MINUTES=10)
    clock = {"now": datetime.fromisoformat("2026-12-04T09:00:00-05:00")}
    monkeypatch.setattr(store.active_hours, "now_local", lambda: clock["now"])
    return clock


def test_disabled_studio_posts_nothing(settings_override):
    settings_override(CREATIVE_ENABLED=False)
    assert "disabled" in store.refusal("imagine")


def test_one_post_per_source_for_ever_even_after_an_uncertain_send(studio):
    ident = store.claim("news", NEWS, "Quota walls just got lower", slot="2026-12-04/07:40/news")
    assert ident and store.used(NEWS)
    store.settle(ident, shipped=False, sent=True)                  # uncertain: stays claimed
    studio["now"] += timedelta(hours=3)
    assert "already used" in store.refusal("imagine", NEWS)
    assert store.slots_done(studio["now"]) == {"2026-12-04/07:40/news"}


def test_a_proven_failure_releases_the_source_and_the_slot(studio):
    ident = store.claim("imagine", NEWS, "Like this? 🤣", "a prompt", slot="2026-12-04/08:45/imagine")
    store.settle(ident, shipped=False, sent=False)
    assert not store.used(NEWS) and not store.slots_done(studio["now"]) and not store.refusal("imagine")


def test_spacing_daily_kind_ceilings_and_the_fast_watch_gap(studio):
    first = store.claim("imagine", "", "Jensen chose violence today 😂", "prompt")
    store.settle(first, shipped=True, url="https://x.com/thesimaximalist/status/1", grok="https://grok.com/imagine/post/x")
    assert "apart" in store.refusal("imagine")
    studio["now"] += timedelta(minutes=11)
    assert not store.refusal("watch")                               # a watched response answers fast
    assert "apart" in store.refusal("news")
    studio["now"] += timedelta(minutes=30)
    assert store.claim("news", NEWS, "Quota walls just got lower")
    studio["now"] += timedelta(minutes=41)
    assert "news ceiling" in store.refusal("news")
    assert store.claim("imagine", "", "The audition nobody was ready for", "prompt")
    studio["now"] += timedelta(minutes=41)
    assert "studio ceiling" in store.refusal("watch")
    studio["now"] += timedelta(days=1)
    assert not store.refusal("imagine")                             # a new Toronto day


def test_malformed_history_stops_the_studio(studio):
    store.STATE.write({"posts": [{"kind": "imagine"}]})
    from src.core.state_errors import StateUnreadable
    with pytest.raises(StateUnreadable):
        store.refusal("imagine")
