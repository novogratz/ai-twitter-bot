"""The studio's own posts: one post per source for ever, daily counts by kind, spacing.

Operator, 2026-12-04: "bot to bring news AI updates and some creative posts ... during the
day", "Do at least 3 grok imagine per day", "any Elon musk tweet ... generate a grok imagine
that you can upload as a response". Kinds: `imagine` (a Grok Imagine clip, fresh or quoting a
hot AI post), `news` (a short take quoting a fresh AI news post) and `watch` (a Grok Imagine
response quoting a new original of the watched author) and `faceswap` (2026-12-05: a viral clip
remade on redothat.ai with one of the cast; its source is the clip it remade) and `coach` (2026-12-09: a text
post or a credited quote of the coach's post ideas, posted through its own button).

A claim is written before the browser can send anything and is never released once the Post
click may have happened: an uncertain send keeps its source, its daily count and its spacing,
and is never retried. Slots record which scheduled opportunity a post took.
"""
from datetime import date, datetime, timedelta
import uuid

from ..core import settings
from ..core.state_errors import StateUnreadable
from ..core.state_store import GUARDED, StateFile
from ..x import x_urls
from . import active_hours

STATE = StateFile("creative_posts.json", {"posts": []}, GUARDED)
KINDS = ("imagine", "news", "watch", "faceswap", "life", "coach")
STATUSES = ("pending", "confirmed", "released")
_CAPS = {"imagine": "CREATIVE_IMAGINE_PER_DAY", "news": "CREATIVE_NEWS_PER_DAY", "watch": "CREATIVE_WATCH_PER_DAY",
         "faceswap": "FACESWAP_PER_DAY", "life": "CREATIVE_LIFE_PER_DAY", "coach": "COACH_EXTRA_POSTS_PER_DAY"}


def posts() -> list:
    data = STATE.read()
    try:
        rows = data["posts"]
        for row in rows:
            if (row["kind"] not in KINDS or row["status"] not in STATUSES or not isinstance(row["id"], str)
                    or not isinstance(row["source"], str) or not isinstance(row["caption"], str)
                    or not datetime.fromisoformat(row["at"]).tzinfo):
                raise ValueError("invalid creative post")
    except (TypeError, ValueError, KeyError, AttributeError) as exc:
        raise StateUnreadable("Creative post history malformed; preserve and repair creative_posts.json") from exc
    return rows


def _live(rows):
    return [row for row in rows if row["status"] != "released"]


def _today(rows, now):
    return [row for row in _live(rows) if datetime.fromisoformat(row["at"]).astimezone(now.tzinfo).date() == now.date()]


def used(source: str) -> bool:
    """A source already quoted, or claimed by an uncertain send, is never used again."""
    sid = x_urls.status_id(x_urls.canonical_status_url(source)) if source else ""
    return bool(sid) and any(x_urls.status_id(row["source"]) == sid for row in _live(posts()))


def count_today(kind: str = "", now=None) -> int:
    now = now or active_hours.now_local()
    return sum(1 for row in _today(posts(), now) if not kind or row["kind"] == kind)


def slots_done(now=None) -> set:
    now = now or active_hours.now_local()
    return {row.get("slot", "") for row in _today(posts(), now) if row.get("slot")}


def last_at(now=None):
    rows = _live(posts())
    return max((datetime.fromisoformat(row["at"]) for row in rows), default=None)


def paused(kind: str, now=None) -> str:
    """The date Grok Imagine resumes, while `kind` is a Grok Imagine kind paused before it; "" otherwise.
    Benoit in the lab group, 2026-12-09, 01:23: "pause grok imagine until Sunday then do things to the level of
    [our October 6 WoW Forever post] once a day"."""
    until = settings.get("CREATIVE_IMAGINE_PAUSED_UNTIL").strip()
    if kind not in ("imagine", "watch") or not until:
        return ""
    now = now or active_hours.now_local()
    try:
        return until if now.date() < date.fromisoformat(until) else ""
    except ValueError:
        return until                        # a date that cannot be read pauses rather than posts


def cap(kind: str, now=None) -> int:
    """The day's ceiling of `kind`: its setting, 0 while Grok Imagine is paused."""
    return 0 if paused(kind, now) else settings.get(_CAPS[kind])


def kind_full(kind: str, now=None) -> bool:
    """This kind's daily ceiling is reached (a ceiling of 0 turns the kind off)."""
    now = now or active_hours.now_local()
    return sum(1 for row in _today(posts(), now) if row["kind"] == kind) >= cap(kind, now)


def refusal(kind: str, source: str = "", now=None) -> str:
    """Why the studio may not post `kind` now; "" when it may."""
    if kind not in KINDS:
        return "unknown creative kind"
    if not settings.get("FACESWAP_ENABLED" if kind == "faceswap" else "CREATIVE_ENABLED"):
        return "face swaps disabled" if kind == "faceswap" else "creative posts disabled"
    now = now or active_hours.now_local()
    rows = posts()
    today = _today(rows, now)
    if len(today) >= settings.get("CREATIVE_MAX_POSTS_PER_DAY"):
        return f"daily studio ceiling reached ({len(today)})"
    if until := paused(kind, now):
        return f"Grok Imagine paused until {until}"
    if kind not in ("watch", "faceswap"):     # 2026-12-09: "do redothat.ai all day", "i dont want to pause anything"
        from ..core import coach_picks
        if held := coach_picks.originals_held(now):
            return f"the coach holds originals until {held}"
    ceiling = cap(kind, now)
    if sum(1 for row in today if row["kind"] == kind) >= ceiling:
        return f"daily {kind} ceiling reached ({ceiling})"
    if source and used(source):
        return "source already used by a studio post"
    live = _live(rows)
    if live:
        latest = max(datetime.fromisoformat(row["at"]) for row in live)
        gap = settings.get("CREATIVE_WATCH_GAP_MINUTES" if kind == "watch" else "CREATIVE_MIN_GAP_MINUTES")
        if now - latest < timedelta(minutes=gap):
            return f"studio posts keep {gap} minutes apart"
    return ""


def claim(kind: str, source: str, caption: str, prompt: str = "", slot: str = "") -> str:
    """Record a post about to be attempted; returns its id, "" when refused."""
    with STATE._lock:
        if refusal(kind, source):
            return ""
        data = STATE.read()
        posts()  # validate before writing
        ident = uuid.uuid4().hex
        data["posts"].append({"id": ident, "kind": kind, "source": x_urls.canonical_status_url(source) if source else "",
                              "caption": caption, "prompt": prompt, "slot": slot, "status": "pending",
                              "at": active_hours.now_local().isoformat(), "url": "", "grok": ""})
        STATE.write(data)
        return ident


def settle(ident: str, *, shipped: bool, sent: bool = True, url: str = "", grok: str = "") -> None:
    """Confirm a shipped post; release one that provably never reached X; keep an uncertain one pending."""
    with STATE._lock:
        data = STATE.read()
        posts()
        for row in data["posts"]:
            if row["id"] == ident:
                if shipped:
                    row.update(status="confirmed", url=url or row.get("url", ""), grok=grok or row.get("grok", ""))
                elif not sent:
                    row["status"] = "released"
                elif grok:
                    row["grok"] = grok
                STATE.write(data)
                return


def note_grok(ident: str, grok: str) -> None:
    settle(ident, shipped=False, sent=True, grok=grok)


def recent(kind: str = "", limit: int = 12) -> list:
    rows = [row for row in _live(posts()) if not kind or row["kind"] == kind]
    return rows[-limit:]
