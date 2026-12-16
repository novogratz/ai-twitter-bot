# Operations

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

Earlier operator status (superseded by the 21:35 pause): **running since 08:41:57 Toronto**. The Reply style uses
plain, brief reactions and understandable humor. Short, relevant questions remain
welcome; technical explanations are for actual help requests. Stop and pause
requests still take precedence over scheduled work.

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

## Current response strategy

`REPLY_MANUAL_ORDINARY=1` and `REPLY_MANUAL_DISCOVERY=1` select the mixed workflow:
ordinary posts are drafts; only selected watched-author actions run automatically.
The daily ordinary review sessions are 05:00,10:00,15:00 and 20:00 Toronto, up to 20
attempts/selections each and 80 selected drafts/day. No catch-up burst fills missed
sessions. The 70 target/60–80 range is advisory, and manual draft counts are not posted
Reply counts. `REPLY_REVIEW_ONLY=1` would disable all writes; with manual discovery
also enabled it can run only the read-only draft scheduler.

All commands use `uv run --with-requirements requirements.txt python main.py`:

| Suffix | Result |
|---|---|
| `--dry-run` | Show next-start jobs, watched deadlines and manual workflow; no browser/model |
| `--reply-review list` | Refresh the local review report and show inbox counts |
| `--reply-review prepare` | Prepare a bounded batch from imported sources; never send |
| `--reply-review discover` | Run the enabled read-only discovery/drafting session within its limits |
| `--reply-review metrics` | Fourteen-day self-reported measurements, separately from confirmed receipts |
| `--reply-review metrics --meaningful-responses 3 --repeat-interactions 2 --reply-views 900 --attributable-profile-visits 4 --attributable-follows 1 --minutes 120` | Set today's optional self-reported totals; add `--date YYYY-MM-DD` for another day |
| `--reply-review posted STATUS_ID --url YOUR_POST_URL` | Keep an explicitly unverified manual-post report; no ledger/receipt claim |

Read `state/theaishrink/manual_reply_review.md`, open each source, verify context,
edit the draft and post manually. The inbox includes relevance/evidence notes and
missing context. Follow-up snapshots retain the external root, our prior reply and
the incoming response; inspect the actual conversation before manually sending.
The existing guarded `manual_reply_review.json` also retains session attempts and
optional reported metrics. No publication-memory migration is needed.

Elon discovery polls every 5 seconds. Selection, likes/reposts and Reply dispatch
check every 2 seconds on independent workers; the approved source/draft is shared.
The first-minute deadline refuses late submissions, including during composition.
Existing three/day and six-hour watched limits and uncertain claims remain.
Only an exact own-X receipt counts as a confirmed Reply. Use the normal launcher
on the Operator's explicit restart; automatic restart stays disabled.

Earlier procedures below apply only where consistent with this current strategy.

## Curated replies and scoped watched actions

Keep the bot paused until the operator explicitly starts/restarts it. The normal
`./bin/run.sh` launcher applies the curated policy; `main.py --dry-run` previews
four jobs and the 100/day, audience, brevity and watched-action limits without
opening Safari or calling a model. Automatic restart remains disabled while paused.

`[CURATED]` logs buffered sources, rejection reasons, generations and confirmed
Replies separately. No eligible audience, a failed visual review, spacing or a used
budget can yield zero. `[REPLY] Confirmed <own status URL>` is publication evidence;
a search, generated draft or submit keystroke alone is not. Missing receipts remain
pending with permanent deduplication and consume the same daily/pacing budgets.

The existing `reply_submissions.json` retains every prior entry. New curated entries
also store `lane`, submitted text and whether it had a heart, including uncertain
attempts. `reposted_tweets.json` remains the durable repost claim/budget record.
Source/video approvals and profile caches are process-local, bounded and disposable;
restarting re-reads evidence without resetting publication history. No migration.

Author follower evidence is exact-profile-bound and expires after six hours. Unknown
counts fail closed. Artist videos require an exact sampled visual review and final
media identity check. Repost selection never authorizes a Reply; an Elon like never
authorizes a repost. No-contact requests override these optional actions.

## Earlier automatic invited help

The next-run configuration uses `REPLY_INVITED_ONLY=1`, `REPLY_PUBLIC_REQUESTS=1`
and `REPLY_REVIEW_ONLY=0`. Three rotating public help/feedback searches alternate
with one mentions/opt-out check. Public turns read Latest and recent Top, up to
forty results and eight scrolls per tab; mentions retain twenty results and one scroll.
A bounded source queue retains unused requests for thirty minutes, with final
source/history checks at delivery. No prepared draft or send claim is added by discovery.
The normal launcher starts only `invited_help_job`, every three minutes during the
04:30–00:00 Toronto window. Apply changes only through the normal launcher after validation; the running
process retains its loaded settings until restart. A nighttime launch waits
for 04:30; restarting does not extend awake hours.

`main.py --dry-run` reports what a new process would load, without browser/model calls.
Look for `Bot started: automatic invited technical help and creative feedback` and `[HOURS]` in
`bot.log`. `[INVITED-HELP]` counts confirmed outcomes separately from discovered
requests, generation attempts and admission refusals. The preceding source summary
shows rejection reasons such as nested replies or no explicit request. Search activity
alone proves no publication. `[REPLY] Confirmed https://x.com/...` identifies an
exact recent own-status receipt. A missing receipt leaves the send uncertain,
charged and permanently claimed, with no automatic resend. Existing confirmed receipts,
permanent parent claims and pending submission records remain authoritative.

Advisory target 250 Replies/day; hard ceiling 250 submissions/day, one per
author/day, at least four minutes plus jitter. Unresolved submissions count. Fewer
than 250 or zero may publish when eligible requests are unavailable. No parent
likes or other engagement actions; videos/news/profile posts are paused. Explicit
no-bot/no-contact objections discovered in these searches are
saved to `manual_reply_opt_outs.json`, also used by `--reply-review opt-out HANDLE`.
Unseen/deleted complaints cannot be inferred from a search; no report-prevention
guarantee is made. Do not clear claims, history or opt-outs to regain capacity.

## Manual Reply review

Optional `REPLY_REVIEW_ONLY=1` disables the live publisher. In that mode, running
`bin/run.sh` prepares a bounded batch from the local inbox and exits; it never starts
Safari discovery, scheduled jobs, parent likes, reposts or video publication.
No API credentials or connection are required. There is no publish/approve command.

All commands below use `uv run --with-requirements requirements.txt python main.py`:

| Suffix | Effect |
|---|---|
| `--dry-run` | Show the selected mode and limits; zero jobs/writes when review-only is enabled |
| `--reply-review add --url URL --text TEXT --standalone` | Add an exact source you just read and confirmed is standalone |
| `--reply-review import FILE.json` | Import up to 2,000 snapshots; each has `url`, `text`, timezone-aware `observed_at`, `is_reply: false` |
| `--reply-review prepare` | Rank questions first and prepare at most 20 drafts/day, without a minimum |
| `--reply-review list` | Refresh the local inbox and show queue counts |
| `--reply-review dismiss STATUS_ID` | Retain the decision without refilling today's allowance |
| `--reply-review opt-out HANDLE` | Persist a no-contact request and dismiss that author's pending work |
| `--reply-review posted STATUS_ID --url YOUR_POST_URL` | Record the operator's unverified manual-post report, without a publication claim or ledger row |

Open the source from the inbox, check that a reply is welcome and useful, verify facts,
edit the draft and post manually in X. Stale sources disappear from the current inbox;
manual decisions and draft history are retained. Corrupt guarded files stop preparation
and must be repaired, never deleted to regain capacity or forget an opt-out.

| State file in `state/<BOT_ACCOUNT>/` | Policy |
|---|---|
| `manual_reply_review.json` | Guarded, versioned sources, drafts, daily usage and permanent manual decisions |
| `manual_reply_opt_outs.json` | Guarded no-contact requests |
| `manual_reply_review.lock` | Cross-process lock for importing, generation and decisions |
| `manual_reply_review.md` | Regenerable review report; never publication evidence |

The historical publishing operations below do not override invited-help or review-only restrictions.

Running, watching and recovering the bot under the 2026-09-20 policy. The
design is in [ARCHITECTURE.md](ARCHITECTURE.md), the rules in
[EDITORIAL_POLICY.md](EDITORIAL_POLICY.md).

The bot publishes on a real account. Start, stop and restart it only when the
operator asks.

The top of `bin/run.sh` defaults to `STARTUP_PUBLICATIONS=0`: no startup post.
The live Account also disables startup videos and news. An explicit `1` passes
`--startup-publications` to request verified news and video from the existing
publishers, without waiting for a new hourly discovery run when an approved news
draft is already queued. `STARTUP_PUBLICATIONS=0` uses ordinary configured jobs.
An unattempted expired video request can rearm on a new start; confirmed/uncertain
claims and daily caps persist. `bin/news.py status` exposes the startup-news
receipt/intent; `bin/video.py status` exposes the video request and reserve. Check
actual post URLs before reporting either startup publication as complete.
The minute news worker also checks uncertain receipts without resubmitting.
An unresolved claim continues to block further news/video sends.

## Setup

Requirements: macOS, Safari logged in to x.com with **Develop → Allow
JavaScript from Apple Events** enabled (Safari need not be the default
browser: the bot opens every page in Safari by name), Python 3.12+,
[uv](https://docs.astral.sh/uv/), and Codex installed and signed in. The local
configuration and provider defaults use Codex with fallbacks disabled; no
Ollama installation or local model is required.

```bash
uv venv
uv pip install -r requirements.txt
cp .env.example .env
mkdir -p state/theaishrink
[ -e state/theaishrink/whitelist_discovered.json ] || echo '[]' > state/theaishrink/whitelist_discovered.json
```

The state of the Account lives in `state/<BOT_ACCOUNT>/` ([State files](#state-files)).
`whitelist_discovered.json` there holds the handles `account_curator`
promotes to the whitelist. Every follow stops while it is missing, so that a
checkout not migrated yet never runs without them: a new install starts it
empty, as above, and a checkout from before issue #206 or #207 runs
[the migrations](#deploying-issue-207) instead.

The repo has no `pyproject.toml`. `bin/run.sh` explicitly supplies the relevant
requirements file to `uv run`. Direct `uv run python main.py` and older launchd
commands still need the dependencies installed in the repo's `.venv`.

`.env.example` describes @thesimaximalist with the policy values; every key is
in [CONFIGURATION.md](CONFIGURATION.md). Its bounded settings
(`MAX_ORIGINALS_PER_DAY`, `LIKE_BOT_DAILY_CAP`…) stay commented: their
default is the policy value, and a line set in `.env` wins over an Account's
`[limits]`. Set `LLM_FALLBACK_CLI=codex` only
to let a failed call fall back to the cloud. Blank, as in the example, there
is no fallback and no call leaves the machine, except the Replies to
@Graphseo: they run on the Claude CLI whenever it is installed (his
Relation's `provider` in `account.toml`, applied by
`direct_reply._own_call`). The start logs a fallback the code ignores,
and `--dry-run` lists it under `ignored_llm_fallbacks`.

Keep `BOT_HANDLE` and `CONTENT_LANG_PRIMARY` out of `.env`: the Account
carries the handle and the language (see [Account](#account)), and a `.env`
value overrides it. With `fr`, the editorial pipeline writes Originals in
French.

`main.py` reads `.env` once at start, through `src/core/settings.py`, without
overriding variables already set in the shell. **Every change to a setting,
in `.env` or in the shell, needs a restart**: nothing re-reads them while the
bot runs. A key `settings.py` does not
know, or a value its type rejects (a switch takes `0` or `1`, a number a
number), stops the start with a message naming the key; a value past its
ceiling or floor is brought back to it and logged as a `[SETTINGS]` warning.
A setting listed under "No effect" in CONFIGURATION.md still starts: delete
its line from `.env`.
Check the setup without a browser or a model with the dry-run command from
[`AGENTS.md#verification`](../AGENTS.md#verification): it stops on the same
keys and names them.

### Account

One process runs one Account: the Safari lock and `bot.lock` stay global,
and the state goes to `state/<BOT_ACCOUNT>/`.
`BOT_ACCOUNT`, in `.env` or the shell, names its folder under `accounts/`;
unset, it is `theaishrink`. `accounts/<name>/account.toml` holds the handle,
the language of the Originals (`en` or `fr`), the `domain` the editorial and
Reply prompts name ("Write ONE original AI post"), the Slots and their
angles, the feeds, Evergreen topics and trusted hosts, the relevance filter,
and the Relations; its comments describe each key. Next to it sit the Voice, the
Operator's `voice_fr.md` and `voice_en.md`, read on every prompt, and the
Relations' prompts under `relations/`, read at start like `account.toml`. A
Voice file missing or empty, a Relation's handle that is no X handle, an
unknown key, an empty fixed dossier, a prompt file missing, empty or with a
`{field}` the Reply generator does not fill, a Voice or prompt file that
resolves outside the Account's folder (symbolic links followed), or a
`network.vip_scan` handle without a prompt of its own while
`relations.default` is unset stops the start; a `VIP_SCAN_HANDLES` handle
from `.env` in that case is skipped with a `[VIP]` warning. Settings resolve
in this order, the later one winning: engine defaults, the Account, `.env`,
the shell.

`main.py` reads the Account once at start, before any job. A `BOT_ACCOUNT`
with no `account.toml`, an unknown key or a badly typed value stops the start
with a message naming the file and the key; `--dry-run` stops on the same
ones. The optional `[limits]` table takes only an engine setting that has a
ceiling or a floor in `src/core/settings.py`, such as
`MAX_ORIGINALS_PER_DAY`: a value past the bound is brought back to it and
logged as a `[SETTINGS]` warning, so an Account can tighten a guardrail and
never lift it. Edit `account.toml` by hand, then restart.

Three more tables hold the Account's network and niche; the jobs read them at
each call, and compare a handle with the one read from a status URL.

- `[network]`: X handles without `@`, checked as `[A-Za-z0-9_]{1,15}`.
  `profile_visits`, `vip_scan` and `pinned_tracked` fill
  `PROFILE_VISIT_ALLOWLIST`, `VIP_SCAN_HANDLES` and `PINNED_TRACKED_HANDLES`,
  which `.env` still overrides. `vip_reply` gets the priority reply model and,
  followed by `big_ai_hype`, `mid_size_ai`, `high_traction_reply` and
  `big_fr`, makes the accounts `early_bird_job` scans first. `engage_vip`
  joins every `engage_job` cycle; the replyback reciprocity likes skip
  `engage_targets` and `reply_targets`; `follow_engagers_job` never follows
  `follow_engagers_skip`. The optional `fr_forced_reply` fills
  `FR_FORCED_REPLY_HANDLES`, the authors always answered in French, which
  `.env` still overrides. The optional `blocked_accounts` adds Blocked
  accounts to the engine's `BLOCKLIST`, matched the same way; no key removes
  one of the engine's, and an unknown key stops the start.
- `[niche]`: Python regular expressions. `post` (case-insensitive) or the
  optional `ticker` (case-sensitive) must match a post the reply jobs find;
  `bio` must match the name and bio of a non-Engager the follow quality
  gate judges. @thesimaximalist sets no `ticker`: its niche covers SI and
  the named Musk/X/SpaceX ecosystem.
- `[searches]`: X search queries. `direct_reply_job` rotates through
  interleaved optional `latest` (first-hour, no popularity floor) and `replies`/`hot_tab` (Top); `like_job` picks one of `likes` and likes what
  it finds without the niche check; the Trend slots and the Startup post run
  every `trending` query on the Top tab and keep what passes the relevance
  filter.

The folder also holds the Operator files, versioned, which the bot reads at
each use and never writes:

| File | Holds | Read by |
|---|---|---|
| `whitelist.json` | Follow whitelist: tiers, seeds, the spec's notes | `follow_policy`, `account_curator`, `bin/mass_unfollow.py` |
| `respect_list.json` | Respected accounts, `{"handles": {handle: {reason, added}}}` | `respect_list`: the hard-rules prompt block, `post_tweet`, Reply admission, `bin/mass_unfollow.py --keep legacy` |
| `following_baseline.json` | The following count the Operator stated on 2026-06-02, its date and note | no code; `following_count.json` holds the live count |

Edit them by hand and commit them; a change is read at the next use, with no
restart. A missing or unreadable one stops the jobs that need it, like a
guarded state file, and nothing recreates it with defaults
([Recovery](#recovery)). What the bot keeps beside them is state: the handles
`account_curator` promotes go to `whitelist_discovered.json`, the live count to
`following_count.json`.

#### Creating an Account

The engine names no Account: a new one is a folder, with no code change.
`accounts/example/` is the template, a fictitious home vegetable gardener
with no Relation, that never runs live.

1. Copy `accounts/example/` to `accounts/<name>/`: lowercase letters,
   digits, `-` and `_`.
2. In `account.toml`, set the `handle`, the `language` and the `domain`,
   the Slots, the feeds and the `trusted_hosts` each feed, source and
   Evergreen topic is fetched from, the relevance filter, `[niche]` and
   `[searches]` of the domain, `trending` included, and the `[network]`
   handles. Every `[network]` list is required, empty or not;
   `fr_forced_reply` and `blocked_accounts` are optional. `[limits]` may
   tighten an engine bound, and `[relations]` is needed only for a handle
   treated apart, or while `vip_scan` lists a handle without a prompt of
   its own. `.env` wins over `[limits]`: a bounded setting set there, such
   as `MAX_ORIGINALS_PER_DAY` or `LIKE_BOT_DAILY_CAP`, undoes the Account's
   value, so leave them commented as `.env.example` does. The dry run shows
   the values that hold under `bounded_settings`.
   Some prompt text still speaks of AI whatever the domain: the editorial
   draft's "model update, research method" and "a model generates text",
   the review's "misleading benchmark comparisons", and the examples of the
   replyback prompt (GPUs, the Fed, Bitcoin). The search Reply lane
   (`ENABLE_REPLY_SEARCH`, off by default) runs an AI-only prompt with its
   own searches: leave it off for another domain.
3. The Operator writes `voice_en.md` and `voice_fr.md`, and fills
   `whitelist.json`, `respect_list.json` and `following_baseline.json`.
4. Check it without a browser or a model:
   `BOT_ACCOUNT=<name> uv run --with-requirements requirements.txt python main.py --dry-run`
   lists its Slots, jobs and bounded settings; an error names the file and
   the key. Its state goes to `state/<name>/`, created at the first real
   start; the dry run writes none. The start still refuses while a state
   file from before issue #207 sits at the project root, whichever Account
   runs ([Deploying issue #207](#deploying-issue-207)).
5. Set `BOT_ACCOUNT=<name>` in `.env`, with Safari logged in to that X
   account. `bot.lock` and the Safari lock are global: a checkout runs one
   Account at a time.

## Start

```bash
./bin/run.sh
```

The script:

1. validates configuration and resolves the current handle and video flag;
2. kills every process matching `python.*main.py` on the machine, not only
   this repo's;
3. clears `__pycache__`;
4. runs `uv run --with-requirements requirements.txt python -u main.py` in
   the foreground, using `requirements-video.txt` when video is enabled.

The launcher performs no model warm-up. Its terminal stays attached, so the
logger writes to both the terminal and its rotating `bot.log`. Startup errors
remain visible on stderr and the exit code is preserved. Background launches
can still follow `tail -F bot.log`.

## Pause and resume video publishing

The Daily Banger Factory (`BANGER_FACTORY_ENABLED`) posts videos from the morning ChatGPT ZIP. It runs inside the reply bot and shares Safari. Pause and resume that pipeline without stopping Replies:

```bash
bin/banger.sh status
bin/banger.sh pause
bin/banger.sh resume
bin/banger.sh dry-run
```

`pause` stops new posts and the ChatGPT download. A ZIP already in the inbox can still be checked. `resume` clears the pause, including one set by an account warning. `dry-run` checks a sample file in a temporary folder and posts nothing. None of these start or stop the reply bot. The switch loads the next time the reply bot starts.

The videos and the database live in `~/BangerFactory/` (`inbox`, `processing`, `ready`, `published`, `failed`, `logs`, `state.db`), outside the repo. The operator named that directory, and the files are large. `state.db` is not a file under `state/<account>/`.

Flags for `main.py`: `--post-only`, `--reply-only`, `--dry-run`. There is no
other mode; `--monthly-recap-now` is gone. Every start in waking hours opens
a Startup post: a restart publishes one trend post within 45 minutes when the
daily ceiling and the twenty-minute spacing allow it. `--reply-only` opens none.

Started outside waking hours, the bot logs `[HOURS] Asleep. Next wake: …` and
waits. X interactions and publication wait until 04:30 Toronto time; independent
video discovery/media can continue. The Account disables daytime breaks with
`HOURLY_BREAK_MINUTES=0`. After changing this value or the waking clock, stop and
restart the terminal bot to load the new configuration.

## Stop

| Command | Effect |
|---|---|
| Ctrl-C in the `run.sh` terminal | SIGINT: `request_stop()`, scheduler shutdown |
| `bin/stop_bot.sh` | Touches `.bot_disabled`, then SIGTERMs the `main.py` processes whose working directory is this repo |
| `bin/stop.sh` | SIGTERM then SIGKILL to every `python.*main.py` on the machine |

`main.py` never reads `.bot_disabled`. Only the legacy `bot_watchdog.sh` at
the repo root honours it; a supervisor that restarts the bot ignores it.

## Supervisors

Only one should be active. Check which one before stopping the bot, or it
comes back:

```bash
launchctl list com.kzer.ai-twitter-bot   # exit 0: the launchd job is loaded
pgrep -f bin/watchdog.sh                 # prints a PID: the watchdog runs
```

Query the exact label: `launchctl list | grep com.kzer.ai-twitter-bot` also
matches `com.kzer.ai-twitter-bot-improve`, the daily improve agent.

- **launchd** (`launchd/com.kzer.ai-twitter-bot.plist`, installed by
  `bin/install_autonomous.sh`): `KeepAlive`, `RunAtLoad`, 30-second throttle.
  The plist hard-codes `/Users/benoitfloch/ai-twitter-bot`; fix the paths
  before installing it elsewhere. Stop it with `launchctl unload
  ~/Library/LaunchAgents/com.kzer.ai-twitter-bot.plist` or
  `bin/uninstall_autonomous.sh`.
- **`bin/watchdog.sh`**: every 120 seconds, starts `run.sh` if no bot runs and
  restarts it if `bot.log` has not changed for 15 minutes. It deletes
  `.bot_disabled` at start. `touch .watchdog_off` makes it hands-off. The
  paused scheduler logs almost nothing overnight, so this watchdog restarts
  the bot roughly every 15 minutes between 00:00 and 04:30; each restart
  comes back asleep.
- **`bot_watchdog.sh`** (repo root): legacy, runs from `$HOME/ai-twitter-bot`
  and exports old LLM variables.

## Manual writes

The `engage`, `follow`, `like`, `reply` and `unfollow` skills write to the
real account from a second process. Before any of them:

1. The operator asked for this run explicitly.
2. The bot is stopped: `pgrep -if "python.*main\.py"` prints nothing. The
   Safari lock only serialises writes inside one process, so a manual write
   beside a running bot interleaves with it in Safari. Stop it through
   [Stop](#stop).
3. No supervisor restarts it during the run: see [Supervisors](#supervisors).
4. Waking hours, on the bot's own Toronto clock:
   `uv run python -c "from src.guards.active_hours import is_active; print(is_active())"`
   prints `True`. The `twitter_client` chokepoints refuse writes Overnight,
   and `bin/mass_unfollow.py` refuses to start Overnight and stops at 00:00.

## Watching

The watched-author scheduler has separate `priority_watch`, `priority_actions`
and `priority_reply` workers. Discovery polls every 20 seconds by default;
actions and Replies check pending discoveries every two seconds. These intervals
are not action deadlines: an existing browser transaction, model call, spacing
or publication ceiling can delay work. Discovered queues are in memory,
bounded, and use existing guarded first-enable boundaries and permanent action
histories. No new state file or migration is needed. Wake-up is 04:30 Toronto,
with midnight bedtime and no daytime breaks for this Account. Restart only on
explicit request.

For engagement results, read `reply_performance.md` in the Account state folder.
The new CSV tenth column is `published_url`; an empty value is unknown. Existing
four-to-nine-column headers are retained, so read rows positionally. Sampling
starts after this deployment; prior Replies are not assigned invented metrics.
The report is read-only and respects sleep/breaks. Code and Account changes
require an explicitly requested start/restart; no lifecycle action is implied.

The Account may set `editorial.use_reply_route = true` to route Original drafts
and independent reviews through the configured Reply provider/model. This is
explicit selection, not a hidden fallback; it supersedes PROFILE_LLM_PROVIDER
for these two calls. The default is false. `[EDITORIAL] Waiting:` logs publication
refusals, and generation errors name the provider/model. Prepared `profile_copy.txt`
is operator-facing copy, never a command to change the profile automatically.

| Where | What it tells you |
|---|---|
| `bot.log` (root) | Runtime activity. Useful tags: `[HOURS]`, `[BREAK]`, `[EDITORIAL]`, `[POST]`, `[REPLY]`, `[REPLYBACK]`, `[VIP]`, `[DEBATE]`, `[FOLLOW]`, `[LIKE]`, `[PIN]`, `[HYGIENE]`, `[HEALTH]`. A failed cycle of a reply, editorial or reach-report job logs `[<label>] Cycle failed.` at ERROR with its traceback, the label being its health label: `direct_reply`, `feed_sweep`, `early_bird`, `replyback`, `debate`, `mega_watch`, `babysitter`, `notify`, `reply`, `editorial`, `reach_report` |
| `state/<account>/editorial_state.json` | Today's attempts per slot, slots `pending` or `published` (Startup posts as `startup@HH:MM:SS`), each pending submission (`pending_sources`, keyed `YYYY-MM-DD/<slot>`: source URL skipped by later drafts, text treated as a recent post, submission time), recent publications and used sources |
| `editorial_review.jsonl` | One line per reviewed draft: draft, source, approval, rejection reason |
| `editorial_reach.md` | Observed views of the last seven days of originals against the 500,000 target, with missing coverage |
| `action_ledger.json` | Every counted write with its Toronto timestamp, one JSON object per line; the source of today's budget |

The other files of the table are in the same `state/<account>/` folder,
`state/theaishrink/` for `BOT_ACCOUNT=theaishrink`:

```bash
S=state/theaishrink
tail -F bot.log | grep -E '\[(HOURS|EDITORIAL|POST)\]'
jq -c 'select(.action == "post" and .dry_run != true)' $S/action_ledger.json | tail -n 5
tail -n 5 $S/editorial_review.jsonl | jq '{ts, slot, approved, reason}'
jq '{date, slots, attempts}' $S/editorial_state.json
```

Silence between 00:00 and 04:30 Toronto time is normal. There is no
heartbeat line.

## Recovery

**X asks to authenticate again (2026-12-16).** The log says `[ACCOUNT]` and nothing more is opened or sent on X. Answer
X's check by hand in Safari or on the phone, then start the bot again (`./bin/run.sh`); the bot never answers it.
From the phone, "pause" in the Telegram channel stops everything on X at once; a restart still takes the Mac.

**Likes go out but no Reply does.** X has probably changed its page (2026-12-16: the reply box became a page of its
own and no Reply shipped for six hours). Count the `reply` rows of the last hour in `action_ledger.json`, then read the
live page in a hidden Safari tab before changing code.

The state files named below are in `state/<BOT_ACCOUNT>/`
([State files](#state-files)), the Operator files in `accounts/<BOT_ACCOUNT>/`.

**The bot refuses to start: `state files still at the project root`.** The
checkout still holds state from before issue #207 at the root, and its new
place, `state/theaishrink/` whichever Account runs, is empty: started, the
bot would read it as empty, and an empty ledger resets today's ceiling. With
the bot stopped, run the migration of
[Deploying issue #207](#deploying-issue-207); `--dry-run` stops on the same
files.

**The bot refuses to start: `state files both at the project root and in
state/theaishrink/, with different bytes`.** A partial rollback, or a
`bin/carry_state.sh restore` on a migrated checkout, put a root copy back
beside the one in `state/theaishrink/`, and the root one may hold today's
rows. With the bot stopped, compare each named pair by hand, keep the right
one in `state/theaishrink/` (for the ledger, the one holding today's rows),
and move the other outside the checkout. A root copy identical to its copy
there only logs a `[STATE]` warning at start; `bin/migrate_state.py`
removes it.

**A slot is `pending`.** The submission was interrupted or its outcome was
unclear, and the bot will not retry it. Until you clear it, it counts toward
today's eight publications and the twenty-minute spacing, and its text stays
a recent post for later drafts. A failed submit keystroke logs
`[EDITORIAL] <slot> stays pending` in `bot.log`. Check the profile first. If the post
is live, set the slot to `"published"` in `editorial_state.json` and append
a matching entry (`ts`, `text`, `source_url`, `angle`, `slot`) to
`published`, so the source rests for seven days and the reach report counts
the post; the published slot keeps counting toward today's ceiling. If it is
not live, delete the slot entry. Either way, delete its entry (keyed
`YYYY-MM-DD/<slot>`) from `pending_sources`: until then later drafts skip that
source and text, across days too, and today's ceiling counts it. Do this with the bot
stopped.

**Priority-watch state and uncertain reposts.** `priority_watch_state.json`
stores each watched handle's first-enable timestamp; preserve it on deploy and
restart. The first enable skips older posts, and later passes read at most the
configured recent window. `reposted_tweets.json` keeps permanent status-ID
claims, with `pending`, `shipped` or `observed` status and an aware timestamp.
Older status-ID entries whose value is exactly `"confirmed"` are also valid:
they remain permanently claimed, with no invented URL or timestamp. The reader
preserves them, including when newer structured claims are added. Do not delete
this older history or migrate it merely to satisfy the newer reader. Unknown
string values, especially undated uncertainty, still require operator repair.
An uncertain repost remains `pending` and reserves the day's publication budget
and spacing. Do not delete either file to retry an action. With the bot stopped,
inspect the exact post on X before manually reconciling a pending claim. If a
repost shipped, retain its claim and ensure a matching `retweet` ledger row
exists before marking it `shipped`; avoid duplicating a row already recorded.
Leave uncertain cases pending. Only confirmed non-submissions may be released.
Unreadable files require repair or restoration, never replacement with defaults.

**Corrupt `editorial_state.json` or `action_ledger.json`.** Both fail closed:
the editorial cycle errors out and the ledger refuses writes. Repair the JSON
by hand, keeping today's entries, or restore a copy taken today. Never delete
the ledger: git holds no copy since issue #193, and a missing ledger resets
today's count and grants extra posts.

The ledger holds one JSON object per line, each with a text `ts`. A last line
without its final newline still counts when it reads as a row, and the next
write adds the newline, so a hand edit may leave it out. A last line cut short
by an interrupted write is skipped with a `[LEDGER]` warning in `bot.log` and
dropped by the next write; the rows before it still count. Any other bad line,
a row without a text `ts`, and a file holding no row (empty or blank) refuse
every write. With the bot stopped, list the bad lines, fix or delete those
lines only, keeping today's rows, then restart:

```bash
python3 - <<'EOF'
import json
for n, line in enumerate(open("state/theaishrink/action_ledger.json"), 1):
    if not line.strip():
        continue
    try:
        row = json.loads(line)
        assert isinstance(row, dict) and isinstance(row.get("ts"), str)
    except (ValueError, AssertionError):
        print(n, line[:80].rstrip())
EOF
```

**A guarded state file is unreadable.** `bot.log` names it in a `[STATE]`
error. The job that needs it stops each cycle without counting toward a
Safari restart, and nothing writes over the file:

| File | Stops |
|---|---|
| `tweet_history.json` | `editorial_job` before any Draft, `post_tweet` (dedup and rationed openers), `babysit_job`, `reply_job` when enabled |
| `followed_accounts.json` | `engage_job`, `followback_job`, `follow_engagers_job` (its Follow run, before any follow); every follow while `following_count.json` holds no count, as below. A follow that ships or finds the account already followed is not added to the file |
| `following_count.json` | Every follow: `follow_policy.judge` counts the unreadable following ceiling as reached and `follow_account` returns `CAP_REACHED` before opening the profile. The count update after a shipped follow or unfollow is skipped |
| `like_bot_state.json` | `like_job` |
| `priority_watch_state.json` | `priority_watch_job` before search or any action |
| `meme_repost_reviews.json` | Selective AI meme review and native repost admission |
| `video_shares.json` | Video shares (Post Video with a short take): permanent claims |
| `creative_posts.json` | Studio posts (Grok Imagine clips, news takes, watched responses): claims, slots, ceilings and spacing |
| `creative_renders.json` | Grok Imagine Agent clips still rendering or converting to 60 fps, the videos measured, the one ready to post; disposable |
| `faceswap_jobs.json` | Face-swap remakes on redothat.ai: source, person, generation id, state, caption; declined sources |
| `faceswap_clips/` | Downloaded face-swap remakes awaiting review or post |
| `stills/` | Opening stills ChatGPT drew for Grok Imagine clips (the latest forty; disposable) |
| `faceswap_hold.json` | A hold on redothat (`until`, `by`): the face-swap job starts, checks and posts nothing until then (30 minutes at most), so another session can work in redothat's tabs; disposable |
| `x_page_loads.json` | X's 100 app loads a quarter of an hour: the times of the X pages opened in the last 15 minutes, kept across a restart; disposable |
| `x_search_budget.json` | X's 50 searches a quarter of an hour: the times of the searches sent in the last 15 minutes and any pause, kept across a restart; disposable |
| `faceswap_lab_chat.json` | The Telegram lab group: its chat id, update offset, the group's messages and the links it sent |
| `lab_files/` | Documents and photos sent in the lab group (5 MB at most each), saved as `<message id>-<file name>` (`<message id>-photo.jpg` for a photo) for the agent session; disposable |
| `post_cleanup.json` | The 16-hour view rule: when it started and, per new post, its views and whether it was kept or deleted |
| `growth_follows.json` | The growth routine's picks (relevant or engaged), the steps done for each, handles passed over, when each of our posts' likes and quotes lists was read, and the quotes of our posts with their like and Reply; disposable |
| `priority_quotes.json` | Watched quote delivery and video admission that reads quote spacing |
| `self_reposts.json` | Own-post discovery and timed repost/undo dispatch |
| `reposted_tweets.json` | Repost writes and Original publication admission, which need its pending reservations |
| `pin_history.json`, `pin_daily_state.json` | `pin_job` |
| `follow_engagers_state.json` | `follow_engagers_job` |
| `personality.json` | The Reply cycles whose Reply call reads the author's dossier (the `direct_reply_job` search lane, `feed_sweep_job`, `early_bird_job`, `mega_watch_job`, `replyback_job`, `babysit_job`): the cycle stops at its first generation, so none ships. `debate_job` and the VIP lane read no dossier and continue; the dossier bump after a Reply is skipped |
| `whitelist.json` (Account folder), `whitelist_discovered.json`, missing too | Every follow: `follow_policy.judge` raises, and `follow_account` stops before opening the profile or writing a ledger row, dry run included. `follow_engagers_job`, `followback_job` and `engage_job` end their cycle as a failure at the first account they judge: no account is marked tried, and `engage_job` likes nothing more that cycle. An unreadable `action_ledger.json` stops the same three jobs the same way, since `follow_policy.relation` reads the Debate turns in it. A whitelist or ledger unreadable once the profile is open is a policy refusal: `follow_account` closes the tab and returns `REFUSED`. Also `account_curator` promotions, and `bin/mass_unfollow.py`, which aborts before any unfollow, even on a missing `whitelist.json` |
| `respect_list.json` (Account folder, missing too) | Every job whose prompt carries the hard rules, before the model call: `editorial_job`, `direct_reply_job`, `feed_sweep_job`, `early_bird_job`, `mega_watch_job`, `replyback_job`, `babysit_job`, `reply_job` when enabled. Also `post_tweet` and Reply admission, before any write, dry run included; `bin/mass_unfollow.py --keep legacy` |

A missing or unreadable `respect_list.json` stops every Original and most Replies
until it is repaired; `main.py` still starts, because nothing renders the
hard-rules block at import. A process killed mid-write
can leave a `.<name>.<random>.tmp` file beside a state file: `.gitignore`
covers it, and it can be deleted once the bot is stopped. With the bot stopped, repair the JSON by hand (usually a truncated
tail), check its top-level type (a list for `tweet_history.json` and
`followed_accounts.json`, an object for the others), then restart. Do not
delete a guarded file: a missing file restarts from empty, which resets a
daily cap, forgets follows and pins, drops the following count the follow
ceiling reads, or drops the curator's promoted handles. An Operator file in
`accounts/<name>/` is versioned: `git diff` shows what changed, and
`git checkout -- accounts/<name>/<file>` puts back the committed copy,
dropping any edit not yet committed.

**Rolling back past issue #147.** Older code reads the ledger as one JSON
list and refuses every write on the per-line format. With the bot stopped,
turn the ledger back into a list before deploying the older code:

```bash
jq -s . state/theaishrink/action_ledger.json > /tmp/ledger.json && mv /tmp/ledger.json state/theaishrink/action_ledger.json
```

On a bad line `jq` stops with a parse error and the ledger stays as it was:
repair the line as above, then run the command again.

**Corrupt `replied_tweets.json`.** The store fails closed: `reply_to_tweet`
and the reply cycles that read it raise `StateUnreadable` until it is
repaired, so no reply ships. `health` logs these failures without counting
them toward a Safari restart; the same holds for the ledger.
Stop the bot, repair the JSON by hand (usually a truncated tail: cut back to
the last complete entry and close the list), then restart. Never delete it:
an empty store lets every loop answer tweets it already answered. The file is
gitignored, so git holds no copy to restore.

**x.com renders a blank page.** After 3 consecutive empty scrapes across at
least 2 different pages (2 in a row on the home feed), `scraper`
restarts Safari with a 5-minute cooldown. Blank pages in the 120 seconds after
a restart and an empty mentions tab do not count. `health` also restarts
Safari after 3 failed cycles in a row, all jobs counted together, and
`session_refresh_job` does it preventively every 2 hours; both wait 30 minutes
after the last restart. A cycle stopped for bedtime is not a failed cycle,
and no restart runs outside waking hours. Each relaunch
clears x.com service workers and caches. To do it by hand, stop the bot first:

```bash
osascript -e 'tell application "Safari" to quit'
sleep 3 && open -a Safari
```

**No original today.** Read `editorial_review.jsonl` for review rejections,
then the `[EDITORIAL]` and `[POST]` lines of `bot.log` and `attempts` in
`editorial_state.json`. Causes that leave no audit line: the twenty-minute spacing
or the daily ceiling, sources that could not be fetched, attempts spent, a
model error, fewer than three trending posts for a trend slot. A pass that
produces no draft spends no attempt. The evergreen
documentation pages always supplement the news, so a quiet news day alone
does not block a post. Missed slots are not caught up.

**Unwanted content.** Add the handle to the respect list
(`accounts/<name>/respect_list.json`, by hand: a lowercased handle without
`@` under `handles`, with a `reason` and an `added` date; picked up at the
next prompt, then committed) or to the Account's `network.blocked_accounts`
in `account.toml` (restart needed); the base `BLOCKLIST` of
`src/core/config.py` holds for every Account. All are operator-managed.
The respect list reaches every Reply prompt and the editorial prompt, through the hard rules, and the write
chokepoints refuse an Original or a Reply that names a Respected account,
the `@handle` of the author a Reply answers excepted.

## What can be tuned

Every change to `.env`, `account.toml`, a setting or the code takes effect at restart, and
only then. The settings, their defaults and bounds are in
[CONFIGURATION.md](CONFIGURATION.md).

A setting with a floor or a ceiling moves only within it: `.env` and an
Account's `[limits]` may tighten it, and a value past it is brought back with
a `[SETTINGS]` warning at start. The bounds are listed in
[EDITORIAL_POLICY.md](EDITORIAL_POLICY.md#bounds-on-volume-and-check-settings).

- Reply pacing and scope: `MIN_SECONDS_BETWEEN_REPLIES` and
  `REPLY_JITTER_SECONDS` above their floors,
  `DEBATE_MAX_TURNS_PER_AUTHOR_PER_DAY` and `MAX_REPLIES_PER_CYCLE` within
  their bounds; freely `DIRECT_REPLY_QUERIES_PER_CYCLE`, `VIP_SCAN_HANDLES`,
  `PROFILE_VISIT_ALLOWLIST`, the other `DEBATE_*` and the `FEED_SWEEP_*`
  variables; the Account's `[network]`, `[niche]` and `[searches]`.
- Follows: freely `FOLLOW_WHITELIST_ONLY` and `FOLLOW_GROWTH_MODE`; within
  their bounds `FOLLOW_TOTAL_CAP`, `MAX_FOLLOWS_PER_DAY`, `FOLLOWBACK_CAP`
  and `FOLLOW_ENGAGERS_PER_DAY` / `FOLLOW_ENGAGERS_PER_CYCLE`.
- Likes: `LIKE_BOT_PER_CYCLE` and `LIKE_BOT_DAILY_CAP` within their bounds.
- Originals: `MAX_ORIGINALS_PER_DAY` from 0 to 8, the spacing above its
  floor, the `DUP_*` duplicate check only stricter.
- Models: `REPLY_LLM_PROVIDER`, `PROFILE_LLM_PROVIDER`,
  `EDITORIAL_OLLAMA_MODEL`, `EDITORIAL_LLM_TIMEOUT_SECONDS`.

What cannot be tuned from `.env` or `account.toml`: any bound of that list,
the price-target ban, quotes at zero, the watched-author repost restriction
and waking hours. The bounds
live in the declarations of `src/core/settings.py`, the rest in
`src/core/config.py`, `src/guards/action_guard.py` and
`src/guards/active_hours.py`; changing them needs an operator request and an
update to [EDITORIAL_POLICY.md](EDITORIAL_POLICY.md).

To stop one job, remove its `add(...)` line in `build_scheduler()` and
restart.

## State files

The live state of an Account is in `state/<BOT_ACCOUNT>/`, `state/theaishrink/`
by default, since issue #207; before it, at the repo root. Every path
resolves through `state_store.root()`, the JSON files of the store and the
files outside it alike. Git ignores `state/` as a whole, so a
`git checkout`, `reset` or `pull` never touches it, and
`tests/test_state_untracked.py` fails on a state file git does not ignore.
`.gitignore` still lists the former root names, for a checkout not migrated
yet. Those root files belong to `theaishrink`, the only Account before
issue #207 (`state_store.LEGACY_ACCOUNT`). `main.py` refuses to start,
`--dry-run` included and whichever Account runs, while one of them has no
copy in `state/theaishrink/` or differs from its copy there, and so do
`bin/migrate_operator_data.py`, `bin/mass_unfollow.py` and
`bin/seed_fr_influencers.py`: see [Deploying issue #207](#deploying-issue-207).

`bot.log`, `bot.lock`, `autonomous_log.md`, `.bot_disabled` and
`.watchdog_off` stay at the root: they belong to the process and its
supervisors, not to an Account. The logger writes `bot.log` and the
watchdog reads its age, one `bot.lock` guards the one Safari, and
`autonomous_log.md` is also the journal `operator_prompt.md` keeps. The
Operator's files stay tracked: the Account's Voice files and the Operator
files of the Account folder ([Account](#account)); git still refuses a pull
that changes one of them while it holds a local edit. Since issue #206 the bot
writes none of them: the promoted handles and the live following count,
which shared a file with the Operator's data, are state files of their own.
`action_ledger.json` keeps its name but holds one JSON object per line since
issue #147. A ledger in the former format, one JSON list like the committed
copy, is still read, and the first write after a restart converts it in place
without dropping a row (`[LEDGER] Converted N rows` in `bot.log`); the same
write then drops the rows past 90 days. The bot indexes the rows it has read
and, at each check, reads only the lines added since; a restored copy or a
file cut shorter is read again in full. An edit in place that keeps every
line's length can go unseen until the next restart: edit the ledger with the
bot stopped.

The JSON files in `src/` go through the state store
(`src/core/state_store.py`), except the action ledger and the Replied store,
which keep their own implementations. The store
writes atomically (temp file, full fsync, rename, directory flush), changes a
file shared by several jobs under that file's lock, and gives each file one
policy.
A missing file reads as empty or default under both policies. A *guarded*
file that does not parse, or whose top-level JSON type is wrong, raises
`StateUnreadable`: the job that needs it stops, `bot.log` gets a `[STATE]`
error, and the store never writes over the file (see
[Recovery](#recovery)). A *disposable* file in that state reads as empty,
with a `[STATE]` warning, and its next write replaces it.

Files written by active jobs, in `state/<BOT_ACCOUNT>/` but the one marked
root:

| File | Written by | Holds | Policy |
|---|---|---|---|
| `news.sqlite3`, `-wal`, `-shm` | `news.store` | Evidence, permanent events, imported history, coverage gaps, budgets, outbox and confirmed/uncertain news sends | guarded SQLite; preserve across deploys |
| `news.lock` | `news.store` | Whole-run OS lock across scheduler and manual runs | never delete while held |
| `news_inbox/` | `news.adapters` | Stable-ID draft/backup JSON files with complete tweet and recommendation | durable; acknowledgement preserves history |
| `editorial_state.json` | `slot_journal` (the Slot journal, for `editorial_bot`) | Slots, attempts, feedback, published originals, used sources | guarded |
| `video_pipeline.sqlite3`, `-wal`, `-shm` | `video.store` | Durable candidates and structured handoffs, leases, inspection/metrics/budgets, posting history, permanent owner shown/delivered/rejected memory, highest matching-copy reach observations, discovery cursors, reserve health, startup/slots and unknown/confirmed sends | guarded SQLite journal; preserve across deploys and cleanup |
| `video_assets/` | `video.media` | Unchanged originals, branded outputs and bounded temporary artifacts | retained while needed; automatic expiry cleanup |
| `video_tools/` | `video.inspection.prepare` | Compiled local Apple audio/OCR helper, keyed by trusted source hash | disposable build cache; rebuild with `prepare-inspector` |
| `video_discovery.lock`, `video_media.lock`, `video_publisher.lock` | `video.workers` | Process role ownership, including main's Safari publisher role | OS locks; never delete while held |
| `video_daily_report.json` | `video.operations` | Local daily status and advisory performance report | disposable |
| `priority_watch_state.json` | `priority_watch` | Watched handles' first-enable timestamps; prevents old backlog on restart | guarded |
| `meme_repost_reviews.json` | `meme_repost_store` | Source/media-bound video sample evidence and reviews; legacy text reviews stay readable; permanent sends remain in reposted_tweets.json | guarded; never invent an approval or clear an uncertain send |
| `video_shares.json` | `video_share_store` | Other accounts' videos posted with our take: one permanent claim per status and per media; pending when a submit was uncertain | guarded |
| `creative_posts.json` | `creative_store` | Studio posts: one claim per quoted source for ever, slot taken, Grok post URL, own receipt; pending when a submit was uncertain, released when nothing reached X | guarded; never clear a pending row without checking the profile |
| `faceswap_hold.json` | `creative.faceswap` | Until when another session holds redothat, and who | disposable; a lost file ends the hold |
| `x_page_loads.json` | `x.page_loads` | Times of the X pages opened in the last 15 minutes | disposable; a lost file forgets the count until X's window ends |
| `x_search_budget.json` | `x.search_budget` | Times of the X searches sent in the last 15 minutes and the pause after X stopped answering | disposable; a lost file forgets the count until X's window ends |
| `creative_renders.json` | `render_store` | Agent clips on Grok's side: post, the latest generations listed at its start, videos measured and their frame rate, state (rendering, ready, posted, failed) | disposable; a lost row is a lost render, never a post |
| `faceswap_jobs.json` | `faceswap_store` | Every face-swap remake (rendering, ready, rejected, failed, posted) and every declined source: a source is tried once for ever | guarded |
| `priority_quotes.json` | `quote_store` | Source-bound editorial reviews, permanent confirmed/uncertain native quote receipts and daily reservations | guarded, process lock; never clear an uncertain send without checking X |
| `self_reposts.json` | `self_repost_store` | Activation, own status IDs, one-hour due times, observed views, next half-hour turn and ambiguous undo/repost phases | guarded, process lock; preserve on restart |
| `reposted_tweets.json` | `repost_store` / `repost_tweet` | Permanent status-ID claims; uncertain reposts reserve publication budget and spacing; process lock beside the file | guarded |
| `editorial_review.jsonl` | `editorial_bot` | Audit trail of editorial attempts | append-only, outside the store |
| `reply_feedback.json` | `reply_feedback` | Three-day deterministic one-in-five Reply sample; exact own URL, actual observation ages, nullable counters and source/model/topic | disposable; never an admission history |
| `reply_performance.json`, `.md` | `reply_feedback` | Advisory targets, confirmed volume, process pipeline timings/outcomes, coverage, likes per 1,000 views, cohorts and separate follower delta | disposable; `.md` outside the store |
| `editorial_reach.json`, `.md` | `reach_report` | Seven-day view report | disposable; `.md` outside the store |
| `action_ledger.json` | `ledger` (`action_guard.record`) | Counted writes and debate turns per author, one JSON object per line, 90 days | own, fails closed |
| `~/BangerFactory/state.db` | `banger.store` | Daily Banger Factory: video id, source, hash, fingerprint, caption, schedule, status, X post. Outside the repo | SQLite with the factory's own lock; a lost file forgets the queue, never a posted claim in the ledger |
| `following_count.json` | `follow_policy.adjust_following` (`follow_account`, `bin/mass_unfollow.py`) | Following count used by the follow ceiling (`count`) and its last update (`updated`); the Operator's baseline is in the Account folder since issue #206 | guarded |
| `replied_tweets.json` | `replied_store` (`reply_to_tweet`) | Permanent status-ID history of Replies and uncertain submissions; never evicted | own, fails closed |
| `replied_tweets.json.lock` | `replied_store` | OS process lock for claims and every history update; held together with a thread lock | lock file; never delete while a writer may hold it |
| `tweet_history.json` | `twitter_client` | Published originals, dedup corpus | guarded |
| `engagement_log.csv` | `engagement_log` | Append-only action log | append-only, outside the store |
| `followed_accounts.json` | `follow_policy.record_followed` (`follow_account`) | Accounts followed by the bot or found already followed | guarded |
| `follow_quality_rejects.json` | `follow_policy` quality gate (`follow_account`) | Handles refused by the quality gate, 30 days | disposable |
| `followers_seen.json` | `follow_policy.record_followers` (`followback_job` scrape) | Followers the followers page showed, last seen, 30 days; the proof of a Follow-back | disposable |
| `follow_engagers_state.json` | `follow_engagers_bot` | Daily count, handles already tried | guarded |
| `like_bot_state.json` | `like_bot` | Daily count of like clicks, unconfirmed ones included | guarded |
| `liked_tweets.json` | `like_tweet` | Tweets already liked | disposable |
| `personality.json` | `personality_store` (`engagement_log`) | Per-account interaction dossiers | guarded |
| `pin_history.json`, `pin_daily_state.json` | `pin_bot` | Pin history, one attempt per day; a dry run marks its own `dry_run_date` | guarded |
| `follower_history.json` | `follower_tracker_bot` | Follower count samples | disposable |
| `dynamic_accounts.json` | `feed_sweeper_bot` | Accounts harvested from the feeds | disposable |
| `safari_health.json`, `safari_hygiene_state.json` | `health`, `safari_hygiene` | Failure counters, last Safari restart | disposable |
| `codex_lockout.json` | `llm_client` | End of a codex usage lockout, deleted once past or unreadable | disposable |
| `autonomous_log.md` (root) | `health` | One line per Safari recovery | append-only, outside the store |

Files active code reads but no active job writes, in `state/<BOT_ACCOUNT>/`
too:

| File | Read by | Holds | Policy |
|---|---|---|---|
| `whitelist_discovered.json` | `follow_policy`, `bin/mass_unfollow.py`; written by `account_curator.run_curator_cycle`, not scheduled | Handles the curator promoted to the whitelist, split from `whitelist.json` in issue #206 | guarded |
| `discovered_accounts.json` | `engage_bot`, `reply_agent` | Handles found by the removed discovery agents | disposable |
| `directives.md` | `evolution_store` | Rules the removed evolution agent last wrote | outside the store |
| `pruned_accounts.json`, `reinforced_accounts.json` | `evolution_store` | Handles skipped or weighted by the selectors | disposable |
| `tracked_accounts.json` | `account_curator.tracked_handles` | Scan pool for `early_bird` and `mega_watch` | disposable |
| `engagement_targets_log.json` | `account_curator.run_curator_cycle`, not scheduled | Per-author conversion weights | disposable |
| `replied_back.json` | `follow_policy` (`follow_account`, `follow_engagers_job`) | Frozen Engager list, see below | disposable |

`replied_back.json` has been frozen since 2026-09-23: replyback dedup moved
to the replied store and the Engager list to the ledger's debate turns.
The follow policy still reads it until its entries age out of the
ledger's 90 days; delete it, and the fallback in `follow_policy`,
around 2026-12-22.

`operator_prompt.md` stays tracked for `operator_cycle.sh`. Issue #193
deleted the root files no code read any more: `daily_state.json`,
`engine_health_alerts.json`, `growth_strategies.md`, `live_strategy.json`
and `suggestions_applied.log`.

A module declares a new state file once, as a `StateFile` with its default
and its policy. Guarded suits a guardrail, or a record that alone stops a
write action from repeating or exceeding a cap; disposable suits what the
bot can lose without acting more. Tests redirect `state_store.root()` to a
temp directory, and the former root location to an empty one, so a state
file never reaches the live one.

Run `git status` before `git pull`: a pull that deletes a file modified in
the checkout stops until that file is moved aside
([2026-09-23 root cleanup](HISTORY.md)). `debate_state.json` is untracked
and unused since debate turns moved to the ledger; it can be deleted.

### Deploying issue #193

The commit that takes the state files out of the index deletes them from
every checkout that pulls it, the live one included, and a missing file
reads as empty: the ledger would reset today's ceiling. Git refuses that
pull while a state file differs from its committed copy, which is always
the case live. Deploy it once, from the live checkout:

1. Stop the bot and its supervisor ([Stop](#stop),
   [Supervisors](#supervisors)); `pgrep -if "python.*main\.py"` prints
   nothing.
2. `git fetch origin`, then `git status --short`: only state files show
   up as modified or untracked. Set anything else aside first.
3. Copy the state, with the script from the incoming commit, since the
   checkout does not have it yet. The backup directory is outside the
   checkout and keeps this fixed name, so a second `save` finds it and
   stops:

   ```bash
   git show origin/main:bin/carry_state.sh > /tmp/carry_state.sh
   B=~/ai-twitter-bot-state-193
   bash /tmp/carry_state.sh save "$B" origin/main
   ```

   It lists the files the pull deletes and writes their SHA-256 to
   `$B/SHA256SUMS`. It refuses to start while `bot.lock` is held or a
   `main.py` runs from this checkout. It also refuses a non-empty `$B`
   (a backup is already there: go on from step 4 with it) and an
   `action_ledger.json` equal to its committed copy: the live ledger always
   holds rows the commit lacks, so an equal one means step 4 already ran
   and the live copies are gone; recover them from the existing backup.
   `save --force` skips that ledger check, for a checkout the bot never
   ran in; never use it on the live checkout.
4. Only once step 3 has printed `saved N files`, put back the committed
   copies, so git accepts the pull, then pull:

   ```bash
   git checkout HEAD -- $(awk '{print $2}' "$B/SHA256SUMS")
   git pull --ff-only origin main
   ```

5. Restore: `bin/carry_state.sh restore "$B"`. If git still tracks a
   saved file, it stops with `pull not done` and copies nothing: finish
   the pull, then run it again. Otherwise it copies back every saved file
   git now ignores, refuses to overwrite one that differs, and checks each
   against its checksum; it ends with `restored N files; N match the
   backup`. The five orphans above, neither tracked nor ignored, are
   `left out` and stay deleted.
6. `git status --short` prints nothing for the state files. Restart the
   bot only on the Operator's request.

If a step fails, the state is still in `$B`: copy it back by hand with the
bot stopped, and check the copies from the checkout with
`shasum -a 256 -c "$B/SHA256SUMS"` before restarting; only the orphans may
report missing. `tests/test_carry_state.py` replays the procedure on a
throwaway clone.

### Deploying issue #206

The commit moves `whitelist.json` and `respect_list.json` from the root to
`accounts/theaishrink/`, the whitelist without its `discovered` tier, and
adds `following_baseline.json` there. The pull deletes both root files; the
live whitelist may hold handles the curator promoted since its last commit.
Deploy it once, from the live checkout, the bot stopped. Pulled together
with issue #207, run `bin/migrate_state.py` between steps 1 and 2
([Deploying issue #207](#deploying-issue-207)): the script of step 2
refuses while the state waits at the root.

1. Save the two files and pull, as in [Deploying issue #193](#deploying-issue-193)
   but with a backup directory of its own. Stop the bot and its supervisor
   first; `pgrep -if "python.*main\.py"` prints nothing. `git fetch origin`,
   then `git status --short` shows only state files and `whitelist.json`.
   Then:

   ```bash
   git show origin/main:bin/carry_state.sh > /tmp/carry_state.sh
   B=~/ai-twitter-bot-state-206
   bash /tmp/carry_state.sh save "$B" origin/main
   ```

   `save` lists the live `whitelist.json` and `respect_list.json` among the
   files the pull deletes, with the state files of #193 if that issue is
   not deployed yet. It refuses a non-empty `$B`: a backup is already
   there, go on with it. Only once it has printed `saved N files`:

   ```bash
   git checkout HEAD -- $(awk '{print $2}' "$B/SHA256SUMS")
   git pull --ff-only origin main
   bin/carry_state.sh restore "$B"
   ```

   `restore` reports both files `left out`: they stay in `$B` only, and it
   ends with `nothing to restore`, or `restored N files` for the state
   files of #193.
2. Carry the values:

   ```bash
   uv run --with-requirements requirements.txt python bin/migrate_operator_data.py --from "$B"
   ```

   It refuses to start while `bot.lock` is held. It checks first, and writes
   nothing if a check fails: the old whitelist outside its `discovered` tier
   must equal `accounts/theaishrink/whitelist.json`, the old respect list
   `accounts/theaishrink/respect_list.json`, and the `baseline`, `as_of` and
   `note` still in `following_count.json` must equal
   `following_baseline.json`. A difference is an edit the live file held
   and the commit lacks: carry it into the Account's file by hand, commit
   it, and run the script again. It then adds the old `discovered` tier to
   `whitelist_discovered.json`, keeping any handle already there, and drops
   `baseline`, `as_of` and `note` from `following_count.json`, keeping
   `count` and `updated`. It prints one line per file, such as
   `whitelist_discovered.json: 31 handles, 31 added from 31 in the old
   discovered tier`. It writes no Operator file, and a second run changes
   nothing (`0 added`, `nothing to drop`).
3. Before restarting, `main.py --dry-run` must exit 0, and
   `git status --short` prints nothing: `whitelist_discovered.json` is
   ignored. Restart the bot only on the Operator's request.

Given a directory without `whitelist.json`, the script refuses while
`whitelist_discovered.json` does not exist yet. Until step 2 has created it,
even empty, every follow stops as on an unreadable guarded file
([Recovery](#recovery)), `account_curator` promotes nothing and
`bin/mass_unfollow.py` aborts: read as empty, the file would take the
promoted handles' Seed account standing and their protection from an
unfollow. The old files stay in `$B`: `shasum -a 256 -c "$B/SHA256SUMS"`
from the checkout reports these two missing.
`tests/test_migrate_operator_data.py` replays the migration on fixtures
shaped like the live files.

A pull made without the backup, after a `git checkout HEAD --` of the two
files, lost the live whitelist; its committed copy before #206 still holds
the `discovered` tier as last committed. Take both files from the commit
before the one that moved them, then run step 2:

```bash
B=~/ai-twitter-bot-state-206
P=$(git log -1 --format=%H --diff-filter=D -- whitelist.json)^
mkdir -p "$B"
git show "$P:whitelist.json" > "$B/whitelist.json"
git show "$P:respect_list.json" > "$B/respect_list.json"
```

The handles promoted after that commit are in `bot.log`, on the
`[CURATOR] PROMOTED` lines: add them to `whitelist_discovered.json` by
hand, with the bot stopped.

A new install, with no old whitelist to carry, writes `[]` in
`state/theaishrink/whitelist_discovered.json` before its first start
([Setup](#setup)).

### Deploying issue #207

The commit moves the state from the repo root to `state/<BOT_ACCOUNT>/`,
`state/theaishrink/` for the live Account. The pull deletes no state file,
git ignoring them since issue #193, but the new code reads them in the new
folder only, where a missing file reads as empty and an empty ledger resets
today's ceiling. The root state is `theaishrink`'s, the only Account before
the commit, so it goes to `state/theaishrink/` whatever `BOT_ACCOUNT` names.
`main.py` refuses to start, `--dry-run` included and whichever Account runs,
while a state file sits at the root and not in `state/theaishrink/`, or
differs from its copy there, and names it.
Deploy it once, from the live checkout:

1. Stop the bot and its supervisor ([Stop](#stop),
   [Supervisors](#supervisors)); `pgrep -if "python.*main\.py"` prints
   nothing. A supervisor left running restarts the new code into the same
   refusal, again and again.
2. `git fetch origin`, then `git status --short`: nothing but untracked
   files. Check that the pull deletes no live file, with the incoming
   script:

   ```bash
   git show origin/main:bin/carry_state.sh > /tmp/carry_state.sh
   B=~/ai-twitter-bot-state-207
   bash /tmp/carry_state.sh save "$B" origin/main
   ```

   With #193 and #206 deployed, it prints `moving to origin/main deletes no
   root file here: nothing to save`. If it saves files, the checkout is
   older: instead of step 3, finish step 1 of
   [Deploying issue #206](#deploying-issue-206) with this `$B` (checkout of
   the saved files, pull, restore), then run step 4 here, step 2 of #206
   with `--from "$B"`, and step 5 here.
3. `git pull --ff-only origin main`.
4. Move the state to `state/theaishrink/`, whatever `BOT_ACCOUNT` names:

   ```bash
   uv run --with-requirements requirements.txt python bin/migrate_state.py
   ```

   It refuses to start while `bot.lock` is held. It checks every file
   before it moves any, and moves nothing if a check fails: each state file
   at the root must be a regular file, and one already in
   `state/theaishrink/` must hold the same bytes. It then moves each file
   under the same name, with a hard link checked against the root file's
   SHA-256 before the root name goes: nothing is rewritten, parsed or
   created with defaults, and the Operator files of `accounts/theaishrink/`
   are never touched. It prints the destination first, then one line per
   file, such as
   `action_ledger.json: moved to state/theaishrink/, sha256 c01b14a2a6cd`,
   then `moved N files, 0 already there`. A file already there and
   identical only loses its root copy, which finishes a run cut short; a
   second run prints `nothing to move`.
5. Before restarting, `main.py --dry-run` must exit 0, `ls *.json` at the
   root lists no state file, and `git status --short` prints nothing.
   Restart the bot only on the Operator's request.

A refusal for a destination that differs means both places hold a copy,
and `main.py` refuses to start on it too: compare them by hand, keep the
right one (for the ledger, the one holding today's rows), move the other
outside the checkout, and run step 4 again.
`.<name>.<random>.tmp` files left at the root by a killed process are not
moved; delete them once the bot is stopped. `tests/test_migrate_state.py`
replays the move on fixtures shaped like the live files.

Rolling back past #207, with the bot stopped, puts the files back at the
root without overwriting any, before deploying the older code:

```bash
mv -n state/theaishrink/* . && rmdir state/theaishrink
```

`rmdir` fails while a file is left, because the root holds one of the same
name: compare them by hand.

## Legacy tools

- `bin/auto_improve.sh` exits unless `AUTO_IMPROVE_FORCE=1`; its prompt
  describes the old system. `operator_cycle.sh` runs only with
  `ENABLE_CODEX_OPERATOR=1` or `ENABLE_AI_MAINTENANCE=1`.
- `bin/mass_unfollow.py` unfollows by hand from `/following`. It refuses to
  run while the bot runs, unless `--force`, and records each unfollow in the
  ledger. Keep the bot stopped even with `--force`: the ledger has a single
  writer, and a row written beside the running bot can be lost. It drives
  Safari through the `safari` primitives and checks the bot's Toronto clock:
  it refuses to start Overnight and stops before its next unfollow at 00:00
  or on SIGTERM. A primitive also refuses to start a page script at that
  point; between a click and its confirm, the run then ends with the modal
  open and nothing unfollowed or recorded, and the next run cancels that
  modal before its first pick. A page script that gets no answer prints
  `JS err: OSAERR:no answer from Safari`; the osascript error, when there is
  one, follows in the same output under `[MASS_UNFOLLOW]` and is also in
  `bot.log`. `--max` defaults
  to 150. A rate limit triggers a cooldown, never an abort. A missing or
  unreadable `whitelist.json` or `whitelist_discovered.json`, or a missing
  or unreadable `respect_list.json` with `--keep legacy`, aborts the run
  before Safari: `whitelist_discovered.json` is missing until
  `bin/migrate_operator_data.py` has run
  ([Deploying issue #206](#deploying-issue-206)), and a keep-set without
  the handles it carries would unfollow them.
  `state/<account>/mass_unfollow_results.json` is rewritten after every
  unfollow.
- `bin/seed_fr_influencers.py` is a one-off from the French era.

## Skills

The operator skills live in `.claude/skills/` only; `.codex/skills` is a
relative symlink to it and OpenCode reads `.claude/skills` natively. They
match the 2026-09-20 policy: none drives a disabled surface. The manual
write skills follow [Manual writes](#manual-writes).

### Scheduled promotion recovery (November 10)

Quotes in `pending` never automatically resubmit. Inspect the exact own post and
source card before reconciling. An own-repost `undo_pending` can continue only
after observing the exact original no longer reposted; `repost_pending` confirms
only after the exact original is visibly reposted. Otherwise it stays held.
Do not delete these stores or reset next-due timestamps. Post/repost receipts,
not elapsed scheduler time, establish success. The ordinary restart workflow
preserves these files and all existing production histories.

November 12: the Operator will restart manually. Preserve `.bot_disabled` until
that start. The local `AWAKE_72H_START` window expires without another restart;
quotes and timed self-reposts stay disabled until explicitly changed. Native AI video
reposts use permanent repost claims; an unconfirmed click cannot be retried by
clearing the review record. Read-only diagnostics do not publish.
