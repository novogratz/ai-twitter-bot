"""Records of the 8-hour view rule for the bot's new posts (Operator, 2026-12-05).

"when we do a new post with this bot, if it does less than 1000 views in 8hours, delete it,
otherwise leave it". Every post the studio or the face-swap job confirmed in creative_store after
the rule started (`since`, stamped on the first run) is read once POST_CLEANUP_HOURS after it went
out: under POST_CLEANUP_MIN_VIEWS it is deleted, otherwise kept for ever. Replies, older posts and
the pinned post are never touched. A count that cannot be read is tried again (six times at
most), then the post is kept: a missing number is never read as zero.
"""
from datetime import datetime, timedelta

from ..core import settings
from ..core.logger import log
from ..core.state_store import GUARDED, StateFile
from . import active_hours, creative_store
from ..x import x_urls

STATE = StateFile("post_cleanup.json", {"since": "", "posts": {}}, GUARDED)
MAX_READS = 6
_PER_RUN = 3


def _data() -> dict:
    data = STATE.read()
    data.setdefault("since", "")
    data.setdefault("posts", {})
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


def _ours(since) -> list:
    return [row for row in creative_store.posts()
            if row["status"] == "confirmed" and x_urls.canonical_status_url(row.get("url", ""))
            and datetime.fromisoformat(row["at"]) >= since]


def eligible(url: str) -> bool:
    """A post the bot made and confirmed after the rule started, not yet kept or deleted."""
    since = _since()
    url = x_urls.canonical_status_url(url)
    if not since or not url:
        return False
    decided = _data()["posts"].get(url, {}).get("decision")
    return decided not in ("kept", "deleted") and any(
        x_urls.canonical_status_url(row["url"]) == url for row in _ours(since))


def _note(url: str, **fields) -> dict:
    with STATE._lock:
        data = _data()
        row = data["posts"].setdefault(url, {"reads": 0})
        row.update(fields)
        STATE.write(data)
        return row


