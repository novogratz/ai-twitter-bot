"""Captions stay as supplied, and only a clear X check is a pass."""
from datetime import datetime
from zoneinfo import ZoneInfo

from src.banger.policy import Person, Policy
from src.banger.rules import (
    caption_problem, cast_of, has_disclosure, match_cast, publish_refusal, x_clear,
)


def _policy():
    return Policy(
        cast=(
            Person("Elon Musk", ("Elon Musk", "Elon"), 0),
            Person("Donald Trump", ("Donald Trump", "Trump"), 2),
        ),
        disclosures=("ai", "parody"),
        max_caption_chars=500,
    )


def test_trumpet_is_not_trump_and_again_is_not_a_disclosure():
    policy = _policy()
    person, why = cast_of({"caption": "A trumpet solo in the parking lot."}, policy)
    assert person is None and why == "caption names nobody in the cast"
    assert match_cast("Trump waves from the car.", policy.cast).name == "Donald Trump"
    assert not has_disclosure("He said it again and walked off.", policy.disclosures)
    assert has_disclosure("He said it again. AI parody.", policy.disclosures)


def test_people_that_name_nobody_in_the_cast_refuse_the_post():
    person, why = cast_of(
        {"people": ["a stranger"], "caption": "Elon Musk parks a rocket. AI parody."}, _policy())
    assert person is None and "nobody in the cast" in why


def test_a_clear_x_check_is_required():
    assert x_clear({"on_x": False})
    assert x_clear("not_on_x")
    assert not x_clear({"on_x": True})
    assert not x_clear({"found": True})
    assert not x_clear("")
    assert not x_clear(None)
    assert not x_clear({})


def test_a_supplied_caption_must_already_credit_the_creator_and_the_disclosure():
    policy = _policy()
    caption = "Northline shows Elon Musk parking the rocket, and it is an AI parody."
    assert caption_problem(caption, "Northline", policy) == ""
    assert caption_problem("Elon Musk parks a rocket. AI parody.", "Northline", policy) == "caption drops the creator"
    assert caption_problem("Northline shows Elon Musk parking a rocket.", "Northline", policy) == "caption drops the AI disclosure"


def test_publish_refusal_waits_for_the_slot_and_the_gap():
    zone = ZoneInfo("America/Toronto")
    now = datetime(2026, 12, 14, 11, 5, tzinfo=zone)
    row = {"status": "ready", "path": "/tmp/clip.mp4", "caption": "Northline shows Elon. AI parody.",
           "scheduled_at": datetime(2026, 12, 14, 12, 20, tzinfo=zone).isoformat()}
    assert publish_refusal(row, now=now, paused="", in_flight=0, last_published="",
                           min_gap_minutes=20, per_day=10, publish_until=datetime(2026, 12, 14, 19, 30).time()) == "not due"
    late = {**row, "scheduled_at": datetime(2026, 12, 14, 11, 0, tzinfo=zone).isoformat()}
    assert publish_refusal(late, now=datetime(2026, 12, 14, 19, 40, tzinfo=zone), paused="", in_flight=0,
                           last_published="", min_gap_minutes=20, per_day=10,
                           publish_until=datetime(2026, 12, 14, 19, 30).time()) == "past the publishing window"
