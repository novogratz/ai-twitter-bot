"""A late queue takes the next free slots. It does not publish in a burst."""
from datetime import datetime, time
from zoneinfo import ZoneInfo

from src.banger.schedule import place

SLOTS = (
    time(7, 0), time(8, 20), time(9, 40), time(11, 0), time(12, 20),
    time(13, 40), time(15, 0), time(16, 20), time(17, 40), time(19, 0),
)


def test_at_10_the_missed_morning_slots_move_and_priority_goes_first():
    zone = ZoneInfo("America/Toronto")
    day = datetime(2026, 12, 14, 10, 0, tzinfo=zone).date()
    now = datetime(2026, 12, 14, 10, 0, tzinfo=zone)
    items = [
        {"id": "seven", "when": datetime(2026, 12, 14, 7, 0, tzinfo=zone), "priority": 2, "seq": 0},
        {"id": "eight", "when": datetime(2026, 12, 14, 8, 20, tzinfo=zone), "priority": 1, "seq": 1},
        {"id": "nine", "when": datetime(2026, 12, 14, 9, 40, tzinfo=zone), "priority": 0, "seq": 2},
    ]
    placed = {ident: moment for ident, moment, reason in place(
        items, now=now, day=day, slots=SLOTS, window_start=time(7, 0), window_end=time(19, 0),
        grace_minutes=15, min_gap_minutes=20)}
    assert (placed["nine"].hour, placed["nine"].minute) == (11, 0)
    assert (placed["eight"].hour, placed["eight"].minute) == (12, 20)
    assert (placed["seven"].hour, placed["seven"].minute) == (13, 40)


def test_the_same_timestamp_is_not_given_to_two_posts():
    zone = ZoneInfo("America/Toronto")
    now = datetime(2026, 12, 14, 10, 0, tzinfo=zone)
    slot = datetime(2026, 12, 14, 11, 0, tzinfo=zone)
    items = [
        {"id": "first", "when": slot, "priority": 1, "seq": 0},
        {"id": "second", "when": slot, "priority": 0, "seq": 1},
    ]
    placed = {ident: moment for ident, moment, reason in place(
        items, now=now, day=now.date(), slots=SLOTS, window_start=time(7, 0), window_end=time(19, 0),
        grace_minutes=15, min_gap_minutes=20)}
    assert placed["first"] == slot
    assert (placed["second"].hour, placed["second"].minute) == (12, 20)


def test_a_full_window_skips_instead_of_bunching():
    zone = ZoneInfo("America/Toronto")
    now = datetime(2026, 12, 14, 19, 20, tzinfo=zone)
    items = [{"id": "late", "when": None, "priority": 0, "seq": 0}]
    ident, moment, reason = place(
        items, now=now, day=now.date(), slots=SLOTS, window_start=time(7, 0), window_end=time(19, 0),
        grace_minutes=15, min_gap_minutes=20)[0]
    assert ident == "late" and moment is None and reason == "no slot left in the window"
