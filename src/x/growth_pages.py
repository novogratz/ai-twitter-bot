"""Read-only pages for the growth routine (Operator, 2026-12-05): a profile's size, badge, pinned post and
recent posts, and who liked or reposted one of our posts. Nothing here clicks, likes or follows.
"""
import json
import re
import time

from ..core.logger import log
from ..guards import active_hours
from . import safari, search_budget, x_urls
from .profile_evidence import count

_PROFILE = r"""(() => {
  const handle = __HANDLE__;
  if (!['x.com','www.x.com','twitter.com','www.twitter.com'].includes(location.hostname)
    || location.pathname.toLowerCase().replace(/\/$/,'') !== '/' + handle) return '{}';
  const primary = document.querySelector('[data-testid="primaryColumn"]');
  const user = primary && primary.querySelector('[data-testid="UserName"]');
  if (!user) return '{}';
  const links = [...primary.querySelectorAll('a[href]')].filter(a => !a.closest('article')
    && ['/'+handle+'/followers','/'+handle+'/verified_followers'].includes(a.pathname.toLowerCase().replace(/\/$/,'')));
  const followers = links.length ? (links[0].textContent || '').trim().replace(/\s+(?:Followers|Abonnés)$/i,'').trim() : '';
  const label = el => { const l = el?.getAttribute('aria-label') || ''; const m = l.match(/^([\d.,]+\s*[KMB]?)\s/i); return m ? m[1] : (/^(Like|Liked|J’aime)/i.test(l) ? '0' : null); };
  const posts = [...primary.querySelectorAll('article[data-testid="tweet"]')].map(a => {
    const link = [...a.querySelectorAll('a[href*="/status/"]')].find(l => l.querySelector('time')
      && l.closest('article') === a && !l.closest('[data-testid="quoteTweet"], div[role="link"]'));
    const ctx = (a.querySelector('[data-testid="socialContext"]')?.innerText || '').trim();
    const like = a.querySelector('[data-testid="like"], [data-testid="unlike"]');
    return {url: link ? link.href.split('?')[0] : '', pinned: /^(Pinned|Épinglé)/i.test(ctx),
            repost: /repost|a reposté/i.test(ctx), text: (a.querySelector('[data-testid="tweetText"]')?.innerText || '').slice(0, 1200),
            likes: label(like), liked: !!a.querySelector('[data-testid="unlike"]')};
  }).filter(p => p.url);
  return JSON.stringify({handle, followers, verified: !!user.querySelector('svg[data-testid="icon-verified"]'),
    name: (user.innerText || '').split('\n')[0].trim(), bio: primary.querySelector('[data-testid="UserDescription"]')?.innerText || '',
    following: !!primary.querySelector('[data-testid="placementTracking"] button[data-testid$="-unfollow"], button[data-testid$="-unfollow"]'),
    posts});
})()"""

_PEOPLE = r"""(() => {
  if (!['x.com','www.x.com'].includes(location.hostname) || !/\/status\/\d+\/(likes|retweets)\/?$/.test(location.pathname)) return '[]';
  const seen = new Set();
  return JSON.stringify([...document.querySelectorAll('[data-testid="UserCell"]')].map(c => {
    const m = (c.innerText || '').match(/@([A-Za-z0-9_]{1,15})/);
    return {handle: m ? m[1].toLowerCase() : '', verified: !!c.querySelector('svg[data-testid="icon-verified"]'),
            following: !!c.querySelector('button[data-testid$="-unfollow"]'),
            follows_us: !!c.querySelector('[data-testid="userFollowIndicator"]')};
  }).filter(r => r.handle && !seen.has(r.handle) && seen.add(r.handle)));
})()"""

_QUOTES = r"""(() => {
  if (!['x.com','www.x.com'].includes(location.hostname) || !/\/status\/\d+\/quotes\/?$/.test(location.pathname)) return '[]';
  const primary = document.querySelector('[data-testid="primaryColumn"]') || document;
  return JSON.stringify([...primary.querySelectorAll('article[data-testid="tweet"]')].map(a => {
    const link = [...a.querySelectorAll('a[href*="/status/"]')].find(l => l.querySelector('time')
      && l.closest('article') === a && !l.closest('[data-testid="quoteTweet"], div[role="link"]'));
    const own = [...a.querySelectorAll('[data-testid="tweetText"]')].find(t => !t.closest('div[role="link"]'));
    return {url: link ? link.href.split('?')[0] : '', text: (own?.innerText || '').slice(0, 1200),
            liked: !!a.querySelector('[data-testid="unlike"]')};
  }).filter(p => p.url));
})()"""

_COMMENTS = r"""(() => {
  if (!['x.com','www.x.com'].includes(location.hostname) || !/\/status\/\d+\/?$/.test(location.pathname)) return '[]';
  const primary = document.querySelector('[data-testid="primaryColumn"]') || document;
  // Below "Discover more", X shows other people's posts, not replies.
  const stop = [...primary.querySelectorAll('h2, [role="heading"]')].find(h =>
    /^(Discover more|More posts|Découvrir plus|Plus de posts)/i.test((h.innerText || '').trim()));
  return JSON.stringify([...primary.querySelectorAll('article[data-testid="tweet"]')].filter(a =>
    !stop || !(stop.compareDocumentPosition(a) & Node.DOCUMENT_POSITION_FOLLOWING)).map(a => {
    const link = [...a.querySelectorAll('a[href*="/status/"]')].find(l => l.querySelector('time')
      && l.closest('article') === a && !l.closest('[data-testid="quoteTweet"], div[role="link"]'));
    return {url: link ? link.href.split('?')[0] : ''};
  }).filter(p => p.url));
})()"""

_SCROLL = r"""(() => { const p = document.scrollingElement || document.documentElement;
  const before = p.scrollTop; p.scrollTop = before + Math.floor((window.innerHeight || 800) * 0.85);
  return p.scrollTop > before ? 'SCROLLED' : 'STALLED'; })()"""


def _json(script: str, default):
    try:
        value = json.loads(safari._run_js(script, 10, log_prefix="[GROWTH]") or "null")
    except (TypeError, ValueError):
        return default
    return value if isinstance(value, type(default)) else default


def profile(handle: str) -> dict:
    """{handle, followers, verified, name, bio, following, pinned, posts}; {} when unreadable.

    `pinned` is the pinned post ({url, text, likes, liked}) or {}; `posts` are the handle's own
    recent originals, pinned and reposts excluded, newest first."""
    handle = (handle or "").lower().lstrip("@")
    if not re.fullmatch(r"[a-z0-9_]{1,15}", handle):
        return {}
    with safari._safari_lock:
        active_hours.require_active()
        try:
            if not safari.open_url("https://x.com/" + handle):
                return {}
            script = _PROFILE.replace("__HANDLE__", json.dumps(handle))
            data = {}
            for _ in range(5):
                time.sleep(2.5)
                data = _json(script, {})
                if data.get("handle") == handle and data.get("posts"):
                    break
            if data.get("handle") != handle:
                return {}
            rows = {row["url"]: row for row in data.get("posts", [])}
            if safari._run_js(_SCROLL, 8, log_prefix="[GROWTH]") == "SCROLLED":
                time.sleep(2.5)
                for row in _json(script, {}).get("posts", []):
                    rows.setdefault(row["url"], row)
        finally:
            safari.close_front_tab()
    own = [dict(row, url=x_urls.canonical_status_url(row["url"]), likes=count(row["likes"]) if row.get("likes") else None)
           for row in rows.values() if x_urls.author(row["url"] or "") == handle and not row.get("repost")]
    own = [row for row in own if row["url"]]
    pinned = next((row for row in own if row.get("pinned")), {})
    posts = sorted((row for row in own if not row.get("pinned")), key=lambda r: int(x_urls.status_id(r["url"])), reverse=True)
    return {"handle": handle, "followers": count(data.get("followers")), "verified": bool(data.get("verified")),
            "name": str(data.get("name", ""))[:80], "bio": str(data.get("bio", ""))[:400],
            "following": bool(data.get("following")), "pinned": pinned, "posts": posts}


def engagers(status_url: str, which: str = "likes", *, views: int = 3) -> list:
    """Who liked (`likes`) or reposted (`retweets`) one of our own posts: [{handle, verified, following,
    follows_us}]. X shows the likes of a post to its author only."""
    url = x_urls.canonical_status_url(status_url)
    if which not in ("likes", "retweets") or not url:
        return []
    found = {}
    with safari._safari_lock:
        active_hours.require_active()
        try:
            if not safari.open_url(f"{url}/{which}"):
                return []
            time.sleep(4)
            for _ in range(views):
                for row in _json(_PEOPLE, []):
                    if isinstance(row, dict) and row.get("handle"):
                        found.setdefault(row["handle"], row)
                if safari._run_js(_SCROLL, 8, log_prefix="[GROWTH]") != "SCROLLED":
                    break
                time.sleep(2)
        finally:
            safari.close_front_tab()
    log.info("[GROWTH] %s of %s: %d accounts read (%d verified).", which, url, len(found),
             sum(1 for r in found.values() if r.get("verified")))
    return list(found.values())


def quotes(status_url: str, *, views: int = 2) -> list:
    """Posts quoting one of our own posts: [{url, text, liked}], the quoting post's own text only
    (Operator, 2026-12-05: "reply to people quote retweeting my bangers and like it")."""
    url = x_urls.canonical_status_url(status_url)
    if not url:
        return []
    # A post's quotes list is an X search (2026-12-09: X answers 50 searches a quarter of an hour).
    if not search_budget.take(f"quotes of {url}", 1):
        return []
    found = {}
    with safari._safari_lock:
        active_hours.require_active()
        try:
            if not safari.open_url(f"{url}/quotes"):
                return []
            time.sleep(4)
            for _ in range(views):
                for row in _json(_QUOTES, []):
                    if isinstance(row, dict) and row.get("url"):
                        found.setdefault(x_urls.canonical_status_url(row["url"]), row)
                if safari._run_js(_SCROLL, 8, log_prefix="[GROWTH]") != "SCROLLED":
                    break
                time.sleep(2)
        finally:
            safari.close_front_tab()
    rows = [dict(row, url=u) for u, row in found.items() if u and x_urls.status_id(u) != x_urls.status_id(url)]
    log.info("[QUOTES] %d quote(s) of %s read.", len(rows), url)
    return rows


def comments(status_url: str, *, views: int = 8) -> list:
    """Replies shown under one of our posts on its own page, ours and the post itself left out: the
    candidates for a comment answer (Operator, 2026-12-05: "bot is not replying to all the replies we
    got"). Each one is still checked on its own page before it is answered.

    A reply X draws with one of ours right under it is already answered (by the bot or by hand): it is not
    a candidate. 2026-12-05, 19:16-19:27: a pass opened twenty answered replies under our most commented
    post and answered none. A reply drawn right under one of ours stays a candidate: it may be the next
    first-level comment, and a turn of our thread is hearted on its own page."""
    url = x_urls.canonical_status_url(status_url)
    if not url:
        return []
    from ..core import account
    own, order = account.own_handles(), []
    with safari._safari_lock:
        active_hours.require_active()
        try:
            if not safari.open_url(url):
                log.info("[THANKS] The page of %s did not open.", url)
                return []
            time.sleep(4)
            for _ in range(views):
                seen = [x_urls.canonical_status_url(row.get("url", "")) for row in _json(_COMMENTS, []) if isinstance(row, dict)]
                order = _merge(order, [link for link in seen if link])
                if safari._run_js(_SCROLL, 8, log_prefix="[THANKS]") != "SCROLLED":
                    break
                time.sleep(2)
        finally:
            safari.close_front_tab()
    mine = [link != url and x_urls.author(link) in own for link in order]
    replies = [link for i, link in enumerate(order) if link != url and not mine[i]]
    found = [link for i, link in enumerate(order) if link != url and not mine[i]
             and not (i + 1 < len(order) and mine[i + 1])]          # our answer drawn right under it
    log.info("[THANKS] %d reply(ies) under %s read, %d not yet answered.", len(replies), url, len(found))
    return found


def _merge(order: list, seen: list) -> list:
    """The page's articles in drawn order across scrolls: each viewport overlaps the last one."""
    if not order:
        return list(dict.fromkeys(seen))
    known = set(order)
    tail = [link for link in seen if link not in known]
    return order + list(dict.fromkeys(tail))

