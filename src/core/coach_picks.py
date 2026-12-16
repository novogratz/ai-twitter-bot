"""Posts the Operator's coach picked for a Reply: a short-lived, process-local allowlist.

Operator, 2026-12-04: "there is a SI maximalist coach ... please follow what the bot says as well,
do the things bot says we should do on top of your flow". The coach (a Grok bot in X chat) names
big posts to answer, some outside the AI niche (tech, space, a good joke). A pick lifts only the
AI-topic requirement and the parent-like floor for that exact status; every other check (excluded
topics, opt-outs, no-bot requests, one Reply per post for ever, spacing, the
daily ceiling, the final text rules) still applies. Never a publication claim.
"""
import threading
import time

from ..x import x_urls

_TTL_SECONDS = 4 * 3600
_lock = threading.Lock()
_picks = {}  # status ID -> monotonic expiry


def pick(url: str) -> bool:
    sid = x_urls.status_id(x_urls.canonical_status_url(url) or "")
    if not sid:
        return False
    with _lock:
        now = time.monotonic()
        for key in [k for k, until in _picks.items() if until <= now]:
            del _picks[key]
        _picks[sid] = now + _TTL_SECONDS
        if len(_picks) > 400:
            for key in sorted(_picks, key=_picks.get)[:100]:
                del _picks[key]
    return True


def picked(url: str) -> bool:
    sid = x_urls.status_id(x_urls.canonical_status_url(url or "") or "")
    with _lock:
        return bool(sid) and _picks.get(sid, 0) > time.monotonic()


def clear():
    with _lock:
        _picks.clear()


# 2026-12-09: each report's "DO THIS NOW" can say "Hold originals until 11:30 AM"; the Operator: "doing everything it
# asks". Until then no studio post or face swap goes out (the watched author's clips are Replies, not originals).
_hold = {"until": None}


def hold_originals(until) -> None:
    with _lock:
        _hold["until"] = until


def originals_held(now) -> str:
    """The coach's hold on new originals, "" when none: its end as the coach wrote it."""
    with _lock:
        until = _hold["until"]
    return until.strftime("%I:%M %p").lstrip("0") if until is not None and now < until else ""


# 2026-12-16: the coach's list in plain words, for the Telegram status.
_progress = {"text": "no report read yet"}


def note_progress(text: str) -> None:
    with _lock:
        _progress["text"] = text


def progress() -> str:
    with _lock:
        return _progress["text"]
