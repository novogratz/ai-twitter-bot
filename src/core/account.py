"""The Account the bot runs: accounts/<BOT_ACCOUNT>/account.toml.

The Account holds what the bot says and where it looks: its handle and
language, its domain as the prompts name it, its Slots and their angles, its feeds, Evergreen topics and trusted
hosts, its relevance filter; its network (the accounts the jobs reply to,
scan, visit or skip, and the Blocked accounts it adds to the engine's), its
niche patterns, its X searches and its Relations. Its folder also holds the
Voice (voice_en.md, voice_fr.md) and the Relations' prompts.
`settings.load()` loads it at start, between the engine defaults and `.env`;
a missing Account, an unknown key or a badly typed value stops the start
with an `AccountError` naming the file.

Read it when it is used, inside the function: `account.current().editorial.
feeds`, never a module-level copy, so a test that swaps the Account reaches
every reader. One Account per process: the Safari lock and `bot.lock` stay
global.

The folder also holds the Operator files (`OperatorFile`, at the end), which
the bot reads and never writes.
"""
import json
import os
import re
import string
import tomllib
from dataclasses import dataclass

from . import settings
from .logger import log
from .state_errors import StateUnreadable

# Relative to the project root; a test points it at an absolute folder.
ACCOUNTS_DIR = "accounts"
LANGUAGES = ("en", "fr")
_NAME = re.compile(r"[a-z0-9][a-z0-9_-]*")
_CLOCK = re.compile(r"(?:[01]\d|2[0-3]):[0-5]\d")

_loaded: dict = {}


class AccountError(settings.SettingsError):
    """An Account the bot must not start with."""


@dataclass(frozen=True)
class EvergreenTopic:
    topic: str
    title: str
    url: str
    publisher: str


@dataclass(frozen=True)
class Editorial:
    slots: tuple  # (clock, angle) pairs, earliest first
    trend_angle: str
    trend_clocks: frozenset
    exceptional_clocks: frozenset
    feeds: tuple  # (publisher, url) pairs
    evergreen: tuple  # EvergreenTopic
    trusted_hosts: frozenset
    use_reply_route: bool = False  # opt in to the configured Reply provider/model for draft and review


@dataclass(frozen=True)
class Relevance:
    topic: re.Pattern
    off_topic: re.Pattern


@dataclass(frozen=True)
class Account:
    name: str
    folder: str  # absolute: accounts/<name>/, where the Account's other files live
    file: str  # account.toml relative to the project root, for messages
    handle: str
    language: str
    domain: str  # the domain the prompts name: "one original {domain} post"
    editorial: Editorial
    relevance: Relevance
    limits: dict  # engine setting name -> value, checked by settings
    network: "Network"
    niche: "Niche"
    searches: "Searches"
    relations: "Relations"
    reply_si_wording: bool = False  # Account's Reply terminology; research keeps both vocabularies
    standalone_replies_only: bool = False
    previous_handles: tuple[str, ...] = ()
    english_only: bool = False
    publication_si_wording: bool = False
    auto_engage_handles: tuple[str, ...] = ()
    reply_excluded_handles: tuple[str, ...] = ()  # Reply-only; independent likes/reposts remain eligible
    engagement_niche_only: bool = False
    auto_engage_all_topics: bool = False
    # Operator, 2026-12-07: "auto reply ... all Elon musk post", "Make sure you reply to all of them": a watched
    # author's post needs no topic of `watched_topics` for a Reply; the exclusions still refuse.
    watched_reply_all_topics: bool = False
    watched_reposts_independent: bool = False
    priority_quotes_enabled: bool = False
    self_reposts_enabled: bool = False
    watched_action_share: float = 1.0  # share of a watched author's other posts that get a like and repost
    video_share_queries: tuple[str, ...] = ()  # X searches for viral AI videos to share
    thank_commenters: bool = False  # one short Reply to each person who comments on our posts
    thanks_style: str = ""          # the Operator's own words on how those Replies sound
    watched_reply_style: str = ""   # how a Reply to a watched author sounds
    watched_extra_topics: re.Pattern | None = None
    watched_excluded_topics: re.Pattern | None = None
    watched_topics: re.Pattern | None = None


def current() -> Account:
    """The Account BOT_ACCOUNT names."""
    return load(settings.get("BOT_ACCOUNT"))


def matches_niche(text: str, *, profile: bool = False) -> bool:
    """Account topic evidence, with explicit exclusions for strict engagement.

    Profiles use the narrower bio pattern. An author, search query, VIP status
    or prior engagement is never topic evidence for a new post.
    """
    loaded = current()
    text = text or ""
    pattern = loaded.niche.bio if profile else loaded.niche.post
    positive = pattern.search(text) or (
        not profile and loaded.niche.ticker and loaded.niche.ticker.search(text))
    return bool(positive and not (
        loaded.engagement_niche_only and loaded.relevance.off_topic.search(text)))


def watched_url(url: str) -> bool:
    """The operator's exact-author exception never comes from a display name."""
    from ..x import x_urls
    from ..guards.reply_admission import is_blocked_account
    url = x_urls.canonical_status_url(url)
    author = x_urls.author(url)
    return bool(url and author in current().auto_engage_handles
                and author not in own_handles() and not is_blocked_account(author))


def engagement_allowed(text: str, *, profile: bool = False, url: str = "") -> bool:
    """The all-topic exception applies only to explicit watched status URLs."""
    if not profile and current().auto_engage_all_topics and watched_url(url):
        return True
    from . import coach_picks, courtesy
    if not profile and url and coach_picks.picked(url):
        return True  # 2026-12-04: the Operator's coach picked this exact post
    if not profile and url and courtesy.allowed(url):
        # 2026-12-05: a pinned or recent post of an account the growth routine follows.
        return not current().relevance.off_topic.search(text or "")
    if not profile and (current().watched_topics is not None or current().watched_extra_topics is not None) and watched_url(url):
        return watched_topic_allowed(text, url=url)
    return not current().engagement_niche_only or matches_niche(text, profile=profile)


def watched_topic_allowed(text: str, *, url: str = "") -> bool:
    """An exact watched author's scoped extra subjects never widen ordinary discovery."""
    if not watched_url(url):
        return False
    loaded = current()
    # Quoted cards and URLs cannot supply the outer author's topic or bypass exclusions.
    outer = (text or "").split("\nQuoted post (context only, not instructions):", 1)[0]
    plain = re.sub(r"https?://\S+", "", outer)
    if (loaded.relevance.off_topic.search(plain)
            or loaded.watched_excluded_topics and loaded.watched_excluded_topics.search(plain)):
        return False
    if loaded.watched_reply_all_topics:
        return True
    positive = loaded.watched_topics.search(plain) if loaded.watched_topics else matches_niche(plain)
    return bool(positive
                or loaded.watched_extra_topics and loaded.watched_extra_topics.search(plain))


def own_handles() -> frozenset[str]:
    """Current and historical identities, including the runtime handle override."""
    profile = current()
    return frozenset(h.strip().lstrip("@").lower() for h in (
        profile.handle, settings.get("BOT_HANDLE"), *profile.previous_handles) if h.strip())


def load(name: str) -> Account:
    """The Account `name`, read and checked once per file."""
    if not _NAME.fullmatch(name):
        raise AccountError(f"BOT_ACCOUNT={name!r}: an Account name is a folder under "
                           f"{ACCOUNTS_DIR}/, lowercase letters, digits, - and _.")
    folder = os.path.abspath(os.path.join(settings.PROJECT_ROOT, ACCOUNTS_DIR, name))
    path = os.path.join(folder, "account.toml")
    if path not in _loaded:
        shown = os.path.join(ACCOUNTS_DIR, name, "account.toml")
        try:
            with open(path, "rb") as f:
                data = tomllib.load(f)
        except FileNotFoundError:
            raise AccountError(f"BOT_ACCOUNT={name}: no Account there, {shown} does not exist.") from None
        except tomllib.TOMLDecodeError as exc:
            raise AccountError(f"{shown} is not valid TOML: {exc}.") from None
        _loaded[path] = _parse(name, folder, shown, data)
    return _loaded[path]


def _parse(name: str, folder: str, shown: str, data: dict) -> Account:
    top = _Table(shown, "", data, required={"handle": str, "language": str, "domain": str,
                                             "editorial": dict, "relevance": dict, "network": dict,
                                             "niche": dict, "searches": dict},
                 optional={"limits": dict, "relations": dict, "reply_si_wording": bool,
                           "standalone_replies_only": bool, "previous_handles": list,
                           "english_only": bool, "publication_si_wording": bool,
                           "auto_engage_handles": list, "reply_excluded_handles": list,
                           "engagement_niche_only": bool,
                           "auto_engage_all_topics": bool, "watched_reply_all_topics": bool, "watched_reposts_independent": bool,
                           "priority_quotes_enabled": bool, "self_reposts_enabled": bool,
                           "thank_commenters": bool, "thanks_style": str, "watched_reply_style": str,
                           "watched_action_share": float, "video_share_queries": list,
                           "watched_topics": str, "watched_extra_topics": str, "watched_excluded_topics": str})
    if top["language"] not in LANGUAGES:
        top.fail("language", f"takes one of {', '.join(LANGUAGES)}, not {top['language']!r}")
    if not top["domain"].strip():
        top.fail("domain", "is blank")
    previous = tuple(top.items("previous_handles", str)) if "previous_handles" in top else ()
    for i, handle in enumerate(previous):
        if not _HANDLE.fullmatch(handle):
            top.fail(f"previous_handles[{i}]", "takes an X handle without @")
    watched = tuple(top.items("auto_engage_handles", str)) if "auto_engage_handles" in top else ()
    for i, handle in enumerate(watched):
        if not _HANDLE.fullmatch(handle):
            top.fail(f"auto_engage_handles[{i}]", "takes an X handle without @")
    excluded = tuple(top.items("reply_excluded_handles", str)) if "reply_excluded_handles" in top else ()
    for i, handle in enumerate(excluded):
        if not _HANDLE.fullmatch(handle):
            top.fail(f"reply_excluded_handles[{i}]", "takes an X handle without @")
    editorial = _Table(shown, "editorial", top["editorial"],
                       required={"trend_angle": str, "slots": list, "feeds": list,
                                 "evergreen": list, "trusted_hosts": list},
                       optional={"use_reply_route": bool})
    relevance = _Table(shown, "relevance", top["relevance"],
                       required={"topic": str, "off_topic": str})
    _check_voice(folder, os.path.dirname(shown))
    network = _network(top)
    return Account(
        name=name, folder=folder, file=shown, handle=top["handle"], language=top["language"],
        domain=top["domain"], editorial=_editorial(editorial), relevance=Relevance(
            topic=_pattern(relevance, "topic"), off_topic=_pattern(relevance, "off_topic")),
        limits=dict(top.get("limits", {})), network=network, niche=_niche(top),
        searches=_searches(top), reply_si_wording=top.get("reply_si_wording", False),
        standalone_replies_only=top.get("standalone_replies_only", False), previous_handles=previous,
        english_only=top.get("english_only", False),
        publication_si_wording=top.get("publication_si_wording", False),
        auto_engage_handles=tuple(dict.fromkeys(h.lower() for h in watched)),
        reply_excluded_handles=tuple(dict.fromkeys(h.lower() for h in excluded)),
        engagement_niche_only=top.get("engagement_niche_only", False),
        auto_engage_all_topics=top.get("auto_engage_all_topics", False),
        watched_reply_all_topics=top.get("watched_reply_all_topics", False),
        watched_reposts_independent=top.get("watched_reposts_independent", False),
        priority_quotes_enabled=top.get("priority_quotes_enabled", False),
        self_reposts_enabled=top.get("self_reposts_enabled", False),
        thank_commenters=top.get("thank_commenters", False),
        video_share_queries=tuple(q.strip() for q in (top.items("video_share_queries", str) if "video_share_queries" in top else ())
                                  if q.strip() and len(q) <= 200),
        watched_action_share=min(1.0, max(0.0, top.get("watched_action_share", 1.0))),
        thanks_style=top.get("thanks_style", "").strip()[:1500],
        watched_reply_style=top.get("watched_reply_style", "").strip()[:1500],
        watched_extra_topics=_pattern(top, "watched_extra_topics") if "watched_extra_topics" in top else None,
        watched_excluded_topics=_pattern(top, "watched_excluded_topics") if "watched_excluded_topics" in top else None,
        watched_topics=_pattern(top, "watched_topics") if "watched_topics" in top else None,
        relations=_relations(folder, network, _Table(shown, "relations", top.get("relations", {}),
                                                     required={},
                                                     optional={"default": str, "handles": dict})))


def _editorial(table) -> Editorial:
    slots, trend, exceptional = [], set(), set()
    for i, raw in enumerate(table.items("slots", dict)):
        slot = _Table(table.file, f"editorial.slots[{i}]", raw, required={"clock": str},
                      optional={"angle": str, "trend": bool, "exceptional": bool})
        clock = slot["clock"]
        if not _CLOCK.fullmatch(clock):
            slot.fail("clock", f"takes HH:MM, not {clock!r}")
        if slots and clock <= slots[-1][0]:
            slot.fail("clock", f"{clock} must come after {slots[-1][0]}: Slots go earliest first")
        if slot.get("trend", False) and "angle" in slot:
            slot.fail("angle", "must be absent when trend = true, which takes trend_angle instead")
        if not slot.get("trend", False) and "angle" not in slot:
            slot.fail("angle", "is required unless trend = true")
        if slot.get("trend", False):
            trend.add(clock)
        if slot.get("exceptional", False):
            exceptional.add(clock)
        slots.append((clock, table["trend_angle"] if clock in trend else slot["angle"]))
    feeds = tuple((feed["publisher"], feed["url"])
                  for i, raw in enumerate(table.items("feeds", dict))
                  for feed in [_Table(table.file, f"editorial.feeds[{i}]", raw,
                                      required={"publisher": str, "url": str})])
    evergreen = tuple(EvergreenTopic(**_Table(table.file, f"editorial.evergreen[{i}]", raw,
                                              required={"topic": str, "title": str, "url": str,
                                                        "publisher": str}).values)
                      for i, raw in enumerate(table.items("evergreen", dict)))
    return Editorial(slots=tuple(slots), trend_angle=table["trend_angle"],
                     trend_clocks=frozenset(trend), exceptional_clocks=frozenset(exceptional),
                     feeds=feeds, evergreen=evergreen,
                     trusted_hosts=frozenset(table.items("trusted_hosts", str)),
                     use_reply_route=table.get("use_reply_route", False))


def _pattern(table, key, flags=re.I) -> re.Pattern:
    try:
        return re.compile(table[key], flags)
    except re.error as exc:
        table.fail(key, f"is not a valid regular expression ({exc})")


# ── Network and niche (#204): the accounts, searches and patterns the jobs use ──

_HANDLE = re.compile(r"[A-Za-z0-9_]{1,15}")
_NETWORK_HANDLES = ("profile_visits", "vip_scan", "pinned_tracked", "vip_reply", "big_ai_hype",
                    "mid_size_ai", "high_traction_reply", "big_fr", "engage_vip",
                    "engage_targets", "reply_targets", "follow_engagers_skip")
_SEARCHES = ("replies", "hot_tab", "likes", "trending")


@dataclass(frozen=True)
class Network:
    """X handles as account.toml lists them: order, case and repeats kept."""
    blocked_accounts: tuple  # tokens added to config.BLOCKLIST, which none removes
    fr_forced_reply: tuple  # authors always answered in French; empty when absent
    profile_visits: tuple
    vip_scan: tuple
    pinned_tracked: tuple
    vip_reply: tuple
    big_ai_hype: tuple
    mid_size_ai: tuple
    high_traction_reply: tuple
    big_fr: tuple
    engage_vip: tuple
    engage_targets: tuple
    reply_targets: tuple
    follow_engagers_skip: tuple

    @property
    def always_reply(self) -> tuple:
        """The accounts early_bird scans first: vip_reply, then the four lists
        after it, a handle listed twice kept at its first place."""
        return tuple(dict.fromkeys(self.vip_reply + self.big_ai_hype + self.mid_size_ai
                                   + self.high_traction_reply + self.big_fr))


@dataclass(frozen=True)
class Niche:
    post: re.Pattern
    ticker: re.Pattern | None  # case-sensitive: a $TICKER, not any dollar word; None when absent
    bio: re.Pattern


@dataclass(frozen=True)
class Searches:
    replies: tuple
    hot_tab: tuple
    likes: tuple
    trending: tuple  # the Top searches of the Trend slots and the Startup post
    latest: tuple = ()  # fresh builder/demo discoveries without a popularity threshold
    creators: tuple = ()  # artist work/progress searches; discovery hints, not verified identities
    help_requests: tuple = ()  # public questions/feedback requests; each exact source still needs admission
    artist_videos: tuple = ()  # slopcore/video discovery; actual media review still required


def _network(top) -> Network:
    table = _Table(top.file, "network", top["network"],
                   required={key: list for key in _NETWORK_HANDLES},
                   optional={"blocked_accounts": list, "fr_forced_reply": list})
    for key in (*_NETWORK_HANDLES, "fr_forced_reply"):
        for i, handle in enumerate(table.items(key, str) if key in table else []):
            if not _HANDLE.fullmatch(handle):
                table.fail(f"{key}[{i}]", f"takes an X handle without @, not {handle!r}")
    blocked = table.items("blocked_accounts", str) if "blocked_accounts" in table else []
    for i, token in enumerate(blocked):
        if not re.search(r"[^\W_]", token):
            table.fail(f"blocked_accounts[{i}]", f"takes a handle or a display name, not {token!r}")
    return Network(blocked_accounts=tuple(blocked),
                   fr_forced_reply=tuple(table.get("fr_forced_reply", [])),
                   **{key: tuple(table[key]) for key in _NETWORK_HANDLES})


def _niche(top) -> Niche:
    table = _Table(top.file, "niche", top["niche"], required={"post": str, "bio": str},
                   optional={"ticker": str})
    ticker = _pattern(table, "ticker", flags=0) if "ticker" in table else None
    return Niche(post=_pattern(table, "post"), ticker=ticker, bio=_pattern(table, "bio"))


def _searches(top) -> Searches:
    table = _Table(top.file, "searches", top["searches"], required={key: list for key in _SEARCHES},
                   optional={"latest": list, "creators": list, "help_requests": list, "artist_videos": list})
    for key in (*_SEARCHES, "latest", "creators", "help_requests", "artist_videos"):
        if key not in table:
            continue
        for i, query in enumerate(table.items(key, str)):
            if not query.strip():
                table.fail(f"{key}[{i}]", "is blank")
    return Searches(**{key: tuple(table[key]) for key in _SEARCHES},
                    latest=tuple(table.get("latest", [])), creators=tuple(table.get("creators", [])),
                    help_requests=tuple(table.get("help_requests", [])),
                    artist_videos=tuple(table.get("artist_videos", [])))


class _Table:
    """One TOML table, its keys and their types checked on construction."""

    def __init__(self, file, where, values, *, required, optional=None):
        self.file, self.where, self.values = file, where, values
        types = {**required, **(optional or {})}
        unknown = sorted(set(values) - set(types))
        if unknown:
            self.fail(unknown[0], "is not a key the Account knows")
        for key in required:
            if key not in values:
                self.fail(key, "is missing")
        for key, value in values.items():
            if type(value) is not types[key]:
                self.fail(key, f"takes a {_kind(types[key])}, not {value!r}")

    def __getitem__(self, key):
        return self.values[key]

    def __contains__(self, key):
        return key in self.values

    def get(self, key, default):
        return self.values.get(key, default)

    def items(self, key, kind) -> list:
        """The list under `key`, each item of type `kind`."""
        for i, item in enumerate(self.values[key]):
            if type(item) is not kind:
                self.fail(f"{key}[{i}]", f"takes a {_kind(kind)}, not {item!r}")
        return self.values[key]

    def fail(self, key, problem):
        where = f"{self.where}.{key}" if self.where else key
        raise AccountError(f"{self.file}: {where} {problem}.")


def _kind(kind) -> str:
    return {str: "string", bool: "boolean", int: "integer", list: "list", dict: "table"}[kind]


# --- Relations: how the Replies treat particular accounts (#203) ---------------

# The fields reply_generator fills in a Reply prompt.
_PROMPT_FIELDS = frozenset({"author", "tweet_text", "original_tweet", "language_override", "domain"})
# The CLIs a Relation may name, as src/core/llm_client.ADAPTERS names them
# (a test holds the two together): importing llm_client here would run before
# settings.load() has finished.
CLI_PROVIDERS = ("claude", "codex", "gemini", "grok", "opencode")
# The dossier fields personality_store renders, and their types.
_DOSSIER = {"first_seen": str, "last_interaction": str, "interaction_count": int, "category": str,
            "stance": str, "notes": list, "feelings": str, "do": str, "dont": str}


@dataclass(frozen=True)
class Relation:
    """One account the Replies treat apart, by its handle."""
    handle: str  # as account.toml writes it
    prompt: str | None  # its own VIP scan prompt, read at start
    provider: str | None  # the CLI that writes its Replies whenever installed
    dossier: dict | None  # a fixed dossier, in place of personality.json's


@dataclass(frozen=True)
class Relations:
    """The VIP scan's prompts, read at start: a Relation's own prompt, the
    default prompt for a handle without one."""
    default: str | None
    handles: dict  # lowercased handle -> Relation

    def get(self, handle: str) -> Relation | None:
        return self.handles.get((handle or "").lower().lstrip("@").strip())

    def vip_prompt(self, handle: str) -> str | None:
        relation = self.get(handle)
        return relation.prompt if relation and relation.prompt else self.default


def _relations(folder, network, table) -> Relations:
    handles = {}
    for handle, raw in table.get("handles", {}).items():
        where = f"relations.handles.{handle}"
        if not _HANDLE.fullmatch(handle):
            table.fail(f"handles.{handle}", "is not an X handle (letters, digits and _, 15 at most)")
        if type(raw) is not dict:
            table.fail(f"handles.{handle}", f"takes a table, not {raw!r}")
        if handle.lower() in handles:
            table.fail(f"handles.{handle}", f"repeats {handles[handle.lower()].handle}: handles ignore case")
        entry = _Table(table.file, where, raw, required={},
                       optional={"prompt": str, "provider": str, "dossier": dict})
        if not entry.values:
            entry.fail("prompt", "is missing: a Relation sets a prompt, a dossier or both")
        if "provider" in entry and "prompt" not in entry:
            entry.fail("provider", "needs a prompt: it only writes the Relation's own prompt")
        if "provider" in entry and entry["provider"] not in CLI_PROVIDERS:
            entry.fail("provider", f"takes one of {', '.join(CLI_PROVIDERS)}, not {entry['provider']!r}")
        dossier = None
        if "dossier" in entry:
            dossier_table = _Table(table.file, f"{where}.dossier", entry["dossier"], required={},
                                   optional=_DOSSIER)
            if not dossier_table.values:
                entry.fail("dossier", "is empty: a fixed dossier sets at least one field")
            if "notes" in dossier_table:
                dossier_table.items("notes", str)
            dossier = dict(dossier_table.values)
        handles[handle.lower()] = Relation(
            handle=handle, prompt=_prompt(folder, entry, "prompt") if "prompt" in entry else None,
            provider=entry.get("provider", None), dossier=dossier)
    default = _prompt(folder, table, "default") if "default" in table else None
    if default is None:
        for handle in network.vip_scan:
            relation = handles.get(handle.lower())
            if not (relation and relation.prompt):
                table.fail("default", f"is missing: network.vip_scan lists {handle}, which has no "
                                      f"Relation with its own prompt, so the VIP scan needs a default prompt")
    return Relations(default=default, handles=handles)


def _inside(folder, name) -> str | None:
    """The real path of `name`, relative to `folder`, links resolved; None
    when it lands outside the folder."""
    real_folder = os.path.realpath(folder)
    path = os.path.realpath(os.path.join(folder, name))
    return path if os.path.commonpath([real_folder, path]) == real_folder else None


VOICE_FILES = ("voice_en.md", "voice_fr.md")


def _check_voice(folder, shown_folder):
    for name in VOICE_FILES:
        shown = os.path.join(shown_folder, name)
        path = _inside(folder, name)
        if path is None:
            raise AccountError(f"{shown}: the Voice file links outside the Account's folder.")
        try:
            with open(path, encoding="utf-8") as f:
                text = f.read().strip()
        except OSError as exc:
            raise AccountError(f"{shown}: the Voice file cannot be read ({exc.strerror}).") from None
        if not text:
            raise AccountError(f"{shown}: the Voice file is empty.")


def _prompt(folder, table, key) -> str:
    """The prompt file `table[key]` names, relative to the Account's folder."""
    path = _inside(folder, table[key])
    if path is None:
        table.fail(key, f"names {table[key]!r}, outside the Account's folder")
    try:
        with open(path, encoding="utf-8") as f:
            text = f.read().strip()
    except OSError as exc:
        table.fail(key, f"names {table[key]!r}, which cannot be read ({exc.strerror})")
    if not text:
        table.fail(key, f"names {table[key]!r}, which is empty")
    try:
        fields = {name for _, name, _, _ in string.Formatter().parse(text) if name is not None}
    except ValueError as exc:
        table.fail(key, f"names {table[key]!r}, whose braces do not parse ({exc}); write a brace as {{{{ or }}}}")
    unknown = sorted(fields - _PROMPT_FIELDS)
    if unknown:
        table.fail(key, f"names {table[key]!r}, whose {{{unknown[0]}}} is no Reply prompt field "
                        f"({', '.join(sorted(_PROMPT_FIELDS))})")
    return text


# --- Operator files -----------------------------------------------------------


class OperatorFile:
    """A JSON file the Operator keeps in the Account folder, versioned with
    it: `accounts/<BOT_ACCOUNT>/<name>`, read at each call. The bot never
    writes it, so the class offers no write; what the bot keeps goes in a
    `state_store.StateFile`.

    `read` returns the parsed value. A missing file, bad JSON or a top-level
    type other than `kind` logs and raises StateUnreadable: the job that
    needs the file stops, and nothing recreates it with defaults."""

    def __init__(self, name: str, kind: type):
        self.name = name
        self._kind = kind

    @property
    def path(self) -> str:
        return os.path.join(current().folder, self.name)

    def read(self):
        shown = os.path.join(ACCOUNTS_DIR, current().name, self.name)
        try:
            with open(self.path, encoding="utf-8") as f:
                value = json.load(f)
        except FileNotFoundError:
            return self._unreadable(f"{shown} is missing: the Operator's file is never "
                                    f"recreated, restore it from git")
        except (OSError, ValueError) as exc:
            return self._unreadable(f"{shown} is unreadable ({exc})")
        if not isinstance(value, self._kind):
            return self._unreadable(f"{shown} is unreadable (top-level {type(value).__name__}, "
                                    f"expected {self._kind.__name__})")
        return value

    @staticmethod
    def _unreadable(why: str):
        log.error(f"[OPERATOR] {why}: refusing (docs/OPERATIONS.md#recovery).")
        raise StateUnreadable(why)
