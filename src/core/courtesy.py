"""Posts the growth routine likes and answers on an account it follows: a short-lived, process-local allowlist.

Operator, 2026-12-05: "find relevant accounts to follow everyday like 10 to 20 the best ones and follow
them + like and comment their pin post + like another post of them", then "when big accounts or verified
accounts like or retweet our posts, we make sure we follow them + we like and reply on top of their pin
post and we like a random post relevant in their home page".

A pinned post is often older than a day and away from the AI topic. An allowance lifts, for that exact
status only, the 24-hour source age, the AI-topic evidence, the parent-like floor, the author follower
floor (the one Reply per author a day is gone for every Reply since 2026-12-11). Excluded topics, opt-outs, no-bot requests, one Reply per post
for ever, Reply spacing, the daily Reply ceiling and the final text rules still apply. Never a
publication claim.
"""
import threading
import time

from ..x import x_urls

_TTL_SECONDS = 3600
_lock = threading.Lock()
_allowed = {}  # status ID -> (monotonic expiry, actions)


def allow(url: str, actions=("like", "reply")) -> bool:
    sid = x_urls.status_id(x_urls.canonical_status_url(url or "") or "")
    if not sid:
        return False
    with _lock:
        now = time.monotonic()
        for key in [k for k, (until, _) in _allowed.items() if until <= now]:
            del _allowed[key]
        _allowed[sid] = (now + _TTL_SECONDS, frozenset(actions))
        if len(_allowed) > 200:
            for key in sorted(_allowed, key=lambda k: _allowed[k][0])[:50]:
                del _allowed[key]
    return True


def allowed(url: str, action: str = "") -> bool:
    """True while this exact status may get `action` ("like" or "reply"; "" for either)."""
    sid = x_urls.status_id(x_urls.canonical_status_url(url or "") or "")
    with _lock:
        until, actions = _allowed.get(sid, (0, frozenset()))
    return bool(sid) and until > time.monotonic() and (not action or action in actions)


def active() -> bool:
    now = time.monotonic()
    with _lock:
        return any(until > now for until, _ in _allowed.values())


def clear():
    with _lock:
        _allowed.clear()
