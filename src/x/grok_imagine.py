"""Grok Imagine in the signed-in Safari session: make a clip, hand it to X with Grok's own button.

Operator, 2026-12-04: "bot can use grok imagine at https://grok.com/imagine using safari",
"make sure you post it from grok imagine app directly so it shows the made with grok imagine on
the X", "always ask grok imagine to put it in 1080p 60 fps super smooth framerate", "you can do
15 seconds video on grok imagine its ok".

Verified live the same day without posting: the Imagine page takes the prompt in a ProseMirror
editor ("Type to imagine"); Video mode offers 480p/720p/1080p, 6s/10s/15s and the aspect ratios
Auto, 2:3, 3:2, 1:1, 9:16, 16:9. Submit moves the tab to /imagine/post/<id>; the clip
(assets.grok.com/.../generated/<id>/generated_video.mp4) was ready in about 25 seconds for six
seconds at 720p. The post's "Post actions" menu holds "Post to X", which opens x.com/compose/post
in a new tab with the clip attached ("<id>.mp4: Ready", "Made with AI"). Nothing reaches X until
our own click on Post in that composer, and that click belongs to twitter_client.post_creative.

Every function here runs under the Safari lock its caller holds.
"""
import json
import re
import time

from ..core.logger import log
from ..guards.active_hours import require_active
from . import safari

PAGE = "https://grok.com/imagine"
DURATIONS = (6, 10, 15)
ASPECTS = ("16:9", "9:16", "2:3", "3:2", "1:1")
RESOLUTIONS = ("1080p", "720p")
_POST_ID = re.compile(r"^/imagine/post/([0-9a-f-]{36})/?$")


class ImagineError(Exception):
    """Nothing was generated, or nothing was handed to X: the caller posts nothing."""


def _call(js: str, timeout: int = 12):
    raw = safari._run_js(js, timeout, log_prefix="[IMAGINE]")
    try:
        return json.loads(raw) if raw else None
    except ValueError:
        return raw


def front_url() -> str:
    """The front tab's address, read by the page itself; "" when unreadable."""
    value = _call("JSON.stringify(location.href)", 8)
    return value if isinstance(value, str) else ""


_STATE = r"""(() => {
  const vis = e => !!e && e.getClientRects().length > 0;
  const editor = [...document.querySelectorAll('.tiptap.ProseMirror[contenteditable="true"]')].filter(vis)[0];
  const button = label => [...document.querySelectorAll('button')].filter(vis)
    .find(b => (b.getAttribute('aria-label') || '').trim() === label);
  const pressed = label => button(label)?.getAttribute('aria-pressed') === 'true';
  const text = label => (button(label)?.innerText || '').trim();
  const page = location.pathname.match(/^\/imagine\/post\/([0-9a-f-]{36})\/?$/);
  const videos = [...document.querySelectorAll('video')].map(v => {
    const src = v.currentSrc || v.src || '';
    const id = (src.match(/\/generated\/([0-9a-f-]{36})\//) || [])[1] || '';
    return {id, src: src.split('?')[0], ready: v.readyState, duration: Number.isFinite(v.duration) ? v.duration : 0,
            width: v.videoWidth, height: v.videoHeight, error: !!v.error};
  }).filter(v => v.id);
  const alerts = [...document.querySelectorAll('[role="alert"],[role="status"],[data-sonner-toast],li[data-type="error"]')]
    .filter(vis).map(e => e.innerText.trim()).filter(Boolean).join(' | ').slice(0, 300);
  const body = (document.body?.innerText || '');
  const progress = (body.match(/\b\d{1,3}%/g) || []).length > 0;
  return JSON.stringify({
    host: location.hostname, path: location.pathname, post: page ? page[1] : '',
    signed_in: !!document.querySelector('button[aria-label^="Account menu"]'),
    editor: !!editor, editor_text: (editor?.innerText || '').replace(/\s+/g, ' ').trim(),
    video_mode: pressed('Video'), resolution: text('Video resolution'), duration: text('Video duration'),
    aspect: text('Aspect Ratio'), submit: !!button('Submit') && !button('Submit').disabled,
    videos, alerts, progress,
    limit: /reached (?:your|the) (?:daily |usage )?limit|upgrade to (?:supergrok|premium)|out of (?:credits|generations)/i.test(body),
  });
})()"""


def state() -> dict:
    value = _call(_STATE)
    return value if isinstance(value, dict) else {}


def _click(label: str) -> bool:
    js = ("(() => { const b=[...document.querySelectorAll('button')].filter(e=>e.getClientRects().length)"
          ".find(b=>(b.getAttribute('aria-label')||'').trim()===%s); if(!b||b.disabled) return 'missing';"
          " b.click(); return 'ok'; })()" % json.dumps(label))
    return safari._run_js(js, 8, log_prefix="[IMAGINE]") == "ok"


def _choose(menu: str, item: str) -> bool:
    """Open one of the composer's menus and pick the entry whose first line is `item`."""
    if not _click(menu):
        return False
    time.sleep(0.8)
    js = ("(() => { const want=%s; const items=[...document.querySelectorAll('[role=menuitem],[role=menuitemradio],[role=option]')]"
          ".filter(e=>e.getClientRects().length); const hit=items.find(e=>(e.innerText||'').trim().split('\\n')[0].trim()===want);"
          " if(!hit) { document.activeElement?.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape',bubbles:true})); return 'missing'; }"
          " hit.click(); return 'ok'; })()" % json.dumps(item))
    chosen = safari._run_js(js, 8, log_prefix="[IMAGINE]") == "ok"
    time.sleep(0.6)
    return chosen


def _wait(predicate, seconds: float, what: str):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        require_active()
        value = predicate()
        if value:
            return value
        time.sleep(1)
    raise ImagineError(f"{what} not reached within {int(seconds)} s")


def _norm(text: str) -> str:
    return " ".join(str(text).split())


def generate(prompt: str, *, seconds: int = 10, aspect: str = "16:9", timeout: int = 300) -> dict:
    """Make one video clip and leave its post page open in the front tab.

    Returns {"post_id", "url", "src", "duration", "width", "height"}; raises ImagineError
    when the page, a setting, the prompt or the clip does not come through.
    """
    prompt = _norm(prompt)
    if not prompt or len(prompt) > 4000:
        raise ImagineError("prompt missing or too long")
    seconds = seconds if seconds in DURATIONS else 10
    aspect = aspect if aspect in ASPECTS else "16:9"
    require_active()
    if not safari.open_url(PAGE):
        raise ImagineError("Imagine page did not open")
    first = _wait(lambda: (s := state()).get("editor") and s.get("signed_in") and s, 30, "Imagine editor")
    if first.get("host") != "grok.com":
        raise ImagineError("Grok Imagine did not load in Safari")
    time.sleep(2)  # the composer's menus hydrate a moment after the editor appears (first live run, 2026-12-04)
    _click("Dismiss cookie notice")
    if not state().get("video_mode"):
        _click("Video")
        _wait(lambda: state().get("video_mode"), 8, "Video mode")
    for resolution in RESOLUTIONS:
        if _choose("Video resolution", resolution):
            break
    _choose("Video duration", f"{seconds}s")
    _choose("Aspect Ratio", aspect)
    typing = ("(() => { const e=[...document.querySelectorAll('.tiptap.ProseMirror[contenteditable=\"true\"]')]"
              ".filter(x=>x.getClientRects().length)[0]; if(!e) return 'missing'; e.focus();"
              " const s=window.getSelection(); s.selectAllChildren(e); document.execCommand('delete');"
              " document.execCommand('insertText', false, %s); return 'ok'; })()" % json.dumps(prompt))
    for attempt in range(3):
        typed = safari._run_js(typing, 10, log_prefix="[IMAGINE]")
        time.sleep(1)
        if typed == "ok" and state().get("editor_text") == prompt:
            break
        log.info("[IMAGINE] Prompt not in the editor yet (attempt %d: %r).", attempt + 1, typed)
        time.sleep(2)
    else:
        raise ImagineError("prompt editor unavailable")
    ready = _wait(lambda: (s := state()).get("submit") and s, 10, "Submit button")
    if ready.get("editor_text") != prompt:
        raise ImagineError("prompt editor does not hold exactly the prompt")
    settings_seen = (ready.get("resolution"), ready.get("duration"), ready.get("aspect"))
    if not _click("Submit"):
        raise ImagineError("Submit could not be clicked")
    started = time.monotonic()
    post_id = _wait(lambda: state().get("post"), 40, "Imagine post page")
    log.info("[IMAGINE] Generating %s (%s/%s/%s): %s", post_id, *settings_seen, prompt[:140])
    deadline = started + timeout
    while time.monotonic() < deadline:
        require_active()
        current = state()
        if current.get("post") != post_id:
            # First live studio run, 2026-12-04: the tab moved to another post mid-generation (a Grok
            # redirect or a hand on Safari). Go back to our own clip instead of giving it up.
            log.info("[IMAGINE] Tab is on %s; back to %s", current.get("post") or current.get("path"), post_id)
            safari._run_js("location.href=" + json.dumps(f"{PAGE}/post/{post_id}") + "; 'imagine-back';", 8)
            time.sleep(5)
            continue
        clips = [v for v in current.get("videos", []) if v.get("id") == post_id and not v.get("error")]
        if clips and max(v.get("ready", 0) for v in clips) >= 2 and not current.get("progress"):
            clip = max(clips, key=lambda v: v.get("ready", 0))
            log.info("[IMAGINE] Clip %s ready in %ds: %.1fs %sx%s", post_id, time.monotonic() - started,
                     clip.get("duration", 0), clip.get("width"), clip.get("height"))
            return {"post_id": post_id, "url": f"{PAGE}/post/{post_id}", "src": clip.get("src", ""),
                    "duration": clip.get("duration", 0), "width": clip.get("width"), "height": clip.get("height")}
        if current.get("limit"):
            raise ImagineError("Grok Imagine usage limit reached")
        if current.get("alerts") and re.search(r"moderat|violat|policy|couldn.t|could not|failed|try again",
                                               current["alerts"], re.I):
            raise ImagineError("Grok Imagine refused or failed: " + current["alerts"][:160])
        time.sleep(3)
    raise ImagineError(f"clip {post_id} not ready within {timeout} s")


_COMPOSER = r"""(() => {
  const vis = e => !!e && e.getClientRects().length > 0;
  const all = [...document.querySelectorAll('[role="dialog"]')].filter(vis);
  const inner = all.filter(d => !all.some(o => o !== d && d.contains(o)));
  const dialogs = inner.filter(d => d.querySelector('[data-testid^="tweetTextarea_"][contenteditable="true"]'));
  const d = dialogs.length === 1 ? dialogs[0] : null;
  const editor = d?.querySelector('[data-testid^="tweetTextarea_"][contenteditable="true"]');
  const button = d ? [...d.querySelectorAll('[data-testid="tweetButton"]')].filter(vis) : [];
  const uploading = [...(d?.querySelectorAll('[role="progressbar"]') || [])].some(p => {
    if (p.closest('[data-testid="dual-phase-countdown-circle"]')) return false;
    const value = p.getAttribute('aria-valuenow');
    return value === null ? vis(p) : Number(value) > 0 && Number(value) < Number(p.getAttribute('aria-valuemax') || 100);
  });
  const v = d?.querySelector('video');
  const text = d?.innerText || '';
  return JSON.stringify({
    host: location.hostname, path: location.pathname,
    account: document.querySelector('[data-testid="AppTabBar_Profile_Link"]')?.getAttribute('href') || '',
    dialogs: dialogs.length, editor: !!editor,
    words: ((editor?.innerText || '').match(/[\p{L}\p{N}_]+/gu) || []),
    files: (text.match(/[0-9a-f]{8}\.mp4/g) || []), ready_label: /\.mp4:\s*Ready/i.test(text),
    uploading, video: !!v, media_ready: !!v && v.readyState >= 2 && !v.error,
    post_enabled: button.length === 1 && !button[0].disabled && button[0].getAttribute('aria-disabled') !== 'true',
    error: (d?.querySelector('[role="alert"]')?.innerText || '').trim().slice(0, 200)});
})()"""


def composer() -> dict:
    value = _call(_COMPOSER)
    return value if isinstance(value, dict) else {}


def words(text: str) -> list:
    """The letters and digits X keeps in its editor; it draws emoji as images."""
    return re.findall(r"[^\W]+", text, re.UNICODE)


def share_to_x(post_id: str, handle: str, *, timeout: int = 180) -> dict:
    """Press Grok's own "Post to X" for this clip and wait until X's composer holds it, ready.

    Leaves the X composer as the front tab. Raises ImagineError when the clip never reaches a
    single ready composer of our account; the caller then discards that composer.
    """
    require_active()
    if state().get("post") != post_id:
        raise ImagineError("the clip's post page is not in front")
    # 2026-12-05: grok.com moved "Post to X" out of the "Post actions" menu onto the post itself
    # (three clips that morning failed "Post actions menu missing"); the menu is the fallback.
    if not _click("Post to X"):
        if not _click("Post actions"):
            raise ImagineError("Post to X button and Post actions menu missing")
        time.sleep(1.2)
        if not _click("Post to X"):
            raise ImagineError("Post to X button missing")
    _wait(lambda: front_url().startswith(("https://x.com/compose/", "https://twitter.com/compose/")), 25, "X composer tab")
    marker = post_id[:8] + ".mp4"
    deadline = time.monotonic() + timeout
    last = None
    while time.monotonic() < deadline:
        require_active()
        view = composer()
        summary = (view.get("dialogs"), view.get("video"), view.get("media_ready"), view.get("uploading"), view.get("post_enabled"))
        if summary != last:
            log.info("[IMAGINE] X composer: dialogs=%s video=%s ready=%s uploading=%s post=%s", *summary)
            last = summary
        if view.get("account", "").casefold() not in ("", "/" + handle.casefold()):
            raise ImagineError("X composer is signed in to another account")
        if view.get("error"):
            raise ImagineError("X composer reported an attachment error: " + view["error"][:120])
        if (view.get("dialogs") == 1 and view.get("editor") and marker in view.get("files", [])
                and len(set(view.get("files", []))) == 1 and view.get("media_ready")
                and not view.get("uploading") and view.get("post_enabled")):
            return view
        time.sleep(2)
    raise ImagineError("X composer never held this clip ready")


def focus_editor() -> bool:
    return safari._run_js(
        "(() => { const all=[...document.querySelectorAll('[role=\"dialog\"]')].filter(e=>e.getClientRects().length);"
        " const inner=all.filter(d=>!all.some(o=>o!==d&&d.contains(o)));"
        " const ds=inner.filter(d=>d.querySelector('[data-testid^=\"tweetTextarea_\"][contenteditable=\"true\"]'));"
        " if(ds.length!==1) return 'dialogs:'+ds.length;"
        " const e=ds[0].querySelector('[data-testid^=\"tweetTextarea_\"][contenteditable=\"true\"]'); e.focus(); return 'ok'; })()",
        8, log_prefix="[IMAGINE]") == "ok"


def click_post() -> bool:
    """Click Post in the single ready composer; never a keyboard shortcut."""
    return safari._run_js(
        "(() => { const all=[...document.querySelectorAll('[role=\"dialog\"]')].filter(e=>e.getClientRects().length);"
        " const inner=all.filter(d=>!all.some(o=>o!==d&&d.contains(o)));"
        " const ds=inner.filter(d=>d.querySelector('[data-testid^=\"tweetTextarea_\"][contenteditable=\"true\"]'));"
        " if(ds.length!==1) return 'dialogs:'+ds.length;"
        " const b=[...ds[0].querySelectorAll('[data-testid=\"tweetButton\"]')].filter(e=>e.getClientRects().length);"
        " if(b.length!==1||b[0].disabled||b[0].getAttribute('aria-disabled')==='true') return 'button';"
        " b[0].click(); return 'ok'; })()", 8, log_prefix="[IMAGINE]") == "ok"


def discard_composer() -> bool:
    """Close an unsent X composer and choose Discard; never Save, never Post."""
    closed = safari._run_js(
        "(() => { const all=[...document.querySelectorAll('[role=\"dialog\"]')].filter(e=>e.getClientRects().length);"
        " const inner=all.filter(d=>!all.some(o=>o!==d&&d.contains(o)));"
        " const ds=inner.filter(d=>d.querySelector('[data-testid^=\"tweetTextarea_\"]'));"
        " if(!ds.length) return 'absent'; const b=ds[0].querySelector('[data-testid=\"app-bar-close\"]');"
        " if(!b) return 'missing-close'; b.click(); return 'closed'; })()", 8, log_prefix="[IMAGINE]")
    if closed == "absent":
        return True
    if closed != "closed":
        return False
    for _ in range(15):
        result = safari._run_js(
            "(() => { const d=[...document.querySelectorAll('[data-testid=\"confirmationSheetCancel\"]')]"
            ".find(b=>/^(Discard|Supprimer)$/i.test(b.innerText.trim())); if(d){ d.click(); return 'discarded'; }"
            " return [...document.querySelectorAll('[data-testid^=\"tweetTextarea_\"]')].some(e=>e.closest('[role=\"dialog\"]')) ? 'open' : 'absent'; })()",
            8, log_prefix="[IMAGINE]")
        if result in ("discarded", "absent"):
            return True
        time.sleep(0.3)
    return False


def close_tab_on(*hosts: str) -> bool:
    """Close the front tab only when it shows one of `hosts`: never a tab of the Operator's."""
    url = front_url()
    if any(url.startswith(f"https://{host}") for host in hosts):
        safari.close_front_tab()
        return True
    return False
