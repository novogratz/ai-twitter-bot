"""The 8-hour view rule's job (Operator, 2026-12-05): "when we do a new post with this bot, if it
does less than 1000 views in 8hours, delete it, otherwise leave it". The records and the rule of
which posts may be judged live in `guards/post_cleanup_store.py`."""
from datetime import datetime, timedelta

from ..core import settings
from ..core.logger import log
from ..guards import active_hours
from ..guards.post_cleanup_store import MAX_READS, _PER_RUN, _data, _note, _ours, start
from ..x import x_urls


def run_post_cleanup_cycle() -> None:
    from ..creative import lab_chat
    from ..x import reply_metrics, twitter_client
    if not settings.get("POST_CLEANUP_ENABLED"):
        return
    since = start()
    now = active_hours.now_local()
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
