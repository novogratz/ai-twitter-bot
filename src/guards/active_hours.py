"""One Toronto clock for scheduling, day budgets, and browser activity."""
from datetime import date, datetime, time, timedelta, timezone
from contextlib import contextmanager, nullcontext
from contextvars import ContextVar
from functools import wraps
import hashlib
import threading
from zoneinfo import ZoneInfo

from ..core import config, settings
from ..core.logger import log


WAKE = time(4, 30)
# Operator, 2026-11-24: sleep from 11:30 PM to 4:30 AM Toronto.
BEDTIME = time(23, 30)
_BREAK_INTERVAL_HOURS = 3
_FIRST_BREAK_HOUR = 7  # October 31: extra waking hour does not move the six daytime breaks.

_STOP = threading.Event()
_REPLY_ACTIVITY = ContextVar("reply_activity", default=False)


@contextmanager
def reply_activity():
    token = _REPLY_ACTIVITY.set(True)
    try:
        yield
    finally:
        _REPLY_ACTIVITY.reset(token)


def may_reply(now: datetime | None = None) -> bool:
    return not stop_requested() and (settings.get("REPLY_ALL_DAY") or may_act(now))


def request_stop():
    _STOP.set()


class OutsideActiveHours(RuntimeError):
    """A running cycle reached bedtime; it must stop doing external work."""


class ScheduledBreak(OutsideActiveHours):
    """The Account is taking its scheduled pause, not experiencing a failure."""


def break_window(now: datetime | None = None) -> tuple[datetime, datetime] | None:
    """One stable break every three waking hours, shared across workers/restarts."""
    minutes = settings.get("HOURLY_BREAK_MINUTES")
    if not minutes:
        return None
    local = (now or now_local()).astimezone(ZoneInfo(config.BOT_TIMEZONE))
    if local.hour < _FIRST_BREAK_HOUR or (local.hour - _FIRST_BREAK_HOUR) % _BREAK_INTERVAL_HOURS:
        return None
    key = f"{settings.get('BOT_ACCOUNT')}:{local:%Y-%m-%d-%H}"
    seed = hashlib.sha256(key.encode()).digest()
    start = local.replace(minute=35 + seed[1] % 16, second=0, microsecond=0)
    wake = local.replace(hour=WAKE.hour, minute=WAKE.minute, second=0, microsecond=0)
    if not is_active(start) or start < wake + timedelta(hours=_BREAK_INTERVAL_HOURS):
        return None
    return start, min(start + timedelta(minutes=minutes), bedtime(start))


def break_until(now: datetime | None = None) -> datetime | None:
    local = (now or now_local()).astimezone(ZoneInfo(config.BOT_TIMEZONE))
    window = break_window(local)
    return window[1] if window and window[0] <= local < window[1] else None


def window_label() -> str:
    label = f"{WAKE:%H:%M}–{BEDTIME:%H:%M} {config.BOT_TIMEZONE}"
    if window := awake_window():
        label += f"; awake from {window[0].isoformat()} until {window[1].isoformat()}"
    night = settings.get("SKIP_SLEEP_NIGHT_DATE")
    return label + (f"; sleep skipped for the night of {night} only" if night else "")


def _skipped_sleep_day():
    night = settings.get("SKIP_SLEEP_NIGHT_DATE")
    return date.fromisoformat(night) + timedelta(days=1) if night else None


def awake_window():
    start = settings.get("AWAKE_72H_START")
    if not start:
        return None
    start = datetime.fromisoformat(start).astimezone(timezone.utc)
    zone = ZoneInfo(config.BOT_TIMEZONE)
    return start.astimezone(zone), (start + timedelta(hours=settings.get("AWAKE_WINDOW_HOURS"))).astimezone(zone)


def now_local() -> datetime:
    return datetime.now(ZoneInfo(config.BOT_TIMEZONE))


def today_iso() -> str:
    """Today's Toronto day, as YYYY-MM-DD."""
    return now_local().date().isoformat()


def is_past_day(stamped) -> bool:
    """A stored day is over: before today in Toronto, or unreadable.

    A later day was stamped by the Mac's clock ahead of Toronto's, before
    issue #191: it counts as today, so a quota already spent stays spent.
    """
    try:
        return date.fromisoformat(stamped) < now_local().date()
    except (TypeError, ValueError):
        return True


def is_active(now: datetime | None = None) -> bool:
    local = (now or now_local()).astimezone(ZoneInfo(config.BOT_TIMEZONE))
    window = awake_window()
    if window and window[0] <= local < window[1]:
        return True
    clock = local.time().replace(tzinfo=None)
    if local.date() == _skipped_sleep_day() and clock < WAKE:
        return True
    # An evening bedtime starts the skipped night before midnight.
    if BEDTIME > WAKE and clock >= BEDTIME and local.date() + timedelta(days=1) == _skipped_sleep_day():
        return True
    if BEDTIME <= WAKE:
        return clock >= WAKE or clock < BEDTIME
    return WAKE <= clock < BEDTIME


def stop_requested() -> bool:
    return _STOP.is_set()


def may_act(now: datetime | None = None) -> bool:
    """External work may start in Waking hours, outside breaks and shutdown."""
    now = now or now_local()
    return not stop_requested() and is_active(now) and break_until(now) is None


def next_wake(now: datetime | None = None) -> datetime:
    local = (now or now_local()).astimezone(ZoneInfo(config.BOT_TIMEZONE))
    wake = local.replace(hour=WAKE.hour, minute=WAKE.minute, second=0, microsecond=0)
    wake = wake if local < wake else wake + timedelta(days=1)
    window = awake_window()
    return min(wake, window[0]) if window and local < window[0] else wake


def require_active() -> None:
    now = now_local()
    if _REPLY_ACTIVITY.get() and settings.get("REPLY_ALL_DAY") and not stop_requested():
        return
    if stop_requested() or not is_active(now):
        raise OutsideActiveHours(f"Bot asleep: active {window_label()}")
    end = break_until(now)
    if end is not None:
        raise ScheduledBreak(f"Scheduled break until {end.isoformat(timespec='minutes')}")


def awake_job(fn, *, reply=False):
    """Also gate queued jobs and work that crossed the BEDTIME boundary."""
    @wraps(fn)
    def run(*args, **kwargs):
        with reply_activity() if reply else nullcontext():
            if not (may_reply() if reply else may_act()):
                return None
            try:
                return fn(*args, **kwargs)
            except ScheduledBreak:
                log.info("[%s] Stopped for a scheduled break.", fn.__name__)
                return None
            except OutsideActiveHours:
                log.info("[%s] Stopped for bedtime.", fn.__name__)
                return None
    return run


def bedtime(now: datetime) -> datetime:
    """Next policy bedtime, including one explicitly skipped Toronto night."""
    local = now.astimezone(ZoneInfo(config.BOT_TIMEZONE))
    end = local.replace(hour=BEDTIME.hour, minute=BEDTIME.minute, second=0, microsecond=0)
    clock = local.time().replace(tzinfo=None)
    if BEDTIME <= WAKE and clock >= WAKE:
        end += timedelta(days=1)
    elif BEDTIME > WAKE and clock < WAKE:
        end -= timedelta(days=1)  # asleep before wake: this night's bedtime was yesterday evening
    night = end.date() if BEDTIME <= WAKE else end.date() + timedelta(days=1)
    if night == _skipped_sleep_day():
        end += timedelta(days=1)
    window = awake_window()
    if window and (window[0] <= end < window[1] or window[0] <= local < window[1]):
        end = window[1]
        if is_active(end):
            end = end.replace(hour=BEDTIME.hour, minute=BEDTIME.minute, second=0, microsecond=0) + timedelta(days=1)
    return end.astimezone(now.tzinfo)


def seconds_until_bedtime() -> float:
    now = now_local()
    return max(0.0, (bedtime(now) - now).total_seconds())


def seconds_until_pause() -> float:
    """Model requests stop at the next break or bedtime, whichever comes first."""
    if stop_requested():
        return 0.0
    if _REPLY_ACTIVITY.get() and settings.get("REPLY_ALL_DAY"):
        return 24 * 60 * 60
    now = now_local()
    if not is_active(now) or break_until(now) is not None:
        return 0.0
    end = bedtime(now)
    for hour in range(now.hour, 24):
        window = break_window(now.replace(hour=hour))
        if window and now < window[0] < end:
            end = window[0]
            break
    return max(0.0, (end - now).total_seconds())
