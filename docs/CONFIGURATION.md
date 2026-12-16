# Configuration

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

Reply drafting now uses the signed-in **Grok CLI**, model `grok-4.7`
with low reasoning effort. Both ordinary and watched Reply generation use this
connection. Draft calls have no tools or web access, and fallback is disabled.
The earlier “go push harder” instruction lifted the 08:14 pause; the later 21:35 pause now takes precedence.

Current setting: **automatic Replies restored**, targeting up to **1,400/day**,
with a 1,400 hard ceiling including uncertain submissions. Broad search and both Home-feed
jobs are configured but paused; manual discovery/review mode is off. Pacing is eight
seconds plus 0–4 seconds jitter. The temporary 200/day boost and later 70/day return
are cleared. Quality/source checks can produce fewer replies; never fill a quota.
The optional manual inbox stays separate and is never automatically posted.

Every Reply requires a confirmed like on its exact parent first. Ordinary Replies
use one short sentence, at most 24 words/140 characters. Elon Replies prefer one or
two words, with a twelve-word/ninety-character ceiling and the existing topic filter.
New exact Elon originals get priority likes and native reposts across topics;
reposts are at least sixty seconds apart. Watched ceilings are 1,400/day, with
Replies also inside the overall Reply ceiling. The former six-hour gap is removed.
Only watched Replies expire at sixty seconds. Normal Toronto hours remain.
Changes take effect after restart; confirm a new own-X Reply receipt and its parent like.

The following earlier strategies are superseded where they differ.

Temporary workload: **200/day target for November 20–23**, returning automatically
to the 70/day plan (60–80 range) on November 24. Ordinary replies are review drafts;
up to 197 drafts reserve three slots for automatic watched Replies. Four sessions
allow up to 50 attempts each during the boost, then 20. Quality may yield fewer.

Tonight's exception skips November 21, 00:00–04:30 Toronto. Normal midnight sleep
resumes **November 22 at 00:00**. The date is fixed and stop requests still apply.
The following base strategy resumes after the temporary workload window.

Current November 20 mixed workflow: `REPLY_MANUAL_ORDINARY=1`,
`REPLY_MANUAL_DISCOVERY=1`, `REPLY_REVIEW_ONLY=0`, with broad curated transport.
`MAX_REPLIES_PER_DAY=80`, advisory targets 60–80 and `REPLY_REVIEW_DAILY_LIMIT=80`.
`REPLY_SHORT_MAX_CHARS=278`; ordinary replies allow three sentences, watched
replies only 1–2 words/40 characters. `PRIORITY_WATCH_INTERVAL_SECONDS=5` and
`PRIORITY_WATCH_DISPATCH_SECONDS=2`; watched work expires after 60 seconds from
publication. Account `watched_topics`, `watched_extra_topics` and
`watched_excluded_topics` keep selection separate from ordinary discovery;
`auto_engage_all_topics=false`. Three/day and six-hour watched limits remain.
Manual sessions run at 05:00/10:00/15:00/20:00 Toronto. Changes load on manual restart.

Earlier settings below describe superseded modes where they differ.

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


Earlier inspected-video settings (superseded above): `REPLY_CURATED_MODE=1`, which retains
`REPLY_INVITED_ONLY=1` as the guarded composition/receipt transport. Curated mode
replaces the earlier explicit-request eligibility rule. `MAX_REPLIES_PER_DAY=100`,
`REPLY_DAILY_TARGET_MIN=0`, `REPLY_DAILY_TARGET_MAX=100`; pending submissions count.
`MIN_SECONDS_BETWEEN_REPLIES=600`, jitter 0–4 seconds, `REPLY_ALL_DAY=0`.
`REPLY_MIN_FOLLOWERS=5000` and `REPLY_MIN_LIKES=20`; unknown/expired counts refuse.
`REPLY_SHORT_MAX_CHARS=140`; also at most 24 words/one sentence. Reviewed artist
reactions have the tighter 90-character/12-word ceiling and optional spaced hearts.

The Account's `searches.artist_videos` and `searches.help_requests` rotate within
bounded Top/Latest discovery. Names in queries are hints, never identity evidence.
Profiles expire after six hours; video/source selection expires after thirty minutes.
The three-minute worker prepares at most six authors, reviews two videos and drafts
three Replies, shipping at most one. There is no minimum output.

`auto_engage_handles=["elonmusk"]` with `auto_engage_all_topics=true` enables scoped
likes. Curated Reply/repost eligibility independently requires AI/SI evidence.
`CURATED_WATCH_REPLIES_PER_DAY=3` (inside the hundred) and
`CURATED_WATCH_REPOSTS_PER_DAY=3` each retain six-hour spacing, counting unknown sends.
The general watch dispatcher only likes; the thirty-minute repost selector reviews
at most four exact sources. Other X actions and profile/video workers remain off.
Changes take effect on the next explicitly requested normal start. Bot remains paused.

Earlier November 20 manual-review configuration: `REPLY_REVIEW_ONLY=1` prepares local
manual-review drafts, with `REPLY_REVIEW_DAILY_LIMIT=20`, no scheduled jobs and no
X writes. `MAX_REPLIES_PER_DAY=0`, `REPLY_DAILY_TARGET_MIN/MAX=0`,
`REPLY_ALL_DAY=0` and `MEME_REPOST_ENABLED=0`. The Account removes watched authors
and their all-topic exception. Source input is manual, with no API or Safari reads.
The settings and code below also describe inactive legacy publishing features.

November 19 restores `b7bc4199` and replaces its unlimited Replies with
`MAX_REPLIES_PER_DAY=1400`, counting unknown sends, and advisory targets of 1,400.
`REPLY_ALL_DAY=true` keeps Reply work and required parent likes active overnight.
Other jobs retain 04:30–00:00 Toronto. Stop always wins. News is off.
The dated configuration below describes the restored baseline.

November 12 restores incremental sixteen-query search drafting and the combined
8-minute feed cycle (20 scrolls / 160 posts per feed). Local `REPLY_MIN_LIKES=0`
restores the three-like preference; budgets remain 80 generations per cycle/feed.
`REPLY_DAILY_TARGET_MIN=1400` and `REPLY_DAILY_TARGET_MAX=1800` are advisory only.
The watch polls every 20 seconds with `PRIORITY_WATCH_NOTIFICATIONS=1`.
November 13 adds `reply_excluded_handles=["elonmusk"]`: an exact-author Reply-only
exclusion before generation and final sending. His independent likes/reposts retain
highest priority; the otherwise unused watched Reply dispatcher is not scheduled. Automatic quote and own-repost Account
switches are now off. `watched_reposts_independent=true` keeps new Elon like/repost
attempts independent of Reply generation and the Original/video budget, with
at least sixty seconds between watched reposts, including uncertain attempts.

`AWAKE_72H_START=2026-11-12T21:48:10-05:00` is a local 72-hour awake window ending
November 15 at 21:48:10 Toronto. It measures elapsed hours even across DST and
survives restarts without extending the deadline. Normal scheduling resumes after
expiry; stop requests still refuse. Blank is the default, timezone-free or invalid
timestamps fail startup. The earlier `SKIP_SLEEP_NIGHT_DATE` is now blank locally.

`MEME_REPOST_ENABLED=1` now means funny AI video reposts (the key/history names
remain compatible). The live cap is twenty/day, thirty minutes apart, with
`MEME_REPOST_MIN_LIKES=0` and `MEME_REPOST_MIN_VIEWS=0`: no popularity threshold.
The five-minute worker reviews one video from existing discoveries, preferring
confirmed Reply parents. On restart, at most ten recent confirmed parents can be
checked, one per turn. Actual 6–16 temporal frames and a grounded, enjoyable visual
joke are required; the humor score is descriptive, with no exceptional-comedy floor.
Missing sound/dialogue needed to understand
the joke holds the source. Source and native video identity are checked again before
reposting; unchanged permanent claims retain dedup, caps and uncertainty holds.

Every engine setting is declared once in `src/core/settings.py`, with its
type, default and bounds, and set in `.env`, which git does not track.
`.env.example` is the starting point for @thesimaximalist; its bounded settings
stay commented, at their default, so that an Account's `[limits]` holds.
What describes the Account rather than the engine (handle, language, Slots,
feeds, trusted hosts, relevance filter, network, niche and searches) lives in
`accounts/<BOT_ACCOUNT>/account.toml` ([Account](OPERATIONS.md#account)): its
`[limits]` may tighten an engine bound, never lift it, and `.env` wins over it.

The Account keeps `BOT_ACCOUNT=theaishrink` for its state namespace while its
handle is `thesimaximalist`; `previous_handles` includes `TheAIShrink`.
Its `[limits]` selects `FEED_SCROLL_PASSES=20`, `FEED_SWEEP_SCAN_LIMIT=160` and
`HOURLY_BREAK_MINUTES=0`: no daytime breaks, with sleep from midnight to 04:30
Toronto. The local `.env` also sets zero so its override cannot restore the old
ten-minute pauses. Other Accounts default to eight scrolls and no breaks.
Feed reads collect every viewport and stop after three with no new posts.
If explicitly enabled in another configuration, the legacy break setting controls
duration in six windows (hours 07, 10, 13, 16, 19 and 22); a repeatable account/day
plan starts each between minutes 35 and 50. Zero disables this entire plan.

The optional Account boolean `engagement_niche_only` defaults to false. The
live Account enables it: `niche.post` supplies AI/SI evidence and
`relevance.off_topic` rejects finance/crypto even alongside AI terms. Replies
check before generation and on the verified parent, likes read the actual
article before clicking, and watched reposts validate their source. Every
follow profile must match `niche.bio` without excluded terms, including seeds
and Engagers. Missing evidence refuses. The live profile, VIP-scan and pinned
lists and their `.env` overrides are empty; the Account's blocklist prevents
retired targets from being rediscovered or promoted.

The optional `auto_engage_handles` Account list defaults to empty. The live
Account sets only `elonmusk`, authorizing priority likes/reposts on his verified
new standalone originals across topics. The optional `reply_excluded_handles`
list also contains `elonmusk`, so no Reply job may answer him. Both lists validate,
lowercase and deduplicate handles; exclusions default to empty for other Accounts
and do not affect independent likes/reposts. Polling defaults to 20 seconds (floor 20), a 24-hour
lookback (never longer), and 20 posts from the first viewport (maximum 40).
The action dispatcher checks every two seconds (floor two), with four like/repost
attempts per dispatch by default. A watched Reply dispatcher with one generation
per turn is registered only when a watched author permits Replies. Normal watched
repost spacing is rechecked on the next dispatch rather than failure-backed-off.
`PRIORITY_WATCH_QUEUE_LIMIT` bounds each disposable handoff/dispatch queue to 80
newest originals by default. A slow model call cannot block the polling worker.
First-enable timestamps survive restarts. Browser and send turns prioritize
watched work, then other ready Replies, then routine work; ongoing transactions
finish first. The existing activity, content and publication limits still apply.
Both Home reads finish before ordinary feed Reply generation; watched discoveries
can generate independently while feed discovery continues.


The optional `publication_si_wording` boolean defaults to false. The live
Account enables it for Originals as well as Replies: drafting, editorial
review and the final write use SI / Super Intelligence in publication prose.
Source evidence and literal references remain unchanged.

Every Reply now requires its verified parent to be visibly liked before
composition. Existing likes need no new click; failed or unconfirmed likes
stop the Reply. Required likes for verified, admitted Replies are exempt from
`LIKE_BOT_DAILY_CAP`, so it cannot become a daily Reply cap. All confirmed likes
remain counted in the ledger; background likes stop at the existing total-like
threshold. `REPLY_LIKE_PARENT_PROB` is retired:
old values are still accepted so existing `.env` files load, but cannot disable
this requirement. No environment change is needed to adopt the policy at restart.

The optional Account boolean `reply_si_wording` defaults to false. The live
Account sets it to true: Reply prose uses SI / Super Intelligence while research
retains AI and SI aliases in `[searches]`, `[niche]` and `[relevance]`. This
preference applies to Replies, including prepared replies and final admission.
It preserves literal references and source evidence; it is not a `.env` setting.

The live Account also sets `english_only = true` (default false for other
Accounts). All Originals and Replies use English, including those to French
parents. It overrides `CONTENT_LANG_PRIMARY`, `FR_FORCED_REPLY_HANDLES` and
per-job language selection, always uses `voice_en.md`, and checks the final
outgoing text on every publication surface. French, mixed or unidentified
prose is refused; literal URLs and @handles do not decide the language.
For Replies up to 80 characters, a narrow English-word fallback also recognizes
clear short reactions, including affectionate and technical vocabulary. Every
word must be recognized; this can also resolve the shared English/French `on`
marker, but never explicit French/mixed prose or unknown words. Generic applause
and emoji-only text remain refused.

The optional Account boolean `standalone_replies_only` defaults to false for
other Accounts; the live Account sets it to true. It disables debate, replyback
and babysitter jobs and refuses conversation continuations at admission and in
the browser. `.env`, including `ENABLE_DEBATES`, cannot override it. Changing
this operator-owned policy requires an explicit operator request.

`previous_handles` is an optional list of valid X handles without `@`. Together
with the Account handle and the runtime `BOT_HANDLE`, it protects all known own
identities from Replies. The former identity remains included so preserved URLs stay recognizable. This list does not rename the
profile or migrate state. Replied status IDs are retained permanently for all
Accounts, with no configurable eviction limit.

- `main.py` reads `.env` once at start. A variable already set in the
  process environment wins over `.env`.
- A key `settings.py` does not know, or a value its type rejects (a switch
  takes `0` or `1`, a number a number), stops the start with a message
  naming the key; `main.py --dry-run` stops on the same keys. Credentials
  the model CLIs read (`*_API_KEY`, `OLLAMA_HOST`, `OPENAI_*`,
  `ANTHROPIC_*`...) may sit in `.env` for those subprocesses.
- A value past its floor or ceiling is brought back to the bound and logged
  as a `[SETTINGS]` warning.
- **Any change to a setting takes effect at the next restart.** Nothing
  re-reads `.env` while the bot runs, `DRY_RUN` included.

The reference at the bottom of this page is generated from the declarations:
after adding or changing one, run
`uv run python bin/configuration_doc.py --write`. `tests/core/test_settings.py`
fails while it is stale, and on any key this page names that the engine does
not know.


The Account's optional `editorial.use_reply_route` selects REPLY rather than
ORIGINAL for both Original draft and review (default false). The live Account
sets it true. Optional `searches.latest` adds first-hour Latest discoveries to
the existing rotating search budget. Optional `searches.creators` supplies
artist-work/progress queries for the bounded creator turn. `REPLY_DAILY_TARGET_MIN/MAX` are advisory
report values only; the live Account and local `.env` set 1500/1800. They change neither admission,
spacing, generation budgets nor the uncapped daily Reply policy.

The November 7 volume request retains
`MIN_SECONDS_BETWEEN_REPLIES=8` and `REPLY_JITTER_SECONDS=4` in the Account and
local `.env`, replacing the local 20/10 override. The engine floor stays eight.
Account and local `DIRECT_REPLY_MAX_PER_CYCLE=80` and
`FEED_SWEEP_MAX_REPLIES_PER_CYCLE=80` replace 40/40, and
`DIRECT_REPLY_QUERIES_PER_CYCLE=16` replaces twelve. These values persist every day.
`DIRECT_REPLY_PRIORITY_QUERIES_PER_CYCLE=4` reserves four grouped Latest searches
of `network.big_ai_hype` before ordinary buffered drafting. Returned authors must
match the queried group by status URL, be standalone AI/SI originals and be at
most 24 hours old (or the tighter configured source limit). These groups name
operator-designated major accounts, not observed follower counts.
The November 9 `DIRECT_REPLY_CREATOR_QUERIES_PER_CYCLE=2` reserves two first-hour
artist Latest searches after those reads; up to four admitted generation attempts
get a turn before ordinary drafting, within the direct-cycle budget even when
declined. The default is zero. This is a search intent, not verified authorship
or human identity, and no volume floor follows. Current creator URLs can be
retained for that turn within the same 400-source buffer, without extending expiry.
`DIRECT_REPLY_LATEST_QUERIES_PER_CYCLE=4` reserves four general first-hour Latest
searches; the remaining six go to Top. Each pool rotates separately, missing
pool capacity can backfill from another pool, and the total stays bounded. A
cycle may finish its Reply budget before every ordinary query runs.
`REPLY_PRIORITIZE_LARGE_ACCOUNTS=1` places the configured group first in ordinary
buffered Reply ordering. Like preference then applies within each group, with
author variety and observed parent views ordering comparable candidates.
At the existing buffer limit, configured major authors are retained first, then
the newest source IDs within each group; the disabled default retains newest
sources alone. Rediscovery can tighten an earlier source expiry, never extend it.
Unknown views are not zero; only the exact parent's analytics can provide them.
Other Accounts default to no major-author searches or ordering preference.
`REPLY_PREFERRED_MIN_LIKES=3` prefers strictly more than two observed likes,
without excluding otherwise eligible lower-liked or unknown-count sources.
Routine Top queries and first-hour Latest queries have no popularity floors;
the separate high-traction Top queries retain their floors.
Discovery budgets and admission checks still apply. Browser and
model work add time beyond the required gap, so settings cannot promise volume.
Repeated watched-parent Reply attempts double `PRIORITY_WATCH_REPLY_RETRY_SECONDS`
up to `PRIORITY_WATCH_REPLY_RETRY_MAX_SECONDS` (default and ceiling 900 seconds,
floor 20), or the configured initial delay if longer. Rediscovery does
not reset this process-local backoff; pruning the parent removes it. New watched
parents and independent like/repost retries are unaffected.

`REPLY_VOLUME_BOOST_DATE` optionally doubles those three discovery/generation
budgets on one Toronto date, written as `YYYY-MM-DD`; blank disables it and an
invalid date refuses startup. The local setting is blank now that 16/80/80 is
the persistent Account baseline, avoiding a second doubling.
An explicitly configured date still expires at midnight without reloading
settings or changing the file.
Explicit manual `max_replies` arguments remain exact. This changes neither
spacing, admission, scheduler concurrency nor the advisory daily targets.
`main.py --dry-run` and the startup log expose the effective budgets. Loading
a newly selected date still requires the Operator's next explicit restart.

Video configuration lives in `accounts/<BOT_ACCOUNT>/video.toml`. The live
Account uses thirteen 90-minute slots from 05:00 through 23:00 Toronto,
`scheduled_daily_cap=13`, `startup_on_boot=false`, `preferred_age_hours=72` and
`max_age_hours=17520` (730 days). X is an enabled source alongside Instagram,
TikTok, RedNote and Bilibili, with observed source views limited to 50,000.
Ordinary starts create no startup request. Publication still uses durable claims,
inspection, dedup and existing spacing. The [README](../README.md) links the
video pipeline guide and operating commands.

The live video configuration enables `auto_edit`, `bangers_only`, `ultra_bangers_only`,
`one_line_caption` and `adaptive_discovery`. It reads the account-local
`discovery_prompt_file`, `query_bank_file` and `discovery_memory_file` on research
passes; paths must resolve inside the Account folder. Source duration is bounded
by `source_max_duration_seconds=300`, the selected excerpt by `edit_max_seconds=120`.
`banger_min_score=88` retains the full editorial rubric. Ultra mode additionally
requires every editorial component at least 9/10, normalized editorial quality
at least 95/100, fit/entertainment 19/20, technical quality 14/15 and
`min_hook_score=9`. Engagement and freshness cannot raise the ultra quality score.
Ultra mode requires automatic editing and the ordinary banger gates. The original raw
ranking retains its unknown components. `discovery_calls_per_hour=3` is shared
across sources and still subject to daily Codex/request budgets. Platform weights
are 40/30/10/4/5/7/4 for Instagram/Bilibili/TikTok/RedNote/X/YouTube/Douyin;
unavailable/cooling providers are skipped. `ready_reserve_min=1` warns below the
existing `buffer_target=3`; it never waives eligibility. Matching X copies use
`x_max_views=50000` and `x_reach_max_age_seconds=21600`. Exact X source metrics
retain the tighter one-hour check. These settings create no extra publisher.

## Policy ceilings

The live Account disables news discovery and publication with `NEWS_ENABLED=0`
and `NEWS_AUTO_PUBLISH=0`; existing news history and uncertain claims remain.

`bin/run.sh` has a [launcher-only startup switch](OPERATIONS.md#start) (default
`0`, allowed `0`/`1`), passed as `main.py --startup-publications`. It does not enable
disabled news/video features or bypass their publication settings. It prioritizes
approved startup news and permits rearming an expired, never-attempted startup
video within the existing daily allowance. It is not an `.env` setting.

The current rules are in [EDITORIAL_POLICY.md](EDITORIAL_POLICY.md). These
hold whatever `.env` says:

| Rule | Where |
|---|---|
| Working hours 04:30–00:00 America/Toronto, DST aware | `active_hours.WAKE`, `BEDTIME`; `BOT_TIMEZONE` in `src/core/config.py` |
| `MIN_TARGET_POSTS_PER_DAY` 3, `TARGET_POSTS_PER_DAY` 6 | Constants in `src/core/config.py`; `config.post_targets()` caps both at the day's ceiling |
| `MAX_PROFILE_POSTS_PER_DAY` 8, combined ceiling of profile publications | Constant in `src/core/config.py`; the day's ceiling, `config.posts_ceiling()`, is the lower of it and `MAX_ORIGINALS_PER_DAY` |
| `MAX_ORIGINALS_PER_DAY` | Ceiling 8: the Account's `[limits]` or `.env` may lower it only |
| `MIN_SECONDS_BETWEEN_POSTS` | Floor 1200 (20 minutes): `.env` may lengthen it only |
| `POST_JITTER_SECONDS` | Floor 0: a negative jitter cannot shorten the spacing |
| Quotes | 0: `action_guard.can_post` refuses them |
| Reposts | Only exact standalone originals by `auto_engage_handles`; share the Originals' combined ceiling and spacing, including pending submissions |
| Replies per day | Unlimited: no setting caps them; `MIN_SECONDS_BETWEEN_REPLIES` (floor 8) plus `REPLY_JITTER_SECONDS` (floor 0) space them |
| `BLOCKLIST` | Constant in `src/core/config.py`, operator-managed |

The Debate turn, Reply spacing, like, follow, price-target and duplicate
settings, and `REPLY_MIN_CHARS`, carry the Operator's bounds of 2026-09-25
(issue #201), listed in
[EDITORIAL_POLICY.md](EDITORIAL_POLICY.md#bounds-on-volume-and-check-settings)
and in the Bounds column below. `BAN_SHORT_TERM_PRICE_TARGETS` has floor `1`:
`0` reads as `1`. `main.py --dry-run` prints each bounded setting's effective
value under `bounded_settings`, and the warnings under `settings_warnings`.

## Models and providers

The live operator configuration and `.env.example` (2026-11-01) set `AI_CLI=codex`,
`PROFILE_LLM_PROVIDER=codex`, `REPLY_LLM_PROVIDER=codex`, `REPLY_MODEL=gpt-6.1-sol`,
`PRIORITY_REPLY_MODEL=gpt-6.1-sol`, and `CODEX_REASONING_EFFORT=xhigh`.
`LLM_DISABLE_FALLBACK=1` keeps every route on Codex even during cached usage
lockouts: those calls return a rate-limit outcome without calling a different model. The engine defaults
below still apply to settings that the operator has not set.

- `AI_CLI` picks the primary provider, `codex` by default (also when blank);
  `PROFILE_LLM_PROVIDER` and `REPLY_LLM_PROVIDER` route the profile surfaces
  and the Replies, `codex` both; blank inherits `AI_CLI`. An unknown provider
  name fails every call it routes without running anything; the start logs it and `--dry-run`
  lists it under `unknown_llm_providers`.
- `LLM_DISABLE_FALLBACK` defaults to `1`. Enabling a fallback requires both
  `LLM_DISABLE_FALLBACK=0` and an explicit `LLM_FALLBACK_CLI` (`codex`, `gemini`
  or `ollama`). Unset means a failed call fails, Originals and Replies alike. Ignored,
  logged at start and listed by `--dry-run` under `ignored_llm_fallbacks`:
  `claude`, a CLI not installed, Ollama behind Ollama, or the primary itself
  without `LLM_FALLBACK_MODEL`. A fallback runs `LLM_FALLBACK_MODEL`, else
  `CODEX_FALLBACK_MODEL` or `GEMINI_FALLBACK_MODEL`.
- A Relation may override the provider with its installed CLI; the live
  Account has no Relation-specific providers. A codex primary
  under a cached usage lockout (`codex_lockout.json`) obeys the same explicit
  fallback settings as a newly failed call; it never selects Ollama implicitly.
- `CODEX_REASONING_EFFORT` sets `model_reasoning_effort` on every Codex
  invocation; blank keeps the CLI's own configured default. It does not
  change another provider or the operator's global Codex configuration.
- `CODEX_MIN_TIMEOUT_SECONDS` gives primary Codex calls a minimum of 300
  seconds by default, including Relations that requested 60 seconds. Set 0
  to keep caller/general deadlines. The primary ceiling remains 360 seconds;
  bedtime and breaks can shorten every call. Fallback budgets are unchanged.
  Codex emits JSON events; text drafting explicitly disables built-in web
  search, shell tools and apps, while the research route retains search.
- `NEWS_MODEL`, `REPLY_MODEL` and `PRIORITY_REPLY_MODEL` name the model of a
  CLI (codex, claude, gemini). Unset or blank, the call takes the default of
  the CLI it runs, from `MODEL_DEFAULTS` below. Ollama never reads them: it
  runs `EDITORIAL_OLLAMA_MODEL` for Originals and `OLLAMA_MODEL` for the
  rest, only when explicitly selected. `bin/run.sh` performs no model warm-up.
  Nor does OpenCode read these CLI model settings, nor a fallback.

## Retired keys

A key no code reads any more is not declared: a `.env` that still sets one
stops the start and names it. Delete the line. The few declared settings
that no longer have an effect are listed under
[No effect](#no-effect-remove-from-env) below. The lists of
keys retired by issues #107, #168 and #170, and the earlier configuration
tables, are in [HISTORY.md](HISTORY.md).

<!-- BEGIN settings reference: generated by bin/configuration_doc.py --write, do not edit -->

## Settings reference

Every setting `src/core/settings.py` declares, in declaration order. A value
past a bound is brought back to it and logged as a `[SETTINGS]` warning.

| Setting | Type | Default | Bounds | Description |
|---|---|---|---|---|
| `BOT_ACCOUNT` | str | `theaishrink` |  | Account the bot runs: the folder accounts/<name>/ holding its account.toml. |
| `BOT_HANDLE` | str | blank |  | X handle the bot runs, without @; the Account's handle unless set. |
| `MAX_REPLIES_PER_CYCLE` | int | `5` |  | Replies one reply cycle may ship. |
| `AI_CLI` | str | `codex` |  | Primary LLM provider: codex by default; other providers require explicit configuration. |
| `NEWS_MODEL` | str | unset: `MODEL_DEFAULTS` |  | CLI model for Originals; unset or blank, the default of the CLI called (MODEL_DEFAULTS). |
| `REPLY_MODEL` | str | unset: `MODEL_DEFAULTS` |  | CLI model for Replies; unset or blank, the default of the CLI called (MODEL_DEFAULTS). |
| `PRIORITY_REPLY_MODEL` | str | unset: `MODEL_DEFAULTS` |  | CLI model for priority Replies; unset or blank, the default of the CLI called (MODEL_DEFAULTS). |
| `PROFILE_LLM_PROVIDER` | str | `codex` |  | Provider for profile surfaces; blank inherits AI_CLI. |
| `REPLY_LLM_PROVIDER` | str | `codex` |  | Provider for Replies; blank inherits AI_CLI. |
| `GROK_REASONING_EFFORT` | str | `low` |  | Reasoning effort for the authenticated Grok CLI draft provider; independent of Codex effort. Replies use tools disabled in an isolated directory. |
| `DRY_RUN` | 0 or 1 | `0` |  | 1 logs every write instead of doing it; config.dry_run() reads it at call time. |
| `REPLY_REVIEW_ONLY` | 0 or 1 | `0` | floor `0` | Prepare Reply drafts for manual review and refuse all X writes. Local-only unless REPLY_MANUAL_DISCOVERY explicitly enables read-only scheduled discovery. |
| `REPLY_MANUAL_DISCOVERY` | 0 or 1 | `0` | floor `0` | Read-only source discovery and manual Reply drafting in four Toronto sessions; normally 20 attempts/session and 80/day, temporarily 50/session within an explicitly dated 200/day workload. Does not authorize X writes. |
| `REPLY_MANUAL_ORDINARY` | 0 or 1 | `0` | floor `0` | Require manual review/posting for ordinary Replies while retaining separately admitted watched-author actions. Uses restricted broad transport; never turns drafts into an automatic outbox. |
| `REPLY_CURATED_MODE` | 0 or 1 | `0` | floor `0` | Select established AI artists and sharp technical conversations; 100/day ceiling, inspected videos and scoped watched-author actions. Requires REPLY_INVITED_ONLY transport guards. |
| `REPLY_BROAD_DISCOVERY` | 0 or 1 | `0` | floor `0` | Feed and rotating artist/technical search discovery with source-bound Replies, at most 1500/day and five observed parent likes. Retains curated write restrictions, exact-source receipts and at least eight seconds between sends. |
| `REPLY_FOR_YOU_FIRST` | 0 or 1 | `0` | floor `0` | Prioritize For You discovery and recent engagement within broad Reply mode; ordinary sources expire after at most 60 minutes, including at final submission. Following and searches are secondary. |
| `REPLY_BROAD_MIN_FOLLOWERS` | int | `0` | floor `0` | Broad discovery: the author's profile must show at least this many followers before drafting (read once, kept six hours); 0 disables. The watched author and coach picks are exempt. Operator, 2026-12-05: "recent with account >2000 followers". |
| `REPLY_MIN_FOLLOWERS` | int | `5000` | floor `1000` | Verified author follower floor in curated mode; unknown counts refuse. |
| `REPLY_SHORT_MAX_CHARS` | int | `140` | floor `40`, ceiling `278` | Requested Reply character ceiling. Broad discovery additionally caps ordinary Replies at 260 characters, 50 words and three sentences, and watched Replies at 90 characters and 12 words; other curated modes cap ordinary Replies at 140; a lower configured value wins. Overlong drafts are refused, never cut mid-thought. |
| `REPLY_REQUIRE_PARENT_LIKE` | 0 or 1 | `0` | floor `0` | Require an observed like on the exact admitted parent before every Reply. Only the Reply transaction authorizes ordinary parent likes; unrelated likes remain disabled in restricted modes. |
| `REPLY_PARENT_LIKE_SHARE` | finite float | `1.0` | floor `0.0`, ceiling `1.0` | Share of Replies whose parent the bot likes first when REPLY_REQUIRE_PARENT_LIKE is on; a stable draw on the status ID, so retries make the same choice. 1 likes every parent. |
| `CURATED_WATCH_REPLIES_PER_DAY` | int | `3` | floor `0`, ceiling `1500` | Watched-author Replies within the Account's configured topics and overall Reply cap; includes uncertain submissions. |
| `CURATED_WATCH_REPOSTS_PER_DAY` | int | `3` | floor `0`, ceiling `1500` | Watched-author native repost ceiling including uncertain submissions. An explicit all-topic independent watched policy enables new originals without selective AI review. |
| `CURATED_WATCH_REPLY_MIN_SECONDS` | int | `21600` | floor `8` | Minimum gap between watched-author Replies, also subject to ordinary Reply spacing and jitter. |
| `CURATED_WATCH_REPOST_MIN_SECONDS` | int | `21600` | floor `60` | Minimum gap between watched-author reposts including uncertain submissions; independent repost spacing also applies. |
| `REPLY_INVITED_ONLY` | 0 or 1 | `0` | floor `0` | Restricted exact-source composition and own-receipt checks. Outside curated mode, explicit help/feedback requests only, at most 250/day and one per author/day, with other X writes disabled. |
| `REPLY_PUBLIC_REQUESTS` | 0 or 1 | `0` | floor `0` | In requested-Reply mode, also discover and answer explicit public requests for technical help or creative feedback; a mention is optional, a topic alone is insufficient. |
| `REPLY_REVIEW_DAILY_LIMIT` | int | `20` | floor `0`, ceiling `200` | Normal manual-review draft limit, including dismissed drafts; effective normal ceiling 80. An explicitly dated workload boost may temporarily allow up to 200. Zero disables drafts. |
| `REPLY_WORKLOAD_BOOST_START_DATE` | YYYY-MM-DD date or blank | blank |  | Fixed first Toronto calendar day of a temporary Reply workload; blank disables it. Restarts never move the start date. |
| `REPLY_WORKLOAD_BOOST_DAYS` | int | `4` | floor `1`, ceiling `4` | Number of Toronto calendar days in the dated workload boost; expiry is checked on every budget read without restart. |
| `REPLY_WORKLOAD_BOOST_TARGET` | int | `200` | floor `1`, ceiling `200` | Temporary advisory daily Reply target and ceiling within the explicitly dated workload window; no filler obligation. Normal limits resume after expiry. |
| `VIDEO_ENABLED` | 0 or 1 | `0` |  | Opt into isolated licensed-video workers and replace the main editorial schedule; defaults off. |
| `VIDEO_LIVE` | 0 or 1 | `0` |  | Permit video API uploads/posts after explicit activation; DRY_RUN still overrides. Defaults off. |
| `POST_ONLY` | 0 or 1 | `0` |  | Operator, 2026-11-24: start without any Reply, watched like or repost job, whichever launcher starts the bot; same as `main.py --post-only`. Videos only while the Operator is away. |
| `VIDEO_WITH_REPLIES` | 0 or 1 | `0` |  | Operator, 2026-11-23: run the video scheduler and its reserved, inspected video posts alongside the restricted Reply modes (invited, curated, broad), which otherwise disable every non-Reply publication. Manual review mode still refuses all writes; VIDEO_LIVE and every video gate still apply. |
| `VIDEO_CONFIG_FILE` | str | blank |  | Operator video TOML path; blank uses accounts/<BOT_ACCOUNT>/video.toml. |
| `VIDEO_CREDENTIALS_FILE` | str | blank |  | Private (mode 600) JSON credentials path for official X API user access; never a token value. |
| `NEWS_CONFIG_FILE` | str | blank |  | News worker TOML; blank uses the Account news.toml. NEWS_ENABLED adds it to normal bot startup. |
| `NEWS_WEBHOOK_URL` | str | blank |  | Optional HTTPS draft destination, used only when news delivery_adapter is webhook. |
| `NEWS_WEBHOOK_TOKEN` | str | blank |  | Optional bearer credential for the configured news draft webhook; never an X/email credential. |
| `NEWS_ENABLED` | 0 or 1 | `0` |  | Run hourly verified news discovery with the normal bot; independent of video mode. |
| `NEWS_AUTO_PUBLISH` | 0 or 1 | `0` |  | Explicit operator opt-in to publish verified main news picks through Safari. Backups remain drafts. |
| `NEWS_MIN_SECONDS_BETWEEN_POSTS` | int | `7200` | floor `1200` | Minimum gap between news publications, including uncertain attempts. |
| `MAX_ORIGINALS_PER_DAY` | int | `8` | floor `0`, ceiling `8` | Originals per Toronto day. |
| `MIN_SECONDS_BETWEEN_POSTS` | int | `1200` | floor `1200` | Minimum gap between two Profile publications. |
| `POST_JITTER_SECONDS` | int | `0` | floor `0` | Random delay added to the post spacing. |
| `MIN_SECONDS_BETWEEN_REPLIES` | int | `8` | floor `8` | Minimum gap between two Replies. |
| `ACTION_GAP_SECONDS` | int | `60` | floor `30` | Minimum gap between two actions on different posts: likes, Replies, reposts, quotes and follows share it. |
| `ACTION_GAP_JITTER_SECONDS` | int | `120` | floor `15` | Random delay added to the gap between two actions. |
| `MAX_REPLIES_PER_DAY` | int | `1400` | floor `0`, ceiling `1500` | Maximum Replies per Toronto day, including unresolved submissions; the explicit upper ceiling is 1500, with lower mode-specific limits retained. |
| `REPLY_ALL_DAY` | 0 or 1 | `0` | floor `0` | Allow Reply workers and required parent likes at all hours; stop requests and daily limits still apply. |
| `REPLY_JITTER_SECONDS` | int | `7` | floor `0` | Random delay added to the Reply spacing. |
| `FOLLOW_WHITELIST_ONLY` | 0 or 1 | `1` |  | Follow only whitelisted accounts. |
| `FOLLOWBACK_BYPASS_WHITELIST` | 0 or 1 | `1` |  | Let Follow-backs past the whitelist. |
| `FOLLOW_ENFORCE_RATIO` | 0 or 1 | `0` |  | Keep following under FOLLOW_RATIO_CEILING x followers. |
| `FOLLOW_RATIO_CEILING` | finite float | `0.8` |  | Following-to-followers ratio when the ratio is enforced. |
| `FOLLOW_TOTAL_CAP` | int | `300` | floor `0`, ceiling `3500` | Accounts followed in total. |
| `FOLLOW_GROWTH_MODE` | 0 or 1 | `0` |  | Untie the following ceiling from the followers count. |
| `FOLLOW_LOW_PHASE_CEILING` | int | `150` |  | Following ceiling while followers are under FOLLOW_LOW_PHASE_FOLLOWERS. |
| `FOLLOW_LOW_PHASE_FOLLOWERS` | int | `300` |  | Followers count that ends the low phase. |
| `MIN_SECONDS_BETWEEN_FOLLOWS` | int | `600` |  | Minimum gap between two follows. |
| `FOLLOW_SPACING_JITTER_SECONDS` | int | `300` |  | Random delay added to the follow spacing. |
| `MAX_FOLLOWS_PER_DAY` | int | `20` | floor `0`, ceiling `40` | Follows per day. Ceiling 40 since 2026-12-05 (Operator: "find relevant accounts to follow everyday like 10 to 20" plus follow-backs of big accounts that engage). |
| `CHURN_COOLDOWN_DAYS` | int | `30` |  | Days before an account followed or unfollowed may be touched again. |
| `FOLLOW_ACTION_JITTER_SECONDS` | int | `45` |  | Random pause around a follow action. |
| `BAN_SHORT_TERM_PRICE_TARGETS` | 0 or 1 | `1` | floor `1` | Refuse text carrying a short-term price target; always on. |
| `ENABLE_REPLY_SEARCH` | 0 or 1 | `0` |  | Schedule the search reply job (main.py, src/replies/reply_bot.py). |
| `CONTENT_LANG_PRIMARY` | str | `en` |  | Primary content language, en or fr (content_guard, editorial_bot); the Account's language unless set. |
| `DEBATE_MAX_TURNS_PER_AUTHOR_PER_DAY` | int | `4` | floor `0`, ceiling `4` | Debate turns per Engager per Toronto day. |
| `DUP_JACCARD_THRESHOLD` | finite float | `0.45` | ceiling `0.45` | Content-word Jaccard that makes an Original a duplicate. |
| `DUP_CONTAINMENT_THRESHOLD` | finite float | `0.6` | ceiling `0.6` | Content-word containment that makes an Original a duplicate. |
| `DUP_SHARED_BIGRAMS` | int | `3` | floor `1`, ceiling `3` | Shared content bigrams that make an Original a duplicate. |
| `DUP_TOPIC_WINDOW_HOURS` | finite float | `24.0` | floor `24.0` | Hours a post counts for the same-story check. |
| `DUP_TOPIC_SHARED_WORDS` | int | `3` | floor `0`, ceiling `3` | Content words shared with a same-entity post that make a same story. |
| `DUP_TEXT_WINDOW_HOURS` | finite float | `48.0` | floor `48.0` | Hours a post counts for the text-similarity checks. |
| `REPLY_MIN_CHARS` | int | `8` | floor `8` | Shortest Reply content_guard accepts; generic applause is still refused. |
| `RATIONED_SHAPE_WINDOW_HOURS` | int | `6` |  | Hours a rationed opener shape blocks its reuse. |
| `FOLLOWING_COUNT_OVERRIDE` | str | unset |  | Following count the ceiling uses instead of following_count.json; digits only. |
| `FOLLOW_MIN_FOLLOWERS` | int | `2000` |  | Followers a non-Engager needs to pass the follow quality gate. |
| `FOLLOW_REQUIRE_ENGLISH` | 0 or 1 | `1` |  | Refuse to follow a profile that does not read English. |
| `FOLLOW_REQUIRE_NICHE` | 0 or 1 | `1` |  | Refuse to follow a non-Engager whose bio is off-niche. |
| `HUMAN_TYPO_HANDLES` | str | blank |  | Comma-separated handles whose Replies get a human typo. |
| `BLANK_GRACE_AFTER_RESTART_SECONDS` | int | `120` |  | Seconds after a Safari restart when blank pages do not count. |
| `PROFILE_VISIT_ALLOWLIST` | str | blank |  | Comma-separated profiles the scraper may visit, besides our own; the Account's network.profile_visits unless set. |
| `NOTIFY_LIKE_REPLIES_COUNT` | int | `3` |  | Replies under our latest post the notify job likes. |
| `OLLAMA_MODEL` | str | `qwen3.6:35b-a3b` |  | Model used only when Ollama is explicitly selected and a call profile names none. |
| `OLLAMA_BASE_URL` | str | `http://localhost:11434` |  | HTTP endpoint used only when Ollama is explicitly selected. |
| `OLLAMA_NUM_CTX` | int | `32768` |  | Ollama context window, in tokens. |
| `OLLAMA_NUM_PREDICT` | int | `1800` |  | Tokens Ollama may generate per call. |
| `LLM_TIMEOUT_SECONDS` | int | `180` |  | Default model-call timeout, and Ollama's floor. |
| `LLM_FALLBACK_CLI` | str | blank |  | Fallback provider: codex, gemini or ollama; blank means none. |
| `LLM_DISABLE_FALLBACK` | 0 or 1 | `1` |  | 1 turns the fallback off whatever LLM_FALLBACK_CLI says; disabled by default. |
| `CODEX_REASONING_EFFORT` | str | blank |  | Codex reasoning effort (for example xhigh); blank keeps the CLI's configured default. |
| `CODEX_MIN_TIMEOUT_SECONDS` | int | `300` | floor `0`, ceiling `360` | Minimum primary Codex call budget, still cut short by sleep or breaks; 0 keeps the caller's timeout. |
| `LLM_FALLBACK_MODEL` | str | blank |  | Model of every fallback call; blank, the fallback CLI's own below. |
| `CODEX_FALLBACK_MODEL` | str | `gpt-5.4-mini` |  | Codex model as the fallback; blank means this default. |
| `GEMINI_FALLBACK_MODEL` | str | `gemini-2.0-flash` |  | Gemini model as the fallback; blank means this default. |
| `FR_FORCED_REPLY_HANDLES` | str | blank |  | Comma-separated handles whose posts always get French Replies; the Account's network.fr_forced_reply unless set. |
| `EDITORIAL_OLLAMA_MODEL` | str | `gemma4:31b` |  | Ollama model that drafts and reviews Originals. |
| `EDITORIAL_LLM_TIMEOUT_SECONDS` | int | `300` |  | Minimum timeout of an editorial model call. |
| `DIRECT_REPLY_MAX_AGE_MINUTES` | int | `7200` | floor `1` | Oldest post the search and feed-sweep Replies answer; For You first mode also enforces at most 60 minutes through submission. |
| `DIRECT_REPLY_INTERVAL_MINUTES` | int | `2` | floor `2` | Interval between search Reply cycles (the direct lane); in For You first mode the first search waits this interval so For You runs first. |
| `VIP_SCAN_HANDLES` | str | blank |  | Comma-separated accounts the direct_reply VIP scan answers; the Account's network.vip_scan unless set. |
| `DIRECT_REPLY_MAX_PER_CYCLE` | int | `3` | floor `0` | Replies one direct_reply cycle may ship; zero disables its scheduled generation. |
| `DIRECT_REPLY_QUERIES_PER_CYCLE` | int | `8` | floor `1` | Search queries one direct_reply cycle scrapes. |
| `DIRECT_REPLY_PRIORITY_QUERIES_PER_CYCLE` | int | `0` | floor `0`, ceiling `16` | Rotating Latest searches of the Account's big_ai_hype authors within the total search budget; zero disables this lane. |
| `DIRECT_REPLY_CREATOR_QUERIES_PER_CYCLE` | int | `0` | floor `0`, ceiling `16` | Rotating first-hour artist searches within the total read budget, after priority-author reads. Up to four generation attempts get an early turn within the cycle budget; zero disables this lane. |
| `DIRECT_REPLY_LATEST_QUERIES_PER_CYCLE` | int | `4` | floor `0` | First-hour Latest searches reserved within the total search budget after priority-author and creator searches; remaining capacity goes to Top, with bounded backfill. |
| `REPLY_PRIORITIZE_LARGE_ACCOUNTS` | 0 or 1 | `0` | floor `0` | Prefer the Account's configured big_ai_hype authors in ordinary buffered Replies, then like tiers, author variety and observed post views; no follower-count or eligibility claim. |
| `REPLY_VOLUME_BOOST_DATE` | YYYY-MM-DD date or blank | blank |  | Toronto date (YYYY-MM-DD) on which search, direct-cycle and per-feed Reply budgets double; blank disables it. Automatically expires at midnight; never changes pacing or admission. |
| `REPLY_DAILY_TARGET_MIN` | int | `0` | floor `0` | Advisory daily Reply target; never changes admission or pacing. |
| `REPLY_DAILY_TARGET_MAX` | int | `0` | floor `0` | Upper advisory daily Reply target; neither a cap nor a quota to fill. |
| `REPLY_CANDIDATE_BUFFER_LIMIT` | int | `400` | floor `1`, ceiling `1000` | Unprocessed source posts retained per search/feed lane in memory; no posting claims. |
| `REPLY_CANDIDATE_BUFFER_TTL_SECONDS` | int | `1800` | floor `60`, ceiling `3600` | Maximum time an unused source stays buffered; source freshness may expire sooner. |
| `REPLY_RECENT_MEMORY_COUNT` | int | `100` | floor `20`, ceiling `200` | Confirmed Replies checked for repeated wording; prompt includes a compact older-pattern summary. |
| `REPLY_PREFERRED_MIN_LIKES` | int | `2` | floor `0`, ceiling `1000` | Prefer candidates with at least this many observed likes; never an eligibility floor. Zero disables the preference. |
| `ENABLE_DEBATES` | 0 or 1 | `1` |  | Let the debate job answer mentions; read at each cycle. |
| `DEBATE_MAX_PER_CYCLE` | int | `3` |  | Debate Replies one debate cycle may ship. |
| `DEBATE_MAX_AGE_HOURS` | finite float | `24.0` |  | Oldest mention the debate job answers. |
| `BABYSIT_WINDOW_MINUTES` | finite float | `60.0` |  | Age of the latest post under which the babysitter sweeps replybacks. |
| `FEED_SWEEP_SCAN_LIMIT` | int | `80` | floor `1` | Posts the feed sweep scrapes per feed. |
| `REPLY_MIN_LIKES` | int | `0` | floor `0` | Required observed parent likes before generation and again before submission; missing counts refuse when enabled. |
| `FEED_SWEEP_INTERVAL_MINUTES` | int | `8` | floor `1` | Interval between feed discovery and Reply cycles; For You runs first when configured, otherwise both feeds are scanned. Overlapping cycles coalesce. |
| `FEED_FOLLOWING_EVERY_CYCLES` | int | `10` | floor `2` | In For You first mode, read Following only after this many For You cycles, after its drafting turn; no Following read on startup. |
| `FEED_SCROLL_PASSES` | int | `8` | floor `1`, ceiling `40` | Maximum scrolls per verified Home feed; collect each viewport before scrolling. |
| `HOURLY_BREAK_MINUTES` | int | `0` | floor `0`, ceiling `10` | Scheduled break length every three waking hours; 0 disables breaks. |
| `SKIP_SLEEP_NIGHT_DATE` | YYYY-MM-DD date or blank | blank |  | Explicit Toronto evening date (YYYY-MM-DD) whose following midnight-to-wake sleep is skipped once. Blank disables; stop requests still win. |
| `AWAKE_72H_START` | ISO timestamp with timezone or blank | blank |  | Explicit timezone-aware start of one awake window, `AWAKE_WINDOW_HOURS` long. Restarts never extend it; blank disables. |
| `AWAKE_WINDOW_HOURS` | int | `72` | floor `1`, ceiling `168` | Length of the awake window that starts at `AWAKE_72H_START`, in elapsed hours (2026-12-13, Benoit: "for the next 5 days all day all night"). |
| `PRIORITY_WATCH_INTERVAL_SECONDS` | int | `20` | floor `5` | Poll watched authors independently of generation; five seconds supports the selective first-minute path. Browser transactions can delay discovery; this is not a delivery guarantee. |
| `PRIORITY_WATCH_NOTIFICATIONS` | 0 or 1 | `0` | floor `0` | Read watched-author status links from X notifications on each watch poll, then verify new exact originals for independent likes/reposts and any permitted Replies. |
| `MEME_REPOST_ENABLED` | 0 or 1 | `0` | floor `0` | Allow visually reviewed funny AI video reposts discovered by existing scans. |
| `MEME_REPOST_DAILY_CAP` | int | `2` | floor `0`, ceiling `20` | Maximum reviewed AI video reposts per Toronto day; uncertain sends hold further reposts. |
| `MEME_REPOST_MIN_LIKES` | int | `0` | floor `0` | Optional exact-parent like floor for AI video reposts; zero imposes no popularity requirement. |
| `MEME_REPOST_MIN_VIEWS` | int | `0` | floor `0` | Optional exact-parent view floor for AI video reposts; zero imposes no popularity requirement. |
| `MEME_REPOST_INTERVAL_MINUTES` | int | `30` | floor `30` | Minimum spacing between confirmed AI video reposts. |
| `PRIORITY_WATCH_DISPATCH_SECONDS` | int | `2` | floor `2` | Check discovered watched posts for independent action and Reply work. |
| `PRIORITY_WATCH_QUEUE_LIMIT` | int | `80` | floor `1`, ceiling `200` | Maximum discovered watched originals retained in process memory, newest first. |
| `PRIORITY_WATCH_ACTIONS_PER_CYCLE` | int | `4` | floor `1`, ceiling `8` | Maximum independent like/repost attempts per watch action dispatch. |
| `PRIORITY_WATCH_REPLY_RETRY_SECONDS` | int | `60` | floor `20` | Initial watched Reply retry delay; repeated attempts double to the configured maximum or this value if longer. Permanent claims still govern admission. |
| `PRIORITY_WATCH_REPLY_RETRY_MAX_SECONDS` | int | `900` | floor `20`, ceiling `900` | Maximum repeated watched Reply cooldown; never shortens the initial retry delay. |
| `PRIORITY_WATCH_MAX_AGE_HOURS` | int | `24` | floor `1`, ceiling `24` | Maximum age of new watched originals; never before the watch was first enabled. |
| `PRIORITY_WATCH_SCAN_LIMIT` | int | `20` | floor `1`, ceiling `40` | Recent standalone originals collected per watched handle. |
| `PRIORITY_WATCH_REPLY_WINDOW_SECONDS` | int | `60` | floor `30`, ceiling `300` | Selective watched actions and Replies are attempted only this long after the original's own timestamp (the Operator's local setting is 120 since 2026-11-25: within two minutes); late work is discarded. A goal, not a delivery guarantee. |
| `VIDEO_SHARE_ENABLED` | 0 or 1 | `0` |  | Post reviewed viral AI videos found on X through the video's own Post Video menu, with a two to four word take, inside VIDEO_SHARE_WINDOWS (Operator's coach, 2026-11-25). |
| `VIDEO_SHARE_WINDOWS` | str | `08:00-09:00=5,12:00-13:00=3,17:00-18:00=6,21:45-22:30=2` |  | Toronto windows and the most video shares in each, as HH:MM-HH:MM=count separated by commas. Opportunities, never a quota. |
| `VIDEO_SHARE_DAILY_CAP` | int | `16` | floor `0`, ceiling `24` | Most video shares per Toronto day, uncertain submissions included. |
| `VIDEO_SHARE_MIN_LIKES` | int | `500` | floor `0` | Observed likes a video post needs on its own page before it is reviewed. |
| `VIDEO_SHARE_SPACING_MINUTES` | int | `10` | floor `5`, ceiling `120` | Minutes between two video shares, and between a share and our own latest video post. |
| `VIDEO_SHARE_REQUIRE_CAST` | 0 or 1 | `0` |  | Share only a clip whose creator text or legible captions name one of the people in the Account's video taste (Operator, 2026-11-25: a burger gag with none of them "was not the case"). |
| `VIDEO_SHARE_MAX_AGE_HOURS` | int | `36` | floor `1`, ceiling `72` | A video post older than this is not shared. |
| `CREATIVE_ENABLED` | 0 or 1 | `0` |  | Studio posts (Operator, 2026-12-04): Grok Imagine clips made in the signed-in Safari session and posted through Grok's own Post to X button, short takes quoting fresh AI news posts, and Grok Imagine responses quoting new originals of the watched author. Slots and searches live in the Account's creative.toml. |
| `CREATIVE_IMAGINE_PER_DAY` | int | `6` | floor `0`, ceiling `30` | Most Grok Imagine studio posts per Toronto day, uncertain sends included (Operator, 2026-12-04: "at least 5 grok imagine posts per day"; 2026-12-07: "I want every day series on grok imagine", "push really really hard today for a lot of responses and new posts and views": ceiling 30). Each slot is an opportunity, never filler. |
| `CREATIVE_IMAGINE_PAUSED_UNTIL` | str | blank |  | Toronto date (YYYY-MM-DD) before which no Grok Imagine clip starts or posts (kinds imagine and watch: slots, the watched author's clips, the Operator's queued ideas); blank: no pause (Operator, 2026-12-09: "pause grok imagine until Sunday then do things to the level of [our October 6 WoW Forever post] once a day"). |
| `CREATIVE_NEWS_PER_DAY` | int | `4` | floor `0`, ceiling `8` | Most AI news takes per Toronto day, uncertain sends included. |
| `CREATIVE_WATCH_PER_DAY` | int | `8` | floor `0`, ceiling `20` | Most Grok Imagine responses to the watched author per Toronto day, uncertain sends included. |
| `CREATIVE_MAX_POSTS_PER_DAY` | int | `18` | floor `0`, ceiling `60` | Most studio posts of every kind per Toronto day, uncertain sends included (ceiling 60 from 2026-12-07, the Operator's daily series). |
| `FACESWAP_ENABLED` | 0 or 1 | `0` |  | Face swaps (Operator, 2026-12-05): viral clips with one or two big, clear faces remade on redothat.ai with Elon, Trump, Jensen or Dario, reviewed and posted with the original's caption plus the name. Queries and profiles live in the Account's creative.toml. |
| `FACESWAP_PER_DAY` | int | `6` | floor `0`, ceiling `20` | Most face-swap posts per Toronto day, uncertain sends included (Operator, 2026-12-05: "lets do 5 to 10 face swap a day"); they share the studio spacing and ceiling. |
| `FACESWAP_IN_FLIGHT` | int | `2` | floor `1`, ceiling `6` | Remakes rendering on redothat.ai at once; a new one starts as soon as fewer run (Operator, 2026-12-05: "always have one running"). A render takes 20 to 60 minutes. |
| `FACESWAP_STARTS_PER_DAY` | int | `24` | floor `0`, ceiling `96` | Remakes started on redothat.ai per Toronto day, failed renders included (Operator, 2026-12-05: "maybe find 20 a day or something minimum"; the tool is still in testing, so only reviewed ones are posted). |
| `REPLY_GIF_SHARE` | finite float | `0.0` | floor `0.0`, ceiling `1.0` | Share of ordinary Replies sent with a GIF from X's own picker, a stable draw on the status ID (Operator, 2026-12-05: "sometimes reply with a GIF, like maybe 30% of the time"). Best effort: a Reply ships without the GIF when the picker fails. |
| `GROWTH_FOLLOW_ENABLED` | 0 or 1 | `0` |  | The growth routine (Operator, 2026-12-05): follow relevant big AI accounts and big or verified accounts that liked or reposted our posts, then like and answer their pinned post and like one other recent post. Every follow cap still applies. |
| `GROWTH_FOLLOWS_PER_DAY` | int | `15` | floor `0`, ceiling `20` | Relevant accounts the growth routine picks a day, spread evenly from 07:00 to 21:30 Toronto (Operator: "10 to 20 the best ones ... at different time of the day"). |
| `FOLLOWBACK_BIG_PER_DAY` | int | `15` | floor `0`, ceiling `20` | Big or verified accounts that liked or reposted our posts the growth routine follows back a day. |
| `FOLLOWBACK_BIG_MIN_FOLLOWERS` | int | `1000` | floor `0`, ceiling `1000000` | Followers a verified account that engaged with our posts needs for a follow-back; an unverified one needs FOLLOW_MIN_FOLLOWERS. |
| `FOLLOWBACK_SCAN_MINUTES` | int | `30` | floor `10`, ceiling `240` | Minutes between two reads of who liked and reposted our recent posts. |
| `QUOTE_THANKS_ENABLED` | 0 or 1 | `0` |  | Operator, 2026-12-05: "please reply to people quote retweeting my bangers and like it bro". Each quote of one of our posts of the last 36 hours is liked and answered once (the ordinary Reply pipeline and its final checks). |
| `QUOTE_THANKS_PER_CYCLE` | int | `3` | floor `1`, ceiling `10` | Quotes of our posts liked and answered per five-minute turn. |
| `QUOTE_SCAN_MINUTES` | int | `20` | floor `5`, ceiling `240` | Minutes between two reads of one of our posts' quotes list; the most viewed posts are read first, two lists a turn. |
| `GROWTH_MINUTES` | int | `10` | floor `5`, ceiling `60` | Minutes between two growth routine turns; one account at most per turn. |
| `CREATIVE_LIFE_PER_DAY` | int | `0` | floor `0`, ceiling `6` | Most short funny everyday-life posts in the persona's voice per Toronto day (Operator, 2026-12-05: "Bring posts funny like 'Bought gta6 for my sons today ...'"). |
| `CREATIVE_STARTUP_IMAGINE` | 0 or 1 | `0` |  | One Grok Imagine post right after each start, outside the slots, still under the daily ceilings and the 40-minute spacing (Operator, 2026-12-05: "1 grok imagine ... directly when we start"). |
| `FACESWAP_FRAME_CHECK` | 0 or 1 | `0` |  | Before a searched clip goes to redothat, read its opening frame (X's video poster) with the review model and skip a poor or unsafe face-swap source (Operator, 2026-12-07: "For ReDoThat we going to need better ones"). Links sent in the lab group skip it. |
| `FACESWAP_BEST_START` | 0 or 1 | `0` |  | Start each face-swap clip at the first second where redothat's face floor holds (bin/redothat_start.sh, yt-dlp and the redothat clone, ~/redothat-work/redothat by default), with '#t=' on the link. |
| `FACESWAP_MAX_SECONDS` | int | `30` | floor `5`, ceiling `120` | Longest clip a face swap starts on, read on redothat before Start (Operator, 2026-12-05: "only pick videos up to 30seconds max"). |
| `FACESWAP_RECIPE` | str | blank |  | redothat recipe the face-swap job starts on, by its whole name on step 3 (its newest version). Blank: Auto, then Viggle on its refusal (2026-12-13: Ref2VA with Kaia's settings and the guard's seam, tail, stranger and veil checks). |
| `FACESWAP_REPORT_MINUTES` | int | `30` | floor `10`, ceiling `240` | Minutes between the lab group's report of today's five best face-swap posts (views, likes, replies, reposts). |
| `FACESWAP_MIN_RATING` | int | `7` | floor `1`, ceiling `10` | A face-swap remake is posted only when the frame review rates it this high out of 10 (Operator, 2026-12-05: a semi-failed swap "we may or may not post it, you have to give it a rating on /10 and if you think we should post we post"). |
| `FACESWAP_LIKENESS_MIN` | finite float | `0.0` | floor `0.0`, ceiling `1.0` | A face-swap remake is posted only when the face looks like its person: the median, over samples with a face of 60 px or more, of the best face's ArcFace likeness to the person's portrait (state/<account>/portraits/<person>.png or .jpg; bin/faceswap_likeness.py). 0 turns the check off. Benoit, 2026-12-10, 18:07, on a 7/10 Elon remake: "we don't recognize Elon" (it measured 0.38; the posted 8/10 remakes 0.55 to 0.78, failed swaps near 0). |
| `FACESWAP_LIKENESS_LOST_SECONDS` | finite float | `1.0` | floor `0.0`, ceiling `30.0` | With the likeness check on (FACESWAP_LIKENESS_MIN), a face-swap remake is not posted when this many seconds of samples in a row, each with a face, measure under the person's floor, whatever the median says; 0 off. 2026-12-13: three takes of Trump on our pizza post lost him for 1 to 2.5 s at a time (the source's Elon showing through, or a generic face), while every remake posted since December 10 dips 0.5 s at most. |
| `FACESWAP_FOLLOW_MIN` | finite float | `0.0` | floor `0.0`, ceiling `1.0` | Share of a face-swap remake's samples that must still show its source clip's scene (colour or shape match of 0.5 or more against some moment of the source) for it to post; 0 off. 2026-12-11: every remake of December 9 to 11 kept 98% to 100%, a Ref2VA render that left the clip for the profile's portrait kept 49%. |
| `BANGER_FACTORY_ENABLED` | 0 or 1 | `0` |  | Daily Banger Factory (2026-12-14): from 06:00, read the operator's existing ChatGPT task result, check the ZIP, and post the qualifying videos on the day's slots. Off leaves the reply bot unchanged. |
| `BANGER_FACTORY_ROOT` | str | blank |  | Folder for the factory inbox, processing, ready, published, failed, logs and state.db. Empty uses ~/BangerFactory. The media stays outside the repo. |
| `BANGER_CHATGPT_CHAT` | str | blank |  | ChatGPT conversation to open in the signed-in Safari session for the morning ZIP. Empty: the factory does not browse. It never types or starts a task. |
| `BANGER_CHATGPT_TASK` | str | `Daily Banger Factory` |  | Name of the ChatGPT scheduled task whose latest ZIP the factory downloads. The factory does not start a second task. |
| `BANGER_PER_DAY` | int | `10` | floor `0`, ceiling `10` | Most factory videos posted on one Toronto day, uncertain uploads included. Fewer qualifying files means fewer posts. |
| `BANGER_CHECK_MINUTES` | int | `15` | floor `5`, ceiling `60` | Minutes between looks for today's ChatGPT ZIP when it is not in yet. A look never starts a generation. |
| `BANGER_MIN_GAP_MINUTES` | int | `20` | floor `10`, ceiling `120` | Minutes after a factory post before the next one can go out, so a late queue cannot publish in a burst. |
| `BANGER_LATE_GRACE_MINUTES` | int | `15` | floor `0`, ceiling `60` | A slot this many minutes in the past can still be used. Older ready videos move to the next free slot or are skipped. |
| `TELEGRAM_FACESWAP_TOKEN` | str | blank |  | Bot token of the face-swap lab's Telegram bot (Operator, 2026-12-05): it reports every remake to the Operator and Pierre's group, with the video, its rating and the review, and takes their links and notes. Empty: no Telegram. |
| `POST_CLEANUP_ENABLED` | 0 or 1 | `0` |  | Delete a new post of ours that has too few views after a while (Operator, 2026-12-05: "when we do a new post with this bot, if it does less than 1000 views in 8hours, delete it, otherwise leave it"). Only the bot's own studio and face-swap posts made after the rule started; never Replies or the pinned post. |
| `POST_CLEANUP_MANUAL` | 0 or 1 | `0` |  | The view rule also judges the posts made by hand on the profile from the moment it is on (Operator, 2026-12-06: "you should delete even the manual posts if they dont meet the 1k views in 16hours"); Replies and the pinned post never. |
| `X_PAGE_LOADS_PER_15_MIN` | int | `85` | floor `0`, ceiling `100` | X page loads (each one boots X's web app, which asks account/settings.json) the bot may open in any 15 minutes; X answers this account 100 (read live, 2026-12-09), past which every X page stays on its black splash. Others using the account's X session in Safari share the 100. |
| `X_SEARCHES_PER_15_MIN` | int | `44` | floor `0`, ceiling `50` | X searches (search pages and quote lists) the bot sends in any quarter of an hour; X answers this account 50 (read live 2026-12-09). The watched author's search may use all of them, a Reply search all but ten, a routine search all but twenty; past it a search waits instead of coming back empty. |
| `X_BACKGROUND_READS` | 0 or 1 | `0` |  | A Reply's exact-source read and a one-screen X search run in a hidden Safari tab of their own instead of waiting for the front tab (2026-12-07); a read that finds nothing there is done in the front tab as before. |
| `X_READER_TAB` | 0 or 1 | `0` |  | A hidden read of a post or a profile moves one kept hidden X tab to its page inside X's app instead of opening a tab of its own, so it takes none of X's 100 app loads a quarter of an hour (2026-12-09); searches still open their own tab. |
| `POST_CLEANUP_DAY_TIMES` | str | `11:00,15:00,19:00,23:00` |  | Toronto times of the day passes of the view rule (Operator, 2026-12-07: "delete the posts of the day that are low quality with low views ... Do this periodically 3 to 4 times a day"); each pass runs once, within two hours of its time. |
| `POST_CLEANUP_DAY_HOURS` | int | `3` | floor `2`, ceiling `12` | A post of the day is judged by a day pass only from this many hours after it went out. |
| `POST_CLEANUP_DAY_VIEWS_PER_HOUR` | int | `0` | floor `0`, ceiling `1000` | A day pass deletes a post of the day under this many views per hour of its age (capped at POST_CLEANUP_MIN_VIEWS); 0 turns the day passes off. |
| `POST_CLEANUP_HOURS` | int | `16` | floor `1`, ceiling `72` | Hours after a new post when its views are read once to keep or delete it. |
| `POST_CLEANUP_MIN_VIEWS` | int | `1000` | floor `1`, ceiling `1000000` | A new post with fewer views than this at POST_CLEANUP_HOURS is deleted. |
| `CREATIVE_MIN_GAP_MINUTES` | int | `40` | floor `15`, ceiling `240` | Minutes between two studio posts, uncertain sends included. |
| `CREATIVE_WATCH_GAP_MINUTES` | int | `10` | floor `5`, ceiling `120` | Minutes a watched-author response keeps from the latest studio post, so it can answer fast. |
| `CREATIVE_IMAGINE_SECONDS` | int | `15` | floor `6`, ceiling `15` | Grok Imagine clip length for studio posts: 6, 10 or 15 seconds (Operator, 2026-12-04: "you can do 15 seconds video"). |
| `CREATIVE_WATCH_SECONDS` | int | `10` | floor `6`, ceiling `15` | Grok Imagine clip length for a watched-author response: 6, 10 or 15 seconds; shorter clips answer faster. |
| `CREATIVE_60FPS` | 0 or 1 | `0` |  | Every Grok Imagine clip is made in Agent mode, converted by the Agent with ffmpeg to 1080p at 60 frames per second, and posted only once one of its videos measures 50 fps or more; a clip that never does is not posted (Operator, 2026-12-05: "make sure they all high quality 60 fps", "fully 60 fps"). The dances carry their song. Off: clips come from Video mode at 24 fps. |
| `CREATIVE_STILL_FIRST` | 0 or 1 | `0` |  | Before a Grok Imagine Agent clip, ChatGPT in Safari draws its opening frame and the Agent animates from it (Operator, 2026-12-06: "use chat gpt to generate pictures first to help you"); a clip whose still fails starts from its storyboard alone. |
| `CREATIVE_REVIEW` | 0 or 1 | `0` |  | An agent rates each 60 fps Grok Imagine clip from its frames and its dialog (transcribed on the Mac) before it posts; a clip rated under CREATIVE_MIN_RATING, or saying a line twice, is made once more from a storyboard rewritten from the review, and dropped (kept in the records) when the second one fails too (the Operator, 2026-12-06: "Please have an agent reviewing the grok imagine video before posting"). |
| `CREATIVE_MIN_RATING` | int | `6` | floor `1`, ceiling `10` | A reviewed Grok Imagine clip posts only from this rating out of 10 (6: the review rated the Operator's "This one was good" clip of 2026-12-06 6/10, and his "trash" one 5/10 with a line said twice). |
| `CREATIVE_BEST_OF_DAY_AT` | str | blank |  | Toronto time (HH:MM) from which, when fewer Grok Imagine clips posted today than CREATIVE_IMAGINE_PER_DAY and none is rendering, the day's best clip the review turned down only for its rating (CREATIVE_BEST_OF_DAY_MIN or more) posts. Blank: off. Benoit, 2026-12-10, 22:26: "let's post the Best 2 grok imagine you have per Day" (none had posted that day, every clip under the bar of 8). |
| `CREATIVE_BEST_OF_DAY_MIN` | int | `6` | floor `0`, ceiling `10` | Lowest review rating out of 10 a clip turned down for its rating may post at CREATIVE_BEST_OF_DAY_AT. |
| `CREATIVE_RENDERS_IN_FLIGHT` | int | `1` | floor `1`, ceiling `4` | Agent clips rendering at once; a new one starts only below this. One at a time: a clip's 60 fps version is told apart from another clip's only by coming after it started. |
| `CREATIVE_RENDER_CHECK_SECONDS` | int | `150` | floor `60`, ceiling `900` | Seconds between two looks at a clip still rendering on Grok's side. |
| `CREATIVE_RENDER_TIMEOUT_MINUTES` | int | `50` | floor `15`, ceiling `180` | An Agent clip not ready at 60 fps this long after its start is given up, never posted. |
| `CREATIVE_WATCH_MAX_AGE_MINUTES` | int | `45` | floor `5`, ceiling `240` | A watched-author original older than this gets no Grok Imagine response. |
| `COACH_CHAT_URL` | str | blank |  | The Operator's coach (a Grok bot in X chat) whose half-hourly reports the bot follows (2026-12-04): its picked posts are answered with its lines through the ordinary Reply checks, its post ideas go to the studio. Blank: no coach. |
| `COACH_READ_MINUTES` | int | `15` | floor `5`, ceiling `60` | Minutes between two reads of the coach chat; between reads the coach job keeps doing the newest report's Replies and Likes, a bounded number a turn. |
| `COACH_REPLIES_PER_REPORT` | int | `8` | floor `0`, ceiling `30` | Most of the coach's ready Replies sent in one turn of the coach job (a comment answer or a big post); the rest wait for the next turns. |
| `COACH_LIKES_PER_RUN` | int | `20` | floor `0`, ceiling `60` | Most likes the coach job gives in one turn to the posts and comments the coach's report lists (2026-12-08); a Reply's own like before it is not counted here. |
| `COACH_VERBATIM` | 0 or 1 | `0` |  | The coach's ready Reply line is sent as written instead of being redrafted in our voice (Operator, 2026-12-08: "you click on reply it will reply the person you will just have to click submit"); every final text rule still applies. |
| `COACH_EXTRA_POSTS_PER_DAY` | int | `3` | floor `0`, ceiling `8` | Studio posts a day made from the coach's ideas: its text posts and credited quotes, each posted through its own button, and as many extra Grok Imagine clips between the studio's own slots; the studio's ceilings and spacing still apply. |
| `THANKS_HEART_FOLLOW_UPS` | 0 or 1 | `1` |  | Operator, 2026-12-04: "we post something they reply on it we reply on their reply then if they reply we just heart it". A reply to one of our Replies is liked once, never answered. |
| `THANKS_PER_CYCLE` | int | `3` | floor `1`, ceiling `10` | Maximum thank-you Replies to commenters per three-minute cycle; ordinary Reply spacing and the daily ceiling still apply. |
| `THANKS_HOT_MINUTES` | int | `30` | floor `0`, ceiling `120` | After one of our video posts, comments are read every minute for this long and every one may be answered (X rewards early back and forth); afterwards every three minutes. |
| `THANKS_MAX_AGE_HOURS` | int | `24` | floor `1`, ceiling `72` | A comment on one of our posts older than this is no longer answered. |
| `THANKS_POST_SCAN_MINUTES` | int | `15` | floor `5`, ceiling `240` | Each of our commented posts has the replies under it read at most this often for comment answers (2026-12-05). |
| `PRIORITY_WATCH_MAX_REPLIES` | int | `1` | floor `1`, ceiling `2` | Maximum Reply generations per dispatch; one selects the newest parent again after each generation. |
| `PRIORITY_WATCH_CATCHUP_SCROLLS` | int | `3` | floor `0`, ceiling `5` | Collect each search viewport on the first poll and every fifteen minutes; zero disables bounded catch-up. |
| `PRIORITY_REPOST_MIN_SECONDS` | int | `60` | floor `60` | Minimum gap for independently authorized watched reposts, including uncertain attempts. |
| `PRIORITY_QUOTE_DAILY_CAP` | int | `2` | floor `0`, ceiling `3` | Maximum selective watched quote posts per Toronto day when the Account opts in; pending sends count. |
| `PRIORITY_QUOTE_INTERVAL_MINUTES` | int | `240` | floor `240` | Minimum interval between selective watched quotes, including uncertain sends. |
| `FEED_SWEEP_MAX_REPLIES_PER_CYCLE` | int | `8` | floor `0` | Reply generations one feed sweep may run per feed; zero disables generation. |
| `FEED_SWEEP_HARVEST_MIN_LIKES` | int | `100` |  | Likes that add a feed post's author to dynamic_accounts.json. |
| `PINNED_TRACKED_HANDLES` | str | blank |  | Comma-separated handles the curator always tracks first (account_curator); the Account's network.pinned_tracked unless set. |
| `CURATOR_WINDOW_DAYS` | int | `14` |  | Days of engagement log the curator scores. |
| `CURATOR_TRACKED_MAX` | int | `40` |  | Earned accounts the curator tracks, pinned ones aside. |
| `CURATOR_MIN_ENGAGEMENTS` | int | `3` |  | On-lane engagements an author needs to be tracked. |
| `CURATOR_DISCOVERED_PER_DAY` | int | `3` |  | Accounts the curator may add to the whitelist discovered tier per day. |
| `CURATOR_DISCOVERED_MAX` | int | `50` |  | Accounts the whitelist discovered tier holds at most. |
| `CURATOR_PROMOTE_MIN_ENGAGEMENTS` | int | `5` |  | On-lane engagements an author needs to be promoted to the whitelist. |
| `PIN_MIN_LIKES` | int | `2` |  | Likes an own post needs before pin_job may pin it. |
| `PIN_MAX_AGE_DAYS` | int | `7` |  | Days after which a pin no longer defends its slot with the 1.3x rule. |
| `LIKE_TOP_TAB_PROBABILITY` | finite float | `0.55` |  | Probability like_job searches the Top tab instead of Live. |
| `LIKE_BOT_PER_CYCLE` | int | `10` | floor `0`, ceiling `10` | Search posts like_job hands to like_tweet per cycle. |
| `LIKE_BOT_DAILY_CAP` | int | `500` | floor `0`, ceiling `500` | Daily background-like threshold; required Reply-parent likes are exempt. like_job also counts UNCONFIRMED clicks. |
| `LIKE_BOT_CYCLE_SECONDS` | finite float | `30.0` |  | Seconds after taking the Safari lock past which like_job starts no like. |
| `FOLLOWBACK_CAP` | int | `8` | floor `0`, ceiling `8` | Follow-back attempts per followback_job cycle. |
| `ENABLE_FOLLOW_ENGAGERS` | 0 or 1 | `1` |  | Run follow_engagers_job. |
| `FOLLOW_ENGAGERS_PER_DAY` | int | `10` | floor `0`, ceiling `10` | Engagers follow_engagers_job follows per Toronto day. |
| `FOLLOW_ENGAGERS_PER_CYCLE` | int | `2` | floor `0`, ceiling `2` | Engagers follow_engagers_job follows per cycle. |

### `MODEL_DEFAULTS`: the model of a CLI when its setting is unset

| Setting | claude | codex | gemini | grok |
|---|---|---|---|---|
| `NEWS_MODEL` | `claude-opus-4-8` | `gpt-5.4-mini` | `gemini-2.0-flash` |  |
| `REPLY_MODEL` | `claude-haiku-4-5-20251001` | `gpt-5.4-mini` | `gemini-1.5-flash` | `grok-4.7` |
| `PRIORITY_REPLY_MODEL` | `claude-haiku-4-5-20251001` | `gpt-5.4-mini` | `gemini-2.0-flash` | `grok-4.7` |

### No effect: remove from `.env`

No code reads these any more. They stay declared so a `.env` that still
sets them starts; delete them from it.

| Setting | Type | Default | Bounds | Description |
|---|---|---|---|---|
| `REPLY_LIKE_PARENT_PROB` | finite float | `0.12` |  | No effect: remove it from .env. |
| `OPENCODE_FALLBACK_MODEL` | str | `opencode/big-pickle` |  | No effect: remove it from .env. |
| `BESTIE_HANDLE` | str | blank |  | No effect: remove it from .env. |
| `DIRECT_REPLY_MAX_EN_PER_CYCLE` | int | `9999` |  | No effect: remove it from .env. |
| `DIRECT_REPLY_FEED_SCAN_LIMIT` | int | `150` |  | No effect: remove it from .env. |
| `DIRECT_REPLY_PROFILE_SCAN_LIMIT` | int | `25` |  | No effect: remove it from .env. |
| `DIRECT_REPLY_HOT_QUERY_LIMIT` | int | `20` |  | No effect: remove it from .env. |
| `DIRECT_REPLY_LIVE_QUERY_LIMIT` | int | `20` |  | No effect: remove it from .env. |

### Keys the shell scripts read

Not read by the engine: these scripts read them after sourcing `.env`.

| Key | Read by |
|---|---|
| `CODEX_BIN` | `operator_cycle.sh` |
| `ENABLE_AI_MAINTENANCE` | `operator_cycle.sh` |
| `ENABLE_CODEX_OPERATOR` | `operator_cycle.sh` |
| `LLM_MAX_CALLS_PER_DAY` | `operator_cycle.sh`, `bot_watchdog.sh` |
| `LLM_MAX_CALLS_PER_HOUR` | `operator_cycle.sh`, `bot_watchdog.sh` |
| `LLM_MIN_SECONDS_BETWEEN_CALLS` | `operator_cycle.sh`, `bot_watchdog.sh` |
| `OPERATOR_MODEL` | `operator_cycle.sh` |
| `QUOTE_MODEL` | `operator_cycle.sh`, `bot_watchdog.sh` |
| `ROAST_MODEL` | `operator_cycle.sh`, `bot_watchdog.sh` |

<!-- END settings reference -->

## November 10 Account opt-ins

`auto_engage_all_topics`, `watched_reposts_independent`, `priority_quotes_enabled`
and `self_reposts_enabled` are optional top-level Account booleans, default false.
The live Account now enables `auto_engage_all_topics` and `watched_reposts_independent`;
quotes and self-reposts were disabled in the November 12 rollback. Watched exceptions are restricted to exact
status URLs of `auto_engage_handles`. They do not change who can be followed.
An optional `REPLY_MIN_LIKES=3` requires observed counts before generation and
again at the write chokepoint; the live value is now zero, with three preferred.
The live combined feed cycle runs every eight minutes, twenty scrolls and 160
posts per feed. If explicitly re-enabled, self-repost delays remain fixed at
3600 seconds initially and 1800 seconds for posts strictly above 50,000 observed views.
