"""Engine settings: each declared once, typed, bounded, read once at startup.

A setting is declared below with its name, type, default, optional floor or
ceiling, and a one-line description. `load()` reads `.env` once and resolves
every setting through these layers, the later one winning:

    declared default -> Account -> .env

The Account is accounts/<BOT_ACCOUNT>/account.toml (src/core/account.py): its
handle and language, the handle lists of its `[network]` that settings serve,
and the bounded settings its `[limits]` tightens. The process environment
still wins over `.env`, as it always has. Bounds are
applied once, after the merge, and to the Account's own values, so an Account
can only tighten a bound: a value past its floor or ceiling is brought back to
it and listed in `startup_warnings()`, which `main.py` logs. A `.env` key this
module does not know, or a value its type rejects, stops the start with a
`SettingsError` naming the key; so does a missing Account, or an unknown key
or badly typed value in its account.toml. Changing a setting needs a restart.

`main.py` calls `load()` before any other project import, so every module and
every model call sees `.env` whatever it imports first; a script or a test
that reads a setting before that loads it on that first read.

Read a setting when it is used, inside the function: `settings.get("X")`, or
`config.X` for a name src/core/config.py already serves, which it reads on
every access. Never copy one at module level, `X = settings.get("X")` or
`from ..core.config import X`: the copy keeps its import-time value and no
`settings_override` reaches it. A side-effect switch is a function that calls
`get` when it runs, like `config.dry_run()` or `config.follow_growth_mode()`.
Tests change settings only through the `settings_override` fixture
(tests/conftest.py), which restores them.

No module reads the environment but this one and `config.dry_run()`
(tests/core/test_settings.py). docs/CONFIGURATION.md carries a reference
generated from the declarations below: after changing one, run
`uv run python bin/configuration_doc.py --write`.

Layout: one section per lot of #187, opened by a header comment and kept
apart from the next by a blank line.
"""
import math
import os
import re
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import date

PROJECT_ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
ENV_FILE = os.path.join(PROJECT_ROOT, ".env")


class SettingsError(SystemExit):
    """A `.env` the bot must not start with."""


@dataclass(frozen=True)
class Setting:
    name: str
    type: type
    default: object
    description: str
    # A switch that must stay on takes floor=True: 0 is brought back to 1.
    floor: float | bool | None = None
    ceiling: float | None = None


DECLARED: dict[str, Setting] = {}
# Declared settings no code reads any more: accepted so a `.env` that still
# sets them starts, documented as to remove from it.
UNUSED: set[str] = set()
# Keys the shell scripts outside the engine read after sourcing `.env`.
SCRIPT_KEYS: set[str] = set()

_values: dict | None = None
_warnings: list[str] = []
_overrides: dict = {}


def _kind(setting: Setting) -> str:
    if setting.name == "AWAKE_72H_START":
        return "ISO timestamp with timezone or blank"
    if setting.name in {"REPLY_VOLUME_BOOST_DATE", "SKIP_SLEEP_NIGHT_DATE", "REPLY_WORKLOAD_BOOST_START_DATE"}:
        return "YYYY-MM-DD date or blank"
    if setting.type is bool:
        return "0 or 1"
    return "finite float" if setting.type is float else setting.type.__name__


def _check(setting: Setting, value):
    """A Python value for `setting`, or TypeError."""
    if value is None and setting.default is None:
        return value
    if setting.type is float and type(value) is int:
        return float(value)
    # nan passes every comparison of `_bound` as within bounds.
    if type(value) is not setting.type or (setting.type is float and not math.isfinite(value)):
        raise TypeError(f"{setting.name} takes {_kind(setting)}, not {value!r}")
    return value


def show(setting: Setting, value) -> str:
    """`value` as `.env` writes it: a switch as 0 or 1."""
    return str(int(value)) if setting.type is bool else str(value)


def _bound(setting: Setting, value):
    """`value` brought back within the bounds, and a warning if it moved."""
    shown = show(setting, value)
    if setting.ceiling is not None and value > setting.ceiling:
        return setting.ceiling, (f"{setting.name}={shown} is above its ceiling: "
                                 f"using {show(setting, setting.ceiling)}.")
    if setting.floor is not None and value < setting.floor:
        return setting.floor, (f"{setting.name}={shown} is below its floor: "
                               f"using {show(setting, setting.floor)}.")
    return value, None


def _declare(name, type_, default, description, *, floor=None, ceiling=None):
    if name in DECLARED:
        raise ValueError(f"setting {name} is declared twice")
    setting = Setting(name, type_, default, description, floor, ceiling)
    if _bound(setting, _check(setting, default))[1]:
        raise ValueError(f"setting {name}: default {default!r} is out of its bounds")
    DECLARED[name] = setting


def _declare_unused(name, type_, default):
    _declare(name, type_, default, "No effect: remove it from .env.")
    UNUSED.add(name)


def _script_keys(*names):
    SCRIPT_KEYS.update(names)


# ── #195 · src/core/config.py, and keys several lots share ──────────────────
# A folder name, not an X account: a live .env that predates BOT_ACCOUNT
# keeps starting on the Account it always ran.
_declare("BOT_ACCOUNT", str, "theaishrink", "Account the bot runs: the folder accounts/<name>/ holding its account.toml.")
_declare("BOT_HANDLE", str, "", "X handle the bot runs, without @; the Account's handle unless set.")
_declare("MAX_REPLIES_PER_CYCLE", int, 5, "Replies one reply cycle may ship.")
_declare("AI_CLI", str, "codex", "Primary LLM provider: codex by default; other providers require explicit configuration.")
_declare("NEWS_MODEL", str, None, "CLI model for Originals; unset or blank, the default of the CLI called (MODEL_DEFAULTS).")
_declare("REPLY_MODEL", str, None, "CLI model for Replies; unset or blank, the default of the CLI called (MODEL_DEFAULTS).")
_declare("PRIORITY_REPLY_MODEL", str, None, "CLI model for priority Replies; unset or blank, the default of the CLI called (MODEL_DEFAULTS).")
# The model the primary CLI runs for a model setting above left unset or
# blank. Ollama never reads them, it runs the call profile's model; nor does
# OpenCode, its own; nor a fallback, its *_FALLBACK_MODEL.
MODEL_DEFAULTS = {
    "NEWS_MODEL": {"codex": "gpt-5.4-mini", "claude": "claude-opus-4-8", "gemini": "gemini-2.0-flash"},
    "REPLY_MODEL": {"codex": "gpt-5.4-mini", "grok": "grok-4.7", "claude": "claude-haiku-4-5-20251001",
                    "gemini": "gemini-1.5-flash"},
    "PRIORITY_REPLY_MODEL": {"codex": "gpt-5.4-mini", "grok": "grok-4.7", "claude": "claude-haiku-4-5-20251001",
                             "gemini": "gemini-2.0-flash"},
}
_declare("PROFILE_LLM_PROVIDER", str, "codex", "Provider for profile surfaces; blank inherits AI_CLI.")
_declare("REPLY_LLM_PROVIDER", str, "codex", "Provider for Replies; blank inherits AI_CLI.")
_declare("GROK_REASONING_EFFORT", str, "low", "Reasoning effort for the authenticated Grok CLI draft provider; independent of Codex effort. Replies use tools disabled in an isolated directory.")
_declare("DRY_RUN", bool, False, "1 logs every write instead of doing it; config.dry_run() reads it at call time.")
_declare("REPLY_REVIEW_ONLY", bool, False, "Prepare Reply drafts for manual review and refuse all X writes. Local-only unless REPLY_MANUAL_DISCOVERY explicitly enables read-only scheduled discovery.", floor=False)
_declare("REPLY_MANUAL_DISCOVERY", bool, False, "Read-only source discovery and manual Reply drafting in four Toronto sessions; normally 20 attempts/session and 80/day, temporarily 50/session within an explicitly dated 200/day workload. Does not authorize X writes.", floor=False)
_declare("REPLY_MANUAL_ORDINARY", bool, False, "Require manual review/posting for ordinary Replies while retaining separately admitted watched-author actions. Uses restricted broad transport; never turns drafts into an automatic outbox.", floor=False)
_declare("REPLY_CURATED_MODE", bool, False, "Select established AI artists and sharp technical conversations; 100/day ceiling, inspected videos and scoped watched-author actions. Requires REPLY_INVITED_ONLY transport guards.", floor=False)
_declare("REPLY_BROAD_DISCOVERY", bool, False, "Feed and rotating artist/technical search discovery with source-bound Replies, at most 1500/day and five observed parent likes. Retains curated write restrictions, exact-source receipts and at least eight seconds between sends.", floor=False)
_declare("REPLY_FOR_YOU_FIRST", bool, False, "Prioritize For You discovery and recent engagement within broad Reply mode; ordinary sources expire after at most 60 minutes, including at final submission. Following and searches are secondary.", floor=False)
_declare("REPLY_BROAD_MIN_FOLLOWERS", int, 0, "Broad discovery: the author's profile must show at least this many followers before drafting (read once, kept six hours); 0 disables. The watched author and coach picks are exempt. Operator, 2026-12-05: \"recent with account >2000 followers\".", floor=0)
_declare("REPLY_MIN_FOLLOWERS", int, 5000, "Verified author follower floor in curated mode; unknown counts refuse.", floor=1000)
_declare("REPLY_SHORT_MAX_CHARS", int, 140, "Requested Reply character ceiling. Broad discovery additionally caps ordinary Replies at 260 characters, 50 words and three sentences, and watched Replies at 90 characters and 12 words; other curated modes cap ordinary Replies at 140; a lower configured value wins. Overlong drafts are refused, never cut mid-thought.", floor=40, ceiling=278)
_declare("REPLY_REQUIRE_PARENT_LIKE", bool, False, "Require an observed like on the exact admitted parent before every Reply. Only the Reply transaction authorizes ordinary parent likes; unrelated likes remain disabled in restricted modes.", floor=False)
_declare("REPLY_PARENT_LIKE_SHARE", float, 1.0, "Share of Replies whose parent the bot likes first when REPLY_REQUIRE_PARENT_LIKE is on; a stable draw on the status ID, so retries make the same choice. 1 likes every parent.", floor=0.0, ceiling=1.0)
_declare("CURATED_WATCH_REPLIES_PER_DAY", int, 3, "Watched-author Replies within the Account's configured topics and overall Reply cap; includes uncertain submissions.", floor=0, ceiling=1500)
_declare("CURATED_WATCH_REPOSTS_PER_DAY", int, 3, "Watched-author native repost ceiling including uncertain submissions. An explicit all-topic independent watched policy enables new originals without selective AI review.", floor=0, ceiling=1500)
_declare("CURATED_WATCH_REPLY_MIN_SECONDS", int, 21600, "Minimum gap between watched-author Replies, also subject to ordinary Reply spacing and jitter.", floor=8)
_declare("CURATED_WATCH_REPOST_MIN_SECONDS", int, 21600, "Minimum gap between watched-author reposts including uncertain submissions; independent repost spacing also applies.", floor=60)
_declare("REPLY_INVITED_ONLY", bool, False, "Restricted exact-source composition and own-receipt checks. Outside curated mode, explicit help/feedback requests only, at most 250/day and one per author/day, with other X writes disabled.", floor=False)
_declare("REPLY_PUBLIC_REQUESTS", bool, False, "In requested-Reply mode, also discover and answer explicit public requests for technical help or creative feedback; a mention is optional, a topic alone is insufficient.", floor=False)
_declare("REPLY_REVIEW_DAILY_LIMIT", int, 20, "Normal manual-review draft limit, including dismissed drafts; effective normal ceiling 80. An explicitly dated workload boost may temporarily allow up to 200. Zero disables drafts.", floor=0, ceiling=200)
_declare("REPLY_WORKLOAD_BOOST_START_DATE", str, "", "Fixed first Toronto calendar day of a temporary Reply workload; blank disables it. Restarts never move the start date.")
_declare("REPLY_WORKLOAD_BOOST_DAYS", int, 4, "Number of Toronto calendar days in the dated workload boost; expiry is checked on every budget read without restart.", floor=1, ceiling=4)
_declare("REPLY_WORKLOAD_BOOST_TARGET", int, 200, "Temporary advisory daily Reply target and ceiling within the explicitly dated workload window; no filler obligation. Normal limits resume after expiry.", floor=1, ceiling=200)
_declare("VIDEO_ENABLED", bool, False, "Opt into isolated licensed-video workers and replace the main editorial schedule; defaults off.")
_declare("VIDEO_LIVE", bool, False, "Permit video API uploads/posts after explicit activation; DRY_RUN still overrides. Defaults off.")
_declare("POST_ONLY", bool, False, "Operator, 2026-11-24: start without any Reply, watched like or repost job, whichever launcher starts the bot; same as `main.py --post-only`. Videos only while the Operator is away.")
_declare("VIDEO_WITH_REPLIES", bool, False, "Operator, 2026-11-23: run the video scheduler and its reserved, inspected video posts alongside the restricted Reply modes (invited, curated, broad), which otherwise disable every non-Reply publication. Manual review mode still refuses all writes; VIDEO_LIVE and every video gate still apply.")
_declare("VIDEO_CONFIG_FILE", str, "", "Operator video TOML path; blank uses accounts/<BOT_ACCOUNT>/video.toml.")
_declare("VIDEO_CREDENTIALS_FILE", str, "", "Private (mode 600) JSON credentials path for official X API user access; never a token value.")
_declare("NEWS_CONFIG_FILE", str, "", "News worker TOML; blank uses the Account news.toml. NEWS_ENABLED adds it to normal bot startup.")
_declare("NEWS_WEBHOOK_URL", str, "", "Optional HTTPS draft destination, used only when news delivery_adapter is webhook.")
_declare("NEWS_WEBHOOK_TOKEN", str, "", "Optional bearer credential for the configured news draft webhook; never an X/email credential.")
_declare("NEWS_ENABLED", bool, False, "Run hourly verified news discovery with the normal bot; independent of video mode.")
_declare("NEWS_AUTO_PUBLISH", bool, False, "Explicit operator opt-in to publish verified main news picks through Safari. Backups remain drafts.")
_declare("NEWS_MIN_SECONDS_BETWEEN_POSTS", int, 7200, "Minimum gap between news publications, including uncertain attempts.", floor=1200)
_declare("MAX_ORIGINALS_PER_DAY", int, 8, "Originals per Toronto day.", floor=0, ceiling=8)
_declare("MIN_SECONDS_BETWEEN_POSTS", int, 1200, "Minimum gap between two Profile publications.", floor=1200)
_declare("POST_JITTER_SECONDS", int, 0, "Random delay added to the post spacing.", floor=0)
_declare("MIN_SECONDS_BETWEEN_REPLIES", int, 8, "Minimum gap between two Replies.", floor=8)
_declare("ACTION_GAP_SECONDS", int, 60, "Minimum gap between two actions on different posts: likes, Replies, reposts, quotes and follows share it.", floor=30)
_declare("ACTION_GAP_JITTER_SECONDS", int, 120, "Random delay added to the gap between two actions.", floor=15)
_declare("MAX_REPLIES_PER_DAY", int, 1400, "Maximum Replies per Toronto day, including unresolved submissions; the explicit upper ceiling is 1500, with lower mode-specific limits retained.", floor=0, ceiling=1500)
_declare("REPLY_ALL_DAY", bool, False, "Allow Reply workers and required parent likes at all hours; stop requests and daily limits still apply.", floor=False)
_declare("REPLY_JITTER_SECONDS", int, 7, "Random delay added to the Reply spacing.", floor=0)
_declare("FOLLOW_WHITELIST_ONLY", bool, True, "Follow only whitelisted accounts.")
_declare("FOLLOWBACK_BYPASS_WHITELIST", bool, True, "Let Follow-backs past the whitelist.")
_declare("FOLLOW_ENFORCE_RATIO", bool, False, "Keep following under FOLLOW_RATIO_CEILING x followers.")
_declare("FOLLOW_RATIO_CEILING", float, 0.8, "Following-to-followers ratio when the ratio is enforced.")
_declare("FOLLOW_TOTAL_CAP", int, 300, "Accounts followed in total.", floor=0, ceiling=3500)
_declare("FOLLOW_GROWTH_MODE", bool, False, "Untie the following ceiling from the followers count.")
_declare("FOLLOW_LOW_PHASE_CEILING", int, 150, "Following ceiling while followers are under FOLLOW_LOW_PHASE_FOLLOWERS.")
_declare("FOLLOW_LOW_PHASE_FOLLOWERS", int, 300, "Followers count that ends the low phase.")
_declare("MIN_SECONDS_BETWEEN_FOLLOWS", int, 600, "Minimum gap between two follows.")
_declare("FOLLOW_SPACING_JITTER_SECONDS", int, 300, "Random delay added to the follow spacing.")
_declare("MAX_FOLLOWS_PER_DAY", int, 20, "Follows per day. Ceiling 40 since 2026-12-05 (Operator: \"find relevant accounts to follow everyday like 10 to 20\" plus follow-backs of big accounts that engage).", floor=0, ceiling=40)
_declare("CHURN_COOLDOWN_DAYS", int, 30, "Days before an account followed or unfollowed may be touched again.")
_declare("FOLLOW_ACTION_JITTER_SECONDS", int, 45, "Random pause around a follow action.")
_declare("BAN_SHORT_TERM_PRICE_TARGETS", bool, True, "Refuse text carrying a short-term price target; always on.",
         floor=True)
_declare("ENABLE_REPLY_SEARCH", bool, False, "Schedule the search reply job (main.py, src/replies/reply_bot.py).")
_declare("CONTENT_LANG_PRIMARY", str, "en", "Primary content language, en or fr (content_guard, editorial_bot); the Account's language unless set.")

# ── Shell scripts that source .env: operator_cycle.sh, bot_watchdog.sh ──────
_script_keys(
    "QUOTE_MODEL",
    "ROAST_MODEL",
    "LLM_MIN_SECONDS_BETWEEN_CALLS",
    "LLM_MAX_CALLS_PER_HOUR",
    "LLM_MAX_CALLS_PER_DAY",
    "ENABLE_AI_MAINTENANCE",
    "ENABLE_CODEX_OPERATOR",
    "OPERATOR_MODEL",
    "CODEX_BIN",
)

# ── #196 · src/guards, src/x ────────────────────────────────────────────────
_declare("DEBATE_MAX_TURNS_PER_AUTHOR_PER_DAY", int, 4, "Debate turns per Engager per Toronto day.",
         floor=0, ceiling=4)
# The duplicate check may only get stricter: a lower threshold or count, or a
# longer window, catches more duplicates (content_guard.is_duplicate).
# DUP_SHARED_BIGRAMS stops at 1: at 0, any Original of the last
# DUP_TEXT_WINDOW_HOURS would make every new one a duplicate.
_declare("DUP_JACCARD_THRESHOLD", float, 0.45, "Content-word Jaccard that makes an Original a duplicate.",
         ceiling=0.45)
_declare("DUP_CONTAINMENT_THRESHOLD", float, 0.6, "Content-word containment that makes an Original a duplicate.",
         ceiling=0.6)
_declare("DUP_SHARED_BIGRAMS", int, 3, "Shared content bigrams that make an Original a duplicate.",
         floor=1, ceiling=3)
_declare("DUP_TOPIC_WINDOW_HOURS", float, 24.0, "Hours a post counts for the same-story check.", floor=24.0)
_declare("DUP_TOPIC_SHARED_WORDS", int, 3, "Content words shared with a same-entity post that make a same story.",
         floor=0, ceiling=3)
_declare("DUP_TEXT_WINDOW_HOURS", float, 48.0, "Hours a post counts for the text-similarity checks.", floor=48.0)
_declare("REPLY_MIN_CHARS", int, 8, "Shortest Reply content_guard accepts; generic applause is still refused.", floor=8)
_declare("RATIONED_SHAPE_WINDOW_HOURS", int, 6, "Hours a rationed opener shape blocks its reuse.")
_declare("FOLLOWING_COUNT_OVERRIDE", str, None, "Following count the ceiling uses instead of following_count.json; digits only.")
_declare("FOLLOW_MIN_FOLLOWERS", int, 2000, "Followers a non-Engager needs to pass the follow quality gate.")
_declare("FOLLOW_REQUIRE_ENGLISH", bool, True, "Refuse to follow a profile that does not read English.")
_declare("FOLLOW_REQUIRE_NICHE", bool, True, "Refuse to follow a non-Engager whose bio is off-niche.")
_declare("HUMAN_TYPO_HANDLES", str, "", "Comma-separated handles whose Replies get a human typo.")
_declare("BLANK_GRACE_AFTER_RESTART_SECONDS", int, 120, "Seconds after a Safari restart when blank pages do not count.")
_declare("PROFILE_VISIT_ALLOWLIST", str, "", "Comma-separated profiles the scraper may visit, besides our own; the Account's network.profile_visits unless set.")
_declare_unused("REPLY_LIKE_PARENT_PROB", float, 0.12)
_declare("NOTIFY_LIKE_REPLIES_COUNT", int, 3, "Replies under our latest post the notify job likes.")

# ── #197 · src/core ─────────────────────────────────────────────────────────
_declare("OLLAMA_MODEL", str, "qwen3.6:35b-a3b", "Model used only when Ollama is explicitly selected and a call profile names none.")
_declare("OLLAMA_BASE_URL", str, "http://localhost:11434", "HTTP endpoint used only when Ollama is explicitly selected.")
_declare("OLLAMA_NUM_CTX", int, 32768, "Ollama context window, in tokens.")
_declare("OLLAMA_NUM_PREDICT", int, 1800, "Tokens Ollama may generate per call.")
_declare("LLM_TIMEOUT_SECONDS", int, 180, "Default model-call timeout, and Ollama's floor.")
_declare("LLM_FALLBACK_CLI", str, "", "Fallback provider: codex, gemini or ollama; blank means none.")
_declare("LLM_DISABLE_FALLBACK", bool, True, "1 turns the fallback off whatever LLM_FALLBACK_CLI says; disabled by default.")
_declare("CODEX_REASONING_EFFORT", str, "", "Codex reasoning effort (for example xhigh); blank keeps the CLI's configured default.")
_declare("CODEX_MIN_TIMEOUT_SECONDS", int, 300, "Minimum primary Codex call budget, still cut short by sleep or breaks; 0 keeps the caller's timeout.", floor=0, ceiling=360)
_declare("LLM_FALLBACK_MODEL", str, "", "Model of every fallback call; blank, the fallback CLI's own below.")
_declare("CODEX_FALLBACK_MODEL", str, "gpt-5.4-mini", "Codex model as the fallback; blank means this default.")
_declare("GEMINI_FALLBACK_MODEL", str, "gemini-2.0-flash", "Gemini model as the fallback; blank means this default.")
_declare_unused("OPENCODE_FALLBACK_MODEL", str, "opencode/big-pickle")
_declare("FR_FORCED_REPLY_HANDLES", str, "", "Comma-separated handles whose posts always get French Replies; the Account's network.fr_forced_reply unless set.")

# ── #198 · src/replies, src/editorial ───────────────────────────────────────
_declare("EDITORIAL_OLLAMA_MODEL", str, "gemma4:31b", "Ollama model that drafts and reviews Originals.")
_declare("EDITORIAL_LLM_TIMEOUT_SECONDS", int, 300, "Minimum timeout of an editorial model call.")
_declare("DIRECT_REPLY_MAX_AGE_MINUTES", int, 7200, "Oldest post the search and feed-sweep Replies answer; For You first mode also enforces at most 60 minutes through submission.", floor=1)
_declare("DIRECT_REPLY_INTERVAL_MINUTES", int, 2, "Interval between search Reply cycles (the direct lane); in For You first mode the first search waits this interval so For You runs first.", floor=2)
_declare_unused("BESTIE_HANDLE", str, "")
_declare("VIP_SCAN_HANDLES", str, "", "Comma-separated accounts the direct_reply VIP scan answers; the Account's network.vip_scan unless set.")
_declare("DIRECT_REPLY_MAX_PER_CYCLE", int, 3, "Replies one direct_reply cycle may ship; zero disables its scheduled generation.", floor=0)
_declare("DIRECT_REPLY_QUERIES_PER_CYCLE", int, 8, "Search queries one direct_reply cycle scrapes.", floor=1)
_declare("DIRECT_REPLY_PRIORITY_QUERIES_PER_CYCLE", int, 0, "Rotating Latest searches of the Account's big_ai_hype authors within the total search budget; zero disables this lane.", floor=0, ceiling=16)
_declare("DIRECT_REPLY_CREATOR_QUERIES_PER_CYCLE", int, 0, "Rotating first-hour artist searches within the total read budget, after priority-author reads. Up to four generation attempts get an early turn within the cycle budget; zero disables this lane.", floor=0, ceiling=16)
_declare("DIRECT_REPLY_LATEST_QUERIES_PER_CYCLE", int, 4, "First-hour Latest searches reserved within the total search budget after priority-author and creator searches; remaining capacity goes to Top, with bounded backfill.", floor=0)
_declare("REPLY_PRIORITIZE_LARGE_ACCOUNTS", bool, False, "Prefer the Account's configured big_ai_hype authors in ordinary buffered Replies, then like tiers, author variety and observed post views; no follower-count or eligibility claim.", floor=False)
_declare("REPLY_VOLUME_BOOST_DATE", str, "", "Toronto date (YYYY-MM-DD) on which search, direct-cycle and per-feed Reply budgets double; blank disables it. Automatically expires at midnight; never changes pacing or admission.")
_declare("REPLY_DAILY_TARGET_MIN", int, 0, "Advisory daily Reply target; never changes admission or pacing.", floor=0)
_declare("REPLY_DAILY_TARGET_MAX", int, 0, "Upper advisory daily Reply target; neither a cap nor a quota to fill.", floor=0)
_declare("REPLY_CANDIDATE_BUFFER_LIMIT", int, 400, "Unprocessed source posts retained per search/feed lane in memory; no posting claims.", floor=1, ceiling=1000)
_declare("REPLY_CANDIDATE_BUFFER_TTL_SECONDS", int, 1800, "Maximum time an unused source stays buffered; source freshness may expire sooner.", floor=60, ceiling=3600)
_declare("REPLY_RECENT_MEMORY_COUNT", int, 100, "Confirmed Replies checked for repeated wording; prompt includes a compact older-pattern summary.", floor=20, ceiling=200)
_declare("REPLY_PREFERRED_MIN_LIKES", int, 2, "Prefer candidates with at least this many observed likes; never an eligibility floor. Zero disables the preference.", floor=0, ceiling=1000)
_declare_unused("DIRECT_REPLY_MAX_EN_PER_CYCLE", int, 9999)
_declare_unused("DIRECT_REPLY_FEED_SCAN_LIMIT", int, 150)
_declare_unused("DIRECT_REPLY_PROFILE_SCAN_LIMIT", int, 25)
_declare_unused("DIRECT_REPLY_HOT_QUERY_LIMIT", int, 20)
_declare_unused("DIRECT_REPLY_LIVE_QUERY_LIMIT", int, 20)
_declare("ENABLE_DEBATES", bool, True, "Let the debate job answer mentions; read at each cycle.")
_declare("DEBATE_MAX_PER_CYCLE", int, 3, "Debate Replies one debate cycle may ship.")
_declare("DEBATE_MAX_AGE_HOURS", float, 24.0, "Oldest mention the debate job answers.")
_declare("BABYSIT_WINDOW_MINUTES", float, 60.0, "Age of the latest post under which the babysitter sweeps replybacks.")
_declare("FEED_SWEEP_SCAN_LIMIT", int, 80, "Posts the feed sweep scrapes per feed.", floor=1)
_declare("REPLY_MIN_LIKES", int, 0, "Required observed parent likes before generation and again before submission; missing counts refuse when enabled.", floor=0)
_declare("FEED_SWEEP_INTERVAL_MINUTES", int, 8, "Interval between feed discovery and Reply cycles; For You runs first when configured, otherwise both feeds are scanned. Overlapping cycles coalesce.", floor=1)
_declare("FEED_FOLLOWING_EVERY_CYCLES", int, 10, "In For You first mode, read Following only after this many For You cycles, after its drafting turn; no Following read on startup.", floor=2)
_declare("FEED_SCROLL_PASSES", int, 8, "Maximum scrolls per verified Home feed; collect each viewport before scrolling.", floor=1, ceiling=40)
_declare("HOURLY_BREAK_MINUTES", int, 0, "Scheduled break length every three waking hours; 0 disables breaks.", floor=0, ceiling=10)
_declare("SKIP_SLEEP_NIGHT_DATE", str, "", "Explicit Toronto evening date (YYYY-MM-DD) whose following midnight-to-wake sleep is skipped once. Blank disables; stop requests still win.")
_declare("AWAKE_72H_START", str, "", "Explicit timezone-aware start of one awake window, `AWAKE_WINDOW_HOURS` long. Restarts never extend it; blank disables.")
_declare("AWAKE_WINDOW_HOURS", int, 72, "Length of the awake window that starts at `AWAKE_72H_START`, in elapsed hours (2026-12-13, Benoit: \"for the next 5 days all day all night\").", floor=1, ceiling=168)
_declare("PRIORITY_WATCH_INTERVAL_SECONDS", int, 20, "Poll watched authors independently of generation; five seconds supports the selective first-minute path. Browser transactions can delay discovery; this is not a delivery guarantee.", floor=5)
_declare("PRIORITY_WATCH_NOTIFICATIONS", bool, False, "Read watched-author status links from X notifications on each watch poll, then verify new exact originals for independent likes/reposts and any permitted Replies.", floor=False)
_declare("MEME_REPOST_ENABLED", bool, False, "Allow visually reviewed funny AI video reposts discovered by existing scans.", floor=False)
_declare("MEME_REPOST_DAILY_CAP", int, 2, "Maximum reviewed AI video reposts per Toronto day; uncertain sends hold further reposts.", floor=0, ceiling=20)
_declare("MEME_REPOST_MIN_LIKES", int, 0, "Optional exact-parent like floor for AI video reposts; zero imposes no popularity requirement.", floor=0)
_declare("MEME_REPOST_MIN_VIEWS", int, 0, "Optional exact-parent view floor for AI video reposts; zero imposes no popularity requirement.", floor=0)
_declare("MEME_REPOST_INTERVAL_MINUTES", int, 30, "Minimum spacing between confirmed AI video reposts.", floor=30)
_declare("PRIORITY_WATCH_DISPATCH_SECONDS", int, 2, "Check discovered watched posts for independent action and Reply work.", floor=2)
_declare("PRIORITY_WATCH_QUEUE_LIMIT", int, 80, "Maximum discovered watched originals retained in process memory, newest first.", floor=1, ceiling=200)
_declare("PRIORITY_WATCH_ACTIONS_PER_CYCLE", int, 4, "Maximum independent like/repost attempts per watch action dispatch.", floor=1, ceiling=8)
_declare("PRIORITY_WATCH_REPLY_RETRY_SECONDS", int, 60, "Initial watched Reply retry delay; repeated attempts double to the configured maximum or this value if longer. Permanent claims still govern admission.", floor=20)
_declare("PRIORITY_WATCH_REPLY_RETRY_MAX_SECONDS", int, 900, "Maximum repeated watched Reply cooldown; never shortens the initial retry delay.", floor=20, ceiling=900)
_declare("PRIORITY_WATCH_MAX_AGE_HOURS", int, 24, "Maximum age of new watched originals; never before the watch was first enabled.", floor=1, ceiling=24)
_declare("PRIORITY_WATCH_SCAN_LIMIT", int, 20, "Recent standalone originals collected per watched handle.", floor=1, ceiling=40)
_declare("PRIORITY_WATCH_REPLY_WINDOW_SECONDS", int, 60, "Selective watched actions and Replies are attempted only this long after the original's own timestamp (the Operator's local setting is 120 since 2026-11-25: within two minutes); late work is discarded. A goal, not a delivery guarantee.", floor=30, ceiling=300)
_declare("VIDEO_SHARE_ENABLED", bool, False, "Post reviewed viral AI videos found on X through the video's own Post Video menu, with a two to four word take, inside VIDEO_SHARE_WINDOWS (Operator's coach, 2026-11-25).")
_declare("VIDEO_SHARE_WINDOWS", str, "08:00-09:00=5,12:00-13:00=3,17:00-18:00=6,21:45-22:30=2", "Toronto windows and the most video shares in each, as HH:MM-HH:MM=count separated by commas. Opportunities, never a quota.")
_declare("VIDEO_SHARE_DAILY_CAP", int, 16, "Most video shares per Toronto day, uncertain submissions included.", floor=0, ceiling=24)
_declare("VIDEO_SHARE_MIN_LIKES", int, 500, "Observed likes a video post needs on its own page before it is reviewed.", floor=0)
_declare("VIDEO_SHARE_SPACING_MINUTES", int, 10, "Minutes between two video shares, and between a share and our own latest video post.", floor=5, ceiling=120)
_declare("VIDEO_SHARE_REQUIRE_CAST", bool, False, "Share only a clip whose creator text or legible captions name one of the people in the Account's video taste (Operator, 2026-11-25: a burger gag with none of them \"was not the case\").")
_declare("VIDEO_SHARE_MAX_AGE_HOURS", int, 36, "A video post older than this is not shared.", floor=1, ceiling=72)
_declare("CREATIVE_ENABLED", bool, False, "Studio posts (Operator, 2026-12-04): Grok Imagine clips made in the signed-in Safari session and posted through Grok's own Post to X button, short takes quoting fresh AI news posts, and Grok Imagine responses quoting new originals of the watched author. Slots and searches live in the Account's creative.toml.")
_declare("CREATIVE_IMAGINE_PER_DAY", int, 6, "Most Grok Imagine studio posts per Toronto day, uncertain sends included (Operator, 2026-12-04: \"at least 5 grok imagine posts per day\"; 2026-12-07: \"I want every day series on grok imagine\", \"push really really hard today for a lot of responses and new posts and views\": ceiling 30). Each slot is an opportunity, never filler.", floor=0, ceiling=30)
_declare("CREATIVE_IMAGINE_PAUSED_UNTIL", str, "", "Toronto date (YYYY-MM-DD) before which no Grok Imagine clip starts or posts (kinds imagine and watch: slots, the watched author's clips, the Operator's queued ideas); blank: no pause (Operator, 2026-12-09: \"pause grok imagine until Sunday then do things to the level of [our October 6 WoW Forever post] once a day\").")
_declare("CREATIVE_NEWS_PER_DAY", int, 4, "Most AI news takes per Toronto day, uncertain sends included.", floor=0, ceiling=8)
_declare("CREATIVE_WATCH_PER_DAY", int, 8, "Most Grok Imagine responses to the watched author per Toronto day, uncertain sends included.", floor=0, ceiling=20)
_declare("CREATIVE_MAX_POSTS_PER_DAY", int, 18, "Most studio posts of every kind per Toronto day, uncertain sends included (ceiling 60 from 2026-12-07, the Operator's daily series).", floor=0, ceiling=60)
_declare("FACESWAP_ENABLED", bool, False, "Face swaps (Operator, 2026-12-05): viral clips with one or two big, clear faces remade on redothat.ai with Elon, Trump, Jensen or Dario, reviewed and posted with the original's caption plus the name. Queries and profiles live in the Account's creative.toml.")
_declare("FACESWAP_PER_DAY", int, 6, "Most face-swap posts per Toronto day, uncertain sends included (Operator, 2026-12-05: \"lets do 5 to 10 face swap a day\"); they share the studio spacing and ceiling.", floor=0, ceiling=20)
_declare("FACESWAP_IN_FLIGHT", int, 2, "Remakes rendering on redothat.ai at once; a new one starts as soon as fewer run (Operator, 2026-12-05: \"always have one running\"). A render takes 20 to 60 minutes.", floor=1, ceiling=6)
_declare("FACESWAP_STARTS_PER_DAY", int, 24, "Remakes started on redothat.ai per Toronto day, failed renders included (Operator, 2026-12-05: \"maybe find 20 a day or something minimum\"; the tool is still in testing, so only reviewed ones are posted).", floor=0, ceiling=96)
_declare("REPLY_GIF_SHARE", float, 0.0, "Share of ordinary Replies sent with a GIF from X's own picker, a stable draw on the status ID (Operator, 2026-12-05: \"sometimes reply with a GIF, like maybe 30% of the time\"). Best effort: a Reply ships without the GIF when the picker fails.", floor=0.0, ceiling=1.0)
_declare("GROWTH_FOLLOW_ENABLED", bool, False, "The growth routine (Operator, 2026-12-05): follow relevant big AI accounts and big or verified accounts that liked or reposted our posts, then like and answer their pinned post and like one other recent post. Every follow cap still applies.")
_declare("GROWTH_FOLLOWS_PER_DAY", int, 15, "Relevant accounts the growth routine picks a day, spread evenly from 07:00 to 21:30 Toronto (Operator: \"10 to 20 the best ones ... at different time of the day\").", floor=0, ceiling=20)
_declare("FOLLOWBACK_BIG_PER_DAY", int, 15, "Big or verified accounts that liked or reposted our posts the growth routine follows back a day.", floor=0, ceiling=20)
_declare("FOLLOWBACK_BIG_MIN_FOLLOWERS", int, 1000, "Followers a verified account that engaged with our posts needs for a follow-back; an unverified one needs FOLLOW_MIN_FOLLOWERS.", floor=0, ceiling=1_000_000)
_declare("FOLLOWBACK_SCAN_MINUTES", int, 30, "Minutes between two reads of who liked and reposted our recent posts.", floor=10, ceiling=240)
_declare("QUOTE_THANKS_ENABLED", bool, False, "Operator, 2026-12-05: \"please reply to people quote retweeting my bangers and like it bro\". Each quote of one of our posts of the last 36 hours is liked and answered once (the ordinary Reply pipeline and its final checks).")
_declare("QUOTE_THANKS_PER_CYCLE", int, 3, "Quotes of our posts liked and answered per five-minute turn.", floor=1, ceiling=10)
_declare("QUOTE_SCAN_MINUTES", int, 20, "Minutes between two reads of one of our posts' quotes list; the most viewed posts are read first, two lists a turn.", floor=5, ceiling=240)
_declare("GROWTH_MINUTES", int, 10, "Minutes between two growth routine turns; one account at most per turn.", floor=5, ceiling=60)
_declare("CREATIVE_LIFE_PER_DAY", int, 0, "Most short funny everyday-life posts in the persona's voice per Toronto day (Operator, 2026-12-05: \"Bring posts funny like 'Bought gta6 for my sons today ...'\").", floor=0, ceiling=6)
_declare("CREATIVE_STARTUP_IMAGINE", bool, False, "One Grok Imagine post right after each start, outside the slots, still under the daily ceilings and the 40-minute spacing (Operator, 2026-12-05: \"1 grok imagine ... directly when we start\").")
_declare("FACESWAP_FRAME_CHECK", bool, False, "Before a searched clip goes to redothat, read its opening frame (X's video poster) with the review model and skip a poor or unsafe face-swap source (Operator, 2026-12-07: \"For ReDoThat we going to need better ones\"). Links sent in the lab group skip it.")
_declare("FACESWAP_BEST_START", bool, False,
         "Start each face-swap clip at the first second where redothat's face floor holds (bin/redothat_start.sh, "
         "yt-dlp and the redothat clone, ~/redothat-work/redothat by default), with '#t=' on the link.")
_declare("FACESWAP_MAX_SECONDS", int, 30, "Longest clip a face swap starts on, read on redothat before Start (Operator, 2026-12-05: \"only pick videos up to 30seconds max\").", floor=5, ceiling=120)
_declare("FACESWAP_RECIPE", str, "", "redothat recipe the face-swap job starts on, by its whole name on step 3 (its newest version). Blank: Auto, then Viggle on its refusal (2026-12-13: Ref2VA with Kaia's settings and the guard's seam, tail, stranger and veil checks).")
_declare("FACESWAP_REPORT_MINUTES", int, 30, "Minutes between the lab group's report of today's five best face-swap posts (views, likes, replies, reposts).", floor=10, ceiling=240)
_declare("FACESWAP_MIN_RATING", int, 7, "A face-swap remake is posted only when the frame review rates it this high out of 10 (Operator, 2026-12-05: a semi-failed swap \"we may or may not post it, you have to give it a rating on /10 and if you think we should post we post\").", floor=1, ceiling=10)
_declare("FACESWAP_LIKENESS_MIN", float, 0.0, "A face-swap remake is posted only when the face looks like its person: the median, over samples with a face of 60 px or more, of the best face's ArcFace likeness to the person's portrait (state/<account>/portraits/<person>.png or .jpg; bin/faceswap_likeness.py). 0 turns the check off. Benoit, 2026-12-10, 18:07, on a 7/10 Elon remake: \"we don't recognize Elon\" (it measured 0.38; the posted 8/10 remakes 0.55 to 0.78, failed swaps near 0).", floor=0.0, ceiling=1.0)
_declare("FACESWAP_LIKENESS_LOST_SECONDS", float, 1.0, "With the likeness check on (FACESWAP_LIKENESS_MIN), a "
         "face-swap remake is not posted when this many seconds of samples in a row, each with a face, measure under the "
         "person's floor, whatever the median says; 0 off. 2026-12-13: three takes of Trump on our pizza post lost him for "
         "1 to 2.5 s at a time (the source's Elon showing through, or a generic face), while every remake posted since "
         "December 10 dips 0.5 s at most.", floor=0.0, ceiling=30.0)
_declare("FACESWAP_FOLLOW_MIN", float, 0.0, "Share of a face-swap remake's samples that must still show its "
         "source clip's scene (colour or shape match of 0.5 or more against some moment of the source) for it to post; 0 off. "
         "2026-12-11: every remake of December 9 to 11 kept 98% to 100%, a Ref2VA render that left the clip for the "
         "profile's portrait kept 49%.", floor=0.0, ceiling=1.0)
_declare("BANGER_FACTORY_ENABLED", bool, False, "Daily Banger Factory (2026-12-14): from 06:00, read the operator's existing ChatGPT task result, check the ZIP, and post the qualifying videos on the day's slots. Off leaves the reply bot unchanged.")
_declare("BANGER_FACTORY_ROOT", str, "", "Folder for the factory inbox, processing, ready, published, failed, logs and state.db. Empty uses ~/BangerFactory. The media stays outside the repo.")
_declare("BANGER_CHATGPT_CHAT", str, "", "ChatGPT conversation to open in the signed-in Safari session for the morning ZIP. Empty: the factory does not browse. It never types or starts a task.")
_declare("BANGER_CHATGPT_TASK", str, "Daily Banger Factory", "Name of the ChatGPT scheduled task whose latest ZIP the factory downloads. The factory does not start a second task.")
_declare("BANGER_PER_DAY", int, 10, "Most factory videos posted on one Toronto day, uncertain uploads included. Fewer qualifying files means fewer posts.", floor=0, ceiling=10)
_declare("BANGER_CHECK_MINUTES", int, 15, "Minutes between looks for today's ChatGPT ZIP when it is not in yet. A look never starts a generation.", floor=5, ceiling=60)
_declare("BANGER_MIN_GAP_MINUTES", int, 20, "Minutes after a factory post before the next one can go out, so a late queue cannot publish in a burst.", floor=10, ceiling=120)
_declare("BANGER_LATE_GRACE_MINUTES", int, 15, "A slot this many minutes in the past can still be used. Older ready videos move to the next free slot or are skipped.", floor=0, ceiling=60)
_declare("TELEGRAM_FACESWAP_TOKEN", str, "", "Bot token of the face-swap lab's Telegram bot (Operator, 2026-12-05): it reports every remake to the Operator and Pierre's group, with the video, its rating and the review, and takes their links and notes. Empty: no Telegram.")
_declare("POST_CLEANUP_ENABLED", bool, False, "Delete a new post of ours that has too few views after a while (Operator, 2026-12-05: \"when we do a new post with this bot, if it does less than 1000 views in 8hours, delete it, otherwise leave it\"). Only the bot's own studio and face-swap posts made after the rule started; never Replies or the pinned post.")
_declare("POST_CLEANUP_MANUAL", bool, False, "The view rule also judges the posts made by hand on the profile from the moment it is on (Operator, 2026-12-06: \"you should delete even the manual posts if they dont meet the 1k views in 16hours\"); Replies and the pinned post never.")
_declare("X_PAGE_LOADS_PER_15_MIN", int, 85, "X page loads (each one boots X's web app, which asks account/settings.json) the bot may open in any 15 minutes; X answers this account 100 (read live, 2026-12-09), past which every X page stays on its black splash. Others using the account's X session in Safari share the 100.", floor=0, ceiling=100)
_declare("X_SEARCHES_PER_15_MIN", int, 44, "X searches (search pages and quote lists) the bot sends in any quarter of an hour; X answers this account 50 (read live 2026-12-09). The watched author's search may use all of them, a Reply search all but ten, a routine search all but twenty; past it a search waits instead of coming back empty.", floor=0, ceiling=50)
_declare("X_BACKGROUND_READS", bool, False, "A Reply's exact-source read and a one-screen X search run in a hidden Safari tab of their own instead of waiting for the front tab (2026-12-07); a read that finds nothing there is done in the front tab as before.")
_declare("X_READER_TAB", bool, False, "A hidden read of a post or a profile moves one kept hidden X tab to its page inside X's app instead of opening a tab of its own, so it takes none of X's 100 app loads a quarter of an hour (2026-12-09); searches still open their own tab.")
_declare("POST_CLEANUP_DAY_TIMES", str, "11:00,15:00,19:00,23:00", "Toronto times of the day passes of the view rule (Operator, 2026-12-07: \"delete the posts of the day that are low quality with low views ... Do this periodically 3 to 4 times a day\"); each pass runs once, within two hours of its time.")
_declare("POST_CLEANUP_DAY_HOURS", int, 3, "A post of the day is judged by a day pass only from this many hours after it went out.", floor=2, ceiling=12)
_declare("POST_CLEANUP_DAY_VIEWS_PER_HOUR", int, 0, "A day pass deletes a post of the day under this many views per hour of its age (capped at POST_CLEANUP_MIN_VIEWS); 0 turns the day passes off.", floor=0, ceiling=1000)
_declare("POST_CLEANUP_HOURS", int, 16, "Hours after a new post when its views are read once to keep or delete it.", floor=1, ceiling=72)
_declare("POST_CLEANUP_MIN_VIEWS", int, 1000, "A new post with fewer views than this at POST_CLEANUP_HOURS is deleted.", floor=1, ceiling=1000000)
_declare("CREATIVE_MIN_GAP_MINUTES", int, 40, "Minutes between two studio posts, uncertain sends included.", floor=15, ceiling=240)
_declare("CREATIVE_WATCH_GAP_MINUTES", int, 10, "Minutes a watched-author response keeps from the latest studio post, so it can answer fast.", floor=5, ceiling=120)
_declare("CREATIVE_IMAGINE_SECONDS", int, 15, "Grok Imagine clip length for studio posts: 6, 10 or 15 seconds (Operator, 2026-12-04: \"you can do 15 seconds video\").", floor=6, ceiling=15)
_declare("CREATIVE_WATCH_SECONDS", int, 10, "Grok Imagine clip length for a watched-author response: 6, 10 or 15 seconds; shorter clips answer faster.", floor=6, ceiling=15)
_declare("CREATIVE_60FPS", bool, False, "Every Grok Imagine clip is made in Agent mode, converted by the Agent with ffmpeg to 1080p at 60 frames per second, and posted only once one of its videos measures 50 fps or more; a clip that never does is not posted (Operator, 2026-12-05: \"make sure they all high quality 60 fps\", \"fully 60 fps\"). The dances carry their song. Off: clips come from Video mode at 24 fps.")
_declare("CREATIVE_STILL_FIRST", bool, False, "Before a Grok Imagine Agent clip, ChatGPT in Safari draws its opening frame and the Agent animates from it (Operator, 2026-12-06: \"use chat gpt to generate pictures first to help you\"); a clip whose still fails starts from its storyboard alone.")
_declare("CREATIVE_REVIEW", bool, False, "An agent rates each 60 fps Grok Imagine clip from its frames and its dialog (transcribed on the Mac) before it posts; a clip rated under CREATIVE_MIN_RATING, or saying a line twice, is made once more from a storyboard rewritten from the review, and dropped (kept in the records) when the second one fails too (the Operator, 2026-12-06: \"Please have an agent reviewing the grok imagine video before posting\").")
_declare("CREATIVE_MIN_RATING", int, 6, "A reviewed Grok Imagine clip posts only from this rating out of 10 (6: the review rated the Operator's \"This one was good\" clip of 2026-12-06 6/10, and his \"trash\" one 5/10 with a line said twice).", floor=1, ceiling=10)
_declare("CREATIVE_BEST_OF_DAY_AT", str, "", "Toronto time (HH:MM) from which, when fewer Grok Imagine clips posted today than CREATIVE_IMAGINE_PER_DAY and none is rendering, the day's best clip the review turned down only for its rating (CREATIVE_BEST_OF_DAY_MIN or more) posts. Blank: off. Benoit, 2026-12-10, 22:26: \"let's post the Best 2 grok imagine you have per Day\" (none had posted that day, every clip under the bar of 8).")
_declare("CREATIVE_BEST_OF_DAY_MIN", int, 6, "Lowest review rating out of 10 a clip turned down for its rating may post at CREATIVE_BEST_OF_DAY_AT.", floor=0, ceiling=10)
_declare("CREATIVE_RENDERS_IN_FLIGHT", int, 1, "Agent clips rendering at once; a new one starts only below this. One at a time: a clip's 60 fps version is told apart from another clip's only by coming after it started.", floor=1, ceiling=4)
_declare("CREATIVE_RENDER_CHECK_SECONDS", int, 150, "Seconds between two looks at a clip still rendering on Grok's side.", floor=60, ceiling=900)
_declare("CREATIVE_RENDER_TIMEOUT_MINUTES", int, 50, "An Agent clip not ready at 60 fps this long after its start is given up, never posted.", floor=15, ceiling=180)
_declare("CREATIVE_WATCH_MAX_AGE_MINUTES", int, 45, "A watched-author original older than this gets no Grok Imagine response.", floor=5, ceiling=240)
_declare("COACH_CHAT_URL", str, "", "The Operator's coach (a Grok bot in X chat) whose half-hourly reports the bot follows (2026-12-04): its picked posts are answered with its lines through the ordinary Reply checks, its post ideas go to the studio. Blank: no coach.")
_declare("COACH_READ_MINUTES", int, 15, "Minutes between two reads of the coach chat; between reads the coach job keeps doing the newest report's Replies and Likes, a bounded number a turn.", floor=5, ceiling=60)
_declare("COACH_REPLIES_PER_REPORT", int, 8, "Most of the coach's ready Replies sent in one turn of the coach job (a comment answer or a big post); the rest wait for the next turns.", floor=0, ceiling=30)
_declare("COACH_LIKES_PER_RUN", int, 20, "Most likes the coach job gives in one turn to the posts and comments the coach's report lists (2026-12-08); a Reply's own like before it is not counted here.", floor=0, ceiling=60)
_declare("COACH_VERBATIM", bool, False, "The coach's ready Reply line is sent as written instead of being redrafted in our voice (Operator, 2026-12-08: \"you click on reply it will reply the person you will just have to click submit\"); every final text rule still applies.")
_declare("COACH_EXTRA_POSTS_PER_DAY", int, 3, "Studio posts a day made from the coach's ideas: its text posts and credited quotes, each posted through its own button, and as many extra Grok Imagine clips between the studio's own slots; the studio's ceilings and spacing still apply.", floor=0, ceiling=8)
_declare("THANKS_HEART_FOLLOW_UPS", bool, True, "Operator, 2026-12-04: \"we post something they reply on it we reply on their reply then if they reply we just heart it\". A reply to one of our Replies is liked once, never answered.")
_declare("THANKS_PER_CYCLE", int, 3,"Maximum thank-you Replies to commenters per three-minute cycle; ordinary Reply spacing and the daily ceiling still apply.", floor=1, ceiling=10)
_declare("THANKS_HOT_MINUTES", int, 30, "After one of our video posts, comments are read every minute for this long and every one may be answered (X rewards early back and forth); afterwards every three minutes.", floor=0, ceiling=120)
_declare("THANKS_MAX_AGE_HOURS", int, 24, "A comment on one of our posts older than this is no longer answered.", floor=1, ceiling=72)
_declare("THANKS_POST_SCAN_MINUTES", int, 15, "Each of our commented posts has the replies under it read at most this often for comment answers (2026-12-05).", floor=5, ceiling=240)
_declare("PRIORITY_WATCH_MAX_REPLIES", int, 1, "Maximum Reply generations per dispatch; one selects the newest parent again after each generation.", floor=1, ceiling=2)
_declare("PRIORITY_WATCH_CATCHUP_SCROLLS", int, 3, "Collect each search viewport on the first poll and every fifteen minutes; zero disables bounded catch-up.", floor=0, ceiling=5)
_declare("PRIORITY_REPOST_MIN_SECONDS", int, 60, "Minimum gap for independently authorized watched reposts, including uncertain attempts.", floor=60)
_declare("PRIORITY_QUOTE_DAILY_CAP", int, 2, "Maximum selective watched quote posts per Toronto day when the Account opts in; pending sends count.", floor=0, ceiling=3)
_declare("PRIORITY_QUOTE_INTERVAL_MINUTES", int, 240, "Minimum interval between selective watched quotes, including uncertain sends.", floor=240)
_declare("FEED_SWEEP_MAX_REPLIES_PER_CYCLE", int, 8, "Reply generations one feed sweep may run per feed; zero disables generation.", floor=0)
_declare("FEED_SWEEP_HARVEST_MIN_LIKES", int, 100, "Likes that add a feed post's author to dynamic_accounts.json.")

# ── #199 · src/account ──────────────────────────────────────────────────────
_declare("PINNED_TRACKED_HANDLES", str, "",
         "Comma-separated handles the curator always tracks first (account_curator); the Account's network.pinned_tracked unless set.")
_declare("CURATOR_WINDOW_DAYS", int, 14, "Days of engagement log the curator scores.")
_declare("CURATOR_TRACKED_MAX", int, 40, "Earned accounts the curator tracks, pinned ones aside.")
_declare("CURATOR_MIN_ENGAGEMENTS", int, 3, "On-lane engagements an author needs to be tracked.")
_declare("CURATOR_DISCOVERED_PER_DAY", int, 3, "Accounts the curator may add to the whitelist discovered tier per day.")
_declare("CURATOR_DISCOVERED_MAX", int, 50, "Accounts the whitelist discovered tier holds at most.")
_declare("CURATOR_PROMOTE_MIN_ENGAGEMENTS", int, 5, "On-lane engagements an author needs to be promoted to the whitelist.")
_declare("PIN_MIN_LIKES", int, 2, "Likes an own post needs before pin_job may pin it.")
_declare("PIN_MAX_AGE_DAYS", int, 7, "Days after which a pin no longer defends its slot with the 1.3x rule.")
_declare("LIKE_TOP_TAB_PROBABILITY", float, 0.55, "Probability like_job searches the Top tab instead of Live.")
_declare("LIKE_BOT_PER_CYCLE", int, 10, "Search posts like_job hands to like_tweet per cycle.",
         floor=0, ceiling=10)
_declare("LIKE_BOT_DAILY_CAP", int, 500, "Daily background-like threshold; required Reply-parent likes are exempt. like_job also counts UNCONFIRMED clicks.",
         floor=0, ceiling=500)
_declare("LIKE_BOT_CYCLE_SECONDS", float, 30.0, "Seconds after taking the Safari lock past which like_job starts no like.")
_declare("FOLLOWBACK_CAP", int, 8, "Follow-back attempts per followback_job cycle.", floor=0, ceiling=8)
_declare("ENABLE_FOLLOW_ENGAGERS", bool, True, "Run follow_engagers_job.")
_declare("FOLLOW_ENGAGERS_PER_DAY", int, 10, "Engagers follow_engagers_job follows per Toronto day.",
         floor=0, ceiling=10)
_declare("FOLLOW_ENGAGERS_PER_CYCLE", int, 2, "Engagers follow_engagers_job follows per cycle.", floor=0, ceiling=2)

# ── End of declarations ─────────────────────────────────────────────────────


# Credentials and endpoints the model CLIs read from their own environment:
# `.env` may carry them for the subprocesses, the bot itself never reads them.
_CLI_PASSTHROUGH = re.compile(r"^(?:[A-Z0-9_]+_API_KEY|OLLAMA_HOST|(?:ANTHROPIC|OPENAI|GEMINI|GOOGLE|CODEX|OPENCODE)_[A-Z0-9_]+)$")


def known_keys() -> set[str]:
    return set(DECLARED) | SCRIPT_KEYS


def _is_known(key: str) -> bool:
    return key in known_keys() or bool(_CLI_PASSTHROUGH.match(key))


def process_environment(overrides: dict[str, str]) -> dict[str, str]:
    """Copy inherited CLI credentials/settings with child-only overrides."""
    return {**os.environ, **overrides}


def load(env_file: str | None = None, environ=None) -> None:
    """Read `.env` once, check it, resolve every setting. Later calls do nothing.

    Keys in `.env` also reach `environ` (os.environ by default) unless it
    already holds them, for `config.dry_run()` and the model CLIs, which
    read it.
    """
    global _values, _warnings
    if _values is not None:
        return
    environ = os.environ if environ is None else environ
    from_file = _read_env_file(ENV_FILE if env_file is None else env_file)
    unknown = sorted(k for k in from_file if not _is_known(k))
    if unknown:
        raise SettingsError(f"Unknown key in .env: {', '.join(unknown)}. Remove it, or declare it "
                            "in src/core/settings.py.")
    raw = {**from_file, **environ}
    account, warnings = _account_layer(raw.get("BOT_ACCOUNT", DECLARED["BOT_ACCOUNT"].default))
    values, problems = {}, []
    for name, setting in DECLARED.items():
        value = account.get(name, setting.default)
        if name in raw:
            try:
                value = _parse(setting, raw[name])
            except ValueError:
                problems.append(f"{name}={raw[name]!r} (expected {_kind(setting)})")
        values[name] = value
    if problems:
        raise SettingsError(f"Bad value in .env or the environment: {'; '.join(problems)}.")
    for name, value in values.items():
        values[name], warning = _bound(DECLARED[name], value)
        if warning:
            warnings.append(warning)
    if values["REPLY_MANUAL_ORDINARY"]:
        values["REPLY_BROAD_DISCOVERY"] = True
    if values["REPLY_BROAD_DISCOVERY"]:
        values["REPLY_CURATED_MODE"] = True
    if values["REPLY_CURATED_MODE"]:
        # Curated discovery retains exact-source composition and own-receipt
        # verification from the restricted Reply transport, even under env overrides.
        values["REPLY_INVITED_ONLY"] = True
    for key, value in from_file.items():
        environ.setdefault(key, value)
    _values, _warnings = values, warnings


def get(name: str):
    """The effective value of a declared setting."""
    setting = _declared(name)
    if name in _overrides:
        return _overrides[name]
    if _values is None:
        load()
    return _values[setting.name]


REPLY_BUDGET_NAMES = (
    "DIRECT_REPLY_QUERIES_PER_CYCLE", "DIRECT_REPLY_MAX_PER_CYCLE",
    "FEED_SWEEP_MAX_REPLIES_PER_CYCLE",
)


def reply_budget(name: str) -> int:
    """A discovery/generation budget, doubled only on the selected Toronto day.

    Check the clock at each cycle so a running process returns to its baseline
    without a restart. This helper cannot change a publication guard or target.
    """
    if name not in REPLY_BUDGET_NAMES:
        raise KeyError(f"{name} is not a Reply discovery/generation budget")
    value = get(name)
    boost_date = get("REPLY_VOLUME_BOOST_DATE")
    if boost_date:
        from ..guards.active_hours import now_local
        if now_local().date().isoformat() == boost_date:
            return value * 2
    return value


def is_overridden(name: str) -> bool:
    """Whether a `settings_override` holds `name`, for a setting read at call
    time from the environment, like `config.dry_run()`."""
    return _declared(name).name in _overrides


def startup_warnings() -> list[str]:
    """The values `load()` brought back to a bound."""
    return list(_warnings)


def source_modified_at() -> float:
    """Configuration-file timestamp for conservative legacy-worker handover."""
    try:
        return os.path.getmtime(ENV_FILE)
    except OSError:
        return 0.0


def bounded() -> dict:
    """Each setting with a floor or a ceiling: its effective value and its
    bounds, for `main.py --dry-run`."""
    report = {}
    for name, setting in DECLARED.items():
        bounds = {key: bound for key, bound in (("floor", setting.floor), ("ceiling", setting.ceiling))
                  if bound is not None}
        if bounds:
            report[name] = {"value": get(name), **bounds}
    return report


@contextmanager
def overriding():
    """Yield `override(NAME=value, ...)`; every override ends with the block.

    A value is checked against its type and bound like a `.env` value; the
    `settings_override` fixture wraps this for tests.
    """
    saved = dict(_overrides)

    def override(**values):
        for name, value in values.items():
            setting = _declared(name)
            _overrides[name] = _bound(setting, _check(setting, value))[0]

    try:
        yield override
    finally:
        _overrides.clear()
        _overrides.update(saved)


def _account_layer(name: str) -> tuple[dict, list[str]]:
    """The settings the Account `name` sets, each within its bound, and a
    warning for each value brought back to it."""
    from . import account
    loaded = account.load(name)
    layer = {"BOT_HANDLE": loaded.handle, "CONTENT_LANG_PRIMARY": loaded.language}
    # The Account's network lists, as the comma-separated settings read them.
    layer.update({"PROFILE_VISIT_ALLOWLIST": ",".join(loaded.network.profile_visits),
                  "VIP_SCAN_HANDLES": ",".join(loaded.network.vip_scan),
                  "PINNED_TRACKED_HANDLES": ",".join(loaded.network.pinned_tracked),
                  "FR_FORCED_REPLY_HANDLES": ",".join(loaded.network.fr_forced_reply)})
    warnings = []
    for key, value in loaded.limits.items():
        setting = DECLARED.get(key)
        if setting is None or (setting.floor is None and setting.ceiling is None):
            raise account.AccountError(f"{loaded.file}: limits.{key} is not an engine setting "
                                       "with a floor or a ceiling.")
        try:
            value = _check(setting, value)
        except TypeError as exc:
            raise account.AccountError(f"{loaded.file}: limits.{exc}.") from None
        layer[key], warning = _bound(setting, value)
        if warning:
            warnings.append(f"{loaded.file}: {warning}")
    return layer, warnings


def _declared(name: str) -> Setting:
    try:
        return DECLARED[name]
    except KeyError:
        raise KeyError(f"{name} is not a declared setting") from None


def _read_env_file(path: str) -> dict:
    """KEY=VALUE lines, the first occurrence of a key winning."""
    values = {}
    try:
        with open(path) as f:
            for raw in f:
                line = raw.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, value = line.split("=", 1)
                key = key.strip()
                if key:
                    values.setdefault(key, value.strip().strip('"').strip("'"))
    except OSError:
        pass
    return values


def _parse(setting: Setting, raw: str):
    if setting.type is bool:
        if raw not in ("0", "1"):
            raise ValueError(raw)
        return raw == "1"
    value = setting.type(raw)
    if setting.name == "AWAKE_72H_START" and value:
        from datetime import datetime
        parsed = datetime.fromisoformat(value)
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise ValueError(raw)
    if setting.name in {"REPLY_VOLUME_BOOST_DATE", "SKIP_SLEEP_NIGHT_DATE", "REPLY_WORKLOAD_BOOST_START_DATE"} and value:
        if date.fromisoformat(value).isoformat() != value:
            raise ValueError(raw)
    if setting.type is float and not math.isfinite(value):
        raise ValueError(raw)
    return value
