"""Grok Imagine clips still rendering, before any post (Operator, 2026-12-05).

"do at least 2 video dance a day with grok imagine - make sure its extremely smooth high 60 frames
per second use the agent mode", "I gave you music use that for 30s grok imagine with agent", "make
sure they all high quality 60 fps". An Agent clip takes minutes, and its ffmpeg conversion to 1080p 60 fps
(asked in the same request) takes minutes more: the studio starts one, lets Safari go, and comes back to check it. This file is
that waiting list. It is disposable: a lost row is a lost render, never a post. The post itself is
claimed in creative_store, as every studio post, only when the clip is ready.
"""
from datetime import datetime
import uuid

from ..core.state_store import DISPOSABLE, StateFile
from . import active_hours

STATE = StateFile("creative_renders.json", {"renders": []}, DISPOSABLE)
STATES = ("rendering", "ready", "posted", "failed", "redone", "rejected")
OPEN = ("rendering", "upscaling", "ready")  # "upscaling": rows of the first hour of December 5
# A clip the review rejected on its second try holds its slot and its source for good (the Operator, 2026-12-06:
# "If it's still not satisfying after a second prompt, discard it and save it in your data base").
HELD = OPEN + ("rejected",)
_FIELDS = {"kind", "slot", "caption", "prompt", "credit", "quote", "idea", "seconds", "aspect", "track",
           "post", "video", "upscale_post", "state", "checked", "checks", "note", "fps", "width", "height",
           "duration", "asked", "url", "page", "seen", "file", "attempt", "first", "rating", "review",
           "reviewed", "review_tries", "transcript", "lines"}


def _data() -> dict:
    data = STATE.read()
    if not isinstance(data, dict) or not isinstance(data.get("renders"), list):
        return {"renders": []}
    data["renders"] = [row for row in data["renders"] if isinstance(row, dict) and row.get("id")]
    return data


def renders() -> list:
    return _data()["renders"]


def open_renders() -> list:
    """Renders not yet posted or given up, oldest first."""
    return [row for row in renders() if row.get("state") in OPEN]


def get(ident: str) -> dict:
    return next((row for row in renders() if row.get("id") == ident), {})


def add(**fields) -> str:
    """Record a render just started on Grok's side; returns its id."""
    ident = uuid.uuid4().hex[:12]
    now = active_hours.now_local().isoformat()
    row = {key: value for key, value in fields.items() if key in _FIELDS}
    row.update(id=ident, state=row.get("state") or "rendering", started=now, checked="", checks=0)
    with STATE._lock:
        data = _data()
        data["renders"].append(row)
        # Keep the history short: the open ones and the latest 200 others.
        closed = [r for r in data["renders"] if r.get("state") not in OPEN]
        if len(closed) > 200:
            drop = {r["id"] for r in closed[:len(closed) - 200]}
            data["renders"] = [r for r in data["renders"] if r["id"] not in drop]
        STATE.write(data)
    return ident


def update(ident: str, **fields) -> dict:
    with STATE._lock:
        data = _data()
        for row in data["renders"]:
            if row.get("id") == ident:
                row.update({key: value for key, value in fields.items() if key in _FIELDS})
                STATE.write(data)
                return dict(row)
    return {}


def started_at(row: dict):
    try:
        return datetime.fromisoformat(row.get("started", ""))
    except (TypeError, ValueError):
        return None


def checked_at(row: dict):
    try:
        return datetime.fromisoformat(row.get("checked", ""))
    except (TypeError, ValueError):
        return None


def _held() -> list:
    return [row for row in renders() if row.get("state") in HELD]


def slots_taken(now=None) -> set:
    """Slots of today with a render still open, or whose clip the review rejected twice: the studio does not
    start them again."""
    now = now or active_hours.now_local()
    day = now.date().isoformat()
    return {row.get("slot", "") for row in _held() if str(row.get("slot", "")).startswith(day)
            or str(row.get("slot", "")).startswith(("startup/" + day, "coach/" + day, "operator/" + day))}


def sources_taken() -> set:
    """Posts a render in flight already answers (the watched author's originals), or a rejected one gave up on."""
    return {row.get("quote", "") for row in _held() if row.get("quote")}
