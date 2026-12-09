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
done here, newest comments first, then the starred posts, the big friends, the other posts and the older
comments, a bounded number per turn, through the ordinary chokepoints:
- a comment on one of our posts: twitter_client.thank_commenter with the coach's line (it likes the comment
  first; one answer per comment for ever, spacing, the daily ceiling and the text rules still apply);
- a reply to one of our Replies: a like only (Operator, 2026-12-05: "if the guy decide to reply on our
  reply we just like it and we dont re reply");
- a big post: the ordinary Reply pipeline with the coach's line as the draft (COACH_VERBATIM), which likes
  the post first; a pick lifts only the checks core.coach_picks names;
- a Like alone: twitter_client.like_courtesy_post (a big post) or heart_follow_up (a comment).
Reposts and the coach's ready posts are not done here. Heads-ups are logged for the Operator, never acted on.
"""
import re
import time
import urllib.parse
from datetime import timedelta

from ..core import coach_picks, courtesy, settings, work_priority
from ..core.logger import log
from ..guards import active_hours
from ..x import coach_page, twitter_client, x_urls
from . import reply_pipeline

_HEADER = re.compile(r"@([A-Za-z0-9_]{1,15}) · (\d{1,2}:\d{2} ?[AP]M) \(Toronto time\)")
_LINK = re.compile(r"\[\[([^|\]]*)\|([^\]]*)\]\]")
_BULLET = re.compile(r"^•\s*(⭐\s*)?@([A-Za-z0-9_]{1,15})")
JOB = reply_pipeline.Job("coach", "COACH", reply_call=None)
MAX_PICK_AGE_HOURS = 6      # a big post the coach picked: answered while it is fresh
RECENT_COMMENT_HOURS = 2    # comments this young come before the starred posts
MAX_TRIES = 2               # a step that failed is tried once more, then left to the next report
RUN_SECONDS = 12 * 60       # one turn's longest stretch, so a new report is read in time
# The Operator, 2026-12-08, 22:30: "can you prioritize the grok bot coach": its reads, likes and Replies take Safari
# and the Reply send turn at the watched author's priority, ahead of the ordinary Reply lanes.
PRIORITY = work_priority.WATCH
_state = {"report": "", "read_at": -1e9, "actions": []}
_tries: dict = {}           # "kind:status id" -> failed attempts, in memory
_finished: set = set()      # "kind:status id" done or refused for good, in memory


def latest_report(text: str) -> tuple:
    """(clock of the newest report, its text up to the end of the chat); ("", "") when none."""
    matches = list(_HEADER.finditer(text or ""))
    if not matches:
        return "", ""
    last = matches[-1]
    return last.group(2).replace(" ", ""), text[last.start():]


def _x_link(href: str):
    parsed = urllib.parse.urlsplit((href or "").strip())
    if parsed.scheme != "https" or parsed.hostname not in ("x.com", "twitter.com"):
        return None, {}
    return parsed.path, urllib.parse.parse_qs(parsed.query)


def actions(report: str) -> list:
    """Every Reply and Like the report prepared, in report order.

    [{"kind": "comment" | "post", "section", "url", "reply": the coach's line or "", "like": bool,
      "star": bool}]: "comment" for the unanswered comments on our posts, "post" for the big friends and
    the big posts to answer. Post ideas, quotes, reposts and links to other sites are left out."""
    section, handle, star, liked, out, seen = "", "", False, False, [], set()
    own = set()
    try:
        from ..core import account
        own = set(account.own_handles())
    except Exception:
        pass
    for line in (report or "").splitlines():
        line = line.strip()
        upper = line.upper()
        if "UNANSWERED COMMENTS" in upper:
            section = "comment"
            continue
        if "BIG FRIENDS" in upper:
            section = "friend"
            continue
        if re.fullmatch(r"[^\w]*REPLIES[^\w]*", upper):
            section = "post"
            continue
        if "POST IDEAS" in upper or "DO THIS NOW" in upper:
            section = ""
            continue
        bullet = _BULLET.match(line)
        if bullet:
            star, handle = bool(bullet.group(1)), bullet.group(2).lower()
            liked = "liked already" in line.lower()
            continue
        if not section or "[[" not in line:
            continue
        reply, like, post, sid, like_only = "", False, "", "", {}
        for label, href in _LINK.findall(line):
            label = label.strip()
            path, query = _x_link(href)
            if path == "/intent/post" and label.lower() == "reply":
                sid = sid or (query.get("in_reply_to") or [""])[0]
                reply = " ".join((query.get("text") or [""])[0].split())
            elif path == "/intent/like" and label.lower() == "like":
                sid = sid or (query.get("tweet_id") or [""])[0]
                like = True
            elif path == "/intent/like" and label.startswith("@"):
                # A "Like only" list: one link per person, the handle as its label.
                like_only[(query.get("tweet_id") or [""])[0]] = label[1:].split()[0]
            elif path and label.lower() == "post" and "/status/" in path:
                post = x_urls.canonical_status_url(href.strip()) or ""
        rows = []
        if sid.isdigit():
            url = post if post and x_urls.status_id(post) == sid else x_urls.canonical_status_url(
                f"https://x.com/{handle}/status/{sid}" if handle else "")
            rows.append((url, reply, like and not liked))
        for like_id, who in like_only.items():
            if like_id.isdigit():
                rows.append((x_urls.canonical_status_url(f"https://x.com/{who}/status/{like_id}"), "", True))
        for url, text, want_like in rows:
            if not url or x_urls.author(url) in own:
                continue
            kind = "comment" if section == "comment" else "post"
            key = f"{kind}:{x_urls.status_id(url)}"
            if key in seen or not (text or want_like):
                continue
            seen.add(key)
            out.append({"kind": kind, "section": section, "url": url, "reply": text, "like": want_like,
                        "star": star and section == "post"})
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
    """The order the Operator's coach asks for: the newest comments, the starred posts, the big friends, the
    other posts, then the older comments."""
    def tier(action):
        if action["kind"] == "comment":
            age = x_urls.age(action["url"])
            return 0 if age is not None and age <= timedelta(hours=RECENT_COMMENT_HOURS) else 4
        if action["star"]:
            return 1
        return 2 if action["section"] == "friend" else 3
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
        text = coach_page.read(url)
    clock, report = latest_report(text)
    if not report:
        log.info("[COACH] No report readable in the coach chat.")
        return
    from ..creative import ideas
    ideas.offer(ideas_text(report))
    if clock != _state["report"]:
        _state["report"] = clock
        for line in warnings(report):
            log.warning("[COACH] %s", line[:300])
    found = ordered(actions(report))
    _state["actions"] = found
    for action in found:
        if action["kind"] == "post" and action["reply"]:
            coach_picks.pick(action["url"])   # its lifts hold wherever the post is met, answered or not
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


def _failed(action) -> str:
    key = _key(action)
    _tries[key] = _tries.get(key, 0) + 1
    if _tries[key] >= MAX_TRIES:
        _finished.add(key)
    return "retry"


def _heart(action, budget) -> str:
    """A like for a comment on our posts or a reply to one of our Replies (the page proves its parent is ours)."""
    if budget["likes"] <= 0:
        return "budget"
    budget["likes"] -= 1
    with work_priority.scope(PRIORITY):
        outcome = twitter_client.heart_follow_up(action["url"])
    budget["liked"] += bool(outcome)
    return "done" if outcome or outcome.value in ("already_liked", "refused", "blocked", "dry_run") else _failed(action)


def _comment(action, budget) -> str:
    from ..guards import replied_store, reply_admission
    from ..guards.reply_admission import Refusal
    from . import commenter_thanks
    url = action["url"]
    want_like = action["like"] and not twitter_client.already_liked(url)
    if url in replied_store.load_replied() or not action["reply"]:
        return _heart(action, budget) if want_like else "done"
    if budget["replies"] <= 0:
        return "budget"
    verdict = reply_admission.judge_comment(url)
    if verdict.refusal is Refusal.ALREADY_REPLIED:
        return _heart(action, budget) if want_like else "done"
    capped = verdict.refusal in (Refusal.DEBATE_TURN_CAP, Refusal.DAILY_CAP)
    if not verdict and not capped:
        log.info("[COACH] Comment not answered (%s): %s", verdict.reason, url)
        return "done" if verdict.refusal.definitive else _failed(action)
    with work_priority.scope(PRIORITY):
        page = twitter_client.read_comment(url)
    if page.get("follow_up"):
        # Operator, 2026-12-05: "if the guy decide to reply on our reply we just like it and we dont re reply".
        return _heart(action, budget)
    if page.get("already_replied"):
        return _heart(action, budget) if want_like else "done"
    if not page or not page.get("text", "").strip():
        return _failed(action)
    if capped:
        return _heart(action, budget) if want_like else "done"
    budget["replies"] -= 1
    with work_priority.scope(PRIORITY), reply_pipeline.reply_slot("COACH", url):
        outcome = twitter_client.thank_commenter(url, action["reply"], expected_text=page["text"],
                                                 recent=tuple(commenter_thanks.recent()), coach=True)
    if outcome:
        budget["sent"] += 1
        return "done"
    return "done" if outcome.value in ("unconfirmed", "dry_run") else _failed(action)


def _post(action, budget) -> str:
    from ..guards import replied_store
    url = action["url"]
    want_like = action["like"] and not twitter_client.already_liked(url)
    age = x_urls.age(url)
    fresh = age is not None and timedelta(0) <= age <= timedelta(hours=MAX_PICK_AGE_HOURS)
    if action["reply"] and fresh and url not in replied_store.load_replied():
        if budget["replies"] <= 0:
            return "budget"
        coach_picks.pick(url)
        with work_priority.scope(PRIORITY):
            page = twitter_client.read_reply_source(url)
        if not page or not page.get("text"):
            log.info("[COACH] Picked post unreadable: %s", url)
            return _failed(action)
        budget["replies"] -= 1
        cycle = reply_pipeline.Cycle()
        candidate = reply_pipeline.Candidate(url, page["text"], f"COACH/{x_urls.author(url)}", coach=action["reply"],
                                             likes=page.get("likes"), views=page.get("views"))
        shipped = reply_pipeline.run(JOB, [candidate], cycle, max_generations=1)
        budget["sent"] += shipped
        if not shipped and cycle.refusals:
            log.info("[COACH] Post not answered %s: %s", url, dict(cycle.refusals))
        return "done"
    if not want_like or age is None or not timedelta(0) <= age <= timedelta(hours=24):
        return "done"
    if budget["likes"] <= 0:
        return "budget"
    budget["likes"] -= 1
    courtesy.allow(url, ("like",))
    with work_priority.scope(PRIORITY):
        outcome = twitter_client.like_courtesy_post(url)
    budget["liked"] += bool(outcome)
    return "done" if outcome or outcome.value in ("already_liked", "refused", "blocked", "dry_run") else _failed(action)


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
        result = (_comment if action["kind"] == "comment" else _post)(action, budget)
        if result == "done":
            _finished.add(key)
        elif result == "budget":
            left += 1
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
    return _work()
