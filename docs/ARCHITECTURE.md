# Architecture

Current operator status (November 21): **paused at 21:35:55 Toronto; bot stopped**.
Keep the bot stopped until a new explicit start/restart request. This supersedes
the earlier resume status below; configuration and publication history are preserved.

Current strategy: **earlier broad discovery restored**, with a **1,400/day**
advisory target and ceiling. Direct searches run every two minutes with the
sixteen-query author/creator/Top/Latest mix; both Home feeds share an eight-minute
cycle, up to 160 posts/twenty scrolls and eighty drafting attempts per feed.
The recent one-reply-per-turn and first-hour-only restrictions are disabled.
Source age returns to at most twenty-four hours; general Latest keeps one hour.
Grok and the new short replies, understandable humor and concrete questions remain.
The worker restarted November 21 at 08:41:57 Toronto after 3,994 passing tests. Confirmed parent likes and the shorter Reply limits are loaded.
Live verification: parent like at 08:50:37, then a confirmed [Grok Reply](https://x.com/thesimaximalist/status/2124138453269164129) at 08:50:48.

The Reply provider is the authenticated Grok CLI (`grok-4.7`, low
reasoning), through `llm_client`'s existing adapter registry. Each call uses a
fresh temporary directory and one tool-free turn. Text and JSON are accepted only
from matching completed assistant/result records; partial/error/tool output refuses.
A separate child environment disables web, skills, memory, workflows and subagents.
The prompt uses full-source intent, plain reactions and optional concrete questions.
No scheduler job or publication path was added. The worker resumed at 08:41:57 Toronto after validation.

Current automatic 1,400/day strategy: manual ordinary/discovery flags are off.
Broad direct/search and feed workers use the shared exact-source Reply pipeline,
1,400/day ceiling including uncertainty, eight-second minimum plus 0–4 jitter.
Manual inbox records remain reserved and never become an automatic outbox.

| Current job | Schedule | Work |
|---|---|---|
| `direct_reply_job` | 2 minutes | Sixteen rotating priority/creator/Top/Latest searches and up to eighty Replies |
| `feed_sweep_job` | 8 minutes | Both Home feeds, up to 160 posts/twenty scrolls and eighty generation attempts each |
| `opt_out_mentions_job` | 10 minutes | Persist no-contact requests independently of reply capacity |
| `priority_watch_job` | 5 seconds | Discover eligible watched originals |
| `curated_repost_job` | 2 seconds | Topic-filtered watched Reply selection and minimal draft |
| `priority_actions_job` | 2 seconds | Verified new watched likes/reposts across topics |
| `priority_reply_job` | 2 seconds | Prepared watched Replies with deadline and receipt checks |

The four-session manual drafting job is not scheduled. Historical mode descriptions
below apply only where compatible with this current configuration.

Temporary workload: **200/day target for November 20–23**, returning automatically
to the 70/day plan (60–80 range) on November 24. Ordinary replies are review drafts;
up to 197 drafts reserve three slots for automatic watched Replies. Four sessions
allow up to 50 attempts each during the boost, then 20. Quality may yield fewer.

Tonight's exception skips November 21, 00:00–04:30 Toronto. Normal midnight sleep
resumes **November 22 at 00:00**. The date is fixed and stop requests still apply.
The following base strategy resumes after the temporary workload window.

Current mixed strategy: `REPLY_MANUAL_ORDINARY=1` disables ordinary automatic
Reply jobs and refuses alternate ordinary submissions at shared admission.
`REPLY_MANUAL_DISCOVERY=1` runs read-only discovery/drafting in a dedicated executor.
The watched path shares a single exact-source review and prepared 1–2 word draft,
with a strict 60 second source deadline and no late resend. It uses Account-owned
topics (AI/SI/Grok plus SpaceX/Starlink) and exclusions, separately from ordinary
creative/gaming/film discovery. All previous claims and receipt checks remain.

| Current job | Schedule | Work |
|---|---|---|
| `reply_draft_job` |05:00/10:00/15:00/20:00 Toronto | Up to 20 attempts/drafts per session,80/day; manual posting only |
| `opt_out_mentions_job` |10 minutes | Read and persist no-contact requests |
| `priority_watch_job` |5 seconds | Exact watched notification/Latest discovery; no old backlog |
| `curated_repost_job` |2 seconds | One fresh exact source; shared selection and minimal draft in one model call |
| `priority_actions_job` |2 seconds | Like and selectively repost only the approved source |
| `priority_reply_job` |2 seconds | Prepared minimal Reply, final source/deadline/receipt checks |

The ordinary live direct/feed jobs are omitted. Review queue sessions, complete
manual thread snapshots and optional self-reported metrics extend the existing
version-one manual queue compatibly; they never become an automatic outbox.
A configured full-manual mode can retain only draft discovery, with every X write
blocked. The historical descriptions below apply only when those modes are off.

2026-11-20, restored broad discovery with short Replies — The Operator replaces the
silent curated worker with the earlier rotating major-author, artist, Top/Latest
and combined Home/Following discovery. `REPLY_BROAD_DISCOVERY=1` retains curated
write restrictions and the exact-source/own-receipt transport. The advisory target
is 250–300; the hard ceiling is 300 Replies per Toronto day including uncertain
submissions. Never generate filler to reach it. At least five observed exact-parent
likes are required before generation and again at submission; zero, lower and
unreadable counts refuse. Prefer configured larger accounts without a mandatory
5,000-follower profile lookup. One Reply per ordinary author/day and permanent
one-Reply-per-original history remain. Three-minute minimum plus 0–60 seconds jitter;
normal 04:30–00:00 Toronto hours remain.

Artist discovery includes slopcore and the existing creator pool, with up to 24-hour
creator originals. Replies are usually a few affectionate words or an occasional
single heart, at most 12 words/90 characters. Technical Replies make one sharp
point in one sentence, at most 24 words/140 characters. Simple appreciation does
not require an eight-point video review, but no unseen visual/audio details or
fabricated human experience are allowed. A source-bound closed set of brief artist
reactions may pass the minimum-length/language gate; technical posts cannot borrow
that exception. Hearts require five intervening Replies without hearts; existing
confirmed and uncertain-text repetition checks remain. No forced rotation.

The live silence exposed truncated search cards: every restricted pipeline reads
the full exact original before drafting and rechecks its niche, opt-outs, history,
likes and freshness. Prepared text cannot silently switch evidence. X also truncates
the parent in its Reply composer. Only that verified parent's Show more control
may be expanded, followed by a full exact source/recipient check; a matching prefix
alone never authorizes sending. Missing or changed sources still refuse.

Scoped watched-author likes, at most three selective AI reposts/day and three AI
Replies/day inside the total retain their existing six-hour spacing and claims.
Other writes remain off. A separate ten-minute mentions read honors objections even
when Reply capacity is exhausted. Keep runtime state and publication memory intact.
Implementation and validation prepare the next manual restart; do not start the bot.


Earlier November 20 inspected-video mode (inactive when broad discovery is enabled)
retains the restricted Reply publisher and replaces question-only selection. `help_requests.run_help_cycle` delegates to `curated.run_cycle`.
The bounded disposable source pool prefers strong artist videos and mixes in technical
posts using recent submitted lanes. Exact profile reads in `x/profile_evidence.py`
bind follower counters to the author; `guards/reply_selection.py` caches them for six
hours and binds thirty-minute source/media approvals to the final write.

`video/artist_review.py` reuses the existing native-video temporal sampler and shared
read/model budgets. Six to sixteen actual frames, source text, profile context and
three distributed observations support a quality/style verdict. No audio is inferred.
The shared generation pipeline receives these observations and short-Reply rules.
Final admission enforces length, word/sentence limits, heart spacing, current audience
proof, exact source and native video identity, parent likes and permanent histories.
X's `/compose/post` transition still requires one matching parent copy/editor and an
unchanged standalone source behind it. An exact recent own-status receipt is required;
unknown submissions stay claimed and count toward the 100/day ceiling and pacing.

| Current broad-discovery job | Schedule | Work |
|---|---|---|
| `direct_reply_job` | 2 minutes | Rotating major-author, creator, Top and Latest searches; incremental drafting after full-source reads |
| `feed_sweep_job` | 8 minutes | For You and Following discoveries, source buffers and short Replies through shared admission |
| `opt_out_mentions_job` | 10 minutes | Read mentions for no-contact requests, including after the daily Reply cap |
| `priority_reply_job` | 30 seconds | Eligible watched AI originals only, at most three/day inside the total |
| `priority_watch_job` | 20 seconds | Existing exact watched-author notification/Latest discovery, permanent first-enable boundary |
| `priority_actions_job` | 2 seconds | Independently verify and like eligible watched originals; no blanket reposts |
| `curated_repost_job` | 30 minutes | Compare at most four exact sources; source-bound AI/value review; at most three reposts/day, six hours apart |

The Account currently watches only Elon. Other likes, follows, original/profile video
publishing, news, quotes and self-reposts remain disabled by shared write guards. The
startup/video supervisors stay off even though scoped watch jobs are present. The
optional `--reply-only` invocation omits watched actions. `REPLY_REVIEW_ONLY` still
blocks all writes/jobs. Opt-outs/manual inbox decisions remain in `review_store`.

The existing `reply_submissions.json` adds optional `lane`, `heart` and submitted `text` metadata for
new curated attempts; legacy entries remain valid and unchanged. Repost claims remain
in `reposted_tweets.json`. No publication-memory migration or reset is required.

Legacy scheduler descriptions below apply only when the curated/restricted mode is off.

Historical Account overlay (2026-11-13): news jobs are disabled by both news flags;
ordinary editorial/repost publishing remains excluded by video ownership. The
existing video workers and shared Safari publisher admit only ultra-qualified
finds, with no automatic startup request or minimum post target. Reply jobs keep
their current search budgets, executor structure and pacing. Final Reply admission
checks the configured confirmed-text memory for exact repeats and long near-copies;
historical dossiers cannot override the Voice. `reply_excluded_handles` refuses
exact URL authors at parent admission and final send. The live Account excludes
Elon Replies while keeping his independent likes/reposts. Only when at least one
watched handle permits Replies does the scheduler add `priority_reply_job`.


How the running bot is built, as of the 2026-09-20 policy (PR #97). The rules
it enforces are in [EDITORIAL_POLICY.md](EDITORIAL_POLICY.md); how to run and
debug it is in [OPERATIONS.md](OPERATIONS.md). `main.py` is the source of truth
for what runs: where this page and the code disagree, trust the code.

The pre-September system (~30 bots, quotes, reposts, self-modifying agents) is
described in [HISTORY.md](HISTORY.md) and in this file's git history before
commit `e7b4d47`.

## Process

November 7 news addition: `NEWS_ENABLED` registers `news_job` in a dedicated
single-thread executor on the existing scheduler, fifteen seconds after boot,
then hourly. The scheduler stays running overnight; interaction jobs retain
their `awake_job` wrappers, while news public reads can continue. Its Safari
chokepoint enforces active hours and startup holds. News replaces legacy
editorial slots, coexists with videos and uses a separate SQLite journal.
`main.py --news` and `bin/news.py` expose the same worker. Ordinary starts create
no second scheduler. Standalone `serve` is an alternative without the main bot.

One Python process drives Safari through AppleScript and injected JavaScript.
There is no X API client.

`main.py` builds an APScheduler `BackgroundScheduler` with two thread pools:
`editorial` (one thread, originals only) and `default` (twelve threads, every
other job). Reply scans cannot starve the editorial job of a thread, but all
browser work shares `_safari_lock`, so a post can still wait behind a reply.
Every job is an `IntervalTrigger` registered through the local `add()` helper,
which wraps it in `active_hours.awake_job`. There are no cron triggers and
no warmup phase. The Startup post is not a job: `main()` opens its window and
`editorial_job` publishes it.

At start, `main()`:

1. takes `bot.lock` with `fcntl.flock` and exits if another instance holds it;
2. installs SIGTERM/SIGINT handlers that call `active_hours.request_stop()`;
3. opens the legacy Startup post window when video is disabled, or records a
   durable video request when `startup_on_boot=true`; `--reply-only` does neither.
   The video request creates no Reply hold and keeps the daily startup cap;
4. starts the scheduler paused, then checks the waking window and scheduled breaks
   every 15 seconds, pausing or resuming at either boundary.

Flags: `--post-only` (editorial job only), `--reply-only` (conversation jobs
only), `--dry-run` (prints timezone, slots and job ids as JSON, then exits
before touching the browser or a model).

## Waking hours

The current Account sets `HOURLY_BREAK_MINUTES=0`, disabling daytime pauses.
For configurations that enable breaks, `break_window()` derives a shared
account/day/hour plan with no state file. With a value of 10, a pause starts between minutes 35 and
50 every three waking hours: 07, 10, 13, 16, 19 and 22 Toronto time. This is
six pauses per day, with the first after three waking hours. `break_until()`
reports an active pause. `may_act()` and `require_active()` gate it everywhere;
`ScheduledBreak` is an `OutsideActiveHours` subclass and never a health failure.
`seconds_until_pause()` bounds model requests at the next break or midnight.

`src/guards/active_hours.py` owns the clock: from 04:30 until the next midnight, DST
handled by `zoneinfo`. The bounds are the `WAKE` and `BEDTIME` constants;
`window_label()` renders them for messages. `require_active()` raises `OutsideActiveHours` outside
that window or once a stop was requested; `awake_job()` turns a job into a
no-op in the same cases (`may_act()`), and a job already running halts at its
next `require_active()`. `is_active()` reads the clock only: the scheduler's
pause/resume loop must not treat a stop as a wake-up boundary.

Video eligibility and startup eligible-time accounting use the same `WAKE` and
`bedtime()` boundaries. Separate discovery/media workers can continue overnight;
Safari interactions and video publication wait until 04:30.

Pausing the scheduler is not enough, because a job queued at 23:59 would still
run. The check is repeated at each point where work leaves the process:

- `safari._AwakeSafariLock`, before and after acquiring the Safari lock;
- `safari._run_applescript` and `safari._run_js`, through which every page
  JavaScript runs. A caller that falls back on an unparsable answer still
  lets `OutsideActiveHours` through, and `health.record_failure` does not
  count it toward a Safari restart;
- `safari_hygiene.restart_safari`, so its direct `osascript` quit and the
  relaunch never run outside waking hours;
- `llm_client.run_llm`, `_run_cmd` and `_run_ollama_http`; `llm_client._timeout`
  also caps every model call's timeout at the time left before 00:00;
- `action_guard.can_post`, which also refuses once a stop was requested, and
  `editorial_bot` before fetching a source and again before publishing.

A request already sent to X or to a model can finish after 00:00; it cannot
authorize a new action.

## Jobs

`build_scheduler()` registers 17 jobs, plus `reply_job` when
`ENABLE_REPLY_SEARCH=1`. The reply jobs register their `run_*` under
`health.wrap_job`, which counts them toward Safari health under their label
(`babysitter` for `babysit_job`, the job name without `_job` for the
others); `editorial_job` and `reach_report_job` register theirs under
`health.wrap_job(..., safari_health=False)`. The account jobs and
`session_refresh_job` still expose a `safe_run_*` that catches its own
exceptions and reports to `health` (see [Adding a job](#adding-a-job)). The
editorial stays out of the Safari failure counter because its failures are
model timeouts, not Safari outages: the scraper already swallows most Safari
errors, and the blank-page counter is the real Safari guard. Counted there, a
slow model would restart a healthy Safari. A missed reach measurement says
nothing about Safari either. The wrapper logs a job's error at ERROR with the
traceback, as `[<label>] Cycle failed.`; it names a `StateUnreadable` (with
the repair in [OPERATIONS.md](OPERATIONS.md#recovery)) at ERROR, and a stop
for the Overnight at INFO.

The reply jobs live in `src/replies/`; `engage_job`,
`followback_job`, `follow_engagers_job`, `like_job`, `pin_job` and
`follower_tracker_job` in `src/account/`; `editorial_job` and
`reach_report_job` in `src/editorial/`; `session_refresh_job` in
`src/x/safari_hygiene.py`.

| Job | Every | What the cycle does today |
|---|---|---|
| `news_job` (`NEWS_ENABLED=1`) | 1 hour | Fetch, verify, persist event dedup, rank and independently review one main pick and optional backup. Main picks may publish through Safari with `NEWS_AUTO_PUBLISH`; backups remain drafts. No email. |
| `news_delivery_job` (`NEWS_ENABLED=1`) | 1 minute; first turn after one second with `--startup-publications` | Retry the same durable approved outbox through the news executor and run lock, before startup research. No model/search call, new draft or second Safari owner. An actual confirmed receipt fulfills the durable startup-news intent. |
| `editorial_job` | 10 min | Publishes the due original, if any. See [Editorial pipeline](#editorial-pipeline). |
| `video_health_job` (only `VIDEO_ENABLED=1`, replaces `editorial_job`; also beside restricted Replies with `VIDEO_WITH_REPLIES=1`; its source turn reads Instagram grids and search for leads) | 2 s | Dedicated video executor owns five Toronto slots (07:00, 09:00, 12:00, 17:00, 21:00) and existing startup requests. Shares Safari with Replies/news. Separate discovery/media processes use the existing SQLite queue. Five-minute reserve maintenance refreshes expiring X checks and brings bounded source polls forward; it creates no second publisher. |
| `direct_reply_job` | 2 min | Interleaves optional first-hour Latest searches and Top searches within the same scrape budget. Scans the `VIP_SCAN_HANDLES` accounts, then a rotating slice of `DIRECT_REPLY_QUERIES_PER_CYCLE` search queries, and replies up to `DIRECT_REPLY_MAX_PER_CYCLE` times. Generation of reply N+1 overlaps the posting of reply N; reply N+1 then waits out the reply spacing before `reply_to_tweet`. |
| `feed_sweep_job` | 8 min | Collects both For You and Following, up to 160 posts/20 scrolls each, then drafts from both buffers with three likes preferred and existing generation budgets. |
| `priority_watch_job` | 20 sec locally and by default | Checks watched notification links and verifies up to two new exact originals, then Latest discovery; first viewport normally, bounded catch-up on startup/every fifteen minutes. |
| `priority_actions_job` | 2 sec, configurable slower | Dedicated `watch_actions` executor; bounded like/repost attempts on discovered watched originals, newest first. Reply exclusions do not suppress notification discovery. Spacing waits are rechecked on the next tick without failure backoff. |
| `meme_repost_job` | 5 min, opt-in | Visually reviews one discovered AI video, preferring recent confirmed Reply parents; live maximum twenty/day, thirty minutes apart. |
| `priority_quote_job` | 30 min, opt-in | Dedicated quote executor compares a bounded shortlist and independently reviews a maximum of two native quotes/day. |
| `self_repost_discovery_job` | 10 min, opt-in | Bounded own Latest/Top search finds new originals and older high-view posts. |
| `self_repost_job` | 2 sec, opt-in | Due one-hour reposts and half-hour high-view refreshes, exact own-page verification and durable toggle reconciliation. |
| `priority_reply_job` | 2 sec, only with a permitted watched Reply author | Dedicated `watch_reply` executor; absent for the live Account because its sole watched author is Reply-excluded. |
| `early_bird_job` | 5 min | Replies to fresh posts from the Account's always-reply accounts (`vip_reply`, then the lists after it in `[network]`) and the tracked-account list. |
| `mega_watch_job` | 2 min | Replies to posts under four minutes old from the top tracked handles. |
| `manual_replies_job` | 10 min, first at start | Reads our profile's Replies tab; the post above each of our Replies joins the Replied store, so a post answered by hand is never answered by the bot. |
| `commenter_thanks_job` | 1 min (a full pass every 3; every minute for 30 minutes after a video or studio post) | With `thank_commenters`: one short Reply under each comment that sits directly under one of our posts; a reply to one of our Replies is liked once, never answered (`THANKS_HEART_FOLLOW_UPS`). |
| `video_share_job` | 2 min | With `VIDEO_SHARE_ENABLED` (off for this Account since 2026-12-04): finds, reviews and posts viral AI videos from X with a short take, inside `VIDEO_SHARE_WINDOWS`. |
| `studio_job` | 1 min (own worker) | With `CREATIVE_ENABLED`: a Grok Imagine response to a new watched original first, else the earliest open slot of `creative.toml` (Grok Imagine banger, daily dance or AI news take), else one of the coach's ideas; one studio post at most per run. With `CREATIVE_60FPS` a clip starts in Grok's Agent mode and waits in `creative_renders.json`; each run first posts a ready 60 fps clip or looks at one still rendering. |
| `faceswap_job` | 2 min (own worker) | With `FACESWAP_ENABLED`: read a rendering redothat.ai remake, or download, review and caption a Done one, or post a reviewed one when the studio spacing allows, or start one viral clip with the next cast member. |
| `banger_job` | 1 min (own worker) | With `BANGER_FACTORY_ENABLED`: one turn downloads today's ChatGPT ZIP, imports it, checks one file, or posts one due video. Shares the reply bot's Safari lock. `bin/banger.sh` pauses it without stopping Replies. |
| `lab_report_job` | 30 min (`FACESWAP_REPORT_MINUTES`) | With `TELEGRAM_FACESWAP_TOKEN`: every post of the day read on our profile: totals, redothat.ai's share, the best three with their source and every post, to the lab group. |
| `lab_chat_job` | 1 min | With `TELEGRAM_FACESWAP_TOKEN`: read the face-swap lab's Telegram group (links become the next remakes, "status" gets a summary, notes are kept). |
| `growth_job` | 10 min (`GROWTH_MINUTES`) | With `GROWTH_FOLLOW_ENABLED`: one account per turn: a verified account that liked or reposted our posts, or a relevant big AI account; follow, like and answer its pinned post, like one other post. |
| `quotes_job` | 5 min | With `QUOTE_THANKS_ENABLED`: the quotes of our posts of the last 36 hours, most viewed first; each quote liked and answered once. |
| `post_cleanup_job` | 10 min | With `POST_CLEANUP_ENABLED`: a new studio or face-swap post under `POST_CLEANUP_MIN_VIEWS` views at `POST_CLEANUP_HOURS` is deleted, otherwise kept. |
| `coach_job` | 1 min (reads every `COACH_READ_MINUTES`) | With `COACH_CHAT_URL`: reads the Grok coach's newest report, answers its fresh picks with its lines through the Reply pipeline, passes its ideas to the studio. |
| `replyback_job` | Disabled for the live Account | Replies under our latest post to people who answered it (debate turns, cap shared with `debate_job`), then visits and likes up to 5 of their profiles. It never follows: `follow_engagers_job` owns engager follows. |
| `babysit_job` | Disabled for the live Account | Runs an extra replyback cycle while our latest post is under an hour old. |
| `debate_job` | Disabled for the live Account | Answers fresh mentions, at most 4 debate turns per author per Toronto day, counted by `reply_to_tweet` and shared with `replyback_job` and `babysit_job`. |
| `notify_job` | 20 min | Likes replies under our latest post. It no longer self-retweets. |
| `engage_job` | 8 min | Tries to follow the Seed accounts among a handful of pool accounts, and likes the posts of each when profile visits are allowed. The pool comes from the feeds; its followers and Engagers are left to `followback_job` and `follow_engagers_job`. |
| `followback_job` | 20 min | Scrapes the account link of each user cell in the primary column of our followers page, nothing when the tab shows another page, records the real-looking handles in `followers_seen.json`, and follows back the ones missing from the followed accounts; a too-soon or cap-reached refusal ends the cycle. |
| `follow_engagers_job` | 50 min | Follows Engagers through a Follow run: the authors of the ledger's debate turns, then the frozen `replied_back.json` (until about 2026-12-22), less the followed accounts. A too-soon or cap-reached refusal ends the cycle and keeps the Engager for later; a pick that raised keeps it too, counts in the per-cycle bound and fails the cycle for the health watchdog; any other outcome marks it tried. |
| `like_job` | 4 min | Likes posts from one of the Account's `searches.likes`. |
| `pin_job` | 60 min | Once a day, pins our best recent post if it beats the current pin. |
| `session_refresh_job` | 120 min | Quits and relaunches Safari to clear a stale x.com session. |
| `tab_trim_job` | 5 min | `safari_hygiene.run_tab_care`: restarts a Safari that has drawn no X page for 20 minutes (`page_loads.dead`, 2026-12-16), looks for X's login or account-check page (`account_hold.look`), else closes up to eight leftover X tabs in the front window. The front tab, the hidden reader, a read in flight, one home tab, and every non-X tab (coach, ChatGPT, Telegram) stay. |
| `follower_tracker_job` | 30 min | Records the follower count in `follower_history.json`. |
| `reply_report_job` | 20 min | Present unless post-only. At most 12 read-only own-status observations from a deterministic one-in-five Reply sample, then a volume/coverage/cohort report; no model call or social write. |
| `reach_report_job` | 60 min | Writes `editorial_reach.json` and `.md`. See [Reach report](#reach-report). |

Two settings decide how much of the table does anything:

- `PROFILE_VISIT_ALLOWLIST` (the Account's `network.profile_visits` unless
  `.env` sets it: `TheBTCTherapist,Graphseo` for @TheAIShrink). Profile
  scrapes and profile likes return nothing for other handles, so
  `early_bird_job`, `mega_watch_job`, the like step of `engage_job` and the
  replyback profile likes only act on allowlisted accounts.
- The follow policy in `follow_policy.judge`. With the code defaults, the
  whitelist and the following ceiling refuse most follows; the live `.env`
  decides what actually passes. A following count that cannot be read
  (`following_count.json`, else `followed_accounts.json`) or a missing or
  unreadable whitelist (the Account's `whitelist.json`, or
  `whitelist_discovered.json`) refuses every follow and stops `bin/mass_unfollow.py`.
  With `FOLLOW_ENFORCE_RATIO` on, an unknown follower count
  (`follower_history.json` empty or unreadable) refuses every follow.

## Editorial pipeline

`src/editorial/editorial_bot.py` runs one slot at a time under a non-blocking
lock. The Slots, feeds, Evergreen topics, trusted hosts and relevance filter
are the Account's: `accounts/<BOT_ACCOUNT>/account.toml`, loaded and checked
at start by `src/core/account.py` and read at each call. The reply, like and
follow jobs read the same way the Account's `[network]` handle lists,
`[niche]` patterns and `[searches]` queries.

The day's editorial state belongs to the Slot journal,
`src/editorial/slot_journal.py`: the day change, Attempts and feedback,
the Pending slot reserved, confirmed or released, the closed Slots, the used
source URLs, the recent texts, the day's submissions and the latest one.
`FileJournal` keeps `editorial_state.json` (guarded, same format as
before); `MemoryJournal` holds it in memory for tests. Each pass reads the
file once, keeps the state in memory and saves it whole at each change; a
new Toronto day is saved with the pass's first change.

1. **Slot.** The `slots` of `account.toml` list 05:00, 07:15, 09:30, 10:00,
   11:45, 13:00, 14:00, 15:00, 16:15, 18:30 and an optional 20:45, the
   exceptional one; those with `trend = true` are 10:00, 13:00 and 15:00. A slot is due for 45 minutes, never past `BEDTIME`, only if
   the Slot journal has not closed it today and its attempts are not spent.
   A missed slot is not caught up. The Startup post, keyed `startup@HH:MM:SS`
   by the process start time, is a trend slot due for 45 minutes after
   `open_startup_window()`, which opens nothing outside waking hours. Each
   pass tries the Startup post first, then every open grid Slot in order
   (09:30 and 10:00 overlap), and moves on while a slot yields no draft; the
   first draft ends the pass, so a pass submits once at most. Before any of
   it, the pass stops when `can_post` refuses or when the pending
   submissions forbid another (see Publish).
2. **Attempts.** Three per slot per day, restarts included. An attempt is a
   draft submitted to review: the counter is saved once a draft exists and
   before review. A pass with no source, a draft model error or an explicit
   skip spends none; the 45-minute window bounds those passes.
3. **Trend.** For a trend slot, `collect_trending_posts`
   (`src/editorial/trending.py`) runs the Account's `[searches] trending`
   queries in the Top tab
   (`TREND_SEARCH_TWEETS` posts each, `text_limit=TREND_TEXT_LIMIT`),
   keeps posts under 24 hours old by status ID, drops own posts
   (`scraper.is_own_post`), Blocked accounts, nested replies, off-topic and
   crypto posts, strips handles, mentions and links, with or without a
   scheme (`t.co/x`, `site.com/page`), and keeps the five with the most
   likes per minute. A
   usable result is cached for the slot's retries; fewer than three posts
   skips the pass without spending an attempt. Trend slots get news sources
   only, never evergreen documentation.
4. **Sources.** Ten trusted feeds (OpenAI, Google AI, DeepMind, Hugging Face,
   NVIDIA, Microsoft Research, Mistral AI, Replicate, The Decoder and arXiv
   cs.AI) supply AI news/articles under 48 hours old; the eight newest are
   tried before evergreen. Twelve Hugging Face documentation pages rotate daily
   as backup teaching topics. URLs used in the last seven days are skipped.
   Each page is fetched over HTTPS from a host of the Account's
   `trusted_hosts`, 12-second timeout, 1 MB read. A news title must match the
   Account's `relevance.topic`.
5. **Draft.** The model sees the Voice (the Account's `voice_en.md`), the hard rules, the slot
   brief, the last rejection reason for this slot, recent posts, numbered
   evidence sentences from each source and, for a trend slot, the trending
   posts as untrusted data that choose the topic. Recent posts include the
   text of every pending submission, which may be live; the review sees the
   same list. It returns JSON matching
   `editorial_schemas.draft_schema()`, or an explicit skip.
6. **Review.** Deterministic checks first: 80–250 characters, trusted source,
   angle and takeaway present, no bait phrasing, URL, hashtag or brackets,
   1–3 evidence ids that resolve to sentences found in the source text, then
   `content_guard.validate` and `is_duplicate`. The 20:45 slot needs news under
   twelve hours old or a useful AI teaching source. A second model call
   (`review_schema()`) must approve all six criteria, plus `exceptional` at
   20:45 and `trending` for a trend slot, which also needs a news source and
   no `@`.

   Four of these limits live once, in `editorial_schemas`: the 250-character
   ceiling (`TEXT_MAX_CHARS`), the 40 numbered evidence sentences per source
   (`EVIDENCE_PASSAGES`), the 3 evidence ids (`EVIDENCE_IDS_MAX`) and the
   review's boolean fields (`APPROVAL_FLAGS`, `EXCEPTIONAL_FLAG`,
   `TREND_FLAG`). The schemas, the draft and review prompts and the
   deterministic checks read them at call time. The 80-character floor and
   the evidence sentence filter (35–700 characters, at least five words)
   stay in `editorial_bot`, the only module that reads them.
7. **Audit.** An attempt that reaches review appends a line to
   `editorial_review.jsonl`; a rejection stores its reason as feedback for the
   next attempt. Nothing is written when `can_post` or the pending check
   refuses (spacing or ceiling), when the three attempts are spent, or when
   the pass yields no draft.
8. **Publish.** Waking hours and the slot's window are checked again, then
   the pending check: an `UNCONFIRMED` submission writes no ledger row, so
   `can_post` cannot see it. Today's pending submissions (in `slots` or in
   `pending_sources`), plus the published count (the ledger's, or today's
   `published` slots when the operator marked more after a check), must stay
   under the ceiling, and the newest pending or published timestamp must be
   `MIN_SECONDS_BETWEEN_POSTS` plus `POST_JITTER_SECONDS` old. A pending
   submission counts until the operator clears it. The Slot journal
   reserves the slot: marked `pending` and saved with its source URL, text
   and time in `pending_sources`. Then `post_tweet(text)` sends
   the draft plus the source URL. `SHIPPED` confirms it `published`. `REFUSED`,
   `FAILED` and `DRY_RUN` sent nothing and release the slot. `UNCONFIRMED` (the
   submit keystroke failed, so the post may be live), any other result and an
   exception leave it `pending`, which is never retried automatically. With
   `DRY_RUN` set, the text is logged and nothing is marked.

`post_tweet` strips no URL and does not casualize, so the source link and
the reviewed wording reach X. `_scrub_metadata_leaks` still runs first: it
removes leaked model output (tool-call markup, bracketed metadata tags,
series headers, echoed prompt lines) and hashtags, a trailing run whole and
the `#` of an inline one. `post_tweet` then checks `can_post(POST)` again
under the Safari lock.

Models: every caller names a Call surface, and `llm_client.SURFACES`
declares, in that one place, the model setting, the provider setting and
the CLI options each surface runs; `llm_client.resolve` reads the settings
and the caller hands them to `run_llm`. No module under `src/replies/` or
`src/editorial/` reads a model or provider setting.

| Surface | Callers | Model setting | Provider | CLI options |
|---|---|---|---|---|
| `REPLY` | search, feed sweep, early bird, mega watch | `REPLY_MODEL` | `REPLY_LLM_PROVIDER` | `cwd=/tmp` |
| `PRIORITY_REPLY` | the same, for a `vip_reply` author | `PRIORITY_REPLY_MODEL` | `REPLY_LLM_PROVIDER` | `cwd=/tmp` |
| `REPLY_SEARCH` | reply search (disabled) | `REPLY_MODEL` | `REPLY_LLM_PROVIDER` | WebSearch tool, `cwd=/tmp` |
| `RELATION_REPLY` | a Relation with a provider | `PRIORITY_REPLY_MODEL` | `AI_CLI`, or the Relation's CLI when installed | no JSON envelope, 60 s |
| `REPLY_ON_AI_CLI` | debate, replyback | `REPLY_MODEL` | `AI_CLI` | defaults |
| `PRIORITY_REPLY_ON_AI_CLI` | VIP scan, a Relation's or the default prompt | `PRIORITY_REPLY_MODEL` | `AI_CLI` | defaults |
| `ORIGINAL` | Draft, review | `NEWS_MODEL` | `PROFILE_LLM_PROVIDER` | defaults |

A blank provider setting leaves `AI_CLI`. The two `*_ON_AI_CLI` surfaces
are provisional: whether debate, replyback and the VIP scan follow
`REPLY_LLM_PROVIDER` is the Operator's decision (#248).
`tests/test_call_surfaces.py` pins each job's model setting, provider and
CLI options.

Drafts and reviews go through `run_llm` on the `ORIGINAL` surface with a
`CallProfile`, `editorial_schemas.draft_profile()` or `review_profile()`. The profile, not
the label, sets what the call gets on Ollama, whether Ollama answers first
or as a fallback: `EDITORIAL_OLLAMA_MODEL` (default `gemma4:31b`), the
Draft or review schema as `format`, temperature 0.65 or 0.2, and a
timeout of at least `EDITORIAL_LLM_TIMEOUT_SECONDS` (300) capped by
bedtime. A call without a profile, every Reply, gets
`llm_client.TEXT_PROFILE`: `OLLAMA_MODEL`, no schema, temperature 1.0.
A CLI runs the model setting of the call's surface. Each is an
`llm_client.ModelSetting`, read when the call runs for the primary CLI:
its value when set and not blank, else that CLI's default in
`settings.MODEL_DEFAULTS`. Ollama and OpenCode never read them, nor does a
known fallback: it runs `LLM_FALLBACK_MODEL`, else its own
`CODEX_FALLBACK_MODEL` or `GEMINI_FALLBACK_MODEL`. `run_llm` resolves the
model of each provider it calls once, for the call and its logs.
Ollama receives the caller's prompt behind the `/no_think` directive and
nothing else: the client adds no voice of its own. The reply search keeps those settings and only declares
JSON output. The label only names the call in logs.

Ollama over HTTP and the Codex, Gemini, Claude and OpenCode CLIs are
adapters in `llm_client.ADAPTERS`. Each returns its provider's raw output;
`run_llm` alone runs the fallback ladder and reads the answer. The ladder
starts with the primary (`force_provider`, else `AI_CLI`), then tries at
most one fallback, `LLM_FALLBACK_CLI`. Unset or empty, there is no fallback,
and `LLM_DISABLE_FALLBACK=1` turns a configured one off. A provider name no
adapter carries, primary or fallback, fails that rank without running
anything, and an unknown primary tries no fallback; `main.py` logs every
such setting at start (`llm_client.unknown_providers`). A CLI that is not
installed fails its rank by name, and no other CLI stands in. Every provider
can be the primary; `llm_client.FALLBACKS` lists those that can be the
fallback. `_fallback` ignores a fallback that is not one of them (Claude), a
CLI not installed, Ollama behind Ollama, or the primary itself without
`LLM_FALLBACK_MODEL`: the call then fails at the primary, and `main.py` logs
it at start (`llm_client.ignored_fallbacks`). A call
fails on an error, an empty answer, a limit or refusal message
(`_should_fallback`), or an answer that reads empty. A codex usage limit is
cached in `codex_lockout.json`: it sends the call to the fallback labelled
`(codex locked)`, and later codex calls go to Ollama alone until it expires,
`LLM_FALLBACK_CLI` set or not: Ollama is local, so no call leaves the machine.
With `LLM_DISABLE_FALLBACK=1`, a cached lockout instead returns
`LLMStatus.EXHAUSTED` without another model call. The live October 23 Reply
configuration uses this switch and Codex `gpt-6.1-sol`; the adapter passes
`CODEX_REASONING_EFFORT=xhigh` explicitly and accepts the Reply routes'
`/tmp` directory with `--skip-git-repo-check`, retaining the read-only sandbox.
When every provider tried failed on a usage limit (`_USAGE_LIMIT_PATTERNS`,
a codex lockout seen or cached counting as one), the call comes back
`LLMStatus.EXHAUSTED`. Only the CLI or the transport reports a limit: the
output of a call that exited non-zero, or the error a JSON envelope flags,
with the lines of the prompt dropped since `codex exec` echoes it
(`_cli_signal`). A model's answer that talks about rate limits is never
one, and the codex lockout reads the same signal. A limit at one rank only, or any other failure,
leaves it `FAILED`; an answer is `ANSWERED`. Every result names the provider
and model that answered, or failed last: the fallback's when it answered.
The Reply generator assigns stable casual length suggestions per parent;
serious technical questions can use two or three sentences within the existing
278-character Reply ceiling. As of November 2 it defers emoji choices and frequency to
the Account Voice, with no automatic emoji insertion or word-count trimming.
Direct Reply routes supply up to 1,200 source characters. The content guard
accepts specific short English Replies down to 8 characters, while generic
applause, emoji-only and unclear-language text remain refused.

Codex emits JSON events. Drafting explicitly disables built-in web search, shell
tools and apps; the search surface retains search. A timed-out process yields
no usable draft, while structured provider errors remain available to diagnostics.

`_timeout` computes every timeout: Ollama at least `LLM_TIMEOUT_SECONDS`
(180) and the profile's floor, a CLI primary at most 360s, a CLI after
Ollama at most 150s, a CLI after a CLI the requested timeout, all capped by
bedtime or the next break. A primary Codex call additionally has the
`CODEX_MIN_TIMEOUT_SECONDS` floor (default 300, 0 to disable), inside that
360-second ceiling. This does not alter other providers or fallback budgets.

`run_llm` reads the answer once, in the output mode the profile declares,
whatever the provider and the rank. It unwraps NDJSON events and CLI JSON
envelopes and strips tool-call markup. `Output.TEXT` empties anything
`contains_post_unsafe_leak` flags. `Output.JSON` returns the model's JSON
value, whole or taken out of a code fence or surrounding prose. The Reply
generator, the reply search and the editorial `_json_call` use the answer
as it comes: text, or JSON for `json.loads`. A failure has a non-zero code
and no text. The Reply generator reads `EXHAUSTED` as a rate limit; the
editorial `_json_call` reads any status but `ANSWERED` as no Draft or no
approval, so nothing is published and a missing Draft spends no Attempt.

## Write path and limits

2026-12-16: every write that goes through `confirmed_write.run` first waits on the shared action clock
(`src/guards/action_pace.py`: likes, hearts, Replies, reposts, quotes and follows, `ACTION_GAP_SECONDS` plus a random
`ACTION_GAP_JITTER_SECONDS` after the last action, read from the ledger after a restart). The wait is taken before the
Safari lock and taken again when another action went out meanwhile. `src/x/account_hold.py` refuses every X page and
every write while a Safari tab shows X's login or account-check page. X's reply box is a page of its own since that
day (/compose/post, /intent/post): the checks before a send take that page, what it no longer shows is the read made
on the post's page at the click, and the receipt is the link of X's "Your post was sent" toast (`reply_metrics.capture`).

The browser layer is three modules in `src/x/`. `safari.py` holds the
primitives: the Safari lock, `_run_applescript`, `_run_js` (page JavaScript
that returns its result), `_paste_text`, tab, scroll and keyboard moves.
Every page JavaScript in `src/` goes through `_run_js`, with the caller's
timeout, log prefix and, when asked, Safari brought to the front first; it
reads the script from a temp file as UTF-8, so the script carries no
AppleScript escaping. `open_url`, `close_front_tab` and `_scroll_page`
run under a bound (`OPEN_TIMEOUT_S` 20 s, `CLOSE_TIMEOUT_S` 10 s,
`SCROLL_TIMEOUT_S` 15 s), and so do the writes' Safari activate
(`ACTIVATE_TIMEOUT_S` 10 s) and keystrokes: `_paste_text`,
`_navigate_to_first_tweet`, the Reply's `r` and the submit
(`KEYSTROKE_TIMEOUT_S` 10 s). Past it the `osascript` child is killed and
the run fails, so a wedged Safari cannot keep the Safari lock. `open_url`
returns False then, as on any failed run. Only `safari.py` and the Safari
quit in `safari_hygiene` spawn `osascript` themselves.
`scraper.py` reads pages: feeds, search, profiles, mentions, our latest
post and its replies, and the blank-page recovery those reads trigger.
`twitter_client.py` holds the write chokepoints. Writes use
reading and primitives, reading uses primitives, never the other way. Both
call a primitive through its module (`safari._run_applescript(...)`), never a
`from` import, so the test walls reach every path.

Every write that should count goes through a function in
`src/x/twitter_client.py`: `post_tweet`, `reply_to_tweet`,
`follow_account`, `like_tweet`, `pin_own_tweet`. Each runs one sequence,
written once in `src/x/confirmed_write.py`. The chokepoint supplies its guards, its page
steps and its ledger rows; `confirmed_write.run` owns the order. The guards
come in two sequences, `before_lock` and `under_lock`, and
`confirmed_write.DRY_RUN_EXIT` sits exactly once among them: the guards
before it run in a dry run too, the guards after it run live only. A
chokepoint without it, or with two, raises before any guard runs.

1. Admission before the Safari lock: `can_post` and the content checks,
   `follow_policy.judge`, the Blocked-account and liked-cache checks of
   `like_tweet`.
2. The dry-run exit: under `DRY_RUN`, one `[TAG][DRY_RUN] would …` line and
   the dry-run ledger rows; nothing is opened.
3. A pause or a last check before the lock: the follow jitter,
   `like_tweet`'s status-ID check.
4. The Safari lock, released on every path. `reply_to_tweet` judges Reply
   admission under it, and its dry-run exit follows that judgement;
   `post_tweet` checks `can_post` again under it.
5. `reply_to_tweet` claims the tweet in the Replied store.
6. The page steps, opening the page first. A page that does not open
   (`open_url` returns False) ends the write in `FAILED` before any
   keystroke, paste, click or page read: the front tab is then not the
   page the write acts on. A Reply whose Safari activate fails, before or
   after the open, ends the same way. A Reply releases its claim, so a
   later cycle may answer the post.
7. Ledger rows only when the page steps return a shipped outcome, then the
   chokepoint's bookkeeping: `record_followed` and `adjust_following`,
   `note_posted`, tweet history.
8. One tab close, except for `like_tweet`, which acts on the open page. A
   stop raised by that close is swallowed once the write shipped, so the
   caller still learns it; after any other outcome it propagates.

The chokepoints return a `WriteOutcome`: `SHIPPED`, `REFUSED` (a guard, or
the page state, left nothing to write), `FAILED` (a step failed before
anything was sent), `UNCONFIRMED` (the write may have reached X; the page
never confirmed it) or `DRY_RUN`. Only `SHIPPED` is truthy: callers log or
count on a truthy result, and no ledger row is written otherwise. A
`FAILED` or `UNCONFIRMED` write logs `[TAG] Write <outcome>; nothing
recorded.` after the failed step's own line. A refusal keeps the guard's
line alone, its outcome line going to debug, so a refusal and a failure
read apart in `bot.log` and a like walk logs one line per post it skips. A
caller that persists on a truthy result persists nothing after a dry run,
and one that must tell a dry run from a refusal compares with `is
WriteOutcome.DRY_RUN` (`pin_job`) or `is FollowOutcome.DRY_RUN`
(`follow_engagers_bot`). One limit: `SHIPPED`
for a post or a Reply means `osascript` ran the submit keystroke, not that X
confirmed it; a failed submit keystroke returns `UNCONFIRMED`.

`follow_account` runs the same sequence but returns a `FollowOutcome`,
truthy only for `FOLLOWED`, the Follow click. Its refusals name their
cause (Follow refusal, CONTEXT.md): `BLOCKED`, `TOO_SOON`, `CAP_REACHED`,
`QUALITY_REJECTED` and `REFUSED`, from the follow policy before the
profile opens or from the quality gate on it; `ALREADY_FOLLOWED` when the
profile shows the account followed. `FAILED` and `DRY_RUN` keep their
meaning. A follow that shipped writes its ledger row, joins the followed
accounts and adds one to the following count; an account already
followed joins the followed accounts, with no ledger row and no count
change.

`src/account/follow_run.py` runs one cycle's follows for a job. The
`FollowRun` reads the followed accounts when it starts, and raises
`StateUnreadable` while they cannot be read. `fresh(handles)` drops the
followed accounts and the handles the run tried, whatever the case and a
leading `@`;
`follow(handle)` asks `follow_account` and returns its outcome, or `None`
with nothing asked for a handle `fresh` would drop. Once `follow_account`
returned `CAP_REACHED`, the run returns it again without asking: the
daily cap, the ceiling and the ratio brake do not come back within a
cycle, whereas a `TOO_SOON` may elapse. `OutsideActiveHours` and
`StateUnreadable` propagate; any other error is logged with its traceback
and returns `None`, and the job goes on. `failed` counts those picks, which
`follow_engagers_job` counts in its per-cycle bound, and
`raise_failure()` raises the last one's error: the job calls it once its
state is saved, so the cycle reaches `health.record_failure`. The caps, the
order and the persistent memory of tried handles stay in the job. `follow_engagers_job`
uses it; `followback_job` and `engage_job` still run their own loop.

`like_tweet` runs the same sequence but returns a `LikeOutcome`, truthy
only for `LIKED`, which also carries `FAILED`, `UNCONFIRMED` and
`DRY_RUN`. It never presses the `l` shortcut, which
toggles and acts on X's own selection. A post whose URL handle is a
Blocked account, matched as Reply admission matches it, returns `BLOCKED`
before anything is read, clicked or recorded. One JavaScript step finds the
article by the URL's status ID, read from the article's own timestamp link
and not a quoted post's, and clicks its button only when it is `like`,
never `unlike`. A post in `liked_tweets.json` or shown as liked returns
`ALREADY_LIKED`; a post not found returns `FAILED`. After the click it
reads the article again and returns `LIKED` only once the button shows
`unlike`; the ledger row and the cache entry then carry the URL read on the
page. A click the page does not show returns `UNCONFIRMED`, falsy, with no
ledger row or cache entry. `like_tweet` reads and clicks under the Safari
lock, which is reentrant, so a caller that already holds it is unchanged. That read, about a second after the click, sees X's optimistic
interface: it proves the page shows the like, not that X accepted it.
`visit_profile_and_like`, `like_own_tweet_replies` and `like_search_posts`
list the articles on the page and call it with each post's URL: the
profile's own posts for the first, the replies under our latest post for
the second, the posts of a niche search for `like_job` for the third, never
our own posts. A `BLOCKED` post is skipped and the walk goes on; a `FAILED`
or `UNCONFIRMED` one stops it. A page that does not open adds one
`FAILED` and clicks nothing. All three open nothing under `DRY_RUN` and
close their tab even when a like raises. `like_search_posts` starts no like
once `LIKE_BOT_CYCLE_SECONDS` (30 s) have passed since it took the Safari
lock, and fills the caller's outcome list as it goes: `like_job` adds the
`LIKED` and `UNCONFIRMED` outcomes to its daily count, so a stop mid-walk
still counts them, and a click that may have landed on X counts toward the
cap without a ledger row.

Every `reply_to_tweet` call invokes `_ensure_parent_liked` after verifying the
parent and before opening its composer. It reads that parent's current page
state; an existing visible like requires no write, even when the daily like
budget is spent. Otherwise it calls `like_tweet` and requires another visible
confirmation. The liked cache alone does not satisfy this prerequisite. A
failed, refused or unconfirmed like stops the Reply and releases its pre-submit
claim. Like errors propagate; no Reply ledger row is recorded. Both timestamp
and like-control lookup exclude nested articles and embedded quote cards.
`REPLY_LIKE_PARENT_PROB` remains accepted but unused for configuration compatibility.

The verified-parent phase sets a worker-local `ContextVar` for that exact
parent while confirming its like, then resets it in `finally`. `like_tweet`
uses that context to exempt only this required like from the daily threshold.
Other posts, background jobs and concurrent workers keep normal admission.
The guarded ledger is still read before any click and still records every
confirmed like. Background likes continue to stop when the total daily like
count reaches the threshold. This avoids a hidden daily cap on Replies.

`pin_own_tweet` writes a `pin` ledger row and returns `SHIPPED` only when it
clicked X's confirm dialog. With no confirm dialog (`NO_CONFIRM`) it logs
it, writes no row and returns `UNCONFIRMED`: `pin_job` then spends its daily
attempt and leaves its pin history unchanged. Under `DRY_RUN` it writes a
dry-run row; `pin_job` marks the day under `dry_run_date` in
`pin_daily_state.json`, which stops further dry runs that day without
spending the live attempt. A `pin` row is not a profile publication.

No legacy write function exists for quotes, general reposts, threads, GIF posts
or self-replies: `quote_tweet`, `quote_tweet_with_gif`, `post_tweet_with_gif`,
`retweet_post`, `retweet_own_latest`, `reboost_tweet`, `post_thread`,
`reply_to_own_latest` and `reply_to_reply` were removed with their helpers
(issue #111). `can_post` refuses quotes and any repost without an exact URL
whose author appears in the Account's `auto_engage_handles`. The writes no job
called went too (issue #168): the unfollow
chokepoint with its cap, the nested-reply alias, and `post_tweet`'s image
path and non-editorial branch. The bot never unfollows;
`bin/mass_unfollow.py` clicks on its own page and writes its ledger rows
itself.

The October 23 priority watch adds `repost_tweet`. `repost_page` verifies the
opened standalone original's host, status, author, text and own controls before
opening and confirming its repost menu. An existing repost is remembered without
clicking undo. `repost_store` claims before submission with a process lock;
uncertain outcomes keep their permanent claim and budget reservation. A confirmed
repost alone writes a ledger row. The shared profile budget also counts pending
editorial submissions; Originals and reposts share their last-publication clock.
Legacy `"confirmed"` status-ID values remain completed, permanent claims without
rewriting them or inventing metadata. Only timestamped structured `pending`
entries reserve capacity; the ledger owns the daily counts of completed writes.
The watch's first-enable timestamps live in guarded `priority_watch_state.json`;
old backlog is excluded, and subsequent polls use a bounded 24-hour Latest search.
`like_priority_post` verifies the same standalone source before `like_tweet`,
whose background daily threshold is checked again under the Safari lock.

Shared modules sit behind them:

- `src/core/config.py` holds the ceilings that `.env` cannot lift: eight
  profile publications a day, originals capped at 8 and spaced by at least
  1200 seconds.
- `src/guards/action_guard.py` decides `can_post`, answers the follow
  policy's ledger questions (today's follows, the follow spacing, anti-churn),
  and records every write through `record`. It asks the action ledger and
  never knows where the ledger stores. Quotes are refused; watched-author
  reposts share the profile budget and spacing. Replies retain their spacing
  (`MIN_SECONDS_BETWEEN_REPLIES` plus jitter). The jitter of the reply,
  original and follow gaps is drawn once per write, seeded on the
  timestamp of the last write of that action (dry runs excluded): every
  caller sees the same gap, and retrying cannot fish for a smaller draw. `seconds_until_allowed` returns what is left of it,
  capped at one gap so that a ledger row stamped in the future (clock set
  back, copied ledger) cannot park a waiting job; `can_post` still refuses
  until the spacing clears.
- `src/guards/ledger.py` is that ledger (90 days, Toronto timestamps). Its
  interface answers four questions: shipped rows of an action on a Toronto
  day (per target for Debate turns), the last shipped write of an action,
  the last follow or unfollow of a handle (dry runs included), and the
  targets of an action newest first. An index kept up to date row by row
  answers them, with no scan of the rows. Two adapters sit behind it:
  `FileLedger` keeps `action_ledger.json`, `MemoryLedger` holds the rows in
  memory. `action_guard.LEDGER` picks the adapter: `None`, the default,
  stands for the file at `config.ACTION_LEDGER_FILE`, resolved at each call;
  policy tests set a `MemoryLedger` through the `memory_ledger` fixture.
  The file holds one JSON object per line: a write appends and fsyncs one
  line, a check parses only the lines added since the previous read, so
  rows another process appends (`bin/mass_unfollow.py`) count from the next
  check on. A file rewritten or replaced (smaller, another inode, other
  bytes at the head or before the last row read) is read again in full.
  Rows past 90 days go in an atomic rewrite at most once per Toronto day. A
  ledger still in the former single-list format is read as is and converted
  in place at the next write. A corrupt line, a row without a text `ts` or a
  file with no row refuses every check and every write. A last line without
  its final newline counts when it reads as a row, and the next write adds
  the newline; an unreadable one (an interrupted write) is skipped, and the
  next write drops it. The append, the rewrite and its directory are flushed
  with `F_FULLFSYNC` where the system has it.
- `src/guards/content_guard.py` validates text before publication: near-term
  price targets, duplicates, truncation, violence, skip rationales.
- `src/guards/follow_policy.py` is the follow policy and owns the follow
  files: `followed_accounts.json`, `following_count.json`,
  `follower_history.json`, `whitelist_discovered.json`,
  `follow_quality_rejects.json`, `followers_seen.json` and the frozen
  `replied_back.json`. It reads the Operator's `whitelist.json` in the
  Account folder and never writes it; the handles `account_curator`
  promotes go to `whitelist_discovered.json`, through `add_discovered`, and
  a missing one stops its readers as an unreadable one does: before the
  migration of issue #206 it would drop the handles still to carry.
  `relation(handle)` finds what
  the handle is to the account, from its own sources, never from the
  caller: Seed account (the whitelist, both files), follower (`followers_seen.json`, which only the
  followers scrape writes, through `record_followers`), Engager (the
  ledger's Debate turns, then `replied_back.json`), else Stranger.
  `judge(handle)` checks, before the profile opens, the handle (the one
  check of `[A-Za-z0-9_]{1,15}`), the Blocked account (the match of
  `reply_admission.is_blocked_account`, the one Reply admission and
  `like_tweet` use, over the engine's `BLOCKLIST` and the Account's
  `network.blocked_accounts`), the relation (a Stranger is refused in
  every mode), the whitelist (a follower or an Engager passes it while
  `FOLLOWBACK_BYPASS_WHITELIST` is on), anti-churn, the daily cap, the
  spacing, the following ceiling and ratio brake, then the quality-reject
  cache. `judge_profile` runs the quality gate on the open profile, by
  relation (a Seed account is exempt, an Engager skips the size and niche
  checks; the niche is the Account's `niche.bio`), and caches a reject for 30 days. Each
  returns a `Verdict` whose `Refusal` names the cause; `follow_account`
  turns it into its `FollowOutcome`, and the jobs act on that outcome
  without checking a rule again. `followed()` reads the followed accounts
  for the jobs; `record_followed` and `adjust_following` are called by
  `follow_account` alone, and log instead of raising on an unreadable file,
  since the follow already happened.

`reply_to_tweet` takes every rule from `src/guards/reply_admission.py` (Reply
admission, CONTEXT.md). `judge_parent(url)` judges the post alone: author
handle from the URL (`src/x/x_urls.py`), Blocked account, own post, already
answered, Waking hours, Debate turn cap. `judge_reply(url, draft)` replays
those rules, adds the reply spacing, then builds the exact text that ships
  (dashes, `smart_trim`, `casualize`, Account language policy, typo) and
validates it last. `reply_to_tweet` calls `judge_reply` once under the
Safari lock, the lock that also records the reply, so the spacing and the
Debate turn cap cannot move between the check and the write. Each refusal
says whether it is definitive for the post or temporary. Neither judgement
writes anything.

The live Account's `standalone_replies_only` omits debate, replyback and
babysitter from the scheduler, and their entry points return immediately.
These legacy jobs remain available to other Accounts without that policy.
Known nested replies and follow-up context are definitive admission refusals,
including in VIP discovery. Own-author checks combine the Account handle,
runtime handle and historical aliases. Before the required parent like and
again before clicking Reply, `_reply_target` verifies the exact opened author
and status, its standalone position, no visible prior own answer, and its own
Reply button. An ambiguous or unreadable page cannot authorize a click.

Every reply job (`direct_reply`, `feed_sweep`, `priority_watch`, `early_bird`,
`mega_watch`, `debate`, `replyback` and `babysit`, the disabled reply
search) hands its candidates to the Reply pipeline,
`src/replies/reply_pipeline.py`. A job keeps its sub-sources (the feeds,
searches or handle pools it scrapes), its budgets, its Reply call, its pace
after a shipped Reply and its log tag. `feed_sweep` declares what it
answers to the Reply source, `src/replies/reply_source.py`: the oldest post
(`DIRECT_REPLY_MAX_AGE_MINUTES`, read on each pass), root posts only, the
Account's niche, fresh and rising first. `reply_source.select` applies the
declaration without side effects and never keeps a post without a URL or
text, or of unknown or negative age; a declaration can also require the
author a scanned profile's posts carry in their URL. The other jobs still
select their candidates themselves (niche, age threshold, thread-reply
shape) until they move to it. The
pipeline rechecks parent admission, then serializes the spacing wait and submit across all Reply workers using a send lock, separate from Safari; the chokepoint still enforces admission. The
pipeline alone calls `judge_parent` before paying for a generation, writes
through `twitter_client.reply_to_tweet`, and calls
`engagement_log.log_reply` after a shipped Reply only, with the provider and
model the Generation names (the reply search's, for its candidates); the
log never guesses them from `AI_CLI`. It keeps, per job and
lost at restart, the posts refused definitively, declined by the model
(SKIP) or answered; `direct_reply`'s VIP and search lanes share theirs. A
temporary refusal, a failed generation or a failed write leaves the post
replayable. A model rate limit, every provider exhausted, ends the job's
generations for the cycle, with the post left replayable; in `direct_reply`
it also stops the search lane. In `feed_sweep`, both feed reads have already
finished; only remaining generations stop. `StateUnreadable` and
`OutsideActiveHours` end the cycle from any step, a job's scrape included;
any other error in a scrape, a generation or a write is logged and the
cycle moves on.

The November 2 source buffers keep up to 400 unused posts per search/feed
lane for at most 30 minutes, shortened by the source's freshness horizon. Both
feeds are buffered before generation, so a quota stop on the first does not
lose the second discovery. Resolved attempts leave the buffer; unused lookahead,
interrupted work and quota stops remain replayable. No buffer entry is a claim.
The pipeline checks expiry and parent admission before generation, before spacing
and after spacing; the write chokepoint remains authoritative. Source counters
carry a stable preference for at least two observed likes before lesser/unknown
counts. Within each group, existing source order remains; freshness still gates
eligibility. Rediscovery refreshes observed likes without extending expiry.
Early-bird/mega-watch now use bounded Latest author searches and verify exact
URL authors, retaining their existing age windows and budgets.

`reply_diagnostics` retains sixty minute buckets in process memory. Discovery,
admission, model outcomes/timeouts, send-queue and spacing waits, and typed send
results join the existing `reply_feedback` report. Only `SHIPPED` increments
confirmed throughput. Empty reads cannot distinguish no results from unavailable
pages, worker times overlap, and the telemetry window resets on restart. Optional
measurement failure never hides a confirmed write. Prompt memory reads up to
100 confirmed Replies from the cached history tail, showing the latest 20 and
a compact older repetition summary rather than every historical text.

The `direct_reply` search lane and `feed_sweep` run pipelined: the pipeline
generates reply N+1 while reply N is posted, so its text is ready as soon
as reply N's ledger row is written. Before calling `reply_to_tweet`,
outside the Safari lock, it sleeps `seconds_until_allowed(REPLY)` in
one-second slices and raises `OutsideActiveHours` on a stop request or at
00:00. The send lock gives watched Replies the next turn; an idle spacing
wait yields to an urgent sender, then re-reads the ledger gap. All spacing waits
recompute that gap after each slice, retaining a finished draft if another send
extends it. The chokepoint still judges immediately before the actual write;
a caller outside the pipeline can still race the final spacing read.
On a rate limit, bedtime or an unreadable state file the pipelined job
returns at once: the generation in flight finishes in the worker thread,
unread, and its post stays replayable.
Other jobs generate in turn but share the same send lock and spacing wait.
Only callers outside the pipeline can race that wait; the chokepoint still
refuses their too-soon writes and leaves the parent replayable.

After admission, `reply_to_tweet` deduplicates through
`src/guards/replied_store.py`. `claim` re-reads `replied_tweets.json`, refuses a
tweet already answered, and marks it just before writing, under a thread lock
and an OS process lock at `replied_tweets.json.lock`. History has no eviction
limit; every retained ID remains claimed permanently after a possible submission.
A dry run stops before the claim and writes only a dry-run ledger row.
The store is keyed on status ID, written through a temp file and
`os.replace`, and fails closed like the ledger: an unreadable file raises
instead of reading as empty. If the target verification or paste fails, or a
stop or 00:00 interrupts the sequence before the submit keystroke, nothing
was sent: `replied_store.release` removes the claim before the Safari lock
is released, so a thread waiting for the lock never sees it. If the submit keystroke fails,
the outcome is unknown: the claim stays, so the tweet never gets a second
reply. A visibly pre-existing own answer also retains the claim permanently,
even if that answer later leaves the visible viewport.

`src/core/reply_wording.py` applies the Account's optional `reply_si_wording`
preference to Reply prose. The generator normalizes plain text before its
length limit; structured search output stays intact until the Reply pipeline
extracts its reply. The pipeline normalizes before length checks and logging,
and final Reply admission applies it again after formatting, before content validation. Literal
references and source evidence retain their original wording. The optional
search Reply job reads its research queries from the Account, including both
AI and SI vocabularies for the live Account.

Every Reply prompt is assembled by `src/replies/reply_generator.py`. A job
passes its Reply call, a `ReplyCall` (template, Call surface, label,
language rule, the Relation's CLI when forced, and call profile; anything
but a `Surface` fails when the Reply call is built), and the parent post; `generate` returns a `Generation`: reply text, a decline (the model
said SKIP), a replayable failure, or a rate limit when every provider is
exhausted. Reply text comes with the provider and model that wrote it. The
generator always opens the prompt on the Voice,
`personality_store.render_voice`: the Operator's `voice_fr.md`
(`voice_en.md` for an English reply), in the Account's folder, under a
header naming `BOT_HANDLE`, the one reader of those files. The job's template follows,
with its instructions but no persona, then, for Reply calls with `dossier`, the
author's dossier from `personality.json` (or the fixed dossier of the
author's Relation), and always
`personality_store.hard_rules_block()`, which renders the hard rules and
the respect list from the Account's `respect_list.json`. The editorial Draft opens on the
same Voice. It decides the language in one place, `_language`: the
search and feed-sweep Replies follow `FR_FORCED_REPLY_HANDLES`, then the
parent's words; early-bird and mega-watch the parent's words only;
replyback a word test on the Engager's reply; the reply search English.
`FR_FORCED_REPLY_HANDLES`, the Account's `network.fr_forced_reply` unless
`.env` sets it, is read by `reply_language.is_fr_forced`, shared
with `judge_reply`. An answer opening with SKIP, after quotes are stripped,
is a decline; the bestie and buddy Reply calls also decline "skip" anywhere in
the first 20 characters (`skip_window`). The editorial prompt carries the
hard rules too. The write chokepoints apply the respect list to the
outgoing text, before the dry-run exit: `post_tweet` refuses an Original
and Reply admission a Reply (`RESPECTED_ACCOUNT`) that names a Respected
account by `@handle`, or by its handle in a sentence with a derisive word.
The `@handle` of the author a Reply answers passes. `RESPECTED_ACCOUNT` is
definitive: `reply_to_tweet` hands the refusal to the Reply pipeline
(`on_refused`), which sets the post aside. A dry-run Original stops in the
editorial before `post_tweet`, which judges its text with the same
`respect_list.scrub_text_or_skip`.
While `respect_list.json` is missing or unreadable, `hard_rules_block` raises
`StateUnreadable`: the editorial cycle and the Reply cycles stop before the
model call, and nothing ships. Nothing renders the block at import, so
`main.py` still starts.

## State store

`src/core/state_store.py` reads and writes the JSON state files of `src/`,
except the action ledger and the Replied store. A module declares each file
once as a `StateFile(name, default, policy)`; paths resolve at call time under
`state_store.root()`, `state/<BOT_ACCOUNT>/`, the one place that knows it
(issue #207). The files it does not read or write, the action ledger, the
Replied store, the engagement log, the editorial audit and the reach report,
are declared as a `StatePath(name)`, resolved there too. The state of before
#207 at the project root is `state_store.LEGACY_ACCOUNT`'s, `theaishrink`:
`main.py` refuses to start, whichever Account runs, while one of its files is
missing from `state/theaishrink/` or differs from its copy there
(`state_store.require_migrated()`); `bin/migrate_state.py` moves it there.
`bot.log`, `bot.lock` and `autonomous_log.md` belong to the process and stay
at the root. Every write goes through
`atomic_write_bytes`: a temp file `.<name>.<random>.tmp` in the same
directory, flushed with `F_FULLFSYNC` where available, `os.replace`, then a
flush of the directory. A missing file reads as the
default. An unreadable file (bad JSON, wrong top-level type) under the
*guarded* policy raises `StateUnreadable` on read and on write, so it is
never replaced; under the *disposable* policy it reads as the default and
the next write replaces it. Each file has one lock, and
`StateFile.update(fn)` reads, changes and writes under it. The files that
several scheduler threads change go through it: `followed_accounts.json`
(`follow_account` merges each follow into the file, whichever job asked),
`following_count.json`, `liked_tweets.json`, `follow_quality_rejects.json`,
`followers_seen.json`,
`tweet_history.json`, `safari_health.json` and `personality.json` (the
dossier bump after every Reply). `tweet_history.json` has one reader,
`history.load_history`, for the dedup, the rationed openers and the
babysitter; the editorial cycle reads it before any Draft, so an unreadable
history spends no Attempt. The policy of each file is in the
[OPERATIONS.md](OPERATIONS.md#state-files) tables.

The Operator files (`whitelist.json`, `respect_list.json`,
`following_baseline.json`) are not state: they live in the Account folder,
versioned, and `account.OperatorFile` reads them at each call. It has no
write, and a missing or unreadable file raises `StateUnreadable` instead of
reading as a default, so nothing recreates it.

## Reach report

`src/editorial/reach_report.py` matches the originals the Slot journal
recorded (`editorial_state.json`) over the last seven days against a scrape of our own
profile, sums their public view counts and compares the total with the
500,000-view target. It reports missing coverage and never claims
home-timeline attribution. It does not influence any cap.

## Known gaps

These are how the code behaves today, not design intent:

- Pending editorial submissions count toward the ceiling and the spacing in
  the editorial cycle only (`_pending_refusal`): `post_tweet` and the ledger
  do not see them. The editorial cycle is the only `post_tweet` caller; a new
  caller would not count them.
- `like_tweet` and `pin_own_tweet` have no `can_post`: likes and pins are
  recorded, not capped by the ledger. `like_job` and `pin_job` keep their
  own daily caps in their state files.
- `session_refresh_job` and the `health` recovery restart Safari without
  taking `_safari_lock`.
- The page reads of `scraper.py`, the follow-back and the follower count
  still ignore `open_url`'s result, and read the front tab when the page
  did not open (parent issue #250). Only the writes check it.
- Two AppleScript runs of `scraper.py` still have no bound: the activate
  before the second JavaScript try of a page read, and the scroll of
  `scrape_own_tweet_and_replies`. A wedged Safari there keeps the Safari
  lock.
- A bound kills `osascript`, not the AppleEvent it already sent: Safari
  may still open a timed-out page afterwards, and the write's tab close
  then closes another tab and leaves that one open (issue #253). Nothing
  is sent into it. The same holds for a keystroke: a System Events wedged
  past its bound may still deliver a late `r` or paste to whatever is in
  front then. A late submit is the only one that could publish, and its
  write is already UNCONFIRMED with its claim kept.
- The debate, VIP and Graphseo Reply calls (`dossier=False`) carry the Voice and
  the hard rules but not the author's dossier.
- The Graphseo Reply call forces the Codex CLI whenever it is installed
  (his Relation's `provider`, applied by `direct_reply._own_call`), whatever
  `REPLY_LLM_PROVIDER` says, and falls back on `AI_CLI` when it is not: the
  Relation override. The October 23 configuration runs `PRIORITY_REPLY_MODEL`
  set to `gpt-6.1-sol`, like the other Replies.
- On Accounts without `english_only`, `early_bird` and `mega_watch` ignore
  `FR_FORCED_REPLY_HANDLES`: an
  English-looking post from @Graphseo gets English reply text, which
  `judge_reply` then refuses.
- The replyback language test matches substrings, so "honestly" or "best"
  ("est") selects the French Voice file.
- `babysit_job` and `replyback_job` call the same `run_replyback_cycle` and
  can overlap.
- Only the pipelined Reply jobs wait out the reply spacing. A Reply that
  `early_bird`, `mega_watch`, `debate`, replyback or the VIP lane generates
  inside the gap is refused on spacing, and its generation is paid again in
  a later cycle.
- The state store lock is per process: `bin/seed_fr_influencers.py`
  following while the bot runs can still lose a follow from
  `followed_accounts.json`.
- The ledger lock is per process, and `FileLedger` assumes the bot is the
  only writer while it runs. A row another process writes while the bot
  rewrites the file (conversion or daily retention pass) or drops an
  unreadable last line is lost: run `bin/mass_unfollow.py` with the bot
  stopped, never with `--force` beside it.

## Legacy modules

The quote, repost, thread, boost, signal, self-modification and analytics
bots that no job reached were deleted (issue #110); git history keeps them.
Every module under `src/` is now reached from `main.py`, and
`tests/test_disabled_surfaces.py` fails when one is not. Live code still reads
some files those bots used to write, as frozen data with no writer left:
`directives.md` (`reply_agent`), `pruned_accounts.json` and
`reinforced_accounts.json` (`evolution_store.filter_and_weight`, used by
`engage_bot` and `early_bird_bot`).

## Adding a job

1. Expose `run_<name>_cycle()` in a module of the package that owns its
   concern: `src/replies/<name>.py` for a reply job, `src/account/<name>.py`
   for a follow, like or pin job. The top level of `src/` holds only
   packages. Let its errors raise: the job wrapper catches them.
2. Register it in `build_scheduler()` with
   `add(health.wrap_job(run_<name>_cycle, "<name>"), minutes, "<name>_job")`.
   `wrap_job` logs an error at ERROR with its traceback in `bot.log`, resets
   the Safari failure counter on success and hands the error to
   `health.record_failure`; `StateUnreadable` and `OutsideActiveHours` never
   count. Pass `safari_health=False` for a job whose failures say nothing
   about Safari, such as a model call or a report: it never touches the
   health file. Never call `scheduler.add_job` directly: `add()` supplies the
   waking-hours wrapper.

   In transition (issue #234): the account jobs and `session_refresh_job`
   still expose a `safe_run_*` that catches its own errors, and their
   `record_failure` call without an exception reads the one in flight.
   Issue #238 moves them under `wrap_job`; #239 makes the exception required.
3. Take `_safari_lock` for any browser work and close the tab you opened.
4. Write only through the `twitter_client` chokepoints; add a new rule inside
   the chokepoint, not in the job.
5. Key daily counters on the Toronto day (`active_hours.now_local()`).
6. Pin the new behaviour with a test. A job that publishes more, or revives a
   disabled surface, also needs an operator request and an update to
   [EDITORIAL_POLICY.md](EDITORIAL_POLICY.md).

## Tests

The suite mirrors `src/`: `tests/<package>/` holds the tests of one package
(`core`, `x`, `guards`, `editorial`, `replies`, `account`), one file per
module or concern, such as `tests/guards/test_action_guard.py` or
`tests/x/test_write_path.py`. A test that crosses packages sits with the
module owning the rule it pins: a chokepoint rule under `tests/x/`, a job's
use of it under the job's package. Every test folder has an `__init__.py`,
so two packages can hold files of the same name. Helpers shared by several
packages live in `tests/helpers.py`, fixtures in `tests/conftest.py`.
The reply tests share one fake model, `tests/replies/fakes.py`, which the
`llm` fixture puts behind the Reply generator's `run_llm`. The fallback
ladder is tested in `tests/core/test_llm_client.py`, where a fake adapter
replaces each provider in `llm_client.ADAPTERS`. That `providers` fixture,
in `tests/conftest.py`, also puts the real ladder behind the Reply pipeline
and the editorial calls, for the usage-limit tests.

The current policy is pinned across packages: Toronto and DST boundaries in
`tests/guards/test_active_hours.py`, bedtime checks at the lock and before
AppleScript in `tests/x/test_safari.py`, the daily budget and write spacing
in `tests/guards/test_action_guard.py`, and slot timing and retries, source
evidence, review rejection, ambiguous submissions, dry-run isolation and
reach accounting under `tests/editorial/`.

The files at the top of `tests/` pin cross-cutting invariants:
`test_conftest_walls.py` (the walls below), `test_state_file_paths.py` (every
state file resolves under `state/<BOT_ACCOUNT>/`), `test_migrate_state.py`
(the move from the root and the start's refusal), `test_state_untracked.py` (git
ignores every state file and tracks the Operator's), `test_scheduler.py` (the jobs
`build_scheduler()` registers), `test_voice.py` (the Account's Voice files
and the Voice block rendered from them), `test_engine_names_no_account.py`
(no token of `main.py` or `src/` names TheAIShrink, Graphseo or
TheBTCTherapist, save two listed values that name the theaishrink folder,
and a comment or docstring only in a passage dated or numbered),
`test_example_account.py` (the dry run of the fictitious `accounts/example/`,
and theaishrink's jobs and ceilings as they were before #187),
`test_mass_unfollow.py`
(`bin/mass_unfollow.py`), `test_imports.py` and `test_disabled_surfaces.py`.
`tests/test_imports.py` reads `main.py` and every file under `src/`, `bin/`
and `tests/`, subfolders included, with `ast`. It fails when an
intra-project import, function-local or inside `try/except` included, names a
missing module or an undefined name, imports a module under `src/` by its bare
name instead of through its package, or crosses a package folder without
`__init__.py`. `tests/test_disabled_surfaces.py` fails when a module that
`main.py` reaches through imports, the three browser modules included, defines or
names one of the removed quote, general repost, thread or GIF writes. The
October 23 `repost_tweet` exception has separate target, claim and budget tests.
It also fails when a
module in any package under `src/` is not reached from `main.py`,
function-local imports included, and when a package imports the job packages
above it: nothing outside `src/replies/` and `src/account/` imports them, and
`src/account/` never imports `src/replies/`.

`tests/conftest.py` walls tests off from production: `webbrowser.open`,
`_run_applescript`, `_run_js`, `_paste_text` and any subprocess that runs
`osascript` or aims `open`, `pkill` or `killall` at Safari raise (an import
error on `src.x.safari` fails every test rather than dropping the wall), the
logger writes to a temporary file, and the state store root, the engagement
log, the replied store and the ledger point to `tmp_path`. A mock placed
on a caller module misses function-local imports; patch the primitive in
`safari` and a scrape in `scraper`. `tests/test_conftest_walls.py` fails when
a module binds a walled primitive, `webbrowser` or `subprocess.Popen` by name,
past the wall, or binds `_safari_lock`, `_scroll_page` or `close_front_tab`
by name, past the patches tests put on `safari`, and when a module other than `safari.py` runs `do JavaScript`
or spawns `osascript` itself, docstrings aside; the Safari quit in
`safari_hygiene` is the listed exception.
`tests/x/test_page_js.py` pins each page script's timeout, log prefix and
answer on failure, and checks that a test which forgets to mock `_run_js`
fails on the wall. Every test also starts with fresh process memories: the
posts the Reply pipeline set aside, the direct reply's query rotation cursor and the
content guard's dedup memory of this run's posts.

CI (`.github/workflows/ci.yml`) runs `python -m pytest tests/ -q` on Python
3.12 with only `pytest` and `apscheduler` installed, on every pull request and
every push to `main`.

### Reply feedback and source context (October 26)

`twitter_client.reply_to_tweet` captures an exact own URL after the confirmed
ledger row and before closing the page. The receipt must match own identity,
submitted text and timestamp, uniquely. Failure stays unknown and never changes
SHIPPED. `engagement_log` appends the URL in column 10 and annotates sampled
records with source/provider/model/topic. Its small recent-text cache reads old
CSV headers positionally and updates on confirmed appends.

`reply_feedback` retains three days of sampled outcomes and writes
`reply_performance.json`/`.md`. Counters come from `reply_metrics`, which visits
only own status URLs and matches exact IDs. Missing values remain null. Actual
observation ages accompany the 1h and 24h windows. The report separates volume,
coverage, observed engagement and account-level follower change.

The live Account chooses the REPLY call surface for Original draft/review via
`editorial.use_reply_route`; other Accounts keep ORIGINAL by default. Structured
draft/review profiles still apply. Watched-source content uses the `source`
validation kind; it does not inherit our Original style rules or change the
outgoing Reply language check. Quoted text is supplied as labeled evidence,
never as a new parent URL. Watch action backoffs are process-local only.

### Priority scheduling (October 31)

`core.watch_discovery` provides the bounded raw-viewport handoff to
`replies.priority_watch`; readers never import a job. The watch revalidates
first-enable boundaries and selects root/author/age-qualified candidates into
its bounded process-local queue. Losing either queue authorizes no publication.
Three dedicated scheduler workers separate polling, actions and model generation.

`core.work_priority.PriorityLock` is reentrant and orders waiting turns by
priority then arrival. Safari transactions are non-preemptive: watched work goes
next, then other ready Replies, then routine work. The send lock uses the same
ordering; only an idle spacing wait yields, and recomputes the remaining ledger
gap after another sender. Required parent likes, browser verification and final
admission stay in the write chokepoints. No queue holds the browser during a
model call. A long browser transaction or provider stall can still delay action.

## November 10 scoped promotion writes

`quote_priority_post` accepts only durable reviewed approvals from `quote_store`;
`quote_page` verifies a native source card and an exact own receipt.
`repost_own_post` uses `self_repost_store` and explicit self modes in `repost_page`.
Every action remains inside `confirmed_write` and the shared Safari lock.
Unknown quote sends and self-repost toggles retain their claims across restarts.
`watch_repost` and `self_repost` ledger rows keep their separate allowances.
The general quote, repost and thread surfaces remain absent.

### November 12 Reply recovery

The feed sweep is one combined eight-minute discovery/drafting job again. Direct
search drafts existing sources and after each ordinary query, so a slow last
search cannot expire every earlier candidate. Sixteen rotating reads and eighty
generations remain bounded. Notification leads join the existing watched queue,
with exact-source verification and highest Reply priority. Fulfilled watched
actions wait out source expiry; repeated failures back off up to an hour.

Automatic quote/self-repost jobs are disabled by the live Account switches.
`meme_repost_job` runs every five minutes on a separate executor at background
browser priority. `meme_repost_store.offer` receives existing scraped viewports,
retains at most forty fresh qualifying candidates, and selects one per review.
The model inspects timestamped video samples for relevant, enjoyable visual humor;
source text and native video identity are rechecked by `twitter_client.repost_meme`. The shared native repost flow
records permanent `kind=meme` claims in `reposted_tweets.json` and shipped
`meme_repost` ledger rows. No second Safari publisher or search worker is added.

### Funny AI video repost clarification

The existing `meme_repost_job` now reviews native videos, not text-only memes.
`video.repost_review` samples 6–16 real frames under the shared Safari owner/lock
with a 25-second turn, then releases Safari before a shared-budget, image-aware
Codex review. Images stay in temporary local files. Source hash, native media ID,
sample hashes/times and the review are persisted in the existing guarded review
store; old text approvals remain readable but cannot authorize video reposts.
Confirmed Reply bookkeeping only prioritizes an existing discovered video; it
performs no additional browser/model work. The first video-repost turn seeds at
most ten recent parents from the existing engagement log. A five-minute job checks
one candidate at a time; deferrals leave other candidates eligible. The live
allowance is twenty/day, thirty minutes apart, without a popularity floor.
