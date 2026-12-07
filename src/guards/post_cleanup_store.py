"""Records of the 8-hour view rule for the bot's new posts (Operator, 2026-12-05).

"when we do a new post with this bot, if it does less than 1000 views in 8hours, delete it,
otherwise leave it". Every post the studio or the face-swap job confirmed in creative_store after
the rule started (`since`, stamped on the first run) is read once POST_CLEANUP_HOURS after it went
out: under POST_CLEANUP_MIN_VIEWS it is deleted, otherwise kept for ever. Replies, older posts and
the pinned post are never touched. A count that cannot be read is tried again (six times at
most), then the post is kept: a missing number is never read as zero.

Operator, 2026-12-06: "you should delete even the manual posts if they dont meet the 1k views in
16hours". With POST_CLEANUP_MANUAL, the posts made by hand on the profile are judged the same way
from the moment that rule began (`manual_since`); the job finds them on the Posts tab (`manual`).
Operator, 2026-12-07: "delete the posts of the day that are low quality with low views - I let you judge how a
successful post is or not. Let's focus on the one that make views. Do this periodically 3 to 4 times a day".
Day passes (`day_passes`) at POST_CLEANUP_DAY_TIMES judge today's posts from POST_CLEANUP_DAY_HOURS on.
"""
from datetime import datetime, timedelta

from ..core import settings
from ..core.logger import log
from ..core.state_store import GUARDED, StateFile
from . import active_hours, creative_store
from ..x import x_urls

STATE = StateFile("post_cleanup.json", {"since": "", "posts": {}, "manual_since": "", "manual": {}, "day_passes": []},
                  GUARDED)
MAX_READS = 6
_PER_RUN = 3


def _data() -> dict:
    data = STATE.read()
    data.setdefault("since", "")
    data.setdefault("posts", {})
    data.setdefault("manual_since", "")
    data.setdefault("manual", {})
    data.setdefault("day_passes", [])
    return data


def _since():
    data = _data()
    return datetime.fromisoformat(data["since"]) if data["since"] else None


def start() -> datetime:
    """Stamp the moment the rule began; posts before it are never judged."""
    with STATE._lock:
        data = _data()
        if not data["since"]:
            data["since"] = active_hours.now_local().isoformat()
            STATE.write(data)
            log.info("[CLEANUP] View rule starts now: posts from %s on are judged at %d h.",
                     data["since"], settings.get("POST_CLEANUP_HOURS"))
        return datetime.fromisoformat(data["since"])


def manual_start() -> datetime:
    """Stamp the moment the rule began for the posts made by hand; earlier ones are never judged."""
    with STATE._lock:
        data = _data()
        if not data["manual_since"]:
            data["manual_since"] = active_hours.now_local().isoformat()
            STATE.write(data)
            log.info("[CLEANUP] Manual posts from %s on are judged at %d h too.", data["manual_since"],
                     settings.get("POST_CLEANUP_HOURS"))
        return datetime.fromisoformat(data["manual_since"])


def add_manual(url: str, at: datetime, text: str) -> bool:
    """Record a post made by hand after the manual rule began; False when it is older or known."""
    url = x_urls.canonical_status_url(url)
    with STATE._lock:
        data = _data()
        since = datetime.fromisoformat(data["manual_since"]) if data["manual_since"] else None
        if not url or not since or at < since or url in data["manual"]:
            return False
        data["manual"][url] = {"at": at.isoformat(), "caption": (text or "")[:200]}
        STATE.write(data)
    return True


def _ours(since) -> list:
    """The posts the rule judges: the bot's confirmed posts since `since`, then those made by hand."""
    bot = [row for row in creative_store.posts()
           if row["status"] == "confirmed" and x_urls.canonical_status_url(row.get("url", ""))
           and datetime.fromisoformat(row["at"]) >= since]
    known = {x_urls.canonical_status_url(row["url"]) for row in bot}
    manual = [{"url": url, "at": row["at"], "kind": "manual", "caption": row.get("caption", "")}
              for url, row in _data()["manual"].items()
              if url not in known and settings.get("POST_CLEANUP_MANUAL")]
    return bot + manual


def eligible(url: str) -> bool:
    """A post the bot made and confirmed after the rule started, not yet kept or deleted."""
    since = _since()
    url = x_urls.canonical_status_url(url)
    if not since or not url:
        return False
    decided = _data()["posts"].get(url, {}).get("decision")
    return decided not in ("kept", "deleted") and any(
        x_urls.canonical_status_url(row["url"]) == url for row in _ours(since))


def day_pass_done(key: str) -> bool:
    """A day pass ("YYYY-MM-DD HH:MM") already run; a restart never runs it twice."""
    return key in _data()["day_passes"]


def mark_day_pass(key: str) -> None:
    with STATE._lock:
        data = _data()
        if key not in data["day_passes"]:
            data["day_passes"] = (data["day_passes"] + [key])[-40:]
            STATE.write(data)


def _note(url: str, **fields) -> dict:
    with STATE._lock:
        data = _data()
        row = data["posts"].setdefault(url, {"reads": 0})
        row.update(fields)
        STATE.write(data)
        return row


