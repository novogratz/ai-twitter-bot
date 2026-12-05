"""The accounts the growth routine picked to follow, and what it did for each (Operator, 2026-12-05).

Two reasons: `pick`, a relevant big AI account found among the authors we answer ("find relevant
accounts to follow everyday like 10 to 20 the best ones"), and `engaged`, a big or verified account that
liked or reposted one of our posts ("we make sure we follow them"). A picked handle is the `PICK`
relation of follow_policy: the follow chokepoint admits it, every follow cap still applies. Duplicate
writes are prevented elsewhere (followed accounts, the Replied store, the liked cache), so this file is
disposable: a malformed copy starts over.
"""
from datetime import datetime, timedelta

from ..core import settings
from ..core.state_store import DISPOSABLE, StateFile
from . import active_hours

STATE = StateFile("growth_follows.json", {"picks": {}, "considered": {}, "lists": {}, "quotes": {}}, DISPOSABLE)
REASONS = ("pick", "engaged")


def _data() -> dict:
    data = STATE.read()
    if not isinstance(data, dict):
        return {"picks": {}, "considered": {}, "lists": {}, "quotes": {}}
    for key in ("picks", "considered", "lists", "quotes"):
        if not isinstance(data.get(key), dict):
            data[key] = {}
    return data


def enabled() -> bool:
    return bool(settings.get("GROWTH_FOLLOW_ENABLED"))


def follow_allowed(handle: str) -> bool:
    """The follow chokepoint's restricted-mode gate: only a handle the growth routine picked."""
    return bool(settings.get("GROWTH_FOLLOW_ENABLED")) and bool(reason(handle))


def reason(handle: str) -> str:
    """"pick" or "engaged" while the routine is working on this handle, else ""."""
    row = _data()["picks"].get((handle or "").lower().lstrip("@"))
    return row.get("reason", "") if isinstance(row, dict) and row.get("reason") in REASONS else ""


def add(handle: str, why: str, followers: int | None, source: str = "") -> None:
    if why not in REASONS:
        raise ValueError("unknown growth reason")
    handle = handle.lower().lstrip("@")
    with STATE._lock:
        data = _data()
        data["picks"][handle] = {"reason": why, "followers": followers, "source": source,
                                 "at": active_hours.now_local().isoformat(), "done": {}}
        STATE.write(data)


def mark(handle: str, step: str, result: str) -> None:
    handle = handle.lower().lstrip("@")
    with STATE._lock:
        data = _data()
        row = data["picks"].get(handle)
        if isinstance(row, dict):
            row.setdefault("done", {})[step] = result
            STATE.write(data)


def note(handle: str, **fields) -> None:
    """Keep page facts beside a pick (its pinned post, the other post to like) for a later resume."""
    handle = handle.lower().lstrip("@")
    with STATE._lock:
        data = _data()
        row = data["picks"].get(handle)
        if isinstance(row, dict):
            row.update({k: v for k, v in fields.items() if k not in ("reason", "at", "done")})
            STATE.write(data)


def picks(why: str = "") -> dict:
    return {h: r for h, r in _data()["picks"].items()
            if isinstance(r, dict) and (not why or r.get("reason") == why)}


def started_today(why: str, now=None) -> int:
    now = now or active_hours.now_local()
    count = 0
    for row in picks(why).values():
        try:
            if datetime.fromisoformat(row["at"]).astimezone(now.tzinfo).date() == now.date():
                count += 1
        except (KeyError, TypeError, ValueError):
            continue
    return count


def considered(handle: str, days: int = 30, now=None) -> bool:
    """A handle already picked, or checked and passed over, within `days`."""
    handle = (handle or "").lower().lstrip("@")
    data = _data()
    if handle in data["picks"]:
        return True
    try:
        at = datetime.fromisoformat(data["considered"].get(handle, ""))
    except (TypeError, ValueError):
        return False
    now = now or active_hours.now_local()
    return now - at.astimezone(now.tzinfo) < timedelta(days=days)


def consider(handle: str, why: str) -> None:
    handle = (handle or "").lower().lstrip("@")
    with STATE._lock:
        data = _data()
        data["considered"][handle] = active_hours.now_local().isoformat()
        if len(data["considered"]) > 5000:
            for key in sorted(data["considered"], key=data["considered"].get)[:1000]:
                del data["considered"][key]
        STATE.write(data)


def list_read_at(status_id: str):
    try:
        return datetime.fromisoformat(_data()["lists"].get(status_id, ""))
    except (TypeError, ValueError):
        return None


def mark_list_read(status_id: str) -> None:
    with STATE._lock:
        data = _data()
        data["lists"][status_id] = active_hours.now_local().isoformat()
        if len(data["lists"]) > 300:
            for key in sorted(data["lists"], key=data["lists"].get)[:100]:
                del data["lists"][key]
        STATE.write(data)


# --- quotes of our posts (Operator, 2026-12-05: "reply to people quote retweeting my bangers and like it")

QUOTE_STEPS = ("like", "reply")


def quotes() -> dict:
    return {u: r for u, r in _data()["quotes"].items() if isinstance(r, dict)}


def add_quote(url: str, of: str, text: str) -> None:
    with STATE._lock:
        data = _data()
        data["quotes"].setdefault(url, {"of": of, "text": text[:1200], "at": active_hours.now_local().isoformat(),
                                        "done": {}})
        if len(data["quotes"]) > 2000:
            for key in sorted(data["quotes"], key=lambda k: data["quotes"][k].get("at", ""))[:500]:
                del data["quotes"][key]
        STATE.write(data)


def note_quote(url: str, **fields) -> None:
    with STATE._lock:
        data = _data()
        row = data["quotes"].get(url)
        if isinstance(row, dict):
            row.update({k: v for k, v in fields.items() if k not in ("at", "done")})
            STATE.write(data)


def mark_quote(url: str, step: str, result: str) -> None:
    with STATE._lock:
        data = _data()
        row = data["quotes"].get(url)
        if isinstance(row, dict):
            row.setdefault("done", {})[step] = result
            STATE.write(data)


def quotes_pending(now=None, hours: int = 12) -> list:
    """[(url, row)] seen within `hours` with a step still to do, oldest first."""
    now = now or active_hours.now_local()
    rows = []
    for url, row in quotes().items():
        try:
            at = datetime.fromisoformat(row["at"])
        except (KeyError, TypeError, ValueError):
            continue
        if now - at.astimezone(now.tzinfo) < timedelta(hours=hours) and any(s not in row.get("done", {}) for s in QUOTE_STEPS):
            rows.append((at, url, row))
    return [(url, row) for _, url, row in sorted(rows, key=lambda r: r[0])]
