"""What a supplied caption must already say, and why a post would be refused. Captions are not rewritten."""
import re
from datetime import datetime, timedelta

from .policy import Person, Policy

_ID = re.compile(r"^[A-Za-z0-9._-]{1,80}$")
_CLEAR = {"clear", "not_on_x", "absent", "none", "pass"}


def collapse(text: str) -> str:
    """The composer keeps one line. Store the line that will actually be posted."""
    return " ".join(str(text or "").split())


def valid_id(value) -> bool:
    text = str(value or "").strip()
    return text not in {".", ".."} and bool(_ID.fullmatch(text))


def x_clear(value) -> bool:
    """The manifest says this footage was not already on X. Anything else is not a clear pass."""
    if isinstance(value, str):
        return value.strip().casefold() in _CLEAR
    if not isinstance(value, dict) or not value:
        return False
    if value.get("on_x") is True or value.get("already_on_x") is True or value.get("found") is True:
        return False
    if str(value.get("status") or "").strip().casefold() == "found":
        return False
    if value.get("on_x") is False or value.get("already_on_x") is False or value.get("found") is False:
        return True
    if value.get("clear") is True or str(value.get("status") or "").strip().casefold() == "clear":
        return True
    return False


def match_cast(text: str, cast: tuple[Person, ...]) -> Person | None:
    """The earliest person in the Account list whose name is a whole word in `text`."""
    found = None
    for person in cast:
        aliases = sorted(person.aliases, key=len, reverse=True)
        if any(re.search(rf"(?<!\w){re.escape(alias)}(?!\w)", text or "", re.I) for alias in aliases):
            if found is None or person.priority < found.priority:
                found = person
    return found


def cast_of(post: dict, policy: Policy) -> tuple[Person | None, str]:
    """A `people` list that names nobody in the cast refuses the post even when the caption does."""
    people = post.get("people")
    if isinstance(people, list):
        text = " ".join(str(item) for item in people)
    elif people:
        text = str(people)
    else:
        text = ""
    if text.strip():
        hit = match_cast(text, policy.cast)
        if hit is None:
            return None, "people names nobody in the cast"
        return hit, ""
    hit = match_cast(str(post.get("caption") or ""), policy.cast)
    if hit is None:
        return None, "caption names nobody in the cast"
    return hit, ""


def credits_creator(caption: str, creator: str) -> bool:
    name = " ".join(str(creator or "").split())
    if not name:
        return False
    if name.casefold() in caption.casefold():
        return True
    handle = name[1:] if name.startswith("@") else ""
    if handle and re.search(rf"(?<!\w)@?{re.escape(handle)}(?!\w)", caption, re.I):
        return True
    tokens = [token for token in re.split(r"\s+", name) if len(token) >= 4]
    return any(re.search(rf"(?<!\w){re.escape(token)}(?!\w)", caption, re.I) for token in tokens)


def has_disclosure(caption: str, tokens: tuple[str, ...]) -> bool:
    for token in tokens:
        if token.casefold() == "ai":
            if re.search(r"\bai\b", caption, re.I):
                return True
            continue
        if token.casefold() in caption.casefold():
            return True
    return False


def caption_problem(caption: str, creator: str, policy: Policy) -> str:
    text = collapse(caption)
    if not text:
        return "empty caption"
    if len(text) > policy.max_caption_chars:
        return "caption too long"
    if not credits_creator(text, creator):
        return "caption drops the creator"
    if not has_disclosure(text, policy.disclosures):
        return "caption drops the AI disclosure"
    from ..guards import content_guard, respect_list
    ok, why = content_guard.validate(text, kind="original")
    if not ok:
        return why
    _cleaned, skipped = respect_list.scrub_text_or_skip(text)
    if skipped:
        return "respect list"
    return ""


def http_url(value) -> str | None:
    """'' when absent, the url when it is http(s), None when it is some other scheme."""
    text = str(value or "").strip()
    if not text:
        return ""
    if text.startswith("https://") or text.startswith("http://"):
        return text
    return None


def source_post_id(value) -> str | None:
    text = str(value or "").strip()
    if not text:
        return ""
    if len(text) <= 80 and " " not in text:
        return text
    return None


def publish_refusal(row: dict, *, now: datetime, paused: str, in_flight: int, last_published: str,
                    min_gap_minutes: int, per_day: int, publish_until) -> str:
    """Why this ready video must not be uploaded now. Empty when the send may proceed."""
    if paused:
        return "paused"
    if row.get("status") != "ready":
        return "not ready"
    if in_flight >= per_day:
        return "daily cap"
    if not row.get("path"):
        return "file missing"
    caption = collapse(row.get("caption") or "")
    if not caption:
        return "empty caption"
    scheduled = row.get("scheduled_at") or ""
    try:
        when = datetime.fromisoformat(scheduled)
    except ValueError:
        return "no slot"
    if when.tzinfo is None:
        when = when.replace(tzinfo=now.tzinfo)
    if now < when:
        return "not due"
    if now.time() > publish_until:
        return "past the publishing window"
    if last_published:
        try:
            previous = datetime.fromisoformat(last_published)
        except ValueError:
            previous = None
        if previous is not None and now < previous.astimezone(now.tzinfo) + timedelta(minutes=min_gap_minutes):
            return "too soon after the last post"
    from ..guards import content_guard
    if content_guard.is_duplicate(caption):
        return "near-duplicate of a recent post"
    return ""
