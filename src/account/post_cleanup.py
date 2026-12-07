"""The 8-hour view rule's job (Operator, 2026-12-05): "when we do a new post with this bot, if it
does less than 1000 views in 8hours, delete it, otherwise leave it". The records and the rule of
which posts may be judged live in `guards/post_cleanup_store.py`."""
from datetime import datetime, timedelta

from ..core import settings
from ..core.logger import log
from ..guards import active_hours
from ..guards import post_cleanup_store
from ..guards.post_cleanup_store import MAX_READS, _PER_RUN, _data, _note, _ours, start
from ..x import x_urls

_MANUAL_READ = {"at": None}
_MANUAL_EVERY = timedelta(minutes=30)
_DAY_MAX = 6   # deletions in one day pass at most: a misread page never empties the profile


def day_floor(age: timedelta) -> int:
    """The views a post of the day needs at `age` to stay: POST_CLEANUP_DAY_VIEWS_PER_HOUR for every hour it has
    been out, never more than the 16-hour rule's own floor. Today's live posts made 150 to 280 views an hour in
    their first hours (read at 18:30 on December 7); a post under 100 an hour is the bottom of the day."""
    rate = settings.get("POST_CLEANUP_DAY_VIEWS_PER_HOUR")
    return min(settings.get("POST_CLEANUP_MIN_VIEWS"), int(rate * age.total_seconds() / 3600))


def day_pass_due(now) -> str:
    """The day pass due now, as "YYYY-MM-DD HH:MM", or "": a pass is due for two hours from its time, once."""
    if not settings.get("POST_CLEANUP_DAY_VIEWS_PER_HOUR"):
        return ""
    for clock in reversed([c.strip() for c in settings.get("POST_CLEANUP_DAY_TIMES").split(",") if c.strip()]):
        try:
            hour, minute = (int(part) for part in clock.split(":"))
            at = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
        except ValueError:
            continue
        if at <= now < at + timedelta(hours=2):
            key = f"{now.date().isoformat()} {hour:02d}:{minute:02d}"
            return "" if post_cleanup_store.day_pass_done(key) else key
    return ""


def _day_pass(now, key: str) -> None:
    """Operator, 2026-12-07: "delete the posts of the day that are low quality with low views - I let you judge how a
    successful post is or not. Let's focus on the one that make views. Do this periodically 3 to 4 times a day",
    then "I mean delete on Twitter as well". Today's posts on the Posts tab (the lab report's read when it is under
    half an hour old), pinned post and Replies never; a post at least POST_CLEANUP_DAY_HOURS old under `day_floor`
    is deleted, the weakest first, six at most. A page whose views mostly cannot be read judges nothing."""
    from ..creative import lab_chat
    from ..x import reply_metrics, twitter_client
    min_age = timedelta(hours=settings.get("POST_CLEANUP_DAY_HOURS"))
    rows = reply_metrics.last_own_posts(max_age_seconds=1800) or reply_metrics.own_posts_today(max_views=14)
    counted = [row for row in rows if type(row.get("views")) is int and isinstance(row.get("at"), datetime)]
    if not rows or len(counted) * 2 < len(rows):
        log.info("[CLEANUP] Day pass %s: views of today's posts unreadable (%d of %d read); tried at the next turn.",
                 key, len(counted), len(rows))
        return
    judged = _data()["posts"]
    weak = sorted((row for row in counted
                   if not row.get("pinned") and now - row["at"] >= min_age
                   and row["views"] < day_floor(now - row["at"])
                   and judged.get(x_urls.canonical_status_url(row["url"]), {}).get("decision") not in ("kept", "deleted")),
                  key=lambda row: row["views"])
    gone = []
    for row in weak[:_DAY_MAX]:
        url = x_urls.canonical_status_url(row["url"])
        hours = (now - row["at"]).total_seconds() / 3600
        outcome = twitter_client.delete_own_post(url)
        if outcome or outcome is twitter_client.WriteOutcome.UNCONFIRMED:
            _note(url, views=row["views"], decision="deleted", at=now.isoformat(),
                  reason="day pass" if outcome else "day pass, delete unconfirmed")
        if outcome:
            gone.append(row)
            log.info("[CLEANUP] Day pass deleted %s: %d views at %.1f h (needed %d).", url, row["views"], hours,
                     day_floor(now - row["at"]))
    post_cleanup_store.mark_day_pass(key)
    log.info("[CLEANUP] Day pass %s: %d post(s) of today read, %d under the floor, %d deleted.",
             key, len(counted), len(weak), len(gone))
    if gone:
        lab_chat.say("🗑 Day cleanup: deleted " + str(len(gone)) + " weak post(s) of today, under "
                     + str(settings.get("POST_CLEANUP_DAY_VIEWS_PER_HOUR")) + " views an hour:\n"
                     + "\n".join(f"• {row['views']} views at {(now - row['at']).total_seconds() / 3600:.1f} h: "
                                  f"{(row.get('text') or '')[:80]}" for row in gone))


def _find_manual(now) -> None:
    """Record the posts made by hand on the profile since the manual rule began (Operator, 2026-12-06:
    "you should delete even the manual posts if they dont meet the 1k views in 16hours"). Read every
    half hour: three viewports of the Posts tab; the pinned post and the bot's own posts are left out."""
    from ..guards import creative_store
    from ..x import reply_metrics
    if _MANUAL_READ["at"] and now - _MANUAL_READ["at"] < _MANUAL_EVERY:
        return
    _MANUAL_READ["at"] = now
    since = post_cleanup_store.manual_start()
    ours = {x_urls.canonical_status_url(row.get("url", "")) for row in creative_store.posts() if row.get("url")}
    for row in reply_metrics.own_posts(max_views=3, today=False):
        if row.get("pinned") or row["url"] in ours or row["at"] < since:
            continue
        if post_cleanup_store.add_manual(row["url"], row["at"], row.get("text", "")):
            log.info("[CLEANUP] Manual post %s found; judged at %d h.", row["url"], settings.get("POST_CLEANUP_HOURS"))


def run_post_cleanup_cycle() -> None:
    from ..creative import lab_chat
    from ..x import reply_metrics, twitter_client
    if not settings.get("POST_CLEANUP_ENABLED"):
        return
    since = start()
    now = active_hours.now_local()
    if settings.get("POST_CLEANUP_MANUAL"):
        _find_manual(now)
    if key := day_pass_due(now):
        _day_pass(now, key)
    due = now - timedelta(hours=settings.get("POST_CLEANUP_HOURS"))
    floor = settings.get("POST_CLEANUP_MIN_VIEWS")
    judged = _data()["posts"]
    done = 0
    for row in _ours(since):
        url = x_urls.canonical_status_url(row["url"])
        if done >= _PER_RUN or judged.get(url, {}).get("decision") or datetime.fromisoformat(row["at"]) > due:
            continue
        done += 1
        seen = reply_metrics.observe(url)
        views = seen.get("views") if seen else None
        if type(views) is not int:
            reads = judged.get(url, {}).get("reads", 0) + 1
            if reads >= MAX_READS:
                _note(url, reads=reads, decision="kept", reason="views never readable", at=now.isoformat())
                log.info("[CLEANUP] Kept %s: its views could not be read.", url)
            else:
                _note(url, reads=reads)
            continue
        if views >= floor:
            _note(url, views=views, decision="kept", at=now.isoformat())
            log.info("[CLEANUP] Kept %s: %d views at %d h.", url, views, settings.get("POST_CLEANUP_HOURS"))
            continue
        outcome = twitter_client.delete_own_post(url)
        if outcome:
            _note(url, views=views, decision="deleted", at=now.isoformat())
            log.info("[CLEANUP] Deleted %s: %d views at %d h (%s).", url, views, settings.get("POST_CLEANUP_HOURS"), row["kind"])
            lab_chat.say(f"🗑 Deleted {row['kind']} post with {views} views after "
                         f"{settings.get('POST_CLEANUP_HOURS')} h: {row['caption'][:120]}")
        elif outcome is twitter_client.WriteOutcome.UNCONFIRMED:
            # The Delete was confirmed in X's dialog but the page did not prove it: never pressed again.
            _note(url, views=views, decision="deleted", reason="delete unconfirmed", at=now.isoformat())
            log.info("[CLEANUP] Delete of %s unconfirmed; not tried again.", url)
        else:
            reads = judged.get(url, {}).get("reads", 0) + 1
            _note(url, views=views, reads=reads, **({"decision": "kept", "reason": "delete failed", "at": now.isoformat()}
                                                    if reads >= MAX_READS else {}))
