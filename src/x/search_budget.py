"""X's own limit on searches: SearchTimeline answers this account 50 requests a quarter of an hour.

Read live, 2026-12-09, 11:28 (bot paused, in a hidden tab): X's answer to a search carries x-rate-limit-limit 50
and a reset 15 minutes after its window opened; one search page load asks it once. In the 15 minutes before the
11:22 blank pages the bot sent 20 front-tab searches, 10 hidden-tab ones, quote lists and their scrolls: from then
on every search came back empty, three empty searches were read as a wedged Safari, and Safari was restarted about
every 15 minutes (22 restarts on December 7, 65 on December 8, 34 by 11:25 on December 9), each time a black X page
on screen until X's next window: the Operator's "x background issue" ("why x has the background issue again? fix
it", "make sure we do fix that for future").

The bot now counts its searches and stays under `X_SEARCHES_PER_15_MIN`: the watched author's search may use the
whole budget, a Reply search (and, from 2026-12-10, a face-swap search) all but WATCH_RESERVE, a routine search
(studio leads, growth) all but ROUTINE_RESERVE. Empty searches while X has stopped answering pause every search until X's window ends; they
never restart Safari.

2026-12-09, 12:37: five minutes after a restart X stopped answering again, "15 sent in 15 minutes": the count lived
in memory and a restart forgot the searches X still counted. It is kept in `x_search_budget.json` (wall-clock times
of the last 15 minutes and any pause), read once per process.
"""
import threading
import time
from collections import deque
from contextlib import contextmanager
from contextvars import ContextVar

from ..core import settings, work_priority
from ..core.logger import log
from ..core.state_store import DISPOSABLE, StateFile

WINDOW_SECONDS = 15 * 60
WATCH_RESERVE = 10        # the watched author's search, every 90 s: ten a window
ROUTINE_RESERVE = 20      # what routine searches leave for the Reply searches and the watch

# 2026-12-09, 13:15: the Reply lanes' searches (the major AI authors, the hot and creator searches) run at background
# priority, so they waited at 24 of 44 like routine searches while the face-swap and studio searches shared it. A search
# made to find Reply candidates counts as a Reply search, whatever its place in Safari's queue.
_purpose: ContextVar = ContextVar("search_purpose", default="")


def replying() -> bool:
    """This work looks for Reply candidates (counted as Reply work by the X budgets)."""
    return _purpose.get() == "reply"


@contextmanager
def for_replies():
    token = _purpose.set("reply")
    try:
        yield
    finally:
        _purpose.reset(token)


STATE = StateFile("x_search_budget.json", {"calls": [], "paused_until": 0.0}, DISPOSABLE)

_lock = threading.Lock()
_calls: deque = deque()   # wall-clock times of the search requests sent to X
_state = {"paused_until": 0.0, "empty": [], "logged": 0.0, "loaded": False}


def _prune(now: float) -> None:
    if not _state["loaded"]:
        _state["loaded"] = True
        data = STATE.read()
        kept = sorted(t for t in data.get("calls", []) if isinstance(t, (int, float)) and 0 <= now - t < WINDOW_SECONDS)
        _calls.extend(t for t in kept if not _calls or t <= _calls[0])
        paused = data.get("paused_until", 0.0)
        if isinstance(paused, (int, float)) and now < paused <= now + WINDOW_SECONDS:
            _state["paused_until"] = max(_state["paused_until"], paused)
    while _calls and now - _calls[0] >= WINDOW_SECONDS:
        _calls.popleft()


def _save() -> None:
    STATE.write({"calls": list(_calls), "paused_until": _state["paused_until"]})


def used() -> int:
    with _lock:
        _prune(time.time())
        return len(_calls)


def refusal(cost: int = 1) -> str:
    """Why a search costing `cost` requests must wait now; "" when X will still answer it."""
    now = time.time()
    limit = settings.get("X_SEARCHES_PER_15_MIN")
    priority = work_priority.current_priority()
    if _purpose.get() == "reply":
        priority = min(priority, work_priority.REPLY)
    reserve = 0 if priority <= work_priority.WATCH else WATCH_RESERVE if priority == work_priority.REPLY else ROUTINE_RESERVE
    with _lock:
        _prune(now)
        if now < _state["paused_until"]:
            return f"X stopped answering searches; they resume in {int(_state['paused_until'] - now)} s"
        if len(_calls) + cost > max(0, limit - reserve):
            return f"{len(_calls)} of {limit} searches used in the last 15 minutes"
    return ""


def take(label: str, cost: int = 1) -> bool:
    """Spend `cost` search requests for `label`, or log once a minute why it waits and return False."""
    why = refusal(cost)
    now = time.time()
    if why:
        with _lock:
            quiet = now - _state["logged"] < 60
            if not quiet:
                _state["logged"] = now
        if not quiet:
            log.info("[SCRAPE] Search waits (%s): %s", why, label[:120])
        return False
    with _lock:
        _prune(now)
        _calls.extend([now] * cost)
        _save()
    return True


def answered() -> None:
    """A search came back with posts: X answers searches."""
    with _lock:
        _state["empty"] = []


def empty(label: str) -> None:
    """A search came back empty. Empty answers to two different searches while most of the window is spent, or to
    three different searches whatever the count (a restart forgets the count), mean X has stopped answering: every
    search pauses until X's window ends. One empty search is a query with no posts."""
    now = time.time()
    with _lock:
        _prune(now)
        if label not in _state["empty"]:
            _state["empty"].append(label)
        distinct, spent = len(_state["empty"]), len(_calls)
        limit = settings.get("X_SEARCHES_PER_15_MIN")
        if not (distinct >= 3 or (distinct >= 2 and spent >= limit * 0.6)):
            return
        _state["empty"] = []
        until = (_calls[0] + WINDOW_SECONDS) if _calls and spent >= limit * 0.6 else now + 300
        until = min(max(until, now + 60), now + WINDOW_SECONDS)
        _state["paused_until"] = until
        _save()
    log.warning("[SCRAPE] X stopped answering searches (%d sent in 15 minutes, its limit is 50): searches pause for "
                "%d minutes; Safari is not restarted.", spent, round((until - now) / 60))


def reset() -> None:
    """Forget the count in memory (tests); the next use reads `x_search_budget.json` again."""
    with _lock:
        _calls.clear()
        _state.update(paused_until=0.0, empty=[], logged=0.0, loaded=False)
