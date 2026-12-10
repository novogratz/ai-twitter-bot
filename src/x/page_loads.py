"""X's own limit on app loads: every x.com page the bot opens boots X's web app, and the boot asks
/i/api/1.1/account/settings.json, which X answers this account 100 times a quarter of an hour.

Read live, 2026-12-09, 14:01 (a hidden tab, the bot running): settings.json answered 429 "Rate limit exceeded"
(x-rate-limit-limit 100, remaining 0) and every X page stayed on X's black splash with its logo, feeds, searches,
posts and coach pages alike: the Operator's "X background bug" ("why yo8 still jave the X background bug"). Each
front-tab page, hidden-tab read and coach button opens a page and boots the app again, and each Safari restart's
warm-up boots it three more times.

Every x.com page load is counted here and kept under `X_PAGE_LOADS_PER_15_MIN`: the watched author's work may use
the whole budget, Reply work (the coach included) all but REPLY_RESERVE, routine work all but ROUTINE_RESERVE; past
it a page waits instead of opening. The count is kept in `x_page_loads.json` across restarts.
"""
import threading
import time
from collections import deque

from ..core import settings, work_priority
from ..core.logger import log
from ..core.state_store import DISPOSABLE, StateFile

WINDOW_SECONDS = 15 * 60
REPLY_RESERVE = 10
ROUTINE_RESERVE = 30

STATE = StateFile("x_page_loads.json", {"loads": []}, DISPOSABLE)
_lock = threading.Lock()
_loads: deque = deque()      # wall-clock times of the X app loads
_state = {"loaded": False, "logged": 0.0, "reported": 0.0}
_by_job: dict = {}          # job label -> X page loads since the last report
REPORT_SECONDS = 600


def _prune(now: float) -> None:
    if not _state["loaded"]:
        _state["loaded"] = True
        kept = sorted(t for t in STATE.read().get("loads", []) if isinstance(t, (int, float)) and 0 <= now - t < WINDOW_SECONDS)
        _loads.extend(t for t in kept if not _loads or t <= _loads[0])
    while _loads and now - _loads[0] >= WINDOW_SECONDS:
        _loads.popleft()


def is_x(url: str) -> bool:
    return str(url or "").startswith(("https://x.com/", "https://twitter.com/", "https://www.x.com/"))


def used() -> int:
    with _lock:
        _prune(time.time())
        return len(_loads)


def spent() -> bool:
    """X's budget is (nearly) spent: a blank X page now is X's limit, not a wedged Safari."""
    return used() >= max(0, settings.get("X_PAGE_LOADS_PER_15_MIN") - ROUTINE_RESERVE)


def resumes_in() -> int:
    with _lock:
        now = time.time()
        _prune(now)
        return int(_loads[0] + WINDOW_SECONDS - now) if _loads else 0


def _reserve(priority) -> int:
    return 0 if priority <= work_priority.WATCH else REPLY_RESERVE if priority == work_priority.REPLY else ROUTINE_RESERVE


def seconds_until_room(priority=None) -> float:
    """Seconds until one more X app load fits at `priority` (the current one by default); 0 when it fits now."""
    priority = work_priority.current_priority() if priority is None else priority
    allowed = max(0, settings.get("X_PAGE_LOADS_PER_15_MIN") - _reserve(priority))
    with _lock:
        now = time.time()
        _prune(now)
        over = len(_loads) + 1 - allowed
        if over <= 0:
            return 0.0
        if not allowed or over > len(_loads):
            return float(WINDOW_SECONDS)
        return max(0.0, _loads[over - 1] + WINDOW_SECONDS - now)


def take(url: str, label: str = "") -> bool:
    """Count one X app load for `url`, or log once a minute why it waits and return False. Other sites pass."""
    if not is_x(url):
        return True
    now = time.time()
    limit = settings.get("X_PAGE_LOADS_PER_15_MIN")
    priority = work_priority.current_priority()
    from . import search_budget
    if search_budget.replying():
        priority = min(priority, work_priority.REPLY)
    reserve = _reserve(priority)
    with _lock:
        _prune(now)
        if len(_loads) + 1 > max(0, limit - reserve):
            quiet = now - _state["logged"] < 60
            if not quiet:
                _state["logged"] = now
                log.info("[SAFARI] X page waits (%d of %d X page loads used in the last 15 minutes): %s",
                         len(_loads), limit, (label or url)[:120])
            return False
        _loads.append(now)
        STATE.write({"loads": list(_loads)})
        job = work_priority.current_job()
        _by_job[job] = _by_job.get(job, 0) + 1
        if not _state["reported"]:
            _state["reported"] = now
        elif now - _state["reported"] >= REPORT_SECONDS:
            report = ", ".join(f"{name} {n}" for name, n in sorted(_by_job.items(), key=lambda kv: -kv[1]))
            _by_job.clear()
            _state["reported"] = now
            log.info("[SAFARI] X page loads in the last 10 min: %s (%d in the last 15 min, limit %d).",
                     report, len(_loads), limit)
    return True


def reset() -> None:
    """Forget the count in memory (tests); the next use reads `x_page_loads.json` again."""
    with _lock:
        _loads.clear()
        _by_job.clear()
        _state.update(loaded=False, logged=0.0, reported=0.0)
