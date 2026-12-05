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
