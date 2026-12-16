"""One clock for everything the bot does to other people's posts: likes, Replies, reposts, quotes, follows.

2026-12-16, Benoit: "you go too fast", then "space likes and comments like a real person we got flag as a bot i
received the notification on my phone ... to authenticate again". The Reply spacing (8 s that night) never covered a
like or a repost: the median gap between two actions was 15 s, and the busiest hour held 181.

A new post waits ACTION_GAP_SECONDS plus up to ACTION_GAP_JITTER_SECONDS after the last action, whatever its kind and
whichever job asks. A second action on the same post (the like, then the Reply) waits a few seconds. Jobs that wait
together go one at a time, the most urgent first. The last action is read from the ledger after a restart.
"""
import random
import threading
import time
from itertools import count

from ..core import config, settings, work_priority
from ..core.logger import log
from . import action_guard, active_hours

PACED = frozenset({"LIKE", "HEART", "REPLY", "REPOST", "QUOTE", "FOLLOW"})
SAME_POST_SECONDS = (6.0, 20.0)
_POLL_SECONDS = 1.0
_guard = threading.Lock()
_order = count()
_waiting: dict = {}
_last = {"at": None, "key": "", "gap": 0.0, "same": 0.0, "turn": 0}


def _draw() -> None:
    _last["gap"] = settings.get("ACTION_GAP_SECONDS") + random.uniform(0, settings.get("ACTION_GAP_JITTER_SECONDS"))
    _last["same"] = random.uniform(*SAME_POST_SECONDS)


def _load() -> None:
    if _last["at"] is not None:
        return
    stamps = [action_guard.last_write(kind) for kind in (action_guard.LIKE, action_guard.REPLY, action_guard.WATCH_REPOST,
                                                         action_guard.QUOTE, action_guard.FOLLOW)]
    _last["at"] = max((stamp.timestamp() for stamp in stamps if stamp), default=0.0)
    _draw()


def _remaining(key: str, now: float) -> float:
    gap = _last["same"] if key and key == _last["key"] else _last["gap"]
    return min(gap, max(0.0, _last["at"] + gap - now))   # a stamp in the future never parks a job for hours


def wait(tag: str, key: str = ""):
    """Return this action's turn when it may go (None when nothing is paced). Raises OutsideActiveHours on a stop or at bedtime."""
    if tag not in PACED or config.dry_run():
        return None
    ticket, told = (work_priority.current_priority(), next(_order)), False
    with _guard:
        _load()
        _waiting[ticket] = key
    try:
        while True:
            active_hours.require_active()
            with _guard:
                now = time.time()
                left = _remaining(key, now)
                same = bool(key) and key == _last["key"]
                if left <= 0 and (same or ticket == min(_waiting)):
                    _last.update(before=(_last["at"], _last["key"]), at=now, key=key, turn=_last["turn"] + 1)
                    _draw()
                    return _last["turn"]
            if left > 5 and not told:
                told = True
                log.info("[PACE] %s waits %.0f s after the last action.", tag, left)
            time.sleep(min(_POLL_SECONDS, left) if left > 0 else _POLL_SECONDS)
    finally:
        with _guard:
            _waiting.pop(ticket, None)


def mine(turn) -> bool:
    """False when another action went out since this turn was given, e.g. while its job waited for Safari."""
    with _guard:
        return turn is None or turn == _last["turn"]


def done(tag: str, key: str = "") -> None:
    """The action left the page (or may have): the next gap starts now, not when this one was let through."""
    if tag in PACED:
        with _guard:
            _last.update(at=time.time(), key=key, turn=_last["turn"] + 1)


def spared(turn) -> None:
    """This turn pressed nothing (a post already reposted, a page X never drew): the clock goes back to the last
    real action, so the next one does not wait a gap for nothing (2026-12-16, 18:05: a minute for each post the
    coach listed again, and no Reply in four minutes)."""
    with _guard:
        if turn is not None and turn == _last["turn"] and _last.get("before"):
            at, key = _last["before"]
            _last.update(at=at, key=key, before=None)


def reset() -> None:
    with _guard:
        _waiting.clear()
        _last.update(at=None, key="", gap=0.0, same=0.0)
