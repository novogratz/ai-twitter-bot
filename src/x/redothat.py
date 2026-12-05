"""The Operator's face-swap tool, redothat.ai, in the signed-in Safari session.

Operator, 2026-12-05: "we can now do faceswap i have developed a tool with a friend ... its on
safari on https://redothat.ai ... click create and follow the process", "use default algo",
"we need the face of the person to be clear and big", "it takes some time so you need to wait".

Verified live the same day: Create opens /remake. Step 1 takes a public video link (X, TikTok,
Instagram; 60 s kept) in `input[name=lien]`, "Fetch" reports "N person found"; step 2 lists the
profiles as radio labels; step 3 checks the video, may warn "1 portion filmed from far away:
12.5 s" with "Leave them as they are" / "Replace them anyway", and "Start" moves the tab to
/generation?id=<uuid>. That page shows Queued, In progress, Done or Failed; a Done page holds a
"Save" link (/api/generations/telecharger?id=<uuid>) that Safari downloads to ~/Downloads as
redothat-<uuid>.mp4 (downloads allowed for the site on the first run).

Nothing here posts anything. Every function runs under the Safari lock its caller holds.
"""
import json
import re
import shutil
import time
from pathlib import Path

from ..core.logger import log
from ..guards.active_hours import require_active
from . import safari

HOST = "https://redothat.ai"
_ID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
DOWNLOADS = Path.home() / "Downloads"


class RedothatError(Exception):
    """The remake was not started, or its result is not available: nothing to post."""


def _js(script: str, timeout: int = 12):
    raw = safari._run_js(script, timeout, log_prefix="[FACESWAP]")
    try:
        return json.loads(raw) if raw else None
    except ValueError:
        return raw


def _wait(check, seconds: float, what: str):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        require_active()
        value = check()
        if value:
            return value
        time.sleep(1.5)
    raise RedothatError(f"{what} did not appear")


_STEP = r"""(() => {
  const vis = e => !!e && e.getClientRects().length > 0;
  const text = document.body.innerText;
  const step = (text.match(/Step (\d) of 3/) || [])[1] || '';
  const found = text.match(/(\d+) (?:person|people|persons) found/) || (/No (?:one|person|people) found/i.test(text) ? [0, 0] : null);
  const far = text.match(/filmed from far away: ([\d.]+) s/);
  const rendered = text.match(/Rendered video: ([\d.]+) s/);
  const start = [...document.querySelectorAll('button')].filter(vis).find(b => b.innerText.trim() === 'Start');
  return JSON.stringify({host: location.hostname, path: location.pathname + location.search, step,
    faces: found ? Number(found[1]) : null, far: far ? Number(far[1]) : 0,
    seconds: rendered ? Number(rendered[1]) : null,
    checking: /Checking the video|Wait for the video to be checked/.test(text),
    start: !!start && !start.disabled, error: /couldn.t|could not|cannot|error|unavailable/i.test(
      (document.querySelector('[role="alert"]') || {}).innerText || '')});
})()"""


def _step() -> dict:
    value = _js(_STEP)
    return value if isinstance(value, dict) else {}


def _click(label: str, *, tags: str = "button") -> bool:
    script = ("(() => { const vis=e=>!!e&&e.getClientRects().length>0;"
              " const all=[...document.querySelectorAll(%s)].filter(vis).filter(e=>e.innerText.trim()===%s);"
              " if(!all.length) return 'none'; all[all.length-1].click(); return 'ok'; })()"
              % (json.dumps(tags), json.dumps(label)))
    return _js(script) == "ok"


def _pick_profile(profile: str) -> bool:
    """Step 2's profiles are `fiche` radios whose label holds the name on its own line, beside
    other text (first live run, 2026-12-05: an exact label match found nothing)."""
    script = ("(() => { const want=%s.toLowerCase();"
              " const radios=[...document.querySelectorAll('input[type=\"radio\"][name=\"fiche\"]')];"
              " const hit=radios.find(r=>{const l=r.closest('label')||document.querySelector('label[for=\"'+r.id+'\"]');"
              "   return l && l.innerText.split('\\n').map(x=>x.trim().toLowerCase()).includes(want);});"
              " if(!hit) return JSON.stringify(radios.map(r=>(r.closest('label')||{}).innerText||r.value).slice(0,30));"
              " (hit.closest('label')||hit).click(); return hit.checked ? 'ok' : 'unchecked'; })()" % json.dumps(profile))
    value = _js(script)
    if value != "ok":
        log.info("[FACESWAP] Profile %r not picked; the page lists %s", profile, str(value)[:400])
    return value == "ok"


def submit(link: str, profile: str) -> dict:
    """Start one remake of `link` with `profile`; returns {"id", "faces", "far", "seconds"}.

    Refuses before Start when the clip shows no face or more than two, or when more than
    `far_share` of it is filmed from far away (the Operator: "it cannot be from far away")."""
    require_active()
    if not safari.open_url(HOST + "/remake"):
        raise RedothatError("remake page did not open")
    _wait(lambda: _step().get("step") == "1", 25, "remake step 1")
    filled = _js("(() => { const i=document.querySelector('input[name=\"lien\"]'); if(!i) return 'none';"
                 " Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set.call(i,%s);"
                 " i.dispatchEvent(new Event('input',{bubbles:true})); i.dispatchEvent(new Event('change',{bubbles:true}));"
                 " return 'ok'; })()" % json.dumps(link))
    if filled != "ok" or not _click("Fetch"):
        raise RedothatError("video link field or Fetch button missing")
    faces = _wait(lambda: (s := _step()).get("faces") is not None and s, 90, "face count")["faces"]
    if not 1 <= faces <= 2:
        raise RedothatError(f"{faces} faces found; one or two clearly visible people needed")
    if not _click("Continue"):
        raise RedothatError("step 1 Continue missing")
    _wait(lambda: _step().get("step") == "2", 15, "profile step")
    time.sleep(1)
    # With two people found, step 2 first asks to "Turn off face finding" ("This version takes the
    # main person"); the profile list appears only after it (verified live, 2026-12-05).
    if _click("Turn off face finding"):
        time.sleep(2)
    if not _pick_profile(profile):
        raise RedothatError(f"profile {profile!r} not found")
    time.sleep(1)
    if not _click("Continue"):
        raise RedothatError("step 2 Continue missing")
    _wait(lambda: _step().get("step") == "3", 15, "start step")
    state = _wait(lambda: (s := _step()).get("start") and not s.get("checking") and s, 120, "video check")
    if state.get("far"):
        # The Operator, 2026-12-05: "click on replace them anyway".
        _click("Replace them anyway", tags="label")
        time.sleep(1)
    if not _click("Start"):
        raise RedothatError("Start button missing")
    page = _wait(lambda: (p := _step().get("path", "")).startswith("/generation?id=") and p, 30, "generation page")
    ident = page.split("id=", 1)[1].split("&", 1)[0]
    if not _ID.match(ident):
        raise RedothatError("generation id unreadable")
    log.info("[FACESWAP] Remake %s started with %s: %d face(s), %.1f s far away of %s s.",
             ident, profile, faces, state.get("far") or 0, state.get("seconds"))
    return {"id": ident, "faces": faces, "far": state.get("far") or 0, "seconds": state.get("seconds")}


def status(ident: str) -> str:
    """queued, in progress, done, failed or unknown: read on the generation's own page."""
    if not _ID.match(ident):
        return "unknown"
    require_active()
    if not safari.open_url(f"{HOST}/generation?id={ident}"):
        return "unknown"
    time.sleep(5)
    value = _js("(() => { const t=document.body.innerText; const m=t.match(/video from [^\\n]*\\n(Queued|In progress|Done|Failed)/);"
                " return JSON.stringify(m ? m[1].toLowerCase() : 'unknown'); })()")
    return value if value in ("queued", "in progress", "done", "failed") else "unknown"


def _allow_downloads() -> None:
    """Safari's one-time "Do you want to allow downloads on redothat.ai?" prompt."""
    safari._run_applescript('''tell application "System Events" to tell process "Safari"
      repeat with g in (every group of tab group 1 of splitter group 1 of window 1)
        try
          if exists button "Allow" of g then click button "Allow" of g
        end try
      end repeat
    end tell''', timeout_s=8)


def download(ident: str, folder: Path, timeout: int = 240) -> Path:
    """Save a Done remake through its own Save link; the MP4 lands in `folder`."""
    if not _ID.match(ident):
        raise RedothatError("generation id unreadable")
    name = f"redothat-{ident}.mp4"
    landed = DOWNLOADS / name
    target = Path(folder) / name
    if target.exists():
        return target
    require_active()
    if not safari.open_url(f"{HOST}/generation?id={ident}"):
        raise RedothatError("generation page did not open")
    time.sleep(5)
    if _js("(() => { const a=[...document.querySelectorAll('a[download]')].find(e=>e.innerText.trim()==='Save');"
           " if(!a) return 'none'; a.click(); return 'ok'; })()") != "ok":
        raise RedothatError("Save link missing: the remake is not done")
    deadline = time.monotonic() + timeout
    last = -1
    while time.monotonic() < deadline:
        time.sleep(3)
        _allow_downloads()
        if landed.exists() and not (DOWNLOADS / (name + ".download")).exists():
            size = landed.stat().st_size
            if size > 0 and size == last:
                Path(folder).mkdir(parents=True, exist_ok=True)
                shutil.move(str(landed), str(target))
                return target
            last = size
    raise RedothatError("download did not finish")
