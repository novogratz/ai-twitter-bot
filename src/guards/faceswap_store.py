"""Face-swap remakes on redothat.ai, from start to post (Operator, 2026-12-05).

One row per remake: the source clip, who plays instead, the redothat generation id and where it
stands (rendering, ready, rejected, failed, posted). A source is tried once for ever, whatever
happened to it; the post itself is claimed in creative_store (kind `faceswap`), which owns the
daily ceilings, the spacing and the uncertain-send rule.
"""
from datetime import datetime

from ..core.state_errors import StateUnreadable
from ..core.state_store import GUARDED, StateFile
from ..x import x_urls
from . import active_hours

STATE = StateFile("faceswap_jobs.json", {"jobs": [], "declined": []}, GUARDED)
STATES = ("rendering", "ready", "rejected", "failed", "posted")


def _data() -> dict:
    data = STATE.read()
    try:
        for row in data["jobs"]:
            if (row["state"] not in STATES or not isinstance(row["id"], str) or not isinstance(row["source"], str)
                    or not datetime.fromisoformat(row["at"]).tzinfo):
                raise ValueError("invalid face swap job")
        if not all(isinstance(url, str) for url in data["declined"]):
            raise ValueError("invalid declined source")
    except (TypeError, ValueError, KeyError, AttributeError) as exc:
        raise StateUnreadable("Face swap history malformed; preserve and repair faceswap_jobs.json") from exc
    return data


def jobs(state: str = "") -> list:
    return [row for row in _data()["jobs"] if not state or row["state"] == state]


def _key(source: str) -> str:
    """An X post by its status ID; a TikTok or Instagram link (sent on Telegram) by itself."""
    sid = x_urls.status_id(x_urls.canonical_status_url(source))
    return f"x:{sid}" if sid else source.strip().split("?")[0].rstrip("/")


def tried(source: str) -> bool:
    """A clip already remade or declined is never tried again."""
    key = _key(source)
    data = _data()
    return bool(key) and (any(_key(row["source"]) == key for row in data["jobs"])
                          or any(_key(url) == key for url in data["declined"]))


def decline(source: str, reason: str) -> None:
    with STATE._lock:
        data = _data()
        url = x_urls.canonical_status_url(source) or source.strip()
        if url and url not in data["declined"]:
            data["declined"].append(url)
            data["declined"] = data["declined"][-2000:]
            STATE.write(data)


def forget(sources) -> int:
    """Take clips off the declined list, so a search may find and judge them again; returns how many.

    2026-12-10, Benoit, on the searches running dry: "Find more", "your job is to improve it". 548 viral clips of the
    last 30 days had been declined by a rule since dropped ("N faces found; one or two clearly visible people needed",
    before his "lots of characters" of December 9; "Link to a list", before /video/1) or by a passing redothat
    problem ("video check did not appear", "cannot be fetched right now"). A remade clip is never forgotten."""
    keys = {_key(url) for url in sources if _key(url)}
    with STATE._lock:
        data = _data()
        kept = [url for url in data["declined"] if _key(url) not in keys]
        gone = len(data["declined"]) - len(kept)
        if gone:
            data["declined"] = kept
            STATE.write(data)
    return gone


def started_today(now=None) -> int:
    now = now or active_hours.now_local()
    return sum(1 for row in jobs() if datetime.fromisoformat(row["at"]).astimezone(now.tzinfo).date() == now.date())


def add(ident: str, source: str, person: str, profile: str, source_text: str) -> None:
    with STATE._lock:
        data = _data()
        data["jobs"].append({"id": ident, "source": x_urls.canonical_status_url(source) or source.strip(), "person": person,
                             "profile": profile, "source_text": source_text[:1200], "state": "rendering",
                             "at": active_hours.now_local().isoformat(), "checked": "", "path": "",
                             "caption": "", "reason": "", "url": ""})
        STATE.write(data)


def update(ident: str, **fields) -> None:
    if "state" in fields and fields["state"] not in STATES:
        raise ValueError("unknown face swap state")
    with STATE._lock:
        data = _data()
        for row in data["jobs"]:
            if row["id"] == ident:
                row.update(fields)
                STATE.write(data)
                return
