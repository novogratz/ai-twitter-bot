"""Reading X pages in Safari: feeds, search, profiles, mentions, our latest
post and its replies, plus the blank-page recovery the scrapes feed."""
import json
import re
import subprocess
import threading
import time
from ..core import config, settings
from ..core.json_safety import sanitize_for_json
from ..core.logger import log
from ..guards.active_hours import OutsideActiveHours
from . import safari, search_budget, x_urls

# Reactive black-screen recovery: track consecutive blank pages.
# When Safari renders an empty app shell (service worker stale state), every
# scrape returns NO_ARTICLES. After N consecutive blanks, trigger a hygiene
# restart without waiting for the scheduled 2h cycle.
_blank_page_lock = threading.Lock()
_blank_recovery_lock = threading.Lock()
_blank_page_count = 0
_home_feed_blank_count = 0
_blank_page_labels: list = []  # labels of the current consecutive-blank run
_BLANK_PAGE_RESTART_THRESHOLD = 3  # lowered 5→3 (2026-06-02): recover from the
                                   # black-screen / stale-page state faster so
                                   # scrapes don't keep returning empty/old data
_HOME_FEED_BLANK_RESTART_THRESHOLD = 2  # home feed fails 2× in a row → restart


def _in_post_restart_grace() -> bool:
    """2026-07-19 storm fix (7 reactive restarts in 2.2h): scrapes queued
    behind a hygiene restart hit a cold, still-warming Safari, go blank, and
    re-trip the threshold ~15 min later — a self-perpetuating restart loop.
    Blanks within BLANK_GRACE_AFTER_RESTART_SECONDS of the last restart are
    EXPECTED and must not count. Setting read at call time."""
    grace = settings.get("BLANK_GRACE_AFTER_RESTART_SECONDS")
    try:
        from . import safari_hygiene
        return (time.time() - safari_hygiene._last_run_ts()) < grace
    except Exception:
        return False


# Pages that can be LEGITIMATELY empty (no new mentions = a blank mentions
# tab). Their blanks say nothing about Safari's health — never count them.
_LEGIT_EMPTY_LABELS = {"mentions"}


def _trigger_black_screen_recovery(reason_detail: str) -> None:
    """Serialize reactive dark-screen recovery.

    Called from scrape code that often already holds _safari_lock. The RLock
    lets that owner restart Safari immediately; other threads block until the
    recovered x.com page has been warmed and verified.
    """
    if not _blank_recovery_lock.acquire(blocking=False):
        log.info("[SCRAPE] Black-screen recovery already in progress; skipping duplicate trigger.")
        return
    try:
        with safari._safari_lock:
            try:
                from . import safari_hygiene
                ok = safari_hygiene.restart_safari(reason="black_screen_recovery")
                if ok:
                    log.info(f"[SCRAPE] Black-screen recovery completed ({reason_detail}).")
                else:
                    log.warning(f"[SCRAPE] Black-screen recovery skipped/failed ({reason_detail}).")
            except Exception as e:
                log.warning(f"[SCRAPE] Black-screen recovery crashed ({reason_detail}): {e}")
    finally:
        _blank_recovery_lock.release()


def _record_timed_out_scrape(label: str) -> None:
    """Treat repeated Safari JS timeouts like blank X renders."""
    _record_blank_page(is_home_feed="home feed" in label, label=label, timed_out=True)


def _record_blank_page(is_home_feed: bool = False, label: str = "", *, timed_out: bool = False):
    global _blank_page_count, _home_feed_blank_count
    if label in _LEGIT_EMPTY_LABELS:
        return
    if label.startswith("search '") and not timed_out:
        # An empty search is X's answer, never a wedged Safari: X answers 50 searches a quarter of an hour
        # (2026-12-09: three empty searches restarted Safari about every 15 minutes, a black X page each time).
        search_budget.empty(label)
        return
    if _in_post_restart_grace():
        log.info("[SCRAPE] Blank page within post-restart grace — not counting toward restart threshold.")
        return
    with _blank_page_lock:
        _blank_page_count += 1
        count = _blank_page_count
        _blank_page_labels.append(label or ("home feed" if is_home_feed else "?"))
        del _blank_page_labels[:-_BLANK_PAGE_RESTART_THRESHOLD]
        distinct = len(set(_blank_page_labels))
        if is_home_feed:
            _home_feed_blank_count += 1
            hf_count = _home_feed_blank_count
        else:
            hf_count = 0
    if hf_count >= _HOME_FEED_BLANK_RESTART_THRESHOLD:
        _reset_blank_page_count()
        log.warning(f"[SCRAPE] Home feed blank {hf_count}× in a row — triggering reactive Safari restart.")
        _trigger_black_screen_recovery(f"home_feed_blank_{hf_count}")
    elif count >= _BLANK_PAGE_RESTART_THRESHOLD:
        # A wedged Safari (stale service-worker shell) blanks EVERY page, so
        # a true wedge shows ≥2 distinct labels fast. One page blanking in a
        # loop is that page being legitimately empty — not a reason to bounce
        # Safari (2026-07-19: storms counted mixed legit-empties as wedges).
        if distinct < 2:
            log.info(f"[SCRAPE] {count} consecutive blanks but all on '{_blank_page_labels[-1]}' — "
                     "single-page empty, not a Safari wedge. Holding restart.")
            return
        _reset_blank_page_count()
        log.warning(f"[SCRAPE] {count} consecutive blank pages — triggering reactive Safari restart.")
        _trigger_black_screen_recovery(f"diverse_blank_pages_{count}")


def _reset_blank_page_count():
    global _blank_page_count, _home_feed_blank_count
    with _blank_page_lock:
        _blank_page_count = 0
        _home_feed_blank_count = 0
        del _blank_page_labels[:]


def refresh_feed():
    """Open X home feed and refresh it so new tweets load."""
    with safari._safari_lock:
        log.info("Refreshing X feed...")
        safari.open_url("https://x.com/home")
        time.sleep(3)
        safari.close_front_tab()


def _scrape_profile_quality() -> dict:
    """Read followers count + bio + name from the CURRENTLY LOADED profile
    tab (no extra navigation). Best-effort: {} on any failure."""
    js = """
    (function() {
        var out = {followers: "", bio: "", name: ""};
        var links = document.querySelectorAll('a[href$="/verified_followers"], a[href$="/followers"]');
        for (var i = 0; i < links.length; i++) {
            var m = (links[i].textContent || "").match(/([\\d.,\\u202f ]+[KkMm]?)/);
            if (m) { out.followers = m[1].trim(); break; }
        }
        var bio = document.querySelector('[data-testid="UserDescription"]');
        if (bio) out.bio = (bio.textContent || "").slice(0, 500);
        var nm = document.querySelector('[data-testid="UserName"]');
        if (nm) out.name = (nm.textContent || "").slice(0, 120);
        return JSON.stringify(out);
    })()
    """
    try:
        raw = safari._run_js(js, 15, log_prefix="[SCRAPE]")
        if raw:
            return json.loads(raw)
    except json.JSONDecodeError:
        pass
    return {}


def _scrape_tweets_from_page(label: str, max_tweets: int = 10, text_limit: int = 200, *, tab: str = ""):
    """Run JS on the current Safari page to extract tweets. Returns list of
    dicts; each `text` is cut to `text_limit` characters."""
    import json as _json

    js_code = """
    (function() {
        function extractFromLabel(label) {
            // Only a counter label (or bare compact count) is evidence.
            // Malformed grouping, unavailable labels and negatives stay unknown.
            var m = (label || '').trim().match(/^((?:\\d{1,3}(?:[, \\u00a0\\u202f]\\d{3})+|\\d+)(?:\\.\\d+)?)\\s*([KMB]?)(?:\\s+(?:views?|vues?)(?:[.\\s].*)?)?$/i);
            if (!m) return null;
            var n = Number(m[1].replace(/[, \\u00a0\\u202f]/g, ''));
            if (!m[2] && !Number.isInteger(n)) return null;
            var count = Math.round(n * ({k:1000, m:1000000, b:1000000000}[m[2].toLowerCase()] || 1));
            return Number.isSafeInteger(count) && count >= 0 ? count : null;
        }
        function extractCount(article, testid) {
            var selector = '[data-testid="' + testid + '"]' + (testid === 'like' ? ',[data-testid="unlike"]' : '');
            var buttons = Array.from(article.querySelectorAll(selector)).filter(el =>
                el.closest('article') === article && !el.closest('[data-testid="quoteTweet"], div[role="link"]'));
            if (buttons.length !== 1) return null;
            var btn = buttons[0];
            var label = btn.getAttribute('aria-label') || '';
            var m = label.trim().match(/^((?:\\d{1,3}(?:[, \\u00a0\\u202f]\\d{3})+|\\d+)(?:\\.\\d+)?)\\s*([KMB]?)(?:\\s+[A-Za-zÀ-ÿ].*)?$/i);
            if (!m) return null;
            var value = Number(m[1].replace(/[, \\u00a0\\u202f]/g, ''));
            if (!m[2] && !Number.isInteger(value)) return null;
            var count = Math.round(value * ({k:1000,m:1000000,b:1000000000}[m[2].toLowerCase()] || 1));
            return Number.isSafeInteger(count) && count >= 0 ? count : null;
        }
        function detectTranslatedLang(article) {
            var html = article.innerHTML;
            if (html.indexOf('Afficher l\\'original') !== -1) return 'en';
            if (html.indexOf('Show original') !== -1) return 'fr';
            return '';
        }
        function detectReplyArticle(article, tweetText) {
            var full = article.innerText || '';
            if ((tweetText || '').trim().indexOf('@') === 0) return true;
            return /Replying to|En réponse à|En reponse a|Répond à|Repond a/i.test(full);
        }
        var tweets = [];
        var articles = document.querySelectorAll('article[data-testid="tweet"]');
        if (articles.length === 0) return 'NO_ARTICLES';
        for (var i = 0; i < Math.min(articles.length, MAX_TWEETS); i++) {
            var a = articles[i];
            var textEl = Array.from(a.querySelectorAll('[data-testid="tweetText"]'))
                .find(el => el.closest('article') === a
                    && !el.closest('[data-testid="quoteTweet"], div[role="link"]'));
            var text = textEl ? textEl.textContent.trim() : '';
            if (!text) continue;
            // A short original may quote the actual SI announcement. Keep
            // that context separate: it must never become the Reply target.
            var quoted = Array.from(a.querySelectorAll('[data-testid="tweetText"]'))
                .filter(el => el !== textEl && el.closest('article') === a
                    && el.closest('[data-testid="quoteTweet"], div[role="link"]'))
                .map(el => el.textContent.trim()).filter(Boolean).join(' | ');
            var links = a.querySelectorAll('a[href*="/status/"]');
            var url = '';
            var timeEl = null;
            for (var l of links) {
                var h = l.getAttribute('href');
                if (l.closest('article') === a
                    && !l.closest('[data-testid="quoteTweet"], div[role="link"]')
                    && l.querySelector('time[datetime]')
                    && h && h.match(/\\/status\\/\\d+(?:\\/history)?$/)) {
                    url = 'https://x.com' + h.replace(/\\/history$/, '');
                    timeEl = l.querySelector('time[datetime]');
                    break;
                }
            }
            var authorEl = a.querySelector('[data-testid="User-Name"] a[role="link"]');
            var author = authorEl ? authorEl.textContent.trim().replace('@','') : '';
            var likes = extractCount(a, 'like');
            var replies = extractCount(a, 'reply');
            var tl = detectTranslatedLang(a);
            var isReply = detectReplyArticle(a, text);
            var ts = timeEl ? timeEl.getAttribute('datetime') : '';
            // Reach belongs to this exact original, never its quoted card,
            // nested article or another status's analytics link.
            var views = null;
            var parentPath = url ? url.slice('https://x.com'.length).toLowerCase() : '';
            var analytics = Array.from(a.querySelectorAll('a[href*="/analytics"]')).filter(el => {
                if (el.closest('article') !== a || el.closest('[data-testid="quoteTweet"], div[role="link"]')) return false;
                try {
                    var target = new URL(el.getAttribute('href'), 'https://x.com');
                    return ['x.com', 'www.x.com', 'twitter.com', 'www.twitter.com'].includes(target.hostname)
                        && target.pathname.toLowerCase() === parentPath + '/analytics';
                } catch (_) { return false; }
            });
            if (analytics.length === 1) {
                var an = analytics[0];
                views = extractFromLabel(an.getAttribute('aria-label') || an.textContent || '');
            }
            var hasVideo = Array.from(a.querySelectorAll('video, [data-testid="videoPlayer"]')).some(el =>
                el.closest('article') === a && !el.closest('[data-testid="quoteTweet"], div[role="link"]'));
            // The length badge X draws on a video ("0:45"), outer video only (2026-12-05: face swaps take 30 s at most).
            var videoLength = '';
            if (hasVideo) {
                var badge = Array.from(a.querySelectorAll('[data-testid="videoPlayer"] span, [data-testid="videoComponent"] span')).find(s =>
                    s.closest('article') === a && !s.closest('[data-testid="quoteTweet"], div[role="link"]')
                    && /^\\d{1,2}:\\d{2}(:\\d{2})?$/.test((s.textContent || '').trim()));
                videoLength = badge ? badge.textContent.trim() : '';
            }
            // The outer video's poster frame (2026-12-07: the face-swap pre-screen looks at it before redothat).
            var videoPoster = '';
            if (hasVideo) {
                var vid = Array.from(a.querySelectorAll('video')).find(v =>
                    v.closest('article') === a && !v.closest('[data-testid="quoteTweet"], div[role="link"]'));
                videoPoster = vid ? (vid.getAttribute('poster') || '') : '';
            }
            // The author's follower count and bio from X's own data behind the card (2026-12-09: the follower floor
            // opened each new author's profile page, one of X's 100 page loads a quarter of an hour each).
            var followers = null, bio = '', parentId = '', parentAuthor = '', threadId = '';
            try {
                var fiberKey = Object.keys(a).find(function (k) { return k.indexOf('__reactFiber$') === 0; });
                var fiber = fiberKey ? a[fiberKey] : null, hop = 0, sid = url ? url.split('/status/')[1] : '';
                while (fiber && hop < 40) {
                    var held = fiber.memoizedProps && fiber.memoizedProps.tweet;
                    if (held && held.id_str === sid && held.user && typeof held.user.screen_name === 'string') {
                        // The post this card answers, its author, and its thread's first post (2026-12-13).
                        parentId = String(held.in_reply_to_status_id_str || '');
                        parentAuthor = String(held.in_reply_to_screen_name || '');
                        threadId = String(held.conversation_id_str || '');
                        if (('/' + held.user.screen_name + '/status/' + sid).toLowerCase() === parentPath
                                && typeof held.user.followers_count === 'number') {
                            followers = held.user.followers_count;
                            bio = String(held.user.description || '').substring(0, 300);
                        }
                        break;
                    }
                    fiber = fiber.return; hop++;
                }
            } catch (e) { followers = null; bio = ''; parentId = ''; parentAuthor = ''; threadId = ''; }
            if (url) tweets.push(JSON.stringify({u: url, t: text.substring(0, TEXT_LIMIT), qt: quoted.substring(0, TEXT_LIMIT), a: author || 'unknown', l: likes, r: replies, v: views, hv: hasVideo, vd: videoLength, vp: videoPoster, tl: tl, ir: isReply, rc: detectReplyArticle(a, ''), ts: ts, fo: followers, fb: bio, lg: (textEl.getAttribute('lang') || '').slice(0, 8), pi: parentId, pa: parentAuthor, cv: threadId}));
        }
        if (tweets.length === 0) return 'ARTICLES_' + articles.length + '_NO_URLS';
        return '[' + tweets.join(',') + ']';
    })()
    """.replace("MAX_TWEETS", str(max_tweets)).replace("TEXT_LIMIT", str(int(text_limit)))

    # Activate Safari first. Without this, "current tab of front window" can
    # block waiting on a different app being frontmost — that was causing the
    # 15s timeouts to dominate the entire engagement loop.
    def _try_once(timeout_s: int) -> str:
        return safari._run_js(js_code, timeout_s, log_prefix="[SCRAPE]",
                              activate=True, raise_timeout=True)

    raw = ""
    if tab:
        # A hidden tab still loading answers NO_ARTICLES: its caller waits and tries again, nothing is a blank page.
        raw = safari.run_js_in_tab(js_code, tab, 20)
        if not raw or raw == "__no_tab__" or raw == "NO_ARTICLES" or raw.startswith("ARTICLES_"):
            return []
    try:
        # First attempt: 30s. Safari can be slow on first JS injection after
        # a fresh tab load (was 15s — too tight, dominant failure mode).
        try:
            raw = raw or _try_once(30)
        except subprocess.TimeoutExpired:
            # One retry: bring Safari to front explicitly, settle, try again.
            log.info(f"[SCRAPE] First JS attempt timed out for {label}; retrying after activate.")
            safari._run_applescript('tell application "Safari" to activate')
            time.sleep(2)
            try:
                raw = _try_once(30)
            except subprocess.TimeoutExpired:
                log.info(f"[SCRAPE] Both attempts timed out for {label}.")
                _record_timed_out_scrape(label)
                return []

        # The page script always answers, so "" means osascript failed: the
        # failure is logged by _run_js and is not a blank page.
        if not raw:
            log.info(f"[SCRAPE] JS failed for {label}.")
            return []
        if raw == 'NO_ARTICLES':
            log.info(f"[SCRAPE] No articles on {label} (page not loaded?)")
            _record_blank_page(is_home_feed="home feed" in label, label=label)
            return []
        if raw.startswith('ARTICLES_'):
            log.info(f"[SCRAPE] {label}: {raw}")
            _record_blank_page(is_home_feed="home feed" in label, label=label)
            return []

        data = sanitize_for_json(_json.loads(raw))
        tweets = [{
            "url": t["u"],
            "text": t["t"],
            "quoted_text": t.get("qt") or "",
            "author": t["a"],
            "likes": int(t.get("l") or 0),
            "replies": int(t.get("r") or 0),
            "translated_from": t.get("tl") or "",
            "is_reply": bool(t.get("ir") or False),
            "has_reply_context": t.get("rc") if type(t.get("rc")) is bool else None,
            # Bug 2026-06-05 (retweets 140/day → 0): the JS extracted the
            # <time datetime> but this mapping DROPPED it, so every candidate
            # had unknown age and the hard 48h freshness gate skipped 100% of
            # feed/search candidates ("No viable candidates this cycle").
            "timestamp": t.get("ts") or "",
            "views": t["v"] if type(t.get("v")) is int and t["v"] >= 0 else None,
            "has_video": t.get("hv") is True,
            "video_seconds": video_seconds(t.get("vd")),
            "video_poster": t["vp"] if isinstance(t.get("vp"), str) and t["vp"].startswith("https://pbs.twimg.com/") else "",
            "author_followers": t["fo"] if type(t.get("fo")) is int and t["fo"] >= 0 else None,
            # X's own language tag of the post's text (the tweetText element's lang attribute), 2026-12-09.
            "language": t["lg"] if isinstance(t.get("lg"), str) and re.fullmatch(r"[a-z]{2,3}", t["lg"]) else "",
            # X's own data behind the card (2026-12-13): the post it answers, that post's author and its thread's
            # first post; "" when the card had none.
            "reply_to": t["pi"] if isinstance(t.get("pi"), str) and t["pi"].isdigit() else "",
            "reply_to_author": t["pa"].lower() if isinstance(t.get("pa"), str) and re.fullmatch(r"\w{1,15}", t["pa"]) else "",
            "thread": t["cv"] if isinstance(t.get("cv"), str) and t["cv"].isdigit() else "",
        } for t in data]
        from ..guards import reply_selection
        for t, tweet in zip(data, tweets):
            reply_selection.remember_language(tweet["url"], tweet["language"])
            if tweet["author_followers"] is not None and (handle := x_urls.author(tweet["url"])):
                reply_selection.remember_profile(handle, tweet["author_followers"],
                                                 t["fb"] if isinstance(t.get("fb"), str) else "")
        _reset_blank_page_count()
        from . import page_loads
        page_loads.drew()
        log.info(f"[SCRAPE] Found {len(tweets)} tweets on {label}")
        # Handoff each viewport immediately, including before a long Home
        # discovery pass finishes. The watch alone decides eligible parents.
        from ..core.watch_discovery import offer
        offer(tweets)
        from ..guards import meme_repost_store
        meme_repost_store.offer(tweets)
        return tweets
    except OutsideActiveHours:
        raise
    except Exception as e:
        log.info(f"[SCRAPE] Exception for {label}: {e}")
        if not tab:
            _record_blank_page(is_home_feed="home feed" in label, label=label)
        return []


def is_own_post(tweet: dict) -> bool:
    """Authoritative ownership check for scraped tweets (2026-06-07).

    The scraper's `author` field is the DISPLAY NAME ("The AI Therapist"),
    not the @handle — five bots compared it against BOT_HANDLE and silently
    classified every own post as foreign (the boost engine never once picked
    a banger; suppression_watch measured nothing). The URL is ground truth:
    own posts and own QRTs live under /BOT_HANDLE/status/; retweets of
    others on our profile carry the ORIGINAL author's URL and are correctly
    excluded."""
    from ..core import account
    from . import x_urls
    return x_urls.author(tweet.get("url") or "") in account.own_handles()


def _profile_visit_allowed(username: str) -> bool:
    """Operator mandate 2026-06-07 PM: NO profile visits for discovery.

    The only scrape surfaces are the profiles of PROFILE_VISIT_ALLOWLIST
    (the Account's network.profile_visits unless .env sets it), the Home
    feed (For You + Following tab), and search terms. Our own profile stays
    visitable (boost/pin/metrics/with_replies callers need it). Env read at
    CALL time (side-effect gate — never an import-time constant)."""
    from ..core.config import BOT_HANDLE
    base = (username or "").strip().lstrip("@").split("/")[0].lower()
    if not base:
        return False
    if base == BOT_HANDLE.lower():
        return True  # own profile (incl. BOT_HANDLE/with_replies callers)
    from ..guards.reply_admission import is_blocked_account
    if is_blocked_account(base):
        return False
    allow = settings.get("PROFILE_VISIT_ALLOWLIST")
    return base in {h.strip().lstrip("@").lower() for h in allow.split(",") if h.strip()}


def scrape_profile_tweets(username: str, max_tweets: int = 5, *, text_limit: int = 200):
    """Visit a profile and scrape their recent tweet URLs and text.

    Gated by `_profile_visit_allowed`: non-allowlisted profiles return []
    BEFORE any Safari work — discovery lives on home/following/search."""
    if not _profile_visit_allowed(username):
        log.info(f"[SCRAPE] profile visit blocked (home/search-only mandate): @{username}")
        return []
    with safari._safari_lock:
        profile_url = f"https://x.com/{username}"
        log.info(f"[SCRAPE] Visiting profile: {profile_url}")
        safari.open_url(profile_url)
        time.sleep(8)
        safari._scroll_page()

        tweets = _scrape_tweets_from_page(f"@{username}", max_tweets, text_limit)
        safari.close_front_tab()
        return tweets


def scrape_mentions(max_tweets: int = 20):
    """Scrape the mentions notifications tab — tweets that mention/reply to
    us anywhere on X. Feeds the debate engine (operator 2026-07-19: 'more
    debates... reply to other people replies and get her on a roll'). The
    mentions tab renders standard tweet articles, so the shared page scraper
    applies; best-effort [] on any failure."""
    with safari._safari_lock:
        log.info("[SCRAPE] Opening mentions notifications...")
        safari.open_url("https://x.com/notifications/mentions")
        time.sleep(8)
        for _ in range(2):
            safari._scroll_page()
        tweets = _scrape_tweets_from_page("mentions", max_tweets)
        safari.close_front_tab()
        return tweets


def scrape_priority_notifications(handles, max_posts=20):
    """Bounded notification links are leads only; the watch verifies their exact pages."""
    allowed = {handle.lower() for handle in handles}
    if not allowed or max_posts <= 0:
        return []
    with safari._safari_lock:
        if not safari.open_url("https://x.com/notifications"):
            return []
        try:
            time.sleep(4)
            raw = safari._run_js("""
            (() => {
                if (!['x.com', 'www.x.com', 'twitter.com', 'www.twitter.com'].includes(location.hostname)
                    || location.pathname !== '/notifications') return '[]';
                return JSON.stringify(Array.from(document.querySelectorAll('main a[href*="/status/"]'))
                    .slice(0, 500).map(a => a.href));
            })()
            """, 8, log_prefix="[PRIORITY-NOTIFICATION]")
            try:
                links = json.loads(raw)
            except (TypeError, ValueError):
                return []
            if not isinstance(links, list):
                return []
            urls = set()
            for link in links[:500]:
                if not isinstance(link, str):
                    continue
                url = x_urls.canonical_status_url(link)
                if url and x_urls.author(url) in allowed:
                    urls.add(url)
            return sorted(urls, key=lambda u: int(x_urls.status_id(u)), reverse=True)[:max_posts]
        finally:
            safari.close_front_tab()


def _feed_tab(labels: tuple[str, ...], *, click: bool) -> str:
    """Select or verify the named Home tab; never trust X's remembered tab."""
    script = """
    (function() {
        var labels = __LABELS__;
        var tabs = document.querySelectorAll('[role="tab"]');
        for (var i = 0; i < tabs.length; i++) {
            var tab = tabs[i];
            if (labels.indexOf(tab.textContent.trim().toLowerCase()) < 0) continue;
            if (tab.getAttribute('aria-selected') === 'true') return 'SELECTED';
            if (__CLICK__) { tab.click(); return 'CLICKED'; }
            return 'NOT_SELECTED';
        }
        return 'NO_TAB';
    })()
    """.replace('__LABELS__', json.dumps(labels)).replace('__CLICK__', 'true' if click else 'false')
    return safari._run_js(script, 8, log_prefix="[SCRAPE]")


def _scrape_feed(label: str, labels: tuple[str, ...], max_tweets: int, text_limit: int,
                 *, stop_when=None) -> list:
    """Read each viewport, optionally ending when a pure source predicate is ready."""
    from .x_urls import status_id
    if max_tweets <= 0:
        return []
    with safari._safari_lock:
        log.info("[SCRAPE] Opening %s...", label)
        if not safari.open_url("https://x.com/home"):
            return []
        try:
            time.sleep(8)
            selected = _feed_tab(labels, click=True)
            if selected not in ("SELECTED", "CLICKED"):
                log.info("[SCRAPE] %s tab unavailable; skipping.", label)
                from . import account_hold
                account_hold.look()
                return []
            if selected == "CLICKED":
                time.sleep(4)
            if _feed_tab(labels, click=False) != "SELECTED":
                log.info("[SCRAPE] %s tab was not selected; skipping.", label)
                return []
            tweets, seen, stalled = [], set(), 0
            passes = settings.get("FEED_SCROLL_PASSES")
            for step in range(passes + 1):
                before = len(tweets)
                for tweet in _scrape_tweets_from_page(label, max_tweets, text_limit):
                    identity = status_id(tweet.get("url", ""))
                    if not identity or identity in seen:
                        continue
                    seen.add(identity)
                    tweets.append(tweet)
                    if len(tweets) >= max_tweets:
                        break
                if stop_when is not None and stop_when(tweets):
                    return tweets
                if len(tweets) >= max_tweets:
                    return tweets
                stalled = stalled + 1 if len(tweets) == before else 0
                if stalled >= 3 or step == passes:
                    break
                if not safari._scroll_timeline():
                    break
            return tweets
        finally:
            safari.close_front_tab()


def scrape_home_feed(max_tweets: int = 15, *, text_limit: int = 200, stop_when=None):
    """Select For You; optionally stop after a viewport has a usable fresh source.

    ``stop_when`` receives the accumulated, deduplicated posts before another
    scroll. It only selects when to finish reading; all write admission remains
    with the caller. Omit it to retain the complete bounded feed scan.
    """
    return _scrape_feed("home feed", ("for you", "pour vous"), max_tweets, text_limit,
                        stop_when=stop_when)


def scrape_following_feed(max_tweets: int = 15, *, text_limit: int = 200):
    """Select Following explicitly; never return the other feed as Following."""
    return _scrape_feed("following feed", ("following", "abonnements", "suivi(e)s"), max_tweets, text_limit)


def video_seconds(badge) -> int | None:
    """A video's length from the badge X draws on it ("0:45", "1:02:03"); None when there is none.

    The badge shows the time left while a video plays, so a playing card can read short: a length is a
    floor-safe hint for skipping clips that are too long, never proof that one is short enough."""
    parts = str(badge or "").strip().split(":")
    if not 2 <= len(parts) <= 3 or not all(p.isdigit() for p in parts) or any(len(p) != 2 for p in parts[1:]):
        return None
    seconds = 0
    for part in parts:
        seconds = seconds * 60 + int(part)
    return seconds


def scrape_x_search(query: str, max_tweets: int = 10, tab: str = "top", text_limit: int = 200,
                    scroll_passes: int = 2):
    """Search X and scrape results, each text cut to `text_limit` characters.

    tab: "live" = chronological (default, current behavior), "top" = X's hot/algorithmic
    ranking. Use "top" to surface tweets that ALREADY have engagement (avoids the
    dead-tweet filter dropping everything).
    """
    import urllib.parse
    f_param = "top" if tab == "top" else "live"
    search_url = f"https://x.com/search?q={urllib.parse.quote(query)}&src=typed_query&f={f_param}"
    label = f"search '{query}' ({f_param})"
    if scroll_passes == 0 and settings.get("X_BACKGROUND_READS"):
        if not search_budget.take(label, 1):
            return []
        tweets = _background_search(search_url, label, max_tweets, text_limit)
        if tweets is not None:
            search_budget.answered()
            return tweets
    # A load asks X once; reading past its first page asks again (2026-12-09: X answers 50 a quarter of an hour).
    if not search_budget.take(label, 2 if scroll_passes else 1):
        return []
    with safari._safari_lock:
        log.info(f"[SCRAPE] Searching X ({f_param}) for: {query}")
        if not safari.open_url(search_url):
            return []
        try:
            time.sleep(8)
            tweets, seen = [], set()
            for index in range(scroll_passes + 1):
                visible = _scrape_tweets_from_page(label, max_tweets, text_limit)
                added = 0
                for tweet in visible:
                    sid = x_urls.status_id(tweet.get("url", ""))
                    if sid and sid not in seen:
                        seen.add(sid)
                        tweets.append(tweet)
                        added += 1
                if len(tweets) >= max_tweets or index == scroll_passes or (index and not added):
                    break
                if not safari._scroll_timeline():
                    break
            if tweets:
                search_budget.answered()
            return tweets[:max_tweets]
        finally:
            safari.close_front_tab()


def _background_search(url: str, label: str, max_tweets: int, text_limit: int):
    """A one-screen search read in a hidden tab of its own (2026-12-07: the watched authors' Latest search took 15%
    of the front tab's time, every 90 seconds); None sends it to the front tab. A hidden page that has not drawn its
    results is never counted as a blank page: only the front tab's reads can restart Safari."""
    log.info(f"[SCRAPE] Searching X in a background tab: {label}")
    with safari.background_tab(url) as opened:
        if not opened:
            return None
        for _ in range(12):
            time.sleep(1)
            tweets = _scrape_tweets_from_page(label, max_tweets, text_limit, tab=url)
            if tweets:
                return tweets
    log.info(f"[SCRAPE] Nothing read in a background tab for {label}; searching in the front tab.")
    return None


def scrape_own_tweet_and_replies():
    """Visit own profile, open latest tweet, scrape the tweet text and reply texts.
    Returns {"own_tweet": str, "replies": [{"user": str, "text": str}]} or None."""
    with safari._safari_lock:
        log.info("[REPLYBACK] Opening own profile...")
        safari.open_url(config.BOT_PROFILE_URL)
        time.sleep(5)

        log.info("[REPLYBACK] Opening latest tweet...")
        safari._navigate_to_first_tweet()
        time.sleep(5)

        # Scroll down to load replies
        safari._run_applescript('''
        tell application "System Events"
            repeat 3 times
                key code 125
                delay 0.5
            end repeat
        end tell
        ''')
        time.sleep(2)

        js_code = r"""
        (function() {
            var articles = document.querySelectorAll('article[data-testid="tweet"]');
            if (articles.length < 2) return JSON.stringify({own_tweet: '', replies: []});
            var ownEl = articles[0].querySelector('[data-testid="tweetText"]');
            var ownText = ownEl ? ownEl.textContent.trim() : '';
            var replies = [];
            for (var i = 1; i < Math.min(articles.length, 8); i++) {
                var a = articles[i];
                var textEl = a.querySelector('[data-testid="tweetText"]');
                var text = textEl ? textEl.textContent.trim() : '';
                if (!text) continue;
                var userEl = a.querySelector('[data-testid="User-Name"] a[role="link"]');
                var user = userEl ? userEl.textContent.trim() : '';
                var url = '';
                var links = a.querySelectorAll('a[href*="/status/"]');
                for (var l of links) {
                    var h = l.getAttribute('href');
                    if (h && h.match(/\/status\/\d+(?:\/history)?$/)) {
                        url = 'https://x.com' + h.replace(/\/history$/, '');
                        break;
                    }
                }
                replies.push({user: user, text: text.substring(0, 200), url: url});
            }
            return JSON.stringify({own_tweet: ownText.substring(0, 200), replies: replies});
        })()
        """
        import json
        try:
            raw = safari._run_js(js_code, 30, log_prefix="[REPLYBACK]", activate=True)
            if raw:
                data = json.loads(raw)
                log.info(f"[REPLYBACK] Found {len(data.get('replies', []))} replies on latest tweet")
                safari.close_front_tab()
                return data
        except json.JSONDecodeError as e:
            log.info(f"[REPLYBACK] Scraping failed: {e}")

        safari.close_front_tab()
        return None


_OWN_REPLY_PARENTS_JS = r"""
(() => {
  const self = __SELF__;
  const path = location.pathname.toLowerCase();
  if (!self.some(h => path === '/' + h + '/with_replies')) return JSON.stringify({error: 'route', path: location.pathname, articles: -1});
  const status = a => {
    for (const link of a.querySelectorAll('a[href*="/status/"]')) {
      if (link.closest('[data-testid="quoteTweet"], div[role="link"]') || !link.querySelector('time')) continue;
      const m = link.pathname.match(/^\/([A-Za-z0-9_]{1,15})\/status\/(\d+)(?:\/history)?\/?$/);
      if (m) return {author: m[1].toLowerCase(), url: 'https://x.com/' + m[1] + '/status/' + m[2]};
    }
    return null;
  };
  const articles = [...document.querySelectorAll('main article')];
  const parents = [];
  for (let i = 1; i < articles.length; i++) {
    const mine = status(articles[i]), prev = status(articles[i - 1]);
    if (!mine || !prev || !self.includes(mine.author) || self.includes(prev.author)) continue;
    // A repost or a pin above our post is not its parent.
    if (articles[i - 1].querySelector('[data-testid="socialContext"]')) continue;
    parents.push(prev.url);
  }
  return JSON.stringify({parents, articles: articles.length});
})()
"""


def scrape_own_reply_parents(scroll_passes: int = 4) -> list | None:
    """Posts our profile's Replies tab shows directly above one of our posts.

    Operator, 2026-11-29: "dont reply to posts ... if i replied manually with
    my phone already". The tab renders each conversation as its parent then
    our Reply, so the post right above ours is the one we answered, whoever
    sent it. A wrong pairing only ever skips a post. None when unreadable.
    """
    from ..core import account
    handle = account.current().handle.strip().lstrip("@")
    if not handle:
        return None
    js = _OWN_REPLY_PARENTS_JS.replace("__SELF__", json.dumps(sorted(account.own_handles())))
    found, readable = [], False
    with safari._safari_lock:
        if not safari.open_url(f"https://x.com/{handle}/with_replies"):
            return None
        try:
            time.sleep(6)
            for index in range(scroll_passes + 1):
                raw = ""
                for _ in range(4 if index == 0 else 1):  # the first viewport may still be loading
                    raw = safari._run_js(js, 10, log_prefix="[MANUAL-REPLIES]") or ""
                    if '"articles":0' not in raw and raw:
                        break
                    time.sleep(3)
                try:
                    data = json.loads(raw or "{}")
                except (TypeError, ValueError):
                    data = {}
                if index == 0:
                    log.info("[MANUAL-REPLIES] First viewport: %s", raw[:160] or "no answer")
                if isinstance(data, dict) and isinstance(data.get("parents"), list):
                    readable = readable or data.get("articles", 0) > 0
                    found += [u for u in data["parents"] if isinstance(u, str)]
                if index < scroll_passes:
                    safari._scroll_page()
                    time.sleep(2)
        finally:
            safari.close_front_tab()
    if not readable:
        return None
    urls = {x_urls.canonical_status_url(u) for u in found}
    return sorted(u for u in urls if u)
