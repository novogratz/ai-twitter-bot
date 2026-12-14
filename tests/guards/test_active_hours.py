"""src/guards/active_hours: Waking hours, DST, bedtime and stop requests."""
from datetime import datetime, timedelta

import pytest

from src.guards import action_guard as ag, active_hours as hours
from tests.helpers import TORONTO, stop_requested, clock


@pytest.mark.parametrize("when,awake", [
    ("2026-09-20T03:59:59-04:00", False),
    ("2026-09-20T04:00:00-04:00", False),
    ("2026-09-20T04:29:59-04:00", False),
    ("2026-09-20T04:30:00-04:00", True),
    ("2026-09-20T22:00:00-04:00", True),
    ("2026-09-20T23:29:59-04:00", True),
    ("2026-09-20T23:30:00-04:00", False),  # Operator, 2026-11-24: bedtime 23:30
    ("2026-09-20T23:59:59-04:00", False),
    ("2026-09-21T00:00:00-04:00", False),
    # 23:30 EDT, then wake after the autumn clock change in EST.
    ("2026-11-01T03:29:59+00:00", True),
    ("2026-11-01T03:30:00+00:00", False),
    ("2026-11-01T03:59:59+00:00", False),
    ("2026-11-01T04:00:00+00:00", False),
    ("2026-11-01T08:59:59+00:00", False),
    ("2026-11-01T09:00:00+00:00", False),
    ("2026-11-01T09:29:59+00:00", False),
    ("2026-11-01T09:30:00+00:00", True),
    ("2026-11-02T04:29:59+00:00", True),
    ("2026-11-02T04:59:59+00:00", False),
    ("2026-11-02T05:00:00+00:00", False),
    # 23:30 EST, then wake after the spring clock change in EDT.
    ("2026-03-08T04:29:59+00:00", True),
    ("2026-03-08T04:59:59+00:00", False),
    ("2026-03-08T05:00:00+00:00", False),
    ("2026-03-08T07:59:59+00:00", False),
    ("2026-03-08T08:00:00+00:00", False),
    ("2026-03-08T08:29:59+00:00", False),
    ("2026-03-08T08:30:00+00:00", True),
    ("2026-03-09T03:29:59+00:00", True),
    ("2026-03-09T03:59:59+00:00", False),
    ("2026-03-09T04:00:00+00:00", False),
])
def test_exact_waking_boundaries_and_dst(when, awake):
    assert hours.is_active(datetime.fromisoformat(when)) is awake


def test_the_window_label_follows_the_constants():
    assert hours.window_label() == "04:30–23:30 America/Toronto"


@pytest.mark.parametrize("when,awake", [
    ("2026-11-12T00:01:00-05:00", False),
    ("2026-11-12T23:59:59-05:00", True),
    ("2026-11-13T00:00:00-05:00", True),
    ("2026-11-13T04:29:59-05:00", True),
    ("2026-11-13T04:30:00-05:00", True),
    ("2026-11-14T00:00:00-05:00", False),
])
def test_skip_sleep_applies_to_one_explicit_toronto_night(settings_override, when, awake):
    settings_override(SKIP_SLEEP_NIGHT_DATE="2026-11-12")
    assert hours.is_active(datetime.fromisoformat(when)) is awake


def test_skipped_night_keeps_model_time_and_stop_still_wins(settings_override, monkeypatch):
    from src.core.reply_feedback import _active_seconds
    settings_override(SKIP_SLEEP_NIGHT_DATE="2026-11-12", HOURLY_BREAK_MINUTES=0)
    now = datetime(2026, 11, 13, 1, tzinfo=TORONTO)
    clock(monkeypatch, now)
    assert hours.bedtime(now) == datetime(2026, 11, 13, 23, 30, tzinfo=TORONTO)
    assert hours.seconds_until_pause() == 22.5 * 3600
    assert _active_seconds(now) == (24 * 3600, 3600)
    assert _active_seconds(now - timedelta(days=1))[0] == 19.5 * 3600
    stop_requested(monkeypatch)
    assert not hours.may_act()
    with pytest.raises(hours.OutsideActiveHours):
        hours.require_active()


def test_72_hour_window_survives_dates_and_expires_without_restart(settings_override, monkeypatch):
    from src.core.reply_feedback import _active_seconds
    settings_override(AWAKE_72H_START="2026-11-12T02:00:00-05:00", HOURLY_BREAK_MINUTES=0)
    for day in (12, 13, 14):
        now = datetime(2026, 11, day, 3, tzinfo=TORONTO)
        assert hours.is_active(now)
        assert hours.bedtime(now) == datetime(2026, 11, 15, 2, tzinfo=TORONTO)
    assert not hours.is_active(datetime(2026, 11, 12, 1, tzinfo=TORONTO))
    assert not hours.is_active(datetime(2026, 11, 15, 2, tzinfo=TORONTO))
    assert _active_seconds(datetime(2026, 11, 15, 3, tzinfo=TORONTO)) == (21.5 * 3600, 2 * 3600)
    assert _active_seconds(datetime(2026, 11, 13, 3, tzinfo=TORONTO)) == (24 * 3600, 3 * 3600)
    clock(monkeypatch, datetime(2026, 11, 13, 3, tzinfo=TORONTO))
    stop_requested(monkeypatch)
    assert not hours.may_act()


def test_72_hours_are_elapsed_hours_across_dst(settings_override):
    settings_override(AWAKE_72H_START="2026-10-30T22:00:00-04:00")
    start, end = hours.awake_window()
    assert end.timestamp() - start.timestamp() == 72 * 3600
    assert end == datetime(2026, 11, 2, 21, tzinfo=TORONTO)


def test_the_awake_window_can_cover_five_nights(settings_override):
    """2026-12-13, Benoit: "for the next 5 days all day all night": one window of 120 hours."""
    settings_override(AWAKE_72H_START="2026-12-13T23:00:00-05:00", AWAKE_WINDOW_HOURS=120, HOURLY_BREAK_MINUTES=0)
    for day in (14, 15, 16, 17, 18):
        assert hours.is_active(datetime(2026, 12, day, 2, tzinfo=TORONTO))
    assert hours.is_active(datetime(2026, 12, 18, 22, 59, tzinfo=TORONTO))
    assert not hours.is_active(datetime(2026, 12, 19, 2, tzinfo=TORONTO))
    start, end = hours.awake_window()
    assert end.timestamp() - start.timestamp() == 120 * 3600


def test_seconds_until_bedtime_counts_the_minutes(monkeypatch):
    clock(monkeypatch, datetime(2026, 9, 20, 22, 30, tzinfo=TORONTO))
    assert hours.seconds_until_bedtime() == 3600
    clock(monkeypatch, datetime(2026, 9, 20, 23, 29, 59, tzinfo=TORONTO))
    assert hours.seconds_until_bedtime() == 1
    clock(monkeypatch, datetime(2026, 9, 20, 23, 30, tzinfo=TORONTO))
    assert hours.seconds_until_bedtime() == 0
    clock(monkeypatch, datetime(2026, 9, 21, 0, 0, tzinfo=TORONTO))
    assert hours.seconds_until_bedtime() == 0
    clock(monkeypatch, datetime(2026, 9, 21, 3, 59, tzinfo=TORONTO))
    assert hours.seconds_until_bedtime() == 0


@pytest.mark.parametrize("day", [(2026, 3, 8), (2026, 11, 1), (2026, 12, 31)])
def test_bedtime_is_this_evening_at_half_past_eleven(day):
    now = datetime(*day, 23, 0, tzinfo=TORONTO)
    assert hours.bedtime(now) == now.replace(minute=30)
    assert hours.bedtime(now.replace(hour=5)) == now.replace(minute=30)


@pytest.mark.parametrize("now,wake", [
    ("2026-09-20T23:45:00-04:00", "2026-09-21T04:30:00-04:00"),
    ("2026-09-21T04:15:00-04:00", "2026-09-21T04:30:00-04:00"),
    ("2026-10-31T23:45:00-04:00", "2026-11-01T04:30:00-05:00"),
    ("2026-03-07T23:45:00-05:00", "2026-03-08T04:30:00-04:00"),
])
def test_next_wake_after_bedtime(now, wake):
    local = datetime.fromisoformat(now).astimezone(TORONTO)
    assert hours.next_wake(local) == datetime.fromisoformat(wake)


def test_no_hardcoded_bedtime_outside_the_constants():
    """Bedtime moved from 22:00 to 23:30 on 2026-09-23; every clock reads
    active_hours.WAKE and BEDTIME, so the old hour must not come back."""
    import re
    from pathlib import Path

    root = Path(__file__).resolve().parents[2]
    pattern = re.compile(r"hour\s*=\s*22\b|time\(\s*22\b|\b22\s*\*\s*60\b|\b22:00\b|\b21:59\b")
    files = [*root.glob("src/**/*.py"), *root.glob("bin/*.py"), root / "main.py"]
    hits = [f"{path.relative_to(root)}:{n}" for path in files
            for n, line in enumerate(path.read_text().splitlines(), 1) if pattern.search(line)]
    assert hits == []


def test_every_day_comes_from_the_toronto_clock():
    """Issue #191: the like, follow and pin counters took their day from the
    Mac's clock, so a Mac in Europe opened a second quota in the Toronto
    evening. No calendar day in src/ is read from the Mac's clock: neither
    date.today(), datetime.now().date(), a strftime of the local time, nor
    the first ten characters of a naive datetime.now().isoformat(). Naive
    timestamps are out of scope."""
    import re
    from pathlib import Path

    root = Path(__file__).resolve().parents[2]
    pattern = re.compile(r"\b(date|datetime)\.today\(|datetime\.now\(\)\.(date|strftime)\("
                         r"|datetime\.now\(\)\.isoformat\([^)]*\)\[:10\]|time\.strftime\(")
    files = [*root.glob("src/**/*.py"), root / "main.py"]
    hits = [f"{path.relative_to(root)}:{n}" for path in files
            for n, line in enumerate(path.read_text().splitlines(), 1) if pattern.search(line)]
    assert hits == []


@pytest.mark.parametrize("stamped, past", [
    ("2026-10-13", True),
    ("2026-10-14", False),
    ("2026-10-15", False),   # stamped by a Mac ahead of Toronto: still today
    (None, True),
    ("", True),
    (20261014, True),
    ("not a day", True),
])
def test_a_stored_day_is_over_before_today_in_toronto_or_when_unreadable(monkeypatch, stamped, past):
    clock(monkeypatch, datetime(2026, 10, 14, 20, 30, tzinfo=TORONTO))

    assert hours.today_iso() == "2026-10-14"
    assert hours.is_past_day(stamped) is past


def test_night_rejects_all_posting_and_queued_jobs(monkeypatch):
    clock(monkeypatch, datetime(2026, 9, 21, 0, 0, tzinfo=TORONTO))
    called = []
    hours.awake_job(lambda: called.append(True))()
    assert not called
    for action in (ag.POST, ag.QUOTE, ag.REPLY, ag.RETWEET):
        assert not ag.can_post(action)[0]


def test_awake_job_starts_nothing_after_stop(monkeypatch):
    from src.guards.active_hours import awake_job

    ran = []
    job = awake_job(lambda: ran.append(True))
    stop_requested(monkeypatch)

    assert job() is None
    assert ran == []


def test_is_active_ignores_stop_for_the_scheduler_loop(monkeypatch):
    from src.guards import active_hours

    stop_requested(monkeypatch)

    assert active_hours.is_active() is True
    assert active_hours.may_act() is False


@pytest.fixture
def pause(settings_override):
    settings_override(HOURLY_BREAK_MINUTES=10)
    windows = [hours.break_window(datetime(2026, 10, 23, h, tzinfo=TORONTO))
               for h in range(24)]
    return next(window for window in windows if window)


def test_break_plan_has_six_repeatable_ten_minute_windows_and_no_overnight_breaks(settings_override):
    settings_override(HOURLY_BREAK_MINUTES=10)
    for day in (datetime(2026, 3, 8, tzinfo=TORONTO),
                datetime(2026, 10, 24, tzinfo=TORONTO),
                datetime(2026, 11, 1, tzinfo=TORONTO)):
        windows = [hours.break_window(day.replace(hour=h)) for h in range(24)]
        breaks = list(filter(None, windows))
        assert [start.hour for start, end in breaks] == [7, 10, 13, 16, 19, 22]
        assert sum((end - start for start, end in breaks), timedelta()) == timedelta(hours=1)
        for window in breaks:
            start, end = window
            assert end - start == timedelta(minutes=10)
            assert 35 <= start.minute <= 50
            assert hours.is_active(start) and end <= hours.bedtime(start)
            assert hours.break_window(start + timedelta(minutes=3)) == window
            assert hours.break_until(start - timedelta(seconds=1)) is None
            assert hours.break_until(start) == end
            assert hours.break_until(end - timedelta(seconds=1)) == end
            assert hours.break_until(end) is None


def test_intervening_hours_stay_active_and_model_budget_reaches_the_next_break(monkeypatch, settings_override):
    settings_override(HOURLY_BREAK_MINUTES=10)
    day = datetime(2026, 10, 24, tzinfo=TORONTO)
    for hour, next_hour in ((5, 7), (6, 7), (8, 10), (9, 10), (20, 22), (21, 22)):
        now = day.replace(hour=hour, minute=45)
        clock(monkeypatch, now)
        assert hours.break_until() is None and hours.may_act()
        following = hours.break_window(day.replace(hour=next_hour))
        assert hours.seconds_until_pause() == (following[0] - now).total_seconds()
    clock(monkeypatch, day.replace(hour=23, minute=15))
    assert hours.may_act() and hours.seconds_until_pause() == hours.seconds_until_bedtime() == 15 * 60


def test_break_gates_jobs_browser_and_publication_then_resumes(monkeypatch, pause, unwalled):
    from src.x import safari
    start, end = pause
    clock(monkeypatch, start)
    ran = []
    job = hours.awake_job(lambda: ran.append(True))
    assert hours.is_active() and not hours.may_act()
    assert job() is None and not ran
    for action in (ag.POST, ag.REPLY, ag.QUOTE, ag.RETWEET):
        assert not ag.can_post(action)[0]
    with pytest.raises(hours.ScheduledBreak):
        hours.require_active()
    with pytest.raises(hours.ScheduledBreak):
        unwalled["_run_js"]("document.title")
    with pytest.raises(hours.ScheduledBreak):
        with safari._safari_lock:
            pytest.fail("Safari lock admitted work during a break")
    clock(monkeypatch, end)
    assert hours.may_act()
    job()
    assert ran == [True]


def test_model_budget_stops_at_break_and_breaks_are_not_failures(monkeypatch, pause):
    from src.core import health
    start, end = pause
    clock(monkeypatch, start - timedelta(seconds=42))
    assert hours.seconds_until_pause() == 42
    clock(monkeypatch, start)
    assert hours.seconds_until_pause() == 0
    monkeypatch.setattr(health, "record_failure", lambda *a: pytest.fail("break counted as failure"))
    monkeypatch.setattr(health, "record_success", lambda *a: pytest.fail("break counted as success"))
    health.wrap_job(hours.require_active, "test")()
    clock(monkeypatch, end)
    assert hours.seconds_until_pause() > 0


def test_zero_break_minutes_keeps_bedtime_budget(monkeypatch, settings_override):
    settings_override(HOURLY_BREAK_MINUTES=0)
    clock(monkeypatch, datetime(2026, 10, 23, 12, tzinfo=TORONTO))
    assert hours.break_window() is None
    assert hours.break_until() is None
    assert hours.seconds_until_pause() == hours.seconds_until_bedtime() == 11.5 * 3600


def test_no_daytime_breaks_keeps_jobs_and_model_budget_active_until_bedtime(monkeypatch, settings_override):
    settings_override(HOURLY_BREAK_MINUTES=0)
    day = datetime(2026, 11, 2, tzinfo=TORONTO)
    called = []
    job = hours.awake_job(lambda: called.append(hours.now_local()))
    for hour in range(24):
        for minute in (0, 29, 30, 35, 42, 50, 59):
            now = day.replace(hour=hour, minute=minute)
            clock(monkeypatch, now)
            assert hours.break_window() is None and hours.break_until() is None
            awake = (4, 30) <= (hour, minute) < (23, 30)
            assert hours.may_act() is awake
            before = len(called)
            job()
            assert len(called) == before + int(awake)
            expected = (day.replace(hour=23, minute=30) - now).total_seconds() if awake else 0
            assert hours.seconds_until_pause() == expected


def test_added_half_hour_blocks_browser_then_opens_at_0430(monkeypatch, settings_override, unwalled):
    from src.x import safari
    settings_override(HOURLY_BREAK_MINUTES=0)
    clock(monkeypatch, datetime(2026, 11, 2, 4, 29, 59, tzinfo=TORONTO))
    with pytest.raises(hours.OutsideActiveHours):
        unwalled["_run_js"]("document.title")
    with pytest.raises(hours.OutsideActiveHours), safari._safari_lock:
        pytest.fail("Safari admitted work before 04:30")
    clock(monkeypatch, datetime(2026, 11, 2, 4, 30, tzinfo=TORONTO))
    with safari._safari_lock:
        hours.require_active()
