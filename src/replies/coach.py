"""Follow the Operator's coach: like and answer everything it prepares, hand its post ideas to the studio.

Operator, 2026-12-04: "there is a SI maximalist coach tab in X.com in grok bots, please follow what
the bot says as well, do the things bot says we should do on top of your flow", "every 30 minutes we
get instructions it will need to follow those instructions", "but again do your own stuff as well".
2026-12-08: "please follow and act on each and every action of 'si maximalist coach' grok bot ... You are
not doing anything", "the good thing with the coach is that you can click and it auto populate things for
you bro you don't need to reinvent the wheel", "You are late on SI maximalist coach replies likes etc please
do them every 30 minutes", "like and reply to all the things asked in the grok bot", "always like before
hitting replying".

The coach (a Grok bot in X chat) posts a report every quarter or half hour; since 2026-12-08 3:15 PM it comes
as a document (coach_page opens it). A report lists the unanswered comments on our posts, big friends and
big posts to answer, each with a ready Reply line and a Like link, and post ideas. Every Reply and Like is
done here, a post with a ready Reply first, then a fresh comment that has a line, then the likes
(2026-12-14), a bounded number per turn, through the ordinary chokepoints:
the coach's own links (2026-12-08, 22:40: "its not the same i want to use the coach links"):
- every Like: twitter_client.coach_like opens the coach's Like link and presses X's Like on it;
- every Reply: the coach's Like link first, then twitter_client.coach_reply opens the coach's Reply link (X's reply
  box already holding the coach's line) and sends it, a comment under our posts or Replies and a big post alike;
  one Reply per post for ever, spacing, the daily ceiling and the final text rules still apply, and a big post's
  full source passes the Reply source checks first (a pick lifts only what core.coach_picks names).
Reposts and the coach's ready posts are not done here. Heads-ups are logged for the Operator, never acted on.
"""
import re
import time
import urllib.parse
from datetime import timedelta

from ..core import coach_picks, settings, work_priority
from ..core.logger import log
from ..guards import active_hours, content_guard, reply_selection
from ..x import coach_page, page_loads, twitter_client, x_urls
from . import reply_pipeline

_HOLD = re.compile(r"Hold (?:new |the next )?originals until (\d{1,2})(?::(\d{2}))? ?([AP]M)", re.I)
# 2026-12-09, 10:45 report: "Next original: 11:45 AM, idea 1. Your last originals went out around 10:20."
_NEXT = re.compile(r"Next original:?\s*(?:at\s+)?(\d{1,2})(?::(\d{2}))?\s*([AP]M)", re.I)
# Either wording of the header (2026-12-13, 09:15: "@thesimaximalist · 9:07 AM Toronto"; `coach_page._HEADER`).
_HEADER = re.compile(r"@([A-Za-z0-9_]{1,15}) · (\d{1,2}:\d{2} ?[AP]M) (?:\(Toronto time\)|Toronto\b)")
_LINK = re.compile(r"\[\[([^|\]]*)\|([^\]]*)\]\]")
_BULLET = re.compile(r"^•\s*(⭐\s*)?@([A-Za-z0-9_]{1,15})")
# 2026-12-13, 09:15 report: an entry starts "@yywvip, 9:01 AM: ..." or "@cb_doge (1.9M), 8:36 AM — ...", no bullet.
_ENTRY = re.compile(r"^(⭐\s*)?@([A-Za-z0-9_]{1,15})(?=[\s,(:—-]|$)")
_HANDLE = re.compile(r"@([A-Za-z0-9_]{1,15})\b")
_VALID_HANDLE = re.compile(r"[A-Za-z0-9_]{1,15}")


def _like_only_author(label: str, sid: str, report: str, replied: dict) -> str:
    """The author of a "Like only" link whose label is a name, not a @handle (2026-12-13: "misko", "routt emoji",
    "JJVibe"): a handle of the same report the label's first word starts, then the post's own address in the Replied
    store (the "Already replied, not liked" list), then the word itself when it is a valid handle; "" otherwise. The
    Like goes through the coach's link, by the post's number; the handle serves the blocked and opt-out checks."""
    word = (label or "").strip().lstrip("@").split()
    word = word[0] if word else ""
    if not word:
        return ""
    handles = {h for h in _HANDLE.findall(report or "")}
    exact = [h for h in handles if h.lower() == word.lower()]
    if exact:
        return exact[0]
    starts = sorted(h for h in handles if h.lower().startswith(word.lower()))
    if len(starts) == 1:
        return starts[0]
    if sid in replied:
        return replied[sid]
    return word if _VALID_HANDLE.fullmatch(word) else ""


def _replied_authors() -> dict:
    """Status number → author, for the posts in the Replied store; {} when it cannot be read."""
    try:
        from ..guards import replied_store
        return {x_urls.status_id(u): x_urls.author(u) for u in replied_store.load_replied() if x_urls.author(u)}
    except Exception:
        return {}
JOB = reply_pipeline.Job("coach", "COACH", reply_call=None)
MAX_PICK_AGE_HOURS = 24     # a big post the coach picked (6 until 2026-12-16: "you have so many replies and likes to do")
RECENT_COMMENT_HOURS = 2    # comments this young come before the starred posts
MAX_TRIES = 2               # a step that failed is tried once more, then left to the next report
RUN_SECONDS = 12 * 60       # one turn's longest stretch, so a new report is read in time
# The Operator, 2026-12-08, 22:30: "can you prioritize the grok bot coach": its reads, likes and Replies take Safari
# and the Reply send turn at the watched author's priority, ahead of the ordinary Reply lanes.
PRIORITY = work_priority.WATCH
_state = {"report": "", "read_at": -1e9, "actions": []}
_tries: dict = {}           # "kind:status id" -> failed attempts, in memory
_finished: set = set()      # "kind:status id" done or refused for good, in memory
_answered: set = set()      # posts liked and answered whose Repost still waits for the end of a turn
REPOSTS_PER_TURN = 4
_undrawn = {"streak": 0}    # pages of the coach's links X drew nothing on, in a row
UNDRAWN_RESTART = 3         # 2026-12-08, 23:33: three reply boxes in a row never drawn; Safari's restart fixed it


def latest_report(text: str) -> tuple:
    """(clock of the newest report, its text up to the end of the chat); ("", "") when none."""
    matches = list(_HEADER.finditer(text or ""))
    if not matches:
        return "", ""
    # 2026-12-16, 08:30: the coach sends a report in parts, each with the header again ("8:01 AM Toronto · part 2/9").
    # The last header alone gave 36 of the 8:01 AM report's 350 actions: the parts of one report are read as one.
    last = matches[-1]
    for match in reversed(matches):
        if match.group(2) != last.group(2):
            break
        last = match
    return last.group(2).replace(" ", ""), text[last.start():]


def _x_link(href: str):
    parsed = urllib.parse.urlsplit((href or "").strip())
    if parsed.scheme != "https" or parsed.hostname not in ("x.com", "twitter.com"):
        return None, {}
    return parsed.path, urllib.parse.parse_qs(parsed.query)


# 2026-12-09, 11:06: the coach writes for its agent now: "REPORT ... | POST NEXT ...", "ACTIONS", then one row per
# action, "1 | REPLY | @Chrishelmersen | [[x.com/intent/post|https://x.com/intent/post?text=...&in_reply_to=ID]] |
# Jensen's dance card is full 😂 | comment 11:32: ...", "2 | LIKE | @Chrishelmersen | [[x.com/intent/like|...]] |
# - | like it too", a JSON "MACHINE BLOCK", and "🚨 Elon posted 3 minutes ago: [[Elon's post|...]]" with a
# [[Ready-to-post reply|...]]. The bot read none of it: "Nothing to act on in report 11:06AM".
_ROW = re.compile(r"^\s*\d+\s*\|\s*(REPLY|LIKE|REPOST|RETWEET)\s*\|\s*@([A-Za-z0-9_]{1,15})\s*\|(.*)$", re.I)


_COMMENT_CONTEXT = re.compile(r"^\W*(?:[a-z]+\s+){0,2}comment\b")


def _table_actions(report: str, own: set) -> list:
    """The rows of the coach's ACTIONS table and its ready-to-post replies, as `actions` gives them."""
    found, order = {}, []
    status_links = {}
    for match in _LINK.finditer(report or ""):
        href = match.group(2).strip()
        if "/status/" in href:
            canonical = x_urls.canonical_status_url(href)
            if canonical:
                status_links.setdefault(x_urls.status_id(canonical), canonical)

    def entry(sid, url, kind):
        if sid not in found:
            found[sid] = {"kind": kind, "section": kind if kind == "comment" else "post", "url": url, "reply": "",
                          "like": False, "star": False, "reply_href": "", "like_href": "", "repost_href": "",
                          "political": False}
            order.append(sid)
        return found[sid]

    for raw in (report or "").splitlines():
        row = _ROW.match(raw.strip())
        ready = None if row else next((m for m in _LINK.finditer(raw) if "ready" in m.group(1).lower()), None)
        if not row and not ready:
            continue
        link = (_LINK.search(row.group(3)) if row else ready)
        if not link:
            continue
        href = link.group(2).strip()
        parsed = urllib.parse.urlsplit(href)
        query = urllib.parse.parse_qs(parsed.query)
        if parsed.scheme != "https" or parsed.netloc not in ("x.com", "twitter.com"):
            continue
        sid = (query.get("in_reply_to") or query.get("tweet_id") or [""])[0]
        if not sid.isdigit():
            continue
        if row:
            handle = row.group(2).lower()
            context = row.group(3).rsplit("|", 1)[-1].strip().lower()
            # 2026-12-09, 15:36: "older comment 10:22, still open" was read as a post: each such row read its
            # status twice as a standalone post (a comment is not one), found it "unreadable" and was tried again.
            kind = ("comment" if _COMMENT_CONTEXT.match(context) or context.startswith(("reply to your", "on your"))
                    else "post")
            url = x_urls.canonical_status_url(f"https://x.com/{handle}/status/{sid}")
        else:
            url, kind = status_links.get(sid, ""), "post"
        if not url or x_urls.author(url) in own:
            continue
        item = entry(sid, url, kind)
        what = row.group(1).upper() if row else "REPLY"
        if what == "REPLY" and parsed.path == "/intent/post" and query.get("text"):
            item["reply"], item["reply_href"] = " ".join(query["text"][0].split()), href
        elif what == "LIKE" and parsed.path == "/intent/like":
            item["like"], item["like_href"] = True, href
        elif what in ("REPOST", "RETWEET") and parsed.path == "/intent/retweet":
            item["repost_href"] = href
    return [found[sid] for sid in order if found[sid]["reply"] or found[sid]["like"] or found[sid]["repost_href"]]


def actions(report: str) -> list:
    """Every Reply and Like the report prepared, in report order.

    [{"kind": "comment" | "post", "section", "url", "reply": the coach's line or "", "like": bool,
      "star": bool}]: "comment" for the unanswered comments on our posts, "post" for the big friends and
    the big posts to answer. Post ideas, quotes, reposts and links to other sites are left out."""
    section, handle, star, liked, political, out, seen = "", "", False, False, False, [], set()
    own = set()
    try:
        from ..core import account
        own = set(account.own_handles())
    except Exception:
        pass
    for item in _table_actions(report, own):
        seen.add(f"{item['kind']}:{x_urls.status_id(item['url'])}")
        out.append(item)
    replied = None
    for line in (report or "").splitlines():
        line = line.strip()
        upper = line.upper()
        # 2026-12-09, 10:45: a "focused report" (⚡ ACTION LIST, 🚀 ELON PLAY, 💬 NEW COMMENTS, 🤝 BIG FRIENDS,
        # 🎯 SMART REPLIES, 🎬 POST IDEAS); the bot knew only the older names and read 9 of its 22 actions.
        header = len(line) <= 60
        if header and ("UNANSWERED COMMENTS" in upper or "NEW COMMENTS" in upper or "COMMENTS ON YOUR POSTS" in upper):
            section = "comment"
            continue
        # 2026-12-13, 09:15 report: "Outward replies", "Like only" (emoji or short laughs, other language, already
        # replied, not liked: comments on our posts, one link each), "Post next, around 10:15", "Other ideas".
        if header and "OUTWARD REPLIES" in upper:
            section = "post"
            continue
        if header and upper.startswith("LIKE ONLY"):
            section = "likeonly"
            continue
        if header and (upper.startswith("POST NEXT") or upper.startswith("OTHER IDEAS")):
            section = ""
            continue
        if header and "BIG FRIENDS" in upper:
            section = "friend"
            continue
        if header and (re.fullmatch(r"[^\w]*(?:SMART )?REPLIES[^\w]*", upper) or "ELON PLAY" in upper):
            section = "post"
            continue
        if header and ("POST IDEAS" in upper or "DO THIS NOW" in upper or "ACTION LIST" in upper):
            section = ""            # the action list repeats the items below, with their context
            continue
        bullet = _BULLET.match(line) or _ENTRY.match(line)
        if bullet:
            star, handle = bool(bullet.group(1)), bullet.group(2).lower()
            low = line.lower()
            # "liked already" (older reports) and "already liked" (the 6:20 PM report).
            liked = "liked already" in low or "already liked" in low
            political = "political" in low
            if "[[" not in line:
                continue
        if not section or "[[" not in line:
            continue
        reply, like, post, sid, like_only, reply_href, like_href, repost_href = "", False, "", "", {}, "", "", ""
        for label, href in _LINK.findall(line):
            label = label.strip()
            path, query = _x_link(href)
            # 2026-12-14, 18:26: the 6:20 PM report labels the Reply link with the line itself
            # ("[[Booster and ship both back|intent/post?text=...&in_reply_to=ID]]"), on the same
            # line as the @handle. A label of "Reply" is the older reports.
            if path == "/intent/post" and query.get("text") and query.get("in_reply_to") and label.lower() != "quote":
                sid = sid or (query.get("in_reply_to") or [""])[0]
                reply = " ".join((query.get("text") or [""])[0].split())
                reply_href = href.strip()
            elif path == "/intent/like" and label.lower() == "like":
                sid = sid or (query.get("tweet_id") or [""])[0]
                like, like_href = True, href.strip()
            elif path == "/intent/retweet" and label.lower() == "repost":
                sid = sid or (query.get("tweet_id") or [""])[0]
                repost_href = href.strip()
            elif path == "/intent/like" and label.startswith("@"):
                # A "Like only" list: one link per person, the handle as its label.
                like_only[(query.get("tweet_id") or [""])[0]] = (label[1:].split()[0], href.strip())
            elif path == "/intent/like" and section == "likeonly" and label.lower() != "like":
                like_id = (query.get("tweet_id") or [""])[0]
                if replied is None:
                    replied = _replied_authors()
                who = _like_only_author(label, like_id, report, replied)
                if who:
                    like_only[like_id] = (who, href.strip())
            elif path and label.lower() == "post" and "/status/" in path:
                post = x_urls.canonical_status_url(href.strip()) or ""
        rows = []
        if sid.isdigit():
            url = post if post and x_urls.status_id(post) == sid else x_urls.canonical_status_url(
                f"https://x.com/{handle}/status/{sid}" if handle else "")
            rows.append((url, reply, like and not liked, reply_href if reply else "", like_href, repost_href))
        for like_id, (who, href) in like_only.items():
            if like_id.isdigit():
                rows.append((x_urls.canonical_status_url(f"https://x.com/{who}/status/{like_id}"), "", True, "", href, ""))
        for url, text, want_like, reply_link, like_link, repost_link in rows:
            if not url or x_urls.author(url) in own:
                continue
            kind = "comment" if section in ("comment", "likeonly") else "post"
            key = f"{kind}:{x_urls.status_id(url)}"
            if key in seen or not (text or want_like or repost_link):
                continue
            seen.add(key)
            out.append({"kind": kind, "section": section, "url": url, "reply": text, "like": want_like,
                        "star": star and section == "post", "reply_href": reply_link, "like_href": like_link,
                        "repost_href": repost_link, "political": political})
    return out


def reply_actions(report: str) -> list:
    """[{"url", "text"}] for the big posts the report answers, fresh enough to answer."""
    out = []
    for action in actions(report):
        age = x_urls.age(action["url"])
        if (action["kind"] == "post" and action["reply"] and age is not None
                and timedelta(0) <= age <= timedelta(hours=MAX_PICK_AGE_HOURS)):
            out.append({"url": action["url"], "text": action["reply"]})
    return out


def ordered(found: list) -> list:
    """Ready Replies first, then fresh comments, then the likes.

    2026-12-14, Benoit: use the coach as much as possible. A report listed about a hundred comments
    ahead of the outward replies, and the newest of those were replies to our own Replies, liked and
    not answered. They filled the turn and the lines he had written waited. A post with a ready Reply
    goes first, then a comment under two hours that has a line, then a starred post or a big friend,
    then the other posts, then the likes and the older comments."""
    # 2026-12-16, 18:15: a post or comment we answered before (the coach lists it again report after report), or
    # whose line will not be sent (emoji alone, the words of a recent Reply), only gets a like. Eight of those went
    # first, a like every 45 s, while 164 comments waited: they go with the likes.
    from ..guards import replied_store
    try:
        replied = replied_store.load_replied()
    except Exception:
        replied = ()

    def line(action):
        text = action.get("reply")
        if not text or action["url"] in replied or content_guard.wordless(text) or _repeats(text):
            return ""
        return text

    def tier(action):
        age = x_urls.age(action["url"]) if action["kind"] == "comment" else None
        fresh = age is not None and age <= timedelta(hours=RECENT_COMMENT_HOURS)
        if action["kind"] == "post" and line(action):
            return 0
        if action["kind"] == "comment" and line(action) and fresh:
            return 1
        if action["star"]:
            return 2
        if action["section"] == "friend":
            return 3
        if action["kind"] == "post":
            return 4
        return 5
    return sorted(found, key=tier)


def ideas_text(report: str) -> str:
    """The report for the studio: ready captions spelled out, other links dropped."""
    def link(match):
        label, href = match.group(1).strip(), match.group(2).strip()
        parsed = urllib.parse.urlsplit(href)
        if label.lower().startswith("post it") and parsed.path == "/intent/post":
            caption = (urllib.parse.parse_qs(parsed.query).get("text") or [""])[0]
            return f" (ready caption: {caption!r})"
        return ""
    lines = [line.strip() for line in _LINK.sub(link, report or "").splitlines()]
    # Operator, 2026-12-05: "Follow more the grok bot except the one where he says post less or reply
    # less": advice to slow down never reaches the studio.
    return "\n".join(line for line in lines if line and not SLOW_DOWN.search(line))[:5000]


_IDEA = re.compile(r"^(\d{1,2})\s*·\s*(.+)$")
_CLOCK = re.compile(r"\b(\d{1,2})(?::(\d{2}))?\s*([AP])\.?M\b", re.I)
_IDEAS_END = re.compile(r"^(?:next original|hot in ai|heads-up)", re.I)
_OTHER_SECTION = re.compile(r"ACTION LIST|ELON PLAY|NEW COMMENTS|UNANSWERED COMMENTS|BIG FRIENDS|SMART REPLIES|DO THIS NOW")


def _clock_today(match, now):
    hour = int(match.group(1)) % 12 + (12 if match.group(3).upper() == "P" else 0)
    return now.replace(hour=hour, minute=int(match.group(2) or 0), second=0, microsecond=0)


def post_ideas(report: str, now=None) -> list:
    """The report's 🎬 POST IDEAS, each with its number, title, time, kind (a Grok Imagine clip, a text post or a
    credited quote), the coach's prompt and the ready text and button (2026-12-09: "follow everything the coach
    says we should do"). The button's own text is the post: the lines shown above it are the same words."""
    now = now or active_hours.now_local()
    out, inside, item, part = [], False, None, ""
    for raw in (report or "").splitlines():
        line = raw.strip()
        if not line:
            continue
        upper = line.upper()
        if len(line) <= 60 and "POST IDEAS" in upper:
            inside, item = True, None
            continue
        if not inside:
            continue
        if _IDEAS_END.match(line) or (len(line) <= 60 and _OTHER_SECTION.search(upper)):
            inside, item = False, None
            continue
        head = _IDEA.match(line)
        if head and "[[" not in line:
            parts = [piece.strip() for piece in head.group(2).split("·")]
            when = next((m for piece in parts[1:] for m in [_CLOCK.search(piece)] if m), None)
            item = {"n": int(head.group(1)), "title": parts[0][:200], "at": _clock_today(when, now) if when else None,
                    "clock": when.group(0).upper().replace(".", "") if when else "", "prompt": "", "text": "",
                    "href": "", "quote": "", "quote_link": "", "original": "", "next": "next" in line.lower()}
            out.append(item)
            part = ""
            continue
        if item is None:
            continue
        links = list(_LINK.finditer(line))
        for match in links:
            label, href = match.group(1).strip().lower(), match.group(2).strip()
            parsed = urllib.parse.urlsplit(href)
            query = urllib.parse.parse_qs(parsed.query)
            if (parsed.scheme == "https" and parsed.netloc in ("x.com", "twitter.com") and parsed.path == "/intent/post"
                    and label.split()[0] in ("post", "quote") and query.get("text") and not query.get("in_reply_to")):
                item["href"], item["text"] = href, query["text"][0]
                item["quote_link"] = (query.get("url") or [""])[0]
                item["quote"] = x_urls.canonical_status_url(item["quote_link"]) if item["quote_link"] else ""
            elif label.startswith("original"):
                item["original"] = x_urls.canonical_status_url(href) or ""
        if links:
            part = ""
            continue
        if line.lower().startswith("prompt:"):
            part, item["prompt"] = "prompt", line.split(":", 1)[1].strip()
        elif line.lower().startswith("caption:"):
            part = "caption"
        elif part == "prompt":
            item["prompt"] = (item["prompt"] + " " + line).strip()
    for item in out:
        imagine = bool(item["prompt"]) or "grok imagine" in item["title"].lower()
        item["kind"] = "imagine" if imagine else "quote" if item["quote"] else "text"
    return [item for item in out if item["text"] and item["href"] and (item["kind"] != "imagine" or item["prompt"])
            and (not item["quote_link"] or item["quote"])]


SLOW_DOWN = re.compile(
    r"\b(?:post|posting|reply|replying|replies|tweet|tweeting)\w*\s+(?:less|fewer|slower)\b|\b(?:fewer|less)\s+"
    r"(?:posts?|replies|tweets?|content)\b|\bslow (?:it )?down\b|\bbreathe\b|\bcut back\b|\bhold off\b|\bundo\b"
    r"|\btake a break\b|\bpause\b|\bspac(?:e|ing) (?:out|them)\b|\btoo (?:many|much|spammy|often)\b", re.I)


def warnings(report: str) -> list:
    return [line.strip() for line in (report or "").splitlines()
            if "heads-up" in line.lower() or line.strip().startswith("🛡")][:4]


def _read(url: str) -> None:
    _state["read_at"] = time.monotonic()
    with work_priority.scope(PRIORITY):
        text = coach_page.read_grok(url) if coach_page.is_grok(url) else coach_page.read(url)
    clock, report = latest_report(text)
    if not report:
        _state["empty"] = _state.get("empty", 0) + 1
        if _state["empty"] == 1:          # once: a chat still loading, never a read a minute for ever
            log.info("[COACH] No report readable in the coach chat; reading it again in a minute.")
            _state["read_at"] = time.monotonic() - settings.get("COACH_READ_MINUTES") * 60 + 60
        else:
            log.warning("[COACH] No report readable in the coach chat again; next read in %d minutes.",
                        settings.get("COACH_READ_MINUTES"))
        return
    _state["empty"] = 0
    from ..creative import ideas
    ideas.offer(ideas_text(report))
    logged = clock != _state["report"]
    if logged:
        _state["report"] = clock
        for line in warnings(report):
            log.warning("[COACH] %s", line[:300])
    found = ordered(actions(report))
    if not found and not logged and _state["actions"]:
        # 2026-12-14, 00:14: the reload after 40 minutes without a new report read the 11:08 PM report before its links
        # were drawn ("0 comments and 0 posts", "Nothing to act on"), ten minutes after reading the same report with 72
        # ready Replies: the actions of the full read are kept, the group is not told, and the page is read again soon.
        log.info("[COACH] Report %s read without its links (the page still drawing); reading it again in a minute.",
                 clock)
        _state["read_at"] = time.monotonic() - settings.get("COACH_READ_MINUTES") * 60 + 60
        return
    _state["actions"] = found
    for action in found:
        if action["kind"] == "post" and action["reply"]:
            coach_picks.pick(action["url"])   # its lifts hold wherever the post is met, answered or not
    now = active_hours.now_local()
    plan = post_ideas(report, now)
    ideas.plan(plan)
    listed = [(item["n"], item["kind"], item["clock"]) for item in plan]
    if plan and listed != _state.get("plan"):
        _state["plan"] = listed
        log.info("[COACH] Post ideas: %s.", "; ".join(
            f"{item['n']} {item['kind']} {('at ' + item['clock']) if item['clock'] else 'now'}: {item['title'][:60]}"
            for item in plan))
    # The coach's hold on new originals: "Hold originals until 11:30 AM", or "Next original: 11:45 AM, idea 1"
    # (2026-12-09, 10:45): the studio's other posts wait until then, so that idea is the next original.
    holds = []
    for pattern in (_HOLD, _NEXT):
        hold = pattern.search(report)
        if hold:
            hour = int(hold.group(1)) % 12 + (12 if hold.group(3).upper() == "PM" else 0)
            holds.append(now.replace(hour=hour, minute=int(hold.group(2) or 0), second=0, microsecond=0))
    until = max(holds, default=None)
    if until and until > now:
        coach_picks.hold_originals(until)
        if logged:
            log.info("[COACH] Holding originals until %s, as the coach asks.", until.strftime("%I:%M %p").lstrip("0"))
    if coach_page.writing(report):
        # 2026-12-09: the 8:56 AM, 9:22 AM and 9:50 AM reports were read while the coach still wrote them.
        log.info("[COACH] The coach is still writing report %s; reading it again in two minutes.", clock)
        _state["read_at"] = time.monotonic() - settings.get("COACH_READ_MINUTES") * 60 + 120
    comments = sum(1 for a in found if a["kind"] == "comment")
    log.info("[COACH] Report %s: %d comments and %d posts to like or answer (%d with a ready Reply).", clock,
             comments, len(found) - comments, sum(1 for a in found if a["reply"]))
    if not found:
        # 2026-12-08: from 3:15 PM every report was a document the bot did not open; six hours of "0 picks".
        why = ("it is a document the bot could not open" if coach_page.document_only(report)
               else "no Reply or Like link the bot can read in it")
        log.warning("[COACH] Nothing to act on in report %s: %s.", clock, why)


def _key(action) -> str:
    return f"{action['kind']}:{x_urls.status_id(action['url'])}"


def has_pending() -> bool:
    """True while the newest report still has an action this process has not finished."""
    return any(_key(action) not in _finished and _key(action) not in _answered for action in _state["actions"])


# 2026-12-16, Benoit: "we are extremely late on our si coach ... prioritize this when you start the bot - then when you
# are done do your usual loops". The other jobs' X pages wait until the list is done once, three hours at most, so a
# coach that cannot finish never holds the day.
CATCH_UP_SECONDS = 3 * 3600
_catch_up = {"since": 0.0, "done": False}


def catching_up() -> bool:
    if _catch_up["done"] or not _catch_up["since"]:
        return False
    if time.monotonic() - _catch_up["since"] > CATCH_UP_SECONDS:
        _catch_up["done"] = True
        log.info("[COACH] Backlog not finished in three hours; the usual loops start beside it.")
        return False
    return has_pending()


page_loads.hold_for_catch_up(catching_up)


# 2026-12-16, Benoit: "repeat messages ... dont sound like a bot". Of the coach's lines sent the night before, "haha"
# with an emoji went out six times, "haha yeah", "haha right?" and "haha true" again and again.
REPEAT_MEMORY = 50


def _repeats(line: str) -> bool:
    """The same words, emoji aside, as one of our last REPEAT_MEMORY Replies."""
    words = re.findall(r"\w+", (line or "").casefold())
    return bool(words) and any(re.findall(r"\w+", row.get("text", "").casefold()) == words
                               for row in reply_selection.recent_sends()[:REPEAT_MEMORY])


def _failed(action) -> str:
    key = _key(action)
    _tries[key] = _tries.get(key, 0) + 1
    if _tries[key] >= MAX_TRIES:
        _finished.add(key)
    return "retry"


def _drawn(outcome) -> None:
    """Restart Safari after UNDRAWN_RESTART links in a row that X drew nothing on (2026-12-08, 23:19 and 23:33: like
    pages and reply boxes never drawn until Safari restarted); any other outcome resets the count."""
    if getattr(outcome, "value", "") != "failed":
        _undrawn["streak"] = 0
        return
    _undrawn["streak"] += 1
    if _undrawn["streak"] >= UNDRAWN_RESTART:
        _undrawn["streak"] = 0
        from ..x import safari_hygiene
        log.warning("[COACH] X drew nothing on %d of the coach's links in a row; restarting Safari.", UNDRAWN_RESTART)
        safari_hygiene.restart_safari(reason="coach links: X drew no page")


def _page() -> str:
    """The coach's grok.com page whose buttons are pressed; "" when the coach is read in X chat."""
    url = settings.get("COACH_CHAT_URL").strip()
    return url.rstrip("/") if coach_page.is_grok(url) else ""


def _page_budget_full() -> bool:
    """True when one more X page does not fit at the current priority. Call inside the coach's priority."""
    return page_loads.seconds_until_room() > 0


def _like(action, budget) -> str:
    """The coach's Like link for this post: "liked" when the post shows our like, else "done", "retry" or "budget"."""
    if not action["like"] or not action.get("like_href") or twitter_client.already_liked(action["url"]):
        return "liked"
    if budget["likes"] <= 0:
        return "budget"
    with work_priority.scope(PRIORITY):
        if _page_budget_full():
            return "wait"
    budget["likes"] -= 1
    with work_priority.scope(PRIORITY):
        outcome = twitter_client.coach_like(action["url"], action["like_href"], page=_page())
    _drawn(outcome)
    budget["liked"] += bool(outcome)
    if outcome or outcome.value in ("already_liked", "dry_run"):
        page_loads.drew()
        return "liked"
    return "done" if outcome.value in ("refused", "blocked") else _failed(action)


def _reply(action, budget, *, comment: bool) -> str:
    """The coach's Reply link for this post, once the post is liked (the Operator: "always like before hitting
    replying")."""
    from . import commenter_thanks
    liked = _like(action, budget)
    if liked != "liked":
        return liked
    if budget["replies"] <= 0:
        return "budget"
    # 2026-12-12: a comment is checked before it takes a Reply slot: from 19:19 to 19:25 three comments each waited 51
    # to 80 s for the Reply spacing, then were found to be replies to our Replies and liked only, the slot unused.
    if comment:
        with work_priority.scope(PRIORITY):
            if twitter_client.coach_comment_refusal(action["url"]):
                return "done"
    budget["replies"] -= 1
    with work_priority.scope(PRIORITY), reply_pipeline.reply_slot("COACH", action["url"]):
        outcome = twitter_client.coach_reply(action["url"], action["reply_href"], comment=comment, page=_page(),
                                             recent=tuple(commenter_thanks.recent()) if comment else (), checked=comment)
    _drawn(outcome)
    if outcome:
        budget["sent"] += 1
        return "done"
    return "done" if outcome.value in ("unconfirmed", "dry_run", "refused") else _failed(action)


def _comment(action, budget) -> str:
    """A comment under one of our posts or Replies: the coach's Like link, then its Reply link (2026-12-08: "like and
    reply to all the things asked in the grok bot", "i want to use the coach links")."""
    from ..guards import replied_store
    url = action["url"]
    # 2026-12-16: a line of emoji alone was refused after two page loads (38 times that night), and a line we just sent
    # reads like a bot: both are liked only, and the comment pass writes its own answer.
    if (url in replied_store.load_replied() or not action["reply"] or not action.get("reply_href")
            or content_guard.wordless(action["reply"]) or _repeats(action["reply"])):
        liked = _like(action, budget)
        return "done" if liked == "liked" else liked
    return _reply(action, budget, comment=True)


# 2026-12-16: the coach lists the same reposts report after report. Each one waited out the shared action clock
# (about a minute) and opened an X page, only to read "Already reposted": 4 of the 6 actions of one turn. A repost
# shipped or refused is not opened again in this process; one that failed is.
_reposts_settled: set = set()


def _repost(action) -> str:
    """The coach's Repost button, when its report asks for one (2026-12-09: "follow everything the coach says we should
    do"). A post the coach itself marks political is not reposted: the Account stays off politics."""
    href = action.get("repost_href")
    if not href:
        return "done"
    if action.get("political"):
        log.info("[COACH] Not reposted, the coach marks it political: %s", action["url"])
        return "done"
    if action["url"] in _reposts_settled:
        return "done"
    outcome = twitter_client.coach_repost(action["url"], href, page=_page())
    _drawn(outcome)
    if getattr(outcome, "name", "") in ("SHIPPED", "REFUSED"):
        if len(_reposts_settled) >= 2000:
            _reposts_settled.clear()
        _reposts_settled.add(action["url"])
    return _failed(action) if getattr(outcome, "name", "") == "FAILED" else "done"


def _answer(action, budget) -> str:
    """A big post: its full source passes the Reply source checks (a coach pick lifts what core.coach_picks names),
    then the coach's Like link and Reply link."""
    from ..guards import replied_store
    url = action["url"]
    age = x_urls.age(url)
    fresh = age is not None and timedelta(0) <= age <= timedelta(hours=MAX_PICK_AGE_HOURS)
    if action["reply"] and action.get("reply_href") and fresh and url not in replied_store.load_replied():
        if budget["replies"] <= 0:
            return "budget"
        coach_picks.pick(url)
        with work_priority.scope(PRIORITY):
            # 2026-12-14, 18:47: the 6:34 PM report met a spent page budget and every remaining post was
            # "unreadable" in one second, then each failed like asked Safari to restart. A page that cannot
            # open waits; it is not a post the reader refused.
            if _page_budget_full():
                return "wait"
            page = twitter_client.read_reply_source(url)
        if not page or not page.get("text"):
            if _page_budget_full():
                return "wait"
            # 2026-12-12, 09:29-09:35: four rows of the coach's "Still open from earlier, checked live" list were
            # comments (three under our posts, one deeper), tagged with their own words instead of "comment"; the
            # source reader refuses a reply, so each was read twice as a post and dropped, report after report.
            # A pick unreadable a second time goes the comment way: answered when it is a first-level comment under
            # a post of ours, liked only otherwise.
            if _tries.get(_key(action), 0) >= 1:
                log.info("[COACH] Picked post unreadable again; taken as a comment: %s", url)
                return _comment(action, budget)
            log.info("[COACH] Picked post unreadable: %s", url)
            return _failed(action)
        page_loads.drew()
        why = (reply_selection.source_refusal(url, page["text"]) or reply_selection.recap_refusal(action["reply"], page["text"])
               or ("the same words as one of our recent Replies" if _repeats(action["reply"]) else ""))
        if why:
            log.info("[COACH] Post not answered (%s): %s", why, url)
            liked = _like(action, budget)
            return "done" if liked == "liked" else liked
        return _reply(action, budget, comment=False)
    if age is None or not timedelta(0) <= age <= timedelta(hours=24):
        return "done"
    liked = _like(action, budget)
    return "done" if liked == "liked" else liked


def _work() -> int:
    budget = {"replies": settings.get("COACH_REPLIES_PER_REPORT"), "likes": settings.get("COACH_LIKES_PER_RUN"),
              "sent": 0, "liked": 0}
    start, left = time.monotonic(), 0
    for action in list(_state["actions"]):
        key = _key(action)
        if key in _finished:
            continue
        if time.monotonic() - start > RUN_SECONDS or not active_hours.may_reply():
            left += 1
            continue
        if action["kind"] != "comment" and key in _answered:
            continue   # its Repost waits for the end of a turn
        result = (_comment if action["kind"] == "comment" else _answer)(action, budget)
        if result == "done" and action["kind"] != "comment" and action.get("repost_href"):
            _answered.add(key)
        elif result == "done":
            _finished.add(key)
        elif result == "wait":
            left += 1 + sum(1 for later in list(_state["actions"])
                            if _key(later) not in _finished and _key(later) != key)
            log.info("[COACH] X's page budget is full; %d actions wait for the next turn.", left)
            break
        elif result == "budget":
            left += 1
    # 2026-12-16, Benoit: "push hard on replies we are so late with the si coach". The Reposts rode with each post,
    # ahead of the Replies behind it. They now come after the turn's Replies and likes, a few a turn.
    reposts = 0
    for action in list(_state["actions"]):
        key = _key(action)
        if key not in _answered or key in _finished:
            continue
        if reposts >= REPOSTS_PER_TURN or time.monotonic() - start > RUN_SECONDS or not active_hours.may_reply():
            left += 1
            continue
        reposts += 1
        if _repost(action) == "done":
            _finished.add(key)
            _answered.discard(key)
    if budget["sent"] or budget["liked"]:
        log.info("[COACH] This turn: %d Replies sent, %d likes; %d actions left for the next turns.",
                 budget["sent"], budget["liked"], left)
    return budget["sent"]


def run_coach_cycle():
    """Read the coach every COACH_READ_MINUTES; do its Replies and Likes, a bounded number a turn."""
    url = settings.get("COACH_CHAT_URL").strip()
    if not url or not active_hours.may_reply():
        return 0
    if time.monotonic() - _state["read_at"] >= settings.get("COACH_READ_MINUTES") * 60:
        _read(url)
    if not _state["actions"]:
        return 0
    if not _catch_up["since"]:
        _catch_up["since"] = time.monotonic()
        if has_pending():
            log.info("[COACH] Doing the backlog first; the usual loops wait for it.")
    sent = _work()
    waiting = sum(_key(action) not in _finished for action in _state["actions"])
    coach_picks.note_progress(f"{waiting} of {len(_state['actions'])} actions left in the {_state['report']} report")
    if not _catch_up["done"] and not has_pending():
        _catch_up["done"] = True
        log.info("[COACH] Backlog done; the usual loops start.")
    return sent
