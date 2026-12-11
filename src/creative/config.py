"""The Account's studio configuration: creative.toml beside account.toml, read at start."""
from dataclasses import dataclass
from pathlib import Path
import re
import tomllib

from ..core import account

KINDS = ("imagine", "news", "dance", "life", "saga")
_KEYS = {"prompt_file", "news_prompt_file", "slots", "slot_grace_minutes", "slot_jitter_minutes",
         "news_queries", "news_min_likes", "news_max_age_hours", "trend_queries", "excluded",
         "dance_brief", "credit", "unrecognizable", "faceswap_queries", "faceswap_profiles", "faceswap_rotation",
         "faceswap_likeness_floors",
         "faceswap_min_likes", "life_prompt_file", "saga_brief", "music_folder", "dance_tracks", "caption_frame",
         "series", "lab_repos"}
_SERIES_KEYS = {"title", "brief", "note", "seconds", "quote", "queries", "min_likes"}
_AUDIO = (".mp3", ".m4a", ".wav", ".aac")


class CreativeConfigError(ValueError):
    """creative.toml is missing a value, has an unknown key or a malformed one."""


@dataclass(frozen=True)
class Slot:
    clock: str  # HH:MM, Toronto
    kind: str

    @property
    def minute(self) -> int:
        hours, minutes = self.clock.split(":")
        return int(hours) * 60 + int(minutes)


@dataclass(frozen=True)
class Series:
    """A daily Grok Imagine series of the Operator's (2026-12-07: "I want every day series on grok imagine minimum
    1 shivon and Elon, 1 Optimus and Elon in wow forever, 1 in GTA6 ..., one funny clip, one dance ... + a cinematic
    one"): its slots carry its name as their kind."""
    name: str
    title: str
    brief: str
    note: str = ""          # what the first-viewer check judges an episode as
    seconds: int = 15
    quote: bool = False     # an episode may quote one of the posts its queries find
    queries: tuple = ()     # X searches whose viral posts an episode may remake
    min_likes: int = 10000


@dataclass(frozen=True)
class CreativeConfig:
    prompt: str
    news_prompt: str
    slots: tuple
    slot_grace_minutes: int
    slot_jitter_minutes: int
    news_queries: tuple
    news_min_likes: int
    news_max_age_hours: int
    trend_queries: tuple
    excluded: re.Pattern
    dance_brief: str = ""
    credit: str = ""
    caption_frame: tuple = ()  # words every caption of a series repeats, read out by the near-duplicate check
    unrecognizable: re.Pattern = re.compile(r"(?!)")
    # 2026-12-05: face swaps on redothat.ai (src/creative/faceswap.py).
    faceswap_queries: tuple = ()
    faceswap_profiles: tuple = ()  # (person's name for the caption, redothat profile label)
    faceswap_rotation: tuple = ()  # names of faceswap_profiles, whom each new remake shows in turn
    faceswap_likeness_floors: tuple = ()  # (person, likeness floor) replacing FACESWAP_LIKENESS_MIN for that person
    lab_repos: tuple = ()          # GitHub "owner/name" repos whose PRs merged today the lab group's answers know
    faceswap_min_likes: int = 20000
    life_prompt: str = ""  # 2026-12-05: short funny everyday-life posts of the persona
    # 2026-12-05: the daily Elon & Optimus episode, and the songs of the Agent dances.
    saga_brief: str = ""
    dance_tracks: tuple = ()  # (Path, title, moves); a track whose file is missing is skipped at use
    series: tuple = ()  # Series, 2026-12-07

    def series_of(self, kind: str):
        """The Series a slot kind names, None for the built-in kinds."""
        return next((series for series in self.series if series.name == kind), None)

    def kinds(self) -> tuple:
        return KINDS + tuple(series.name for series in self.series)

    def tracks(self) -> tuple:
        """The dance tracks whose files are here (the folder is kept out of git)."""
        return tuple(track for track in self.dance_tracks if track[0].is_file())


def _text(folder: Path, name, key) -> str:
    if not isinstance(name, str) or not name or "/" in name:
        raise CreativeConfigError(f"{key} must name a file of the Account folder")
    text = (folder / name).read_text(encoding="utf-8").strip()
    if not text:
        raise CreativeConfigError(f"{name} is empty")
    return text


def _int(raw, key, low, high) -> int:
    value = raw.get(key)
    if type(value) is not int or not low <= value <= high:
        raise CreativeConfigError(f"{key} must be an integer from {low} to {high}")
    return value


def _queries(raw, key) -> tuple:
    value = raw.get(key, [])
    if not isinstance(value, list) or not all(isinstance(q, str) and q.strip() for q in value):
        raise CreativeConfigError(f"{key} must be a list of search strings")
    return tuple(q.strip() for q in value)


def parse(folder: Path, raw: dict) -> CreativeConfig:
    unknown = set(raw) - _KEYS
    if unknown:
        raise CreativeConfigError(f"unknown creative.toml key(s): {', '.join(sorted(unknown))}")
    series = _series(raw.get("series", {}))
    kinds = KINDS + tuple(row.name for row in series)
    slots = []
    for row in raw.get("slots", []):
        if (not isinstance(row, dict) or set(row) != {"clock", "kind"} or row["kind"] not in kinds
                or not isinstance(row["clock"], str) or not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", row["clock"])):
            raise CreativeConfigError("each slot needs clock = \"HH:MM\" and kind = imagine, news, dance, life, saga "
                                      "or the name of a [series.*] table")
        slots.append(Slot(row["clock"], row["kind"]))
    if any(slot.kind == "life" for slot in slots) and "life_prompt_file" not in raw:
        raise CreativeConfigError("a life slot needs life_prompt_file")
    try:
        excluded = re.compile(raw.get("excluded", r"(?!)"), re.I)
    except (re.error, TypeError) as exc:
        raise CreativeConfigError("excluded must be a regular expression") from exc
    music = raw.get("music_folder", "dance_music")
    if not isinstance(music, str) or not re.fullmatch(r"[A-Za-z0-9_.-]+", music) or music.startswith("."):
        raise CreativeConfigError("music_folder must name a folder of the Account folder")
    tracks = []
    for row in raw.get("dance_tracks", []):
        if (not isinstance(row, dict) or set(row) != {"file", "title", "moves"}
                or not all(isinstance(row[k], str) and row[k].strip() for k in row)
                or "/" in row["file"] or not row["file"].lower().endswith(_AUDIO)
                or len(row["title"]) > 80 or len(row["moves"]) > 400):
            raise CreativeConfigError("each dance track needs file (an audio file name), title and moves")
        tracks.append((folder / music / row["file"], row["title"].strip(), " ".join(row["moves"].split())))
    if any(slot.kind == "saga" for slot in slots) and not raw.get("saga_brief"):
        raise CreativeConfigError("a saga slot needs saga_brief")
    profiles = raw.get("faceswap_profiles", {})
    if (not isinstance(profiles, dict) or not all(isinstance(k, str) and k.strip() and isinstance(v, str) and v.strip()
                                                   for k, v in profiles.items())):
        raise CreativeConfigError("faceswap_profiles must map a person's name to a redothat profile label")
    repos = raw.get("lab_repos", [])
    if not isinstance(repos, list) or not all(isinstance(r, str) and re.fullmatch(r"[\w.-]+/[\w.-]+", r.strip())
                                              for r in repos):
        raise CreativeConfigError('lab_repos must list GitHub repositories as "owner/name"')
    rotation = raw.get("faceswap_rotation", [])
    if not isinstance(rotation, list) or not all(
            isinstance(name, str) and name.strip() in {k.strip() for k in profiles} for name in rotation):
        raise CreativeConfigError("faceswap_rotation must list names of faceswap_profiles")
    floors = raw.get("faceswap_likeness_floors", {})
    if not isinstance(floors, dict) or not all(
            isinstance(k, str) and k.strip() in {p.strip() for p in profiles} and isinstance(v, (int, float))
            and not isinstance(v, bool) and 0 <= v <= 1 for k, v in floors.items()):
        raise CreativeConfigError("faceswap_likeness_floors must map names of faceswap_profiles to a likeness from 0 to 1")
    return CreativeConfig(
        prompt=_text(folder, raw.get("prompt_file"), "prompt_file"),
        news_prompt=_text(folder, raw.get("news_prompt_file"), "news_prompt_file"),
        slots=tuple(sorted(slots, key=lambda slot: slot.minute)),
        slot_grace_minutes=_int(raw, "slot_grace_minutes", 10, 240),
        slot_jitter_minutes=_int(raw, "slot_jitter_minutes", 0, 30),
        news_queries=_queries(raw, "news_queries"),
        news_min_likes=_int(raw, "news_min_likes", 0, 1_000_000),
        news_max_age_hours=_int(raw, "news_max_age_hours", 1, 48),
        trend_queries=_queries(raw, "trend_queries"),
        excluded=excluded,
        dance_brief=_string(raw, "dance_brief", 3000),
        credit=_string(raw, "credit", 60),
        unrecognizable=_pattern(raw, "unrecognizable"),
        faceswap_queries=_queries(raw, "faceswap_queries"),
        faceswap_profiles=tuple((k.strip(), v.strip()) for k, v in profiles.items()),
        faceswap_rotation=tuple(name.strip() for name in rotation),
        faceswap_likeness_floors=tuple((k.strip(), float(v)) for k, v in floors.items()),
        lab_repos=tuple(r.strip() for r in repos),
        caption_frame=tuple(str(word).strip() for word in raw.get("caption_frame", []) if str(word).strip()),
        faceswap_min_likes=_int(raw, "faceswap_min_likes", 0, 10_000_000) if "faceswap_min_likes" in raw else 20000,
        life_prompt=_text(folder, raw["life_prompt_file"], "life_prompt_file") if "life_prompt_file" in raw else "",
        saga_brief=_string(raw, "saga_brief", 3000),
        dance_tracks=tuple(tracks),
        series=series)


def _series(raw) -> tuple:
    """The [series.<name>] tables: a title, a brief of at most 3,000 characters, and optional settings."""
    if not isinstance(raw, dict):
        raise CreativeConfigError("series must be [series.<name>] tables")
    found = []
    for name, row in raw.items():
        if (not isinstance(row, dict) or not re.fullmatch(r"[a-z][a-z0-9_]{1,20}", str(name))
                or name in KINDS or name in ("watch", "startup", "coach") or set(row) - _SERIES_KEYS):
            raise CreativeConfigError(f"[series.{name}] needs a lowercase name of its own and only the keys "
                                      + ", ".join(sorted(_SERIES_KEYS)))
        if not isinstance(row.get("brief"), str) or not row["brief"].strip():
            raise CreativeConfigError(f"[series.{name}] needs a brief")
        seconds = row.get("seconds", 15)
        if seconds not in (6, 10, 15) or type(seconds) is not int:
            raise CreativeConfigError(f"[series.{name}] seconds must be 6, 10 or 15")
        if type(row.get("quote", False)) is not bool:
            raise CreativeConfigError(f"[series.{name}] quote must be true or false")
        found.append(Series(
            name=name, title=_string(row, "title", 80) or name, brief=_string(row, "brief", 3000),
            note=_string(row, "note", 600), seconds=seconds, quote=row.get("quote", False),
            queries=_queries(row, "queries"),
            min_likes=_int(row, "min_likes", 0, 10_000_000) if "min_likes" in row else 10000))
    return tuple(found)


def _pattern(raw, key):
    try:
        return re.compile(raw.get(key, r"(?!)"), re.I)
    except (re.error, TypeError) as exc:
        raise CreativeConfigError(f"{key} must be a regular expression") from exc


def _string(raw, key, limit) -> str:
    value = raw.get(key, "")
    if not isinstance(value, str) or len(value) > limit:
        raise CreativeConfigError(f"{key} must be a string of at most {limit} characters")
    return " ".join(value.split())


_loaded = {}


def load() -> CreativeConfig:
    """The current Account's studio configuration; read once per process."""
    folder = Path(account.current().folder)
    path = folder / "creative.toml"
    key = str(path)
    if key not in _loaded:
        try:
            raw = tomllib.loads(path.read_text(encoding="utf-8"))
        except (OSError, tomllib.TOMLDecodeError) as exc:
            raise CreativeConfigError(f"{path} unreadable: {exc}") from exc
        _loaded[key] = parse(folder, raw)
    return _loaded[key]
