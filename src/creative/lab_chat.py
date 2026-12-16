"""The face-swap lab's Telegram group: the Operator, Pierre and the lab bot (2026-12-05).

The Operator: "on telegram lets create a new bot to provide feedback on redothat.ai ... invite me
pierre and a new bot and lets have the new bot report things, feedback, say what he started and why",
"alert on what faceswap we did, whats the result, whats the rating", "provide the actual videos in
the channel", "provide suggestion to implement on the bot", "we will also discuss with bot there im
benoit and you have to listen to what I say", "sometimes I will provide you links directly myself".

The bot (TELEGRAM_FACESWAP_TOKEN) posts to the first group it is added to; the chat id is kept in
`faceswap_lab_chat.json`. Every message the group sends it is kept in the same file (the newest
300) for the agent session that runs the bot to read: links to clips become priority remakes,
"status" gets a summary, anything else is acknowledged and kept. Nothing here posts to X.
"""
import json
import logging
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

from ..core import account, settings
from ..core.logger import log
from ..core.state_store import DISPOSABLE, StateFile, StatePath
from ..guards import active_hours

STATE = StateFile("faceswap_lab_chat.json", {"chat": None, "offset": 0, "inbox": [], "requests": [], "ideas": []},
                  DISPOSABLE)
API = "https://api.telegram.org/bot{token}/{method}"
FILE_API = "https://api.telegram.org/file/bot{token}/{path}"
# 2026-12-12, 17:44: Benoit sent Kaia's two guides ("give it the whole file") as documents with no caption, and the
# poller kept only messages with text: both were dropped, and the update offset moved past them for good. A document
# is now kept in the inbox, and one of at most FILE_MAX_BYTES is saved under FILES for the agent session to read.
# 2026-12-13, 06:46: Benoit sent Trump's multi-view reference sheet as a photo with a caption: the caption was kept and
# the picture dropped. A photo is saved the same way, at the largest size Telegram offers (`_photo`).
FILES = StatePath("lab_files")
FILE_MAX_BYTES = 5_000_000
LINK = re.compile(r"https?://(?:www\.|m\.|vm\.|vt\.)?(?:x\.com|twitter\.com|tiktok\.com|instagram\.com)/\S+", re.I)
PEOPLE = {"elon": "Elon Musk", "musk": "Elon Musk", "trump": "Donald Trump", "jensen": "Jensen Huang",
          "huang": "Jensen Huang", "dario": "Dario Amodei", "amodei": "Dario Amodei"}


def _token() -> str:
    return settings.get("TELEGRAM_FACESWAP_TOKEN").strip()


def enabled() -> bool:
    return bool(_token())


def _call(method: str, fields: dict | None = None, *, files: dict | None = None, timeout: int = 30):
    token = _token()
    if not token:
        return None
    url = API.format(token=token, method=method)
    if files:
        boundary = uuid.uuid4().hex
        body = bytearray()
        for key, value in (fields or {}).items():
            body += (f"--{boundary}\r\nContent-Disposition: form-data; name=\"{key}\"\r\n\r\n{value}\r\n").encode()
        for key, path in files.items():
            body += (f"--{boundary}\r\nContent-Disposition: form-data; name=\"{key}\"; filename=\"{Path(path).name}\"\r\n"
                     "Content-Type: video/mp4\r\n\r\n").encode() + Path(path).read_bytes() + b"\r\n"
        body += f"--{boundary}--\r\n".encode()
        request = urllib.request.Request(url, data=bytes(body), headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    else:
        request = urllib.request.Request(url, data=urllib.parse.urlencode(fields or {}).encode())
    for attempt in (1, 2):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                answer = json.loads(response.read().decode())
            break
        except (urllib.error.URLError, TimeoutError, ValueError, OSError) as exc:
            # 2026-12-10: twice that day (05:11, 10:06) an answer to Benoit was lost to "Connection reset by peer".
            # A connection Telegram reset or refused took nothing, so it is tried once more; a timeout may have
            # delivered the message, so it never is (no double post).
            if attempt == 1 and _refused(exc):
                log.info("[LAB] Telegram %s: connection reset, trying once more.", method)
                time.sleep(2)
                continue
            log.info("[LAB] Telegram %s failed: %s", method, str(exc).replace(token, "<token>")[:200])
            return None
    return answer.get("result") if answer.get("ok") else None


def _refused(exc) -> bool:
    reason = getattr(exc, "reason", exc)
    return isinstance(reason, (ConnectionResetError, ConnectionRefusedError, ConnectionAbortedError))


def chat_id():
    return STATE.read().get("chat")


def say(text: str) -> bool:
    """One message to the lab group; False when there is no group yet or Telegram failed."""
    chat = chat_id()
    if not chat or not text.strip():
        return False
    return _call("sendMessage", {"chat_id": chat, "text": text[:4000], "disable_web_page_preview": "true"}) is not None


def show(path, caption: str) -> bool:
    """A video with its caption; past Telegram's 50 MB bot limit, the caption alone."""
    chat = chat_id()
    if not chat:
        return False
    if not Path(path).is_file() or Path(path).stat().st_size > 49_000_000:
        return say(caption)
    return _call("sendVideo", {"chat_id": chat, "caption": caption[:1024], "supports_streaming": "true"},
                 files={"video": path}, timeout=180) is not None


def _person(text: str) -> str:
    lowered = text.lower()
    return next((name for key, name in PEOPLE.items() if re.search(rf"\b{key}\b", lowered)), "")


def poll() -> list:
    """Read the group's new messages; returns them. The first group the bot sees becomes the lab."""
    updates = _call("getUpdates", {"offset": STATE.read().get("offset", 0), "timeout": 0,
                                   "allowed_updates": json.dumps(["message", "channel_post", "my_chat_member"])}, timeout=20)
    if not updates:
        return []
    with STATE._lock:
        data = STATE.read()
        fresh = []
        for update in updates:
            data["offset"] = max(data.get("offset", 0), update.get("update_id", 0) + 1)
            event = update.get("message") or update.get("channel_post") or update.get("my_chat_member") or {}
            chat = event.get("chat") or {}
            if chat.get("type") in ("group", "supergroup") and not data.get("chat"):
                data["chat"] = chat["id"]
                log.info("[LAB] Lab group found: %s", chat.get("title"))
            # 2026-12-16, Benoit: "i also want to be able to talk to you on telegram". He writes in a private channel,
            # whose posts carry no sender; only its administrators can post there.
            message = update.get("message") or update.get("channel_post")
            if not message or chat.get("id") != data.get("chat"):
                continue
            text = (message.get("text") or message.get("caption") or "").strip()
            document = message.get("document") or _photo(message)
            if not text and not document:
                continue
            sender = message.get("from") or ({"first_name": OPERATOR.title()} if "channel_post" in update else {})
            row = {"id": message.get("message_id"), "from": sender.get("first_name") or sender.get("username") or "?",
                   "from_id": sender.get("id"), "text": text[:2000], "at": message.get("date")}
            if document:
                row["file"] = _save_document(document, message.get("message_id"))
            data["inbox"] = (data.get("inbox", []) + [row])[-300:]
            # 2026-12-05, 20:20: Benoit sent our own post with "This is shit please delete": it was queued as a
            # face swap and the bot answered "your clip is next in line". A link to one of our posts, or any link
            # in a message asking to delete, is never a face-swap source.
            # 2026-12-07, 20:03: "you are missing so many replies like <link>" sent a comment under our post to redothat.
            # 2026-12-14, Benoit: face-swap generation is out of the algo. A link is not queued, and the
            # lab answer says so, instead of "your clip is next in line" for a remake that will not start.
            incoming = []
            if not DELETE.search(text) and not NOT_A_CLIP.search(text):
                for link in LINK.findall(text):
                    if not _ours(link.rstrip(").,")):
                        incoming.append({"url": link.rstrip(").,"), "person": _person(text), "from": row["from"],
                                         "message": row["id"], "state": "queued"})
            if incoming and settings.get("FACESWAP_ENABLED"):
                data["requests"].extend(incoming)
                row["queued"] = len(incoming)
            elif incoming:
                row["generation_off"] = True
            fresh.append(row)
        STATE.write(data)
    return fresh


def _photo(message: dict) -> dict:
    """A photo message as a document (`_save_document`): its largest size, named after the message; {} without one."""
    sizes = [size for size in message.get("photo") or [] if size.get("file_id")]
    if not sizes:
        return {}
    largest = max(sizes, key=lambda size: (size.get("width") or 0) * (size.get("height") or 0))
    return {"file_id": largest["file_id"], "file_name": "photo.jpg", "file_size": largest.get("file_size")}


def _save_document(document: dict, message_id) -> dict:
    """The document's name, and where it was saved (`path`) when it fits FILE_MAX_BYTES and Telegram served it."""
    name = re.sub(r"[^\w.-]+", "_", document.get("file_name") or "file")[:80]
    kept = {"name": document.get("file_name") or name, "size": document.get("file_size"), "file_id": document.get("file_id")}
    if not document.get("file_id") or (document.get("file_size") or 0) > FILE_MAX_BYTES:
        return kept
    try:
        found = _call("getFile", {"file_id": document["file_id"]}) or {}
        if not found.get("file_path"):
            return kept
        url = FILE_API.format(token=_token(), path=found["file_path"])
        with urllib.request.urlopen(url, timeout=60) as response:
            content = response.read(FILE_MAX_BYTES + 1)
        if len(content) > FILE_MAX_BYTES:
            return kept
        folder = Path(FILES)
        folder.mkdir(parents=True, exist_ok=True)
        target = folder / f"{message_id}-{name}"
        target.write_bytes(content)
        log.info("[LAB] File from the group saved: %s", target)
        return {**kept, "path": str(target)}
    except Exception as exc:
        log.info("[LAB] File from the group not saved (%s): %s", type(exc).__name__, kept["name"])
        return kept


DELETE = re.compile(r"\b(delete|remove|take (?:it |this )?down|supprime|efface)\b", re.I)
# A link sent to show a reply, a comment or something missed is never a clip to remake.
NOT_A_CLIP = re.compile(r"\b(repl(?:y|ies|ied|ying)|respon(?:d|se|ses|ding)|comments?|missing|missed|answer(?:ed|s)?|"
                        r"like(?:s|d)?|coach)\b", re.I)


# A status link as X's share button writes it: the status, then perhaps /video/1 or /photo/1 and a query.
_STATUS_PART = re.compile(r"https?://(?:www\.|mobile\.|m\.)?(?:x|twitter)\.com/[A-Za-z0-9_]{1,15}/status/\d+", re.I)


def _ours(link: str) -> str:
    """The canonical URL when the link is a status of ours, else "".

    2026-12-06, 19:37: Benoit sent our 19:35 clip as ".../status/<id>/video/1?a=...&s=46" with his feedback on it;
    the /video/1 suffix hid that it was ours and it was queued as a face-swap source (twice that day)."""
    from ..x import x_urls
    found = _STATUS_PART.match(link or "")
    url = x_urls.canonical_status_url(found.group(0) if found else link) or ""
    return url if url and x_urls.author(url) in account.own_handles() else ""


def own_posts(text: str) -> list:
    """Our own posts linked in a message, in order, each once."""
    return list(dict.fromkeys(url for url in (_ours(link.rstrip(").,")) for link in LINK.findall(text)) if url))


def next_request() -> dict:
    """The oldest link the group sent that is not started yet."""
    return next((row for row in STATE.read().get("requests", []) if row.get("state") == "queued"), {})


def settle_request(url: str, state: str) -> None:
    with STATE._lock:
        data = STATE.read()
        for row in data.get("requests", []):
            if row["url"] == url and row.get("state") == "queued":
                row["state"] = state
        STATE.write(data)


# The Operator, 2026-12-05: "please have bot respond to benoit in channel and do what benoit asks". The group
# holds only him, Pierre and the bot; he shows as "Benoit F.".
OPERATOR = "benoit"


# 2026-12-16: X flagged the account on his phone first; he can stop the bot from there.
PAUSE = re.compile(r"^\s*/?(?:please\s+)?(?:pause|stop)(?:\s+(?:the\s+)?(?:bot|everything|it|now|bro|man|please))*\s*[.!]*\s*$", re.I)


def is_operator(row: dict) -> bool:
    return str(row.get("from", "")).strip().lower().startswith(OPERATOR)


def add_idea(text: str, by: str) -> str:
    """A Grok Imagine clip the Operator asked for in the group: the studio makes it next."""
    ident = uuid.uuid4().hex[:8]
    with STATE._lock:
        data = STATE.read()
        data["ideas"] = (data.get("ideas", []) + [{"id": ident, "text": text[:1500], "from": by, "state": "queued",
                                                    "at": time.time()}])[-50:]
        STATE.write(data)
    return ident


def next_idea() -> dict:
    """The oldest clip idea of the Operator's not made yet."""
    return next((row for row in STATE.read().get("ideas", []) if row.get("state") == "queued"), {})


def settle_idea(ident: str, state: str) -> None:
    with STATE._lock:
        data = STATE.read()
        for row in data.get("ideas", []):
            if row.get("id") == ident and row.get("state") == "queued":
                row["state"] = state
        STATE.write(data)



# --- issues explained in the group (the Operator, 2026-12-06: "when you have an issue send a telegram message
# to explain what the issue is"): the bot's own log lines tell, at most once in 45 minutes per issue. ---------

_ISSUES = (
    # (key, what the log line holds, how many in a row before telling, what the group reads)
    ("replies", "[REPLY] Submission outcome uncertain", 3,
     "Replies are not going through: {n} in a row came back from X without a receipt."),
    ("keyboard", "The text never reached the composer", 1,
     "The bot's typing does not reach Safari's page (its paste lands nowhere), so nothing is sent. "
     "Usually a macOS window holding the keyboard."),
    ("memory", "out-of-memory window held the keyboard", 1,
     "The Mac ran short on memory and macOS opened its Force Quit window, which took the keyboard. "
     "The bot closed it and carries on."),
    ("still", "Grok did not start the clip from the ChatGPT still", 1,
     "Grok Imagine would not start a clip from the ChatGPT photo: clips start from their storyboard alone "
     "for the next six hours."),
    ("clip", "Agent clip not started", 2,
     "Grok Imagine clips are not starting ({n} in a row): {line}"),
    ("grok-login", "Couldn't set model", 2,
     "The Grok login on the Mac has lapsed: Replies and clip ideas cannot be written until it refreshes."),
    ("faceswap-post", "[FACESWAP] Post step failed", 1,
     "A face swap could not be posted: {line}"),
    # 2026-12-08: from 3:15 PM the coach's reports came as documents and the bot did nothing for six hours.
    # 2026-12-16: from 02:39 to 08:11 Safari opened no X page and nobody was told.
    ("safari", "[HYGIENE] No X page has drawn", 1,
     "Safari has not opened an X page for 20 minutes, so nothing was going out. The bot is restarting Safari."),
    ("coach", "[COACH] Nothing to act on in report", 1,
     "The bot could not read the SI Maximalist Coach's latest report, so its likes and replies are not being done: {line}"),
)
_RESETS = {"replies": ("[REPLY] Confirmed",), "clip": ("clip rendering in Grok's Agent",),
           "grok-login": ("[REPLY] Confirmed",)}
_ISSUE_COOLDOWN = 45 * 60
_sending = threading.local()


class IssueHandler(logging.Handler):
    """Reads the bot's log and tells the lab group, in plain words, when something goes wrong."""

    def __init__(self):
        super().__init__(level=logging.INFO)
        self._guard = threading.Lock()
        self._counts = {}
        self._told = {}

    def emit(self, record):
        if getattr(_sending, "on", False):
            return
        try:
            message = record.getMessage()
        except Exception:
            return
        if message.startswith("[LAB]"):
            return
        text = self.check(message, record.levelno, time.monotonic())
        if text:
            threading.Thread(target=_tell, args=(text,), daemon=True).start()

    def check(self, message: str, level: int, now: float) -> str:
        """The message the group gets for this log line, "" when there is nothing to tell."""
        with self._guard:
            for key, marks in _RESETS.items():
                if any(mark in message for mark in marks):
                    self._counts[key] = 0
            for key, mark, threshold, explain in _ISSUES:
                if mark not in message:
                    continue
                n = self._counts[key] = self._counts.get(key, 0) + 1
                if n >= threshold and now - self._told.get(key, -1e12) > _ISSUE_COOLDOWN:
                    self._told[key] = now
                    line = message.split("] ", 1)[-1].strip()[:220]
                    return "⚠️ " + explain.format(n=n, line=line)
                return ""
            if level >= logging.ERROR:
                head = message.split("\n", 1)[0].strip()[:200]
                key = "error:" + head[:60]
                if now - self._told.get(key, -1e12) > _ISSUE_COOLDOWN:
                    self._told[key] = now
                    return "⚠️ A bot job hit an error: " + head
        return ""


def _tell(text: str) -> None:
    _sending.on = True
    try:
        say(f"{active_hours.now_local():%H:%M} {text}")
    except Exception:
        pass
    finally:
        _sending.on = False


def install_issue_alerts(logger) -> bool:
    """Attach the issue alerts to the bot's logger once; False without a lab group."""
    if not enabled() or any(isinstance(h, IssueHandler) for h in logger.handlers):
        return False
    logger.addHandler(IssueHandler())
    return True
