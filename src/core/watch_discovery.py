"""Bounded, disposable handoff from page readers to the watched-author jobs."""
import threading

from . import account, settings
from ..x import x_urls

_lock = threading.Lock()
_tweets = {}
_recent = {}  # the same originals, never consumed: the studio's read-only view (2026-12-04)


def offer(tweets):
    handles = account.current().auto_engage_handles
    if not handles:
        return
    with _lock:
        for tweet in tweets:
            url = x_urls.canonical_status_url(tweet.get("url", ""))
            if (url and x_urls.author(url) in handles
                    and not x_urls.is_reply_like_tweet(tweet)):
                _tweets[url] = {**tweet, "url": url}
                _recent[url] = {**tweet, "url": url}
        for store in (_tweets, _recent):
            keep = sorted(store, key=lambda u: int(x_urls.status_id(u)), reverse=True)
            for url in keep[settings.get("PRIORITY_WATCH_QUEUE_LIMIT"):]:
                del store[url]


def take():
    with _lock:
        tweets = list(_tweets.values())
        _tweets.clear()
        return tweets


def recent():
    """The newest watched originals seen by any reader, newest first; nothing is consumed."""
    with _lock:
        rows = list(_recent.values())
    return sorted(rows, key=lambda row: int(x_urls.status_id(row["url"])), reverse=True)
