"""ChatGPT in Safari makes the opening still of a Grok Imagine clip (Operator, 2026-12-06: "for new grok
imagine, you can use chat gpt to generate pictures first to help you, its open on safari", then "dont forget
to use chat gpt to generate photos").

Verified live on 2026-12-06: a new chat in the signed-in ChatGPT tab, the prompt typed with insertText, the
composer's "Send" button, and about 30 seconds later a 1672x941 "Generated image 1" whose blob was read back
in base64 slices; the faces of the cast were recognizable.

Everything here runs in the ChatGPT tab, found by its address, never in the front tab the bot reads and
writes: the Replies keep Safari while ChatGPT draws. A tab is added at the end of the front window when none
is open (a new tab there does not become the current one).
"""
import base64
import json
import subprocess
import time
from pathlib import Path

from ..core.logger import log
from ..guards import active_hours
from ..guards.active_hours import require_active
from . import safari

ORIGIN = "https://chatgpt.com"
HOME = ORIGIN + "/"
_SLICE = 400_000


class ChatGPTError(Exception):
    pass


def _tab_js(js: str, timeout: int = 20) -> str:
    """Run `js` in the first ChatGPT tab of any window; "__no_tab__" when none is open, "" on failure."""
    return safari._run_js(js, timeout, log_prefix="[CHATGPT]", target_prefix=ORIGIN)


def _ensure_tab() -> None:
    if _tab_js("'ok'") == "ok":
        return
    safari.open_background_tab(HOME)
    time.sleep(8)
    if _tab_js("'ok'") != "ok":
        raise ChatGPTError("no ChatGPT tab in Safari")


_COMPOSER = r"""(() => { const vis = e => !!e && e.getClientRects().length > 0;
  const el = [...document.querySelectorAll('#prompt-textarea, div[contenteditable="true"]')].filter(vis)[0];
  const signed = !/^(Log in|Sign up)/m.test((document.querySelector('header') || document.body).innerText.slice(0, 600));
  return JSON.stringify({path: location.pathname, composer: !!el, signed,
    images: [...document.querySelectorAll('img')].filter(i => /^Generated image/i.test(i.alt || '')).length}); })()"""

_TYPE = r"""(() => { const vis = e => !!e && e.getClientRects().length > 0;
  const el = [...document.querySelectorAll('#prompt-textarea, div[contenteditable="true"]')].filter(vis)[0];
  if (!el) return 'missing';
  el.focus(); const s = window.getSelection(); s.selectAllChildren(el); document.execCommand('delete');
  document.execCommand('insertText', false, __TEXT__);
  return (el.innerText || '').replace(/\s+/g, ' ').trim().slice(0, 40) === __HEAD__ ? 'typed' : 'lost'; })()"""

_SEND = r"""(() => { const vis = e => !!e && e.getClientRects().length > 0;
  const el = [...document.querySelectorAll('#prompt-textarea, div[contenteditable="true"]')].filter(vis)[0];
  const scope = (el && el.closest('form')) || document;
  const b = [...scope.querySelectorAll('button')].filter(vis)
    .find(b => /^(Send|Send prompt|Send message)$/.test(b.getAttribute('aria-label') || '') && !b.disabled);
  if (!b) return 'no send'; b.click(); return 'sent'; })()"""

_RESULT = r"""(() => { const vis = e => !!e && e.getClientRects().length > 0;
  const imgs = [...document.querySelectorAll('img')].filter(i => /^Generated image/i.test(i.alt || '') && i.naturalWidth > 300);
  const stop = [...document.querySelectorAll('button')].filter(vis)
    .some(b => /^Stop/i.test(b.getAttribute('aria-label') || '') || /stop/i.test(b.getAttribute('data-testid') || ''));
  const said = [...document.querySelectorAll('[data-message-author-role="assistant"]')].pop();
  return JSON.stringify({path: location.pathname, image: imgs.length ? imgs[imgs.length - 1].naturalWidth + 'x' + imgs[imgs.length - 1].naturalHeight : '',
    busy: stop, said: said ? (said.innerText || '').replace(/\s+/g, ' ').trim().slice(0, 300) : ''}); })()"""

_GRAB = r"""(() => { const imgs = [...document.querySelectorAll('img')].filter(i => /^Generated image/i.test(i.alt || '') && i.naturalWidth > 300);
  if (!imgs.length) return 'none'; window.__still = null;
  fetch(imgs[imgs.length - 1].src).then(r => r.blob()).then(b => { const fr = new FileReader();
    fr.onload = () => { window.__still = String(fr.result).split(',')[1] || ''; }; fr.readAsDataURL(b); })
    .catch(() => { window.__still = ''; });
  return 'fetching'; })()"""


def _json(js: str, default: dict) -> dict:
    try:
        value = json.loads(_tab_js(js) or "null")
    except (TypeError, ValueError):
        return default
    return value if isinstance(value, dict) else default


def _to_jpeg(raw: Path, out: Path) -> bool:
    """At most 1,600 pixels a side, JPEG: small enough to hand to Grok's page in a few slices."""
    done = subprocess.run(["sips", "-Z", "1600", "-s", "format", "jpeg", str(raw), "--out", str(out)],
                          capture_output=True, text=True, timeout=60)
    return done.returncode == 0 and out.is_file()


def make_still(prompt: str, folder: Path, *, timeout: int = 150) -> Path:
    """Ask ChatGPT for one image in a new chat and save it under `folder` as JPEG; ChatGPTError when no image
    comes (a refusal, a limit, a page that never answers)."""
    prompt = " ".join(str(prompt).split())
    if not 40 <= len(prompt) <= 3800:
        raise ChatGPTError("still prompt missing or too long")
    require_active()
    _ensure_tab()
    _tab_js(f"location.href = {json.dumps(HOME)}; 'ok'")
    deadline = time.monotonic() + 30
    page = {}
    while time.monotonic() < deadline:
        time.sleep(2)
        page = _json(_COMPOSER, {})
        if page.get("composer") and page.get("path") == "/" and not page.get("images"):
            break
    else:
        raise ChatGPTError(f"new chat did not open ({page})")
    if not page.get("signed"):
        raise ChatGPTError("ChatGPT is signed out in Safari")
    typed = _tab_js(_TYPE.replace("__TEXT__", json.dumps(prompt)).replace("__HEAD__", json.dumps(prompt[:40].strip())))
    if typed != "typed":
        raise ChatGPTError(f"prompt not typed ({typed})")
    time.sleep(1)
    if _tab_js(_SEND) != "sent":
        raise ChatGPTError("Send button missing")
    started = time.monotonic()
    result = {}
    while time.monotonic() - started < timeout:
        time.sleep(5)
        result = _json(_RESULT, {})
        if result.get("image"):
            break
        # Finished without a picture: a refusal or a limit, in ChatGPT's own words.
        if time.monotonic() - started > 25 and not result.get("busy") and result.get("said"):
            raise ChatGPTError("no image: " + result["said"][:160])
    else:
        raise ChatGPTError(f"no image within {timeout} s")
    if _tab_js(_GRAB) != "fetching":
        raise ChatGPTError("image not readable")
    size = 0
    for _ in range(20):
        time.sleep(1)
        try:
            size = int(_tab_js("String(window.__still === null ? -1 : (window.__still || '').length)") or -1)
        except ValueError:
            size = -1
        if size >= 0:
            break
    if size <= 0:
        raise ChatGPTError("image bytes not read")
    parts = [_tab_js(f"window.__still.slice({start}, {start + _SLICE})", timeout=30) for start in range(0, size, _SLICE)]
    data = "".join(parts)
    if len(data) != size:
        raise ChatGPTError("image read short")
    _tab_js("window.__still = null; 'ok'")
    folder.mkdir(parents=True, exist_ok=True)
    stamp = active_hours.now_local().strftime("%Y%m%d-%H%M%S")
    raw = folder / f"still-{stamp}.png"
    raw.write_bytes(base64.b64decode(data))
    out = folder / f"still-{stamp}.jpg"
    converted = _to_jpeg(raw, out)
    raw.unlink(missing_ok=True)
    if not converted:
        raise ChatGPTError("image not converted")
    for old in sorted(folder.glob("still-*.jpg"))[:-40]:      # keep the latest forty
        old.unlink(missing_ok=True)
    log.info("[STUDIO] ChatGPT still %s (%s) in %.0f s.", out.name, result.get("image"), time.monotonic() - started)
    return out
