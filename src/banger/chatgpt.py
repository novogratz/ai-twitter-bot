"""Download the morning ZIP from the signed-in ChatGPT tab. Never type, never start a task."""
import json
import re
import subprocess
import time
import zipfile
from pathlib import Path

from ..core import settings
from ..core.logger import log
from ..x import chatgpt_page

_SEND = re.compile(r"^(send|schedule|new task|run|create|update)$", re.I)
# A space ends the name. The night report's control reads "Download the agent ZIP Download <file>.zip".
_ZIP = re.compile(r"([^\s/?#\\]+?\.zip)\b", re.I)

# Scrapes attachment controls. It does not read cookies.
LIST_JS = r"""(() => {
  const nodes = [...document.querySelectorAll('a, button, [role="button"]')];
  const items = nodes.map(el => {
    const label = (el.getAttribute('aria-label') || el.innerText || '').replace(/\s+/g, ' ').trim().slice(0, 180);
    const href = el.href || el.getAttribute('href') || '';
    const download = el.getAttribute('download') || '';
    return {label, href: String(href).slice(0, 400), download};
  });
  const header = ((document.querySelector('header') || document.body).innerText || '').slice(0, 600);
  const signed = !/^(Log in|Sign up)/m.test(header);
  return JSON.stringify({signed, href: location.href, items});
})()"""


def choose_attachment(items, ignored=()) -> dict | None:
    """The latest ZIP that is not a composer control and not already ignored.

    ChatGPT lists oldest first, so the last match is the latest.
    """
    ignored_names = {str(item.get("name") or "") for item in ignored}
    ignored_hrefs = {str(item.get("href") or "") for item in ignored if item.get("href")}
    chosen = None
    for item in items or []:
        if not isinstance(item, dict):
            continue
        label = str(item.get("label") or "").strip()
        if _SEND.fullmatch(label):
            continue
        name = _zip_name(item)
        href = str(item.get("href") or "")
        if not name:
            continue
        if name in ignored_names or (href and href in ignored_hrefs):
            continue
        chosen = {"name": name, "href": href, "label": label}
    return chosen


def click_js(name: str) -> str:
    """Click the last control whose download, text or href is this ZIP. Send is never clicked."""
    target = json.dumps(name)
    return f"""(() => {{
  const bad = /^(send|schedule|new task|run|create|update)$/i;
  const want = {target};
  const hits = [...document.querySelectorAll('a, button, [role="button"]')].filter(el => {{
    const label = (el.getAttribute('aria-label') || el.innerText || '').replace(/\\s+/g, ' ').trim();
    if (bad.test(label)) return false;
    const href = el.href || el.getAttribute('href') || '';
    const download = el.getAttribute('download') || '';
    const blob = [label, href, download].join(' ');
    return blob.includes(want) && /\\.zip(\\?|\\s|$)/i.test(blob);
  }});
  const el = hits[hits.length - 1];
  if (!el) return 'none';
  el.click();
  return 'clicked';
}})()"""


def downloads_dir() -> Path:
    try:
        raw = subprocess.check_output(
            ["defaults", "read", "com.apple.Safari", "DownloadsPath"], text=True, timeout=5).strip()
        if raw:
            return Path(raw).expanduser()
    except (OSError, subprocess.SubprocessError):
        pass
    return Path.home() / "Downloads"


def fetch_daily(store, root: Path, *, now) -> str:
    """Look once. Returns no-url, signed-out, not-ready, downloaded, download-timeout, or no-tab."""
    store.meta_set("chatgpt_check_at", now.isoformat())
    url = str(settings.get("BANGER_CHATGPT_CHAT") or "").strip()
    if not url.startswith("https://chatgpt.com/"):
        log.info("[BANGER] ChatGPT conversation URL is not set.")
        return "no-url"
    try:
        chatgpt_page._ensure_tab()
        moved = chatgpt_page._tab_js("location.href=" + json.dumps(url) + "; 'moved'", 20)
        if moved == "__no_tab__":
            return "no-tab"
        time.sleep(5)
        page = json.loads(chatgpt_page._tab_js(LIST_JS, 20) or "null")
    except (OSError, TypeError, ValueError, chatgpt_page.ChatGPTError) as exc:
        log.info("[BANGER] ChatGPT page was not readable (%s)", exc)
        return "no-tab"
    if not isinstance(page, dict) or page.get("signed") is False:
        return "signed-out"
    chosen = choose_attachment(page.get("items"), store.ignored_attachments())
    if not chosen:
        log.info("[BANGER] Today's ZIP is not on the ChatGPT page yet.")
        return "not-ready"
    before = _zip_names(downloads_dir())
    clicked = chatgpt_page._tab_js(click_js(chosen["name"]), 20)
    if clicked != "clicked":
        log.info("[BANGER] The ZIP control was not on the page (%s).", clicked)
        return "not-ready"
    found = _wait_download(downloads_dir(), before, timeout=180)
    if found is None:
        return "download-timeout"
    inbox = Path(root) / "inbox"
    inbox.mkdir(parents=True, exist_ok=True)
    dest = inbox / found.name
    if dest.exists():
        dest = inbox / f"{found.stem}-{int(time.time())}{found.suffix}"
    found.replace(dest)
    note_download(store, chosen["name"], chosen["href"], dest.name)
    log.info("[BANGER] Downloaded %s", dest.name)
    return "downloaded"


def note_download(store, name: str, href: str, file: str) -> None:
    """Remember which page control saved `file`, so a rejected ZIP is not clicked again."""
    store.meta_set("last_attachment", json.dumps({"name": name, "href": href, "file": file}))


def ignore_downloaded(store, filename: str) -> None:
    """A rejected download is ignored by the control that produced it, when that control is known."""
    try:
        item = json.loads(store.meta_get("last_attachment") or "")
    except ValueError:
        item = {}
    if isinstance(item, dict) and item.get("file") == filename:
        store.remember_attachment(str(item.get("name") or filename), str(item.get("href") or ""))
        return
    store.remember_attachment(filename)


def _zip_name(item: dict) -> str:
    for field in (item.get("download"), item.get("name"), item.get("label"), item.get("href")):
        match = _ZIP.search(str(field or ""))
        if match:
            return match.group(1)
    return ""


def _zip_names(folder: Path) -> set[str]:
    if not folder.is_dir():
        return set()
    return {path.name for path in folder.iterdir() if path.suffix.lower() == ".zip" and path.is_file()}


def _wait_download(folder: Path, before: set[str], *, timeout: int) -> Path | None:
    deadline = time.monotonic() + timeout
    stable = None
    last_size = -1
    while time.monotonic() < deadline:
        time.sleep(2)
        if not folder.is_dir():
            continue
        fresh = [path for path in folder.iterdir()
                 if path.is_file() and path.suffix.lower() == ".zip" and path.name not in before
                 and not path.name.endswith(".download")]
        if not fresh:
            continue
        newest = max(fresh, key=lambda path: path.stat().st_mtime)
        size = newest.stat().st_size
        if newest == stable and size == last_size and size > 0 and zipfile.is_zipfile(newest):
            return newest
        stable = newest
        last_size = size
    return None
