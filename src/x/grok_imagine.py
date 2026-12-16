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
import urllib.parse

from ..core.logger import log
from ..guards.active_hours import require_active
from . import safari, x_urls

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
    const box = v.getBoundingClientRect();
    return {id, src: src.split('?')[0], ready: v.readyState, duration: Number.isFinite(v.duration) ? v.duration : 0,
            width: v.videoWidth, height: v.videoHeight, error: !!v.error, area: Math.round(box.width * box.height)};
  }).filter(v => v.id);
  // The Agent's own progress line ("Preparing a frame") while a clip is being made (2026-12-05).
  const busy = [...document.querySelectorAll('div, span, p')]
    .some(e => vis(e) && e.children.length === 0 && /^(Preparing a frame|Preparing|Generating|Thinking|Planning|Rendering|Upscaling|Working on it)/i
      .test((e.innerText || '').trim()) && (e.innerText || '').trim().length < 60);
  const alerts = [...document.querySelectorAll('[role="alert"],[role="status"],[data-sonner-toast],li[data-type="error"]')]
    .filter(vis).map(e => e.innerText.trim()).filter(Boolean).join(' | ').slice(0, 300);
  const body = (document.body?.innerText || '');
  const progress = (body.match(/\b\d{1,3}%/g) || []).length > 0;
  return JSON.stringify({
    host: location.hostname, path: location.pathname, post: page ? page[1] : '',
    signed_in: !!document.querySelector('button[aria-label^="Account menu"]'),
    editor: !!editor, editor_text: (editor?.innerText || '').replace(/\s+/g, ' ').trim(),
    video_mode: pressed('Video'), agent: pressed('Agent'), audio: !!button('Remove audio'), busy,
    image: !!button('Remove image'),
    resolution: text('Video resolution'), duration: text('Video duration'),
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


# --- Agent mode (Operator, 2026-12-05: "do at least 2 video dance a day with grok imagine - make sure its
# extremely smooth high 60 frames per second use the agent mode", "I gave you music use that for 30s grok
# imagine with agent", "make sure they all high quality 60 fps").
#
# Verified live that day: the Agent button switches the composer ("What would you like to create?");
# Upload opens Grok's media panel (Generations, Uploads, Audio...) whose hidden file input takes audio;
# the first upload asks to agree to the upload terms, then a Trim sheet closes with Done and the
# composer shows "Remove audio". Submit moves the tab to /imagine/post/<id>, where "Preparing a frame"
# shows until the clip is in (a 30 s dance came back 1280x720 at 24 fps with the song, in about six
# minutes). Every clip Grok makes is 24 fps, and so is the 1080p file of a clip page's Upscale button
# (`generated_video_1080_hd.mp4`, 1920x1056). The one true 60 fps clip came from the Agent told, in the
# same request, to "use ffmpeg to convert that video to 1920x1080 at a true 60 frames per second with
# motion interpolation (minterpolate fps=60, mi_mode=mci), keep the audio": a new 1920x1080 video at
# 60 fps beside the 24 fps cut (Operator: "use the agent mode and tell him to use ffmpeg to upscale to
# 1080p 60 fps"). Asked only to "upscale to 1080p at 60 fps", without ffmpeg, it made new 24 fps clips.
# The 60 fps version gets its own post page; on the clip's page it shows only in the side list of the
# latest generations (a 1920x1080 10.05 s 60 fps file beside a 10 s 24 fps cut, 15:05). The clip page
# has no Agent chat box, only the prompt editor: the request has to be in the first prompt.
# A clip's MP4 keeps its header first, so its first 600 KB give the exact frame rate.

AUDIO_TYPES = {".mp3": "audio/mpeg", ".m4a": "audio/x-m4a", ".wav": "audio/wav", ".aac": "audio/aac"}


def sixty_fps_ask(aspect: str = "16:9") -> str:
    """The request that got a true 60 fps video out of the Agent: its own ffmpeg conversion."""
    size = {"9:16": "1080x1920", "1:1": "1080x1080", "2:3": "1080x1620", "3:2": "1620x1080"}.get(aspect, "1920x1080")
    # 2026-12-06: the heavier settings tried that morning (aobmc, bidir, vsbmc) took 64% longer (46 s against
    # 28 s for 4 s of 1080p on this Mac), and the Agent already skipped its conversion on 3 of 8 clips; the
    # plain settings made every 60 fps clip so far. Interpolating before the scale keeps it cheap.
    return (f"Then use ffmpeg to convert the final video to {size} at a true 60 frames per second with motion "
            "interpolation (-vf \"minterpolate=fps=60:mi_mode=mci\" first, then scale), keep the audio and every "
            "shot, and give me the final 60 fps MP4.")



def _click_text(label: str) -> bool:
    """Click the visible button whose own text is exactly `label` (dialog buttons carry no aria-label)."""
    js = ("(() => { const b=[...document.querySelectorAll('button')].filter(e=>e.getClientRects().length)"
          ".find(b=>(b.innerText||'').trim()===%s && !b.disabled); if(!b) return 'missing'; b.click(); return 'ok'; })()"
          % json.dumps(label))
    return safari._run_js(js, 8, log_prefix="[IMAGINE]") == "ok"


def _type_prompt(prompt: str) -> None:
    typing = ("(() => { const e=[...document.querySelectorAll('.tiptap.ProseMirror[contenteditable=\"true\"]')]"
              ".filter(x=>x.getClientRects().length)[0]; if(!e) return 'missing'; e.focus();"
              " const s=window.getSelection(); s.selectAllChildren(e); document.execCommand('delete');"
              " document.execCommand('insertText', false, %s); return 'ok'; })()" % json.dumps(prompt))
    for attempt in range(3):
        typed = safari._run_js(typing, 10, log_prefix="[IMAGINE]")
        time.sleep(1)
        if typed == "ok" and state().get("editor_text") == prompt:
            return
        log.info("[IMAGINE] Prompt not in the editor yet (attempt %d: %r).", attempt + 1, typed)
        time.sleep(2)
    raise ImagineError("prompt editor unavailable")


def _upload_audio(path) -> None:
    """Hand the song to the media panel's audio input, as a picked file would (no macOS dialog)."""
    import base64
    data = base64.b64encode(path.read_bytes()).decode()
    if safari._run_js("window.__song = []; 'ok'", 8, log_prefix="[IMAGINE]") != "ok":
        raise ImagineError("song upload could not start")
    for start in range(0, len(data), 150_000):
        safari._run_js("window.__song.push(%s); 'ok'" % json.dumps(data[start:start + 150_000]), 15, log_prefix="[IMAGINE]")
    js = ("(() => { const b64=(window.__song||[]).join(''); window.__song=null; const bin=atob(b64);"
          " const bytes=new Uint8Array(bin.length); for(let i=0;i<bin.length;i++) bytes[i]=bin.charCodeAt(i);"
          " const input=[...document.querySelectorAll('input[type=file]')].find(i=>/audio/.test(i.accept||''));"
          " if(!input) return 'no-input'; const dt=new DataTransfer(); dt.items.add(new File([bytes], %s, {type: %s}));"
          " input.files=dt.files; input.dispatchEvent(new Event('input',{bubbles:true}));"
          " input.dispatchEvent(new Event('change',{bubbles:true})); return 'set'; })()"
          % (json.dumps(path.name), json.dumps(AUDIO_TYPES.get(path.suffix.lower(), "audio/mpeg"))))
    answer = safari._run_js(js, 30, log_prefix="[IMAGINE]")
    if answer != "set":
        raise ImagineError(f"song upload refused ({answer})")


def _attach_audio(path) -> None:
    """Attach one song to the Agent composer: the copy already in Grok's library, else an upload."""
    from pathlib import Path
    path = Path(path)
    if not path.is_file() or path.suffix.lower() not in AUDIO_TYPES or path.stat().st_size > 25_000_000:
        raise ImagineError(f"song file unusable: {path.name}")
    if not _click("Upload"):
        raise ImagineError("Upload button missing")
    time.sleep(1.5)
    _click_text("Audio")
    time.sleep(1.2)
    if _click("Use " + path.name):
        log.info("[IMAGINE] Song %s taken from Grok's library.", path.name)
    else:
        _upload_audio(path)
        log.info("[IMAGINE] Song %s uploaded.", path.name)
    deadline = time.monotonic() + 45
    while time.monotonic() < deadline:
        require_active()
        time.sleep(1.5)
        if _click_text("I agree") or _click_text("Done"):
            continue
        if state().get("audio"):
            return
    raise ImagineError("song not attached")


def _attach_image(path) -> None:
    """The opening still, through the page's image input (verified live on 2026-12-06: in Agent mode the
    composer then shows the picture and a "Remove image" button; no macOS dialog)."""
    import base64
    from pathlib import Path
    path = Path(path)
    kind = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}.get(path.suffix.lower())
    if not kind or not path.is_file() or path.stat().st_size > 15_000_000:
        raise ImagineError(f"still unusable: {path.name}")
    data = base64.b64encode(path.read_bytes()).decode()
    if safari._run_js("window.__img = []; 'ok'", 8, log_prefix="[IMAGINE]") != "ok":
        raise ImagineError("still upload could not start")
    for start in range(0, len(data), 150_000):
        safari._run_js("window.__img.push(%s); 'ok'" % json.dumps(data[start:start + 150_000]), 15, log_prefix="[IMAGINE]")
    js = ("(() => { const b64=(window.__img||[]).join(''); window.__img=null; const bin=atob(b64);"
          " const bytes=new Uint8Array(bin.length); for(let i=0;i<bin.length;i++) bytes[i]=bin.charCodeAt(i);"
          " const input=[...document.querySelectorAll('input[type=file]')].find(i=>/image/.test(i.accept||''));"
          " if(!input) return 'no-input'; const dt=new DataTransfer(); dt.items.add(new File([bytes], %s, {type: %s}));"
          " input.files=dt.files; input.dispatchEvent(new Event('input',{bubbles:true}));"
          " input.dispatchEvent(new Event('change',{bubbles:true})); return 'set'; })()"
          % (json.dumps(path.name), json.dumps(kind)))
    answer = safari._run_js(js, 30, log_prefix="[IMAGINE]")
    if answer != "set":
        raise ImagineError(f"still upload refused ({answer})")
    _wait(lambda: state().get("image"), 20, "the still in the composer")
    log.info("[IMAGINE] Opening still %s attached.", path.name)


def agent_submit(prompt: str, audio=None, image=None) -> dict:
    """Start one clip in Agent mode, with `audio` as its soundtrack and `image` as its opening still when given.

    Returns {"post_id", "url"} as soon as the post page opens: the clip keeps rendering on Grok's
    side, the caller comes back for it with `open_post`."""
    prompt = _norm(prompt)
    if not prompt or len(prompt) > 4000:
        raise ImagineError("prompt missing or too long")
    require_active()
    if not safari.open_url(PAGE):
        raise ImagineError("Imagine page did not open")
    first = _wait(lambda: (s := state()).get("editor") and s.get("signed_in") and s, 30, "Imagine editor")
    if first.get("host") != "grok.com":
        raise ImagineError("Grok Imagine did not load in Safari")
    time.sleep(2)
    _click("Dismiss cookie notice")
    # A click before the page answers clicks is lost (2026-12-05, 14:26: the first start-up clip): try again.
    for _ in range(3):
        if state().get("agent"):
            break
        _click("Agent")
        try:
            _wait(lambda: state().get("agent"), 5, "Agent mode")
        except ImagineError:
            continue
    if not state().get("agent"):
        raise ImagineError("Agent mode could not be switched on")
    if audio:
        _attach_audio(audio)
    if image:
        _attach_image(image)
    _type_prompt(prompt)
    _wait(lambda: state().get("submit"), 10, "Submit button")
    # The latest generations already listed: the clip's own videos are the ones that come after.
    before = sorted({v["id"] for v in state().get("videos", []) if v.get("id")})
    if not _click("Submit"):
        raise ImagineError("Submit could not be clicked")
    if not image:
        post_id = _wait(lambda: state().get("post"), 60, "Imagine post page")
    else:
        post_id = _second_submit()
    log.info("[IMAGINE] Agent clip %s started%s: %s", post_id, f" with {getattr(audio, 'name', audio)}" if audio else "",
             prompt[:140])
    return {"post_id": post_id, "url": f"{PAGE}/post/{post_id}", "before": before}


def _second_submit() -> str:
    """The post page after a Submit with a photo attached, Submit clicked once more if Grok ignored the first.

    2026-12-06: with a ChatGPT photo attached, five starts in nine sat 60 s on an enabled Submit, the prompt
    still in the editor, while the ones that worked reached their post page within three seconds: the click
    came while the photo was still uploading. Grok clears its editor when it takes a request, so a prompt
    still there under an enabled Submit 20 s later means nothing started, and one more click is safe."""
    try:
        return _wait(lambda: state().get("post"), 20, "Imagine post page")
    except ImagineError:
        now = state()
        if now.get("post"):
            return now["post"]
        if not (now.get("editor_text") and now.get("submit")):
            return _wait(lambda: state().get("post"), 40, "Imagine post page")
        log.info("[IMAGINE] Submit ignored with the photo attached; clicking it once more.")
        if not _click("Submit"):
            raise ImagineError("Submit could not be clicked again")
        return _wait(lambda: state().get("post"), 40, "Imagine post page")


def open_post(post_id: str, *, settle: int = 25) -> dict:
    """Open one of our clips and read it: the page state, with `main` the clip shown largest, and in
    `videos` the side list's latest generations too (tiny), where the Agent's 60 fps version shows."""
    if not re.fullmatch(r"[0-9a-f-]{36}", post_id or ""):
        raise ImagineError("post id unreadable")
    require_active()
    if not safari.open_url(f"{PAGE}/post/{post_id}"):
        raise ImagineError("clip page did not open")
    current = {}
    deadline = time.monotonic() + settle
    while time.monotonic() < deadline:
        time.sleep(2)
        current = state()
        # An Agent conversation's address moves to its latest video's page (2026-12-05): any clip page counts.
        if current.get("host") == "grok.com" and current.get("post") and (
                current.get("busy") or any(v.get("ready", 0) >= 2 for v in current.get("videos", []))):
            break
    videos = [v for v in current.get("videos", []) if not v.get("error")]
    current["main"] = max(videos, key=lambda v: (v.get("area", 0), v.get("ready", 0)), default={})
    return current


_HEAD = r"""(() => { window.__head = null; window.__heade = null;
  const v = [...document.querySelectorAll('video')].find(v => (v.currentSrc || v.src || '').includes('/generated/' + __ID__ + '/'));
  if (!v) return 'no-video';
  fetch(v.currentSrc || v.src, {credentials: 'include'}).then(async r => {
    if (!r.ok) throw new Error('http ' + r.status);
    const reader = r.body.getReader(); const parts = []; let got = 0;
    while (got < 600000) { const {done, value} = await reader.read(); if (done) break; parts.push(value); got += value.length; }
    try { reader.cancel(); } catch (e) {}
    const all = new Uint8Array(got); let at = 0; for (const p of parts) { all.set(p, at); at += p.length; }
    let s = ''; for (let i = 0; i < all.length; i += 32768) s += String.fromCharCode.apply(null, all.subarray(i, i + 32768));
    window.__head = btoa(s);
  }).catch(e => { window.__heade = String(e); });
  return 'ok'; })()"""


def clip_facts(video_id: str) -> dict:
    """The exact frame rate, size, length and audio of one clip on the open page: its first 600 KB,
    fetched inside the signed-in page, read by ffprobe. {} when unreadable."""
    import base64
    import shutil
    import subprocess
    import tempfile
    if not re.fullmatch(r"[0-9a-f-]{36}", video_id or ""):
        return {}
    if safari._run_js(_HEAD.replace("__ID__", json.dumps(video_id)), 10, log_prefix="[IMAGINE]") != "ok":
        return {}
    size = 0
    for _ in range(40):
        time.sleep(0.5)
        status = safari._run_js("JSON.stringify([window.__head ? window.__head.length : 0, window.__heade])", 8,
                                log_prefix="[IMAGINE]")
        try:
            size, error = json.loads(status or "[0, null]")
        except (TypeError, ValueError):
            size, error = 0, None
        if size or error:
            break
    if not size:
        return {}
    data = "".join(safari._run_js(f"window.__head.slice({i}, {i + 1_000_000})", 20, log_prefix="[IMAGINE]") or ""
                   for i in range(0, size, 1_000_000))
    safari._run_js("window.__head = null; 'ok'", 5, log_prefix="[IMAGINE]")
    probe = shutil.which("ffprobe") or "/opt/homebrew/bin/ffprobe"
    with tempfile.NamedTemporaryFile(suffix=".mp4") as head:
        try:
            head.write(base64.b64decode(data))
            head.flush()
            out = subprocess.run([probe, "-v", "error", "-show_entries",
                                  "stream=codec_type,width,height,r_frame_rate,avg_frame_rate:format=duration",
                                  "-of", "json", head.name], capture_output=True, text=True, timeout=30).stdout
            info = json.loads(out or "{}")
        except (OSError, ValueError, subprocess.SubprocessError):
            return {}

    def rate(text):
        try:
            top, _, bottom = str(text).partition("/")
            return float(top) / float(bottom or 1)
        except (TypeError, ValueError, ZeroDivisionError):
            return 0.0
    video = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), {})
    if not video:
        return {}
    return {"fps": round(max(rate(video.get("avg_frame_rate")), rate(video.get("r_frame_rate"))), 2),
            "width": int(video.get("width") or 0), "height": int(video.get("height") or 0),
            "duration": float((info.get("format") or {}).get("duration") or 0),
            "audio": any(s.get("codec_type") == "audio" for s in info.get("streams", []))}



_COMPOSER = r"""(() => {
  const vis = e => !!e && e.getClientRects().length > 0;
  const all = [...document.querySelectorAll('[role="dialog"]')].filter(vis);
  const inner = all.filter(d => !all.some(o => o !== d && d.contains(o)));
  let dialogs = inner.filter(d => d.querySelector('[data-testid^="tweetTextarea_"][contenteditable="true"]'));
  let d = dialogs.length === 1 ? dialogs[0] : null;
  // 2026-12-16: X's intent reply page draws the line and the Reply button on the page, not in a
  // dialog. Looking only inside a dialog left every coach Reply unsent while the box sat open.
  const composePath = /^\/(intent|compose)\//.test((typeof location !== 'undefined' && location.pathname) || '');
  if (!d && dialogs.length === 0 && composePath) {
    const editors = [...document.querySelectorAll('[data-testid^="tweetTextarea_"][contenteditable="true"]')].filter(vis);
    const buttons = [...document.querySelectorAll('[data-testid="tweetButton"]')].filter(vis);
    if (editors.length === 1 && buttons.length === 1) { d = document.body; dialogs = [d]; }
  }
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
    replying: ((text.match(/(?:Replying to|En réponse à)([^\n]*)/i) || ['', ''])[1].match(/@[A-Za-z0-9_]+/g) || [])
      .map(h => h.slice(1).toLowerCase()),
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


def share_to_x(post_id: str, handle: str, *, timeout: int = 180, files=()) -> dict:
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
    return _ready_composer(post_id, handle, timeout=timeout, files=files)


def reply_with_clip(post_id: str, status_url: str, handle: str, *, timeout: int = 180, files=()) -> dict:
    """Open X's reply composer under `status_url` with this Grok clip attached, and wait until it is ready.

    The Operator, 2026-12-06: "for Elon i dont want a quote retweet grok imagine, i just want a reply on his
    post with grok imagine". X's intent page takes the clip from the Grok post, as Grok's own Post to X
    does (`externalMedia`, the address that button opens), and the post to answer (`in_reply_to`).
    Verified live without posting: "Replying to @elonmusk", "<id>.mp4: Ready", "Made with AI".
    """
    require_active()
    sid, author = x_urls.status_id(status_url), x_urls.author(status_url)
    if not sid or not author:
        raise ImagineError("the post to answer is not an exact status URL")
    url = "https://x.com/intent/post?" + urllib.parse.urlencode({"in_reply_to": sid, "externalMedia": f"{PAGE}/post/{post_id}"})
    if not safari.open_url(url):
        raise ImagineError("X reply composer did not open")
    return _ready_composer(post_id, handle, timeout=timeout, files=files, replying=author)


def _ready_composer(post_id: str, handle: str, *, timeout: int, files=(), replying: str = "") -> dict:
    """Wait until the front tab holds one ready X composer of our account with exactly this clip (and,
    with `replying`, answering that handle's post)."""
    # An Agent clip's file is named after its video, not its post (2026-12-05): with `files`, only the
    # measured video itself may be posted, never the page's other cut.
    markers = {ident[:8] + ".mp4" for ident in (files or (post_id,)) if ident}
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
        if (view.get("dialogs") == 1 and view.get("editor") and markers & set(view.get("files", []))
                and len(set(view.get("files", []))) == 1 and view.get("media_ready")
                and not view.get("uploading") and view.get("post_enabled")
                and (not replying or replying.casefold() in view.get("replying", []))):
            return view
        time.sleep(2)
    raise ImagineError("X composer never held this clip ready" + (f" as a reply to @{replying}" if replying else ""))


def focus_editor() -> bool:
    return safari._run_js(
        "(() => { const vis=e=>!!e&&e.getClientRects().length>0;"
        " const all=[...document.querySelectorAll('[role=\"dialog\"]')].filter(vis);"
        " const inner=all.filter(d=>!all.some(o=>o!==d&&d.contains(o)));"
        " const ds=inner.filter(d=>d.querySelector('[data-testid^=\"tweetTextarea_\"][contenteditable=\"true\"]'));"
        " let root=ds.length===1?ds[0]:null;"
        " const compose=/^\\/(intent|compose)\\//.test((typeof location!=='undefined'&&location.pathname)||'');"
        " if(!root&&ds.length===0&&compose){"
        " const editors=[...document.querySelectorAll('[data-testid^=\"tweetTextarea_\"][contenteditable=\"true\"]')].filter(vis);"
        " if(editors.length===1) root=document; }"
        " if(!root) return 'dialogs:'+ds.length;"
        " const e=root.querySelector('[data-testid^=\"tweetTextarea_\"][contenteditable=\"true\"]');"
        " if(!e) return 'missing'; e.focus(); return 'ok'; })()",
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


_ASSETS = "https://assets.grok.com/"
# The file comes in 4 MB ranges: in a hidden tab never shown, the whole file in one request never arrived (2026-12-07,
# 02:45: pending for minutes, no bytes, no error), while a 3 MB range came back in 307 ms in that same tab.
_FETCH = r"""(() => { window.__gvb = null; window.__gve = null; window.__gvp = 0;
  const url = __URL__, step = 4000000, parts = [];
  const next = at => fetch(url, {credentials: 'include', headers: {Range: 'bytes=' + at + '-' + (at + step - 1)}})
    .then(r => {
      if (r.status === 416) return null;
      if (!r.ok) throw new Error('http ' + r.status);
      return r.arrayBuffer().then(b => ({status: r.status, bytes: new Uint8Array(b)}));
    })
    .then(got => {
      if (got) { parts.push(got.bytes); window.__gvp += got.bytes.length; }
      if (!got || got.status === 200 || got.bytes.length < step) {
        const all = new Uint8Array(window.__gvp); let o = 0;
        for (const p of parts) { all.set(p, o); o += p.length; }
        window.__gvb = all; return;
      }
      if (window.__gvp > __MAX__) throw new Error('too large');
      return next(at + step);
    });
  next(0).catch(e => { window.__gve = String(e); });
  return 'ok'; })()"""
_SLICE = r"""(() => { const u = window.__gvb.subarray(__AT__, __AT__ + 750000); let s = '';
  for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(null, u.subarray(i, i + 32768));
  return btoa(s); })()"""


# The fetch runs in a tab of its own on this page of Grok's origin, a plain text file the bot never shows in its front
# tab. 2026-12-07, 06:22: a fresh grok.com/imagine tab answered the address before its page committed, and its blank
# placeholder answered readyState "complete"; the fetch started there was wiped when grok.com's page arrived ("clip
# fetch did not finish", the script's own variable never set in the page that loaded). A tab found by origin alone
# could also be the bot's front tab, which the Reply jobs navigate away mid-fetch.
_FETCH_PAGE = "https://grok.com/robots.txt"


def fetch_clip(url: str, target, *, timeout: int = 180, max_bytes: int = 250_000_000):
    """A clip's file fetched inside a signed-in grok.com tab of its own, never the front one, handed back in base64
    slices of the bytes the page holds. Grok's asset host serves a clip not yet shared only with the session
    (403 without it, measured 2026-12-06, 22:15; a shared one is public). No Safari lock, as redothat's background
    tab. Raises ImagineError."""
    import base64
    from pathlib import Path
    if not (str(url).startswith(_ASSETS) and str(url).endswith(".mp4")):
        raise ImagineError("not a Grok clip file")

    def js(code: str, wait: int = 15) -> str:
        return safari._run_js(code, wait, target_url=_FETCH_PAGE, log_prefix="[IMAGINE]") or ""

    safari.close_background_tab(_FETCH_PAGE)           # a leftover of a stopped process
    if not safari.open_background_tab(_FETCH_PAGE):
        raise ImagineError("no grok.com tab for the fetch")
    try:
        deadline = time.monotonic() + 30
        while js("location.href + '|' + document.readyState", 8) != _FETCH_PAGE + "|complete":
            if time.monotonic() > deadline:
                raise ImagineError("the grok.com tab did not load")
            time.sleep(1)
        if js(_FETCH.replace("__URL__", json.dumps(url)).replace("__MAX__", str(int(max_bytes)))) != "ok":
            raise ImagineError("clip fetch did not start")
        deadline, size = time.monotonic() + timeout, 0
        while time.monotonic() < deadline:
            time.sleep(1.5)
            try:
                size, error, alive = json.loads(js(
                    "JSON.stringify([window.__gvb ? window.__gvb.length : 0, window.__gve || '', "
                    "typeof window.__gvp === 'number'])", 8) or '[0, "", true]')
            except (TypeError, ValueError):
                size, error, alive = 0, "", True
            if error:
                raise ImagineError(f"clip fetch failed ({str(error)[:80]})")
            if size:
                break
            if not alive:
                raise ImagineError("the fetch page was replaced")
        else:
            raise ImagineError("clip fetch did not finish")
        if size > max_bytes:
            raise ImagineError(f"clip too large ({size} bytes)")
        parts = []
        for at in range(0, size, 750_000):
            part = js(_SLICE.replace("__AT__", str(at)), 30)
            if not part:
                raise ImagineError("clip slice unreadable")
            parts.append(base64.b64decode(part))
        data = b"".join(parts)
    finally:
        safari.close_background_tab(_FETCH_PAGE)
    if len(data) != size or data[4:8] != b"ftyp":
        raise ImagineError("fetched clip is not an MP4")
    Path(target).write_bytes(data)
    return Path(target)


def close_tab_on(*hosts: str) -> bool:
    """Close the front tab only when it shows one of `hosts`: never a tab of the Operator's."""
    url = front_url()
    if any(url.startswith(f"https://{host}") for host in hosts):
        safari.close_front_tab(only=tuple(f"https://{host}" for host in hosts))
        return True
    return False
