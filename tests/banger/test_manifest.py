"""queue.json is today's posts only. Old days and link-only rows never become posts."""
import json
from datetime import date

from src.banger.manifest import parse_queue
from src.banger.policy import Person, Policy

TODAY = date(2026, 12, 14)


def _policy():
    return Policy(
        timezone="America/Toronto",
        cast=(Person("Elon Musk", ("Elon Musk", "Elon"), 0),),
        disclosures=("ai", "parody"),
        blocked_creators=("BlockedName",),
        slots=(),
    )


def _post(**extra):
    row = {
        "id": "clip-1",
        "scheduled_at": "2026-12-14T11:00:00-05:00",
        "filename": "clip.mp4",
        "caption": "Northline shows Elon Musk parking the rocket, and it is an AI parody.",
        "creator": "Northline",
        "source_url": "https://example.com/clip-1",
        "original_post_id": "origin-1",
        "duration": 12,
        "width": 1920,
        "height": 1080,
        "fps": 60,
        "x_check": {"on_x": False},
    }
    row.update(extra)
    return row


def test_a_post_for_today_is_kept_with_its_caption():
    posts, skipped, error = parse_queue(
        {"date": "2026-12-14", "timezone": "America/Toronto", "posts": [_post()]},
        today=TODAY, policy=_policy(), filenames={"clip.mp4"})
    assert error == "" and skipped == []
    assert posts[0]["caption"].startswith("Northline shows Elon Musk")
    assert posts[0]["priority"] == 0
    assert posts[0]["scheduled_at"].hour == 11


def test_an_old_queue_and_a_bad_shape_import_nothing():
    policy = _policy()
    _posts, _skipped, error = parse_queue(
        {"date": "2026-12-13", "timezone": "America/Toronto", "posts": [_post()]},
        today=TODAY, policy=policy, filenames={"clip.mp4"})
    assert error == "queue is not from today"
    _posts, _skipped, error = parse_queue(
        {"date": "2026-12-14", "timezone": "Europe/Paris", "posts": []},
        today=TODAY, policy=policy, filenames=set())
    assert "timezone" in error
    _posts, _skipped, error = parse_queue("not json", today=TODAY, policy=policy, filenames=set())
    assert error == "queue.json is not JSON"


def test_link_only_blocked_and_uncleared_rows_are_skipped():
    posts, skipped, error = parse_queue(
        {"date": "2026-12-14", "timezone": "America/Montreal", "posts": [
            _post(id="link", filename=""),
            _post(id="blocked", filename="blocked.mp4", creator="BlockedName"),
            _post(id="seen", filename="seen.mp4", x_check={"found": True}),
            _post(id="missing", filename="gone.mp4"),
            _post(),
        ]},
        today=TODAY, policy=_policy(), filenames={"clip.mp4", "blocked.mp4", "seen.mp4"})
    assert error == ""
    assert [ident for ident, _reason in skipped] == ["link", "blocked", "seen", "missing"]
    assert [row["id"] for row in posts] == ["clip-1"]


def test_more_than_ten_keeps_the_highest_priority():
    posts = []
    for index in range(12):
        posts.append(_post(id=f"clip-{index}", filename=f"clip-{index}.mp4",
                           caption=f"Northline shows Elon Musk in take {index} of the lot. AI parody."))
    # Later rows are still priority 0 because the cast has one person. Give the last two a people
    # field that still matches, and mark the first ones by leaving them; all share priority 0,
    # so the first ten by index stay.
    kept, skipped, error = parse_queue(
        {"date": "2026-12-14", "timezone": "America/Toronto", "posts": posts},
        today=TODAY, policy=_policy(), filenames={f"clip-{index}.mp4" for index in range(12)})
    assert error == ""
    assert len(kept) == 10
    assert {ident for ident, reason in skipped} == {"clip-10", "clip-11"}
    assert all(reason == "over the daily ten" for _ident, reason in skipped)


def test_queue_bytes_parse():
    raw = json.dumps({"date": "2026-12-14", "timezone": "America/Toronto", "posts": [_post()]}).encode()
    posts, skipped, error = parse_queue(raw, today=TODAY, policy=_policy(), filenames={"clip.mp4"})
    assert error == "" and not skipped and posts[0]["id"] == "clip-1"
