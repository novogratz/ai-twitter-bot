"""Operator, 2026-12-04: a coach pick lifts the AI-topic requirement for that exact post only."""
from src.core import account, coach_picks

PICK = "https://x.com/Jason/status/2128958470540116256"


def test_a_pick_opens_only_that_exact_status(monkeypatch):
    coach_picks.clear()
    assert not account.engagement_allowed("Six tires and a drone, for absolutely nothing", url=PICK)
    assert coach_picks.pick(PICK + "?s=20")
    assert coach_picks.picked(PICK)
    assert account.engagement_allowed("Six tires and a drone, for absolutely nothing", url=PICK)
    assert not account.engagement_allowed("Six tires and a drone", url=PICK.replace("6", "7"))
    assert not account.engagement_allowed("Six tires and a drone", profile=True, url=PICK)
    coach_picks.clear()
    assert not coach_picks.picked(PICK)


def test_a_pick_expires(monkeypatch):
    coach_picks.clear()
    clock = {"t": 1000.0}
    monkeypatch.setattr(coach_picks.time, "monotonic", lambda: clock["t"])
    coach_picks.pick(PICK)
    clock["t"] += 4 * 3600 + 1
    assert not coach_picks.picked(PICK)


def test_a_coach_pick_passes_an_unknown_language_and_a_watched_post_but_never_french(settings_override, monkeypatch):
    """2026-12-07: 24 coach picks were refused "detected unknown @ 0%" and 8 of the watched author's posts for want
    of a selector review; the Operator: "follow what SI coach is saying in grok and do everything he says"."""
    from datetime import timedelta
    from src.guards import reply_selection
    from src.x import x_urls
    settings_override(REPLY_CURATED_MODE=True, REPLY_BROAD_DISCOVERY=True)
    monkeypatch.setattr(x_urls, "age", lambda url, now=None: timedelta(minutes=20))
    monkeypatch.setattr(reply_selection, "evidence", lambda url, text: {})
    coach_picks.clear()
    emoji = "https://x.com/cb_doge/status/2129910544681386400"
    assert reply_selection.source_refusal(emoji, "Grok 5 👀🔥").startswith("source content refused")
    coach_picks.pick(emoji)
    assert reply_selection.source_refusal(emoji, "Grok 5 👀🔥") == ""
    french = "https://x.com/someone/status/2129910544681386401"
    coach_picks.pick(french)
    assert reply_selection.source_refusal(french, "C'est vraiment incroyable, je suis sans voix").startswith(
        "source content refused")
    watched = "https://x.com/elonmusk/status/2129910544681386402"
    assert reply_selection.source_refusal(watched, "Starship flight 12 is go") != ""
    coach_picks.pick(watched)
    assert reply_selection.source_refusal(watched, "Starship flight 12 is go") == ""
    coach_picks.clear()
