"""Read one day's queue.json. Old days, bad shapes, and link-only rows never become posts."""
import json
from datetime import date, datetime
from zoneinfo import ZoneInfo

from .policy import Policy
from .rules import (
    caption_problem, cast_of, collapse, http_url, source_post_id, valid_id, x_clear,
)

ACCEPTED_ZONES = {"America/Toronto", "America/Montreal"}


def parse_queue(raw, *, today: date, policy: Policy, filenames: set[str]) -> tuple[list[dict], list[tuple[str, str]], str]:
    """Return (posts, skipped id/reason pairs, whole-queue error).

    A whole-queue error means nothing in the file is imported. Skipped rows are one bad post each.
    """
    if isinstance(raw, (bytes, str)):
        try:
            data = json.loads(raw)
        except ValueError:
            return [], [], "queue.json is not JSON"
    else:
        data = raw
    if not isinstance(data, dict):
        return [], [], "queue is not an object"
    try:
        queued = date.fromisoformat(str(data.get("date") or ""))
    except ValueError:
        return [], [], "queue date is missing"
    if queued != today:
        return [], [], "queue is not from today"
    zone_name = str(data.get("timezone") or "")
    if zone_name not in ACCEPTED_ZONES:
        return [], [], "queue timezone is not Toronto or Montreal"
    posts = data.get("posts")
    if not isinstance(posts, list):
        return [], [], "queue posts is not a list"
    zone = ZoneInfo(policy.timezone or "America/Toronto")
    kept = []
    skipped = []
    seen_names = set()
    seen_ids = set()
    for index, post in enumerate(posts):
        ident, reason, row = _one(post, index, policy, filenames, seen_names, seen_ids, zone)
        if reason:
            skipped.append((ident, reason))
            continue
        kept.append(row)
    if len(kept) > 10:
        ranked = sorted(enumerate(kept), key=lambda pair: (pair[1]["priority"], pair[0]))
        keep_ids = {ranked[i][1]["id"] for i in range(10)}
        kept_now = []
        for row in kept:
            if row["id"] in keep_ids:
                kept_now.append(row)
            else:
                skipped.append((row["id"], "over the daily ten"))
        kept = kept_now
    return kept, skipped, ""


def _one(post, index, policy: Policy, filenames: set[str], seen_names: set, seen_ids: set, zone: ZoneInfo):
    if not isinstance(post, dict):
        return f"row-{index}", "malformed entry", None
    ident = str(post.get("id") or "").strip() or f"row-{index}"
    if not valid_id(post.get("id")):
        return ident, "malformed id", None
    if ident in seen_ids:
        return ident, "duplicate id", None
    seen_ids.add(ident)
    filename = str(post.get("filename") or "").strip()
    if not filename or "/" in filename or "\\" in filename or filename != filename.split("/")[-1]:
        return ident, "link-only or incomplete", None
    if not filename.lower().endswith(".mp4"):
        return ident, "link-only or incomplete", None
    if filename not in filenames:
        return ident, "incomplete download", None
    if filename in seen_names:
        return ident, "duplicate filename", None
    seen_names.add(filename)
    creator = " ".join(str(post.get("creator") or "").split())
    if creator.casefold() in {item.casefold() for item in policy.blocked_creators}:
        return ident, "blocked creator", None
    person, why = cast_of(post, policy)
    if why:
        return ident, why, None
    caption = collapse(post.get("caption") or "")
    why = caption_problem(caption, creator, policy)
    if why:
        return ident, why, None
    source = http_url(post.get("source_url"))
    if source is None:
        return ident, "source url", None
    origin = source_post_id(post.get("original_post_id"))
    if origin is None:
        return ident, "original post id", None
    if not x_clear(post.get("x_check")):
        return ident, "not cleared for X", None
    when = _when(post.get("scheduled_at"), zone)
    return ident, "", {
        "id": ident,
        "filename": filename,
        "caption": caption,
        "creator": creator,
        "source_url": source,
        "original_post_id": origin,
        "scheduled_at": when,
        "priority": person.priority,
        "x_check": json.dumps(post.get("x_check"), ensure_ascii=False)[:500],
        "duration": _number(post.get("duration")),
        "width": _int(post.get("width")),
        "height": _int(post.get("height")),
        "fps": _number(post.get("fps")),
        "seq": index,
    }


def _when(value, zone: ZoneInfo):
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=zone)
    return parsed.astimezone(zone)


def _number(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None
