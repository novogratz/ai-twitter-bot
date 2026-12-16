"""Read-only, exact-status Reply receipts and counters. Never infer a zero."""
import json
import time
from datetime import timedelta

from ..core import account
from ..guards import active_hours
from . import safari, x_urls

# Use the article's timestamp link, not a quoted post or analytics URL. All
# counters must belong to that same article and status. Missing labels stay null.
_VISIBLE = r"""(() => {
  if (!['x.com', 'www.x.com', 'twitter.com', 'www.twitter.com'].includes(location.hostname)) return '[]';
  function count(el) {
    if (!el) return null;
    const label = el.getAttribute('aria-label') || el.textContent || '';
    const m = label.match(/(?:^|\s)(\d[\d,]*(?:\.\d+)?)\s*([kKmM]?)(?:\s|$|\.)/);
    if (!m) return null;
    const n = Number(m[1].replace(/,/g, ''));
    return Math.round(n * ({k:1000,m:1000000}[m[2].toLowerCase()] || 1));
  }
  return JSON.stringify(Array.from(document.querySelectorAll('article[data-testid="tweet"]')).flatMap(a => {
    const time = a.querySelector('time[datetime]');
    const link = time && time.closest('a[href*="/status/"]');
    const match = link && (link.getAttribute('href') || '').match(/^\/([A-Za-z0-9_]{1,15})\/status\/(\d+)$/);
    const text = a.querySelector('[data-testid="tweetText"]');
    const user = a.querySelector('[data-testid="User-Name"] a[href]');
    if (!match || !text || !user || user.getAttribute('href').toLowerCase() !== '/' + match[1].toLowerCase()) return [];
    const own = el => el && el.closest('article[data-testid="tweet"]') === a;
    const like = a.querySelector('[data-testid="like"], [data-testid="unlike"]');
    const views = a.querySelector('a[href$="/status/' + match[2] + '/analytics"]');
    const reply = a.querySelector('[data-testid="reply"]');
    const repost = a.querySelector('[data-testid="retweet"], [data-testid="unretweet"]');
    return [{url:'https://x.com/' + match[1] + '/status/' + match[2], text:text.textContent.trim(),
             likes:count(own(like) ? like : null), views:count(own(views) ? views : null),
             replies:count(own(reply) ? reply : null), reposts:count(own(repost) ? repost : null),
             pinned:/^(Pinned|Épinglé)/i.test((a.querySelector('[data-testid="socialContext"]')||{}).innerText||'')}];
  }));
})()"""


def read_visible():
    active_hours.require_active()
    raw = safari._run_js(_VISIBLE, 8, log_prefix="[REPLY-METRICS]", activate=False)
    try:
        rows = json.loads(raw)
        return [r for r in rows if isinstance(r, dict)] if isinstance(rows, list) else []
    except (ValueError, TypeError):
        return []


# 2026-12-16, from 12:00: X's reply box is a page of its own (/compose/post, /intent/post). After the send X goes
# to Home, where our new Reply is not drawn, and shows "Your post was sent. View" for about five seconds, the link
# being the new status itself (read live at 17:39:47: /thesimaximalist/status/2133331277541519378).
_SENT_TOAST = r"""JSON.stringify([...document.querySelectorAll('[data-testid="toast"] a[href*="/status/"]')]
  .map(a => a.href))"""


def _sent_toast(since, now, parent: str) -> str:
    """The one own status X's "Your post was sent" toast links to, made since the send; "" without it."""
    try:
        links = json.loads(safari._run_js(_SENT_TOAST, 8, log_prefix="[REPLY-METRICS]", activate=False) or "[]")
    except (ValueError, TypeError):
        return ""
    found = set()
    for link in links if isinstance(links, list) else []:
        url = x_urls.canonical_status_url(link) if isinstance(link, str) else ""
        at = x_urls.posted_at(url) if url else None
        if (url and x_urls.author(url) in account.own_handles() and at
                and since - timedelta(seconds=5) <= at <= now + timedelta(seconds=5)
                and x_urls.status_id(url) != x_urls.status_id(parent)):
            found.add(url)
    return next(iter(found)) if len(found) == 1 else ""


def capture(text: str, *, since, parent: str) -> str:
    """Match one recent own status with exactly the submitted text, or unknown."""
    now = active_hours.now_local()
    if sent := _sent_toast(since, now, parent):
        return sent
    matches = set()
    expected = " ".join(text.split())
    for row in read_visible():
        url = x_urls.canonical_status_url(row.get("url", ""))
        at = x_urls.posted_at(url)
        if (url and x_urls.author(url) in account.own_handles() and at
                and since - timedelta(seconds=5) <= at <= now
                and x_urls.status_id(url) != x_urls.status_id(parent)
                and " ".join(str(row.get("text", "")).split()) == expected):
            matches.add(url)
    return next(iter(matches)) if len(matches) == 1 else ""


def observe(url: str) -> dict | None:
    url = x_urls.canonical_status_url(url)
    if not url or x_urls.author(url) not in account.own_handles():
        return None
    with safari._safari_lock:
        active_hours.require_active()
        opened = safari.open_url(url)
        if not opened:
            return None
        try:
            time.sleep(4)
            matches = [row for row in read_visible()
                       if x_urls.canonical_status_url(row.get("url", "")) == url]
            if len(matches) == 1:
                return {**matches[0], "url": url}
            return None
        finally:
            safari.close_front_tab()


_SCROLL = r"""(() => { const p = document.scrollingElement || document.documentElement;
  const before = p.scrollTop; p.scrollTop = before + Math.floor((window.innerHeight || 800) * 0.85);
  return p.scrollTop > before ? 'SCROLLED' : 'STALLED'; })()"""


_last = {"rows": [], "at": 0.0}


def last_own_posts(max_age_seconds: int = 3600) -> list:
    """The posts `own_posts_today` read last, while under an hour old; [] otherwise."""
    return list(_last["rows"]) if time.time() - _last["at"] <= max_age_seconds else []


def own_posts_today(*, max_views: int = 10) -> list:
    """Today's own posts (Replies excluded) read on our profile, with their counters, oldest first.

    Operator, 2026-12-05: "show all posts of today views and likes etc" in the redothat.ai group's
    report. Read-only; a post whose counters X does not draw keeps None, never zero."""
    rows = own_posts(max_views=max_views)
    _last.update(rows=rows, at=time.time())
    return rows


def own_posts(*, max_views: int = 10, today: bool = True) -> list:
    """Our own posts on the profile's Posts tab (no Replies, no reposts of others), oldest first; with
    `today`, only today's. Each row: url, at, text, counters, pinned."""
    handle = account.current().handle
    now = active_hours.now_local()
    seen, stale = {}, 0
    with safari._safari_lock:
        active_hours.require_active()
        if not safari.open_url(f"https://x.com/{handle}"):
            return []
        try:
            time.sleep(5)
            for _ in range(max_views):
                fresh = old = 0
                for row in read_visible():
                    url = x_urls.canonical_status_url(row.get("url", ""))
                    at = x_urls.posted_at(url) if url else None
                    if not url or not at or x_urls.author(url) not in account.own_handles():
                        continue
                    if today and at.astimezone(now.tzinfo).date() != now.date():
                        old += 1
                        continue
                    fresh += url not in seen
                    seen[url] = {**row, "url": url, "at": at.astimezone(now.tzinfo)}
                stale = stale + 1 if old and not fresh else 0
                if stale >= 2 or safari._run_js(_SCROLL, 8, log_prefix="[REPLY-METRICS]", activate=False) != "SCROLLED":
                    break
                time.sleep(2.5)
        finally:
            safari.close_front_tab()
    return sorted(seen.values(), key=lambda row: row["at"])
