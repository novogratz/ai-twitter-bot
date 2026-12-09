"""The coach's latest post ideas, handed from the coach job to the studio; disposable.

Operator, 2026-12-04: follow the coach "on top of your flow". The studio reads the newest ideas
when it writes a concept, and may post one of them between its own slots.
"""
import threading
import time

_lock = threading.Lock()
_latest = {"text": "", "at": 0.0, "used": True}
_plan = {"items": [], "at": 0.0}
_TTL_SECONDS = 3 * 3600


def offer(text: str) -> None:
    text = (text or "").strip()
    if not text:
        return
    with _lock:
        if text != _latest["text"]:
            _latest.update(text=text[:6000], at=time.monotonic(), used=False)


def latest() -> str:
    with _lock:
        fresh = _latest["text"] and time.monotonic() - _latest["at"] <= _TTL_SECONDS
        return _latest["text"] if fresh else ""


def unused() -> str:
    """Ideas no studio post has taken yet."""
    with _lock:
        fresh = _latest["text"] and time.monotonic() - _latest["at"] <= _TTL_SECONDS
        return _latest["text"] if fresh and not _latest["used"] else ""


def mark_used() -> None:
    with _lock:
        _latest["used"] = True


def plan(items) -> None:
    """The newest report's post ideas, each with its time and ready text (2026-12-09); a report without any keeps
    the last plan."""
    items = list(items or ())
    if not items:
        return
    with _lock:
        _plan.update(items=items, at=time.monotonic())


def planned() -> list:
    with _lock:
        fresh = _plan["items"] and time.monotonic() - _plan["at"] <= _TTL_SECONDS
        return list(_plan["items"]) if fresh else []


def clear() -> None:
    with _lock:
        _latest.update(text="", at=0.0, used=True)
        _plan.update(items=[], at=0.0)
