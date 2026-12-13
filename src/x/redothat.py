"""The Operator's face-swap tool, redothat.ai, in the signed-in Safari session.

Operator, 2026-12-05: "we can now do faceswap i have developed a tool with a friend ... its on
safari on https://redothat.ai ... click create and follow the process", "use default algo",
"we need the face of the person to be clear and big", "it takes some time so you need to wait".

Verified live the same day: Create opens /remake. Step 1 takes a public video link (X, TikTok,
Instagram; 60 s kept) in `input[name=lien]`, "Fetch" reports "N person found"; step 2 lists the
profiles as radio labels; step 3 checks the video, may warn "1 portion filmed from far away:
12.5 s" with "Leave them as they are" / "Replace them anyway", and "Start" moves the tab to
/generation?id=<uuid>. That page shows Queued, In progress, Done or Failed; the file of a Done remake is
/api/generations/telecharger?id=<uuid>, which answers only inside the signed-in session.

Nothing here posts anything. Every page opens in redothat's own Safari tab, found by its address and closed
when the step is done, never in the front tab the bot reads and writes (2026-12-06: a Fetch held the front tab
for minutes, up to 35% of Safari's time, while the Replies waited): no step needs the Safari lock.
"""
import json
import re
import time
from pathlib import Path

from ..core.logger import log
from ..guards.active_hours import require_active
from . import safari

HOST = "https://redothat.ai"
_ID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")


class RedothatError(Exception):
    """The remake was not started, or its result is not available: nothing to post."""


class SignedOut(RedothatError):
    """redothat sent its page to its sign-in form: Safari's session ended and someone must log in again. Not a
    problem of the clip: the face-swap job waits instead of declining it."""


AUTH = "https://auth.redothat.ai"


def _signed_out() -> bool:
    """True when a redothat page landed on its sign-in form; those tabs are closed. 2026-12-12: Safari's redothat
    session ended about 07:11, every page went to auth.redothat.ai's "Se connecter" form, the steps read only
    redothat.ai and saw a page that "did not open", eight sign-in tabs piled up, and clips were declined for it."""
    raw = safari._run_js("JSON.stringify('ok')", 8, log_prefix="[FACESWAP]", target_prefix=AUTH)
    if not raw or raw == "__no_tab__":
        return False
    for _ in range(12):
        if not safari.close_background_tab(AUTH + "/"):
            break
    return True


def _js(script: str, timeout: int = 12):
    raw = safari._run_js(script, timeout, log_prefix="[FACESWAP]", target_prefix=HOST)
    if raw == "__no_tab__":
        return None
    try:
        return json.loads(raw) if raw else None
    except ValueError:
        return raw


def _ping() -> str:
    """"ok" when redothat's tab answers, "none" when no redothat tab is open, "hung" when one is open and silent."""
    raw = safari._run_js("JSON.stringify('ok')", 8, log_prefix="[FACESWAP]", target_prefix=HOST)
    return "none" if raw == "__no_tab__" else "ok" if raw == '"ok"' else "hung"


def _open(url: str) -> bool:
    """Show `url` in redothat's own tab, added at the end of the front window when none is open (it never becomes
    the current tab); True once that tab is at `url` and loaded."""
    # 2026-12-09, 13:23: a generation page stopped answering (its Safari process at 100% CPU). Every step targets the
    # first redothat tab, so each one timed out on that page, opened another tab and left the silent one open:
    # redothat work stalled. A silent redothat tab is closed before the page opens.
    for _ in range(3):
        if _ping() != "hung":
            break
        log.info("[FACESWAP] A redothat tab stopped answering; it is closed.")
        _close_tab(HOST + "/")
    if _js("JSON.stringify('ok')", 8) == "ok":
        _js(f"(() => {{ location.href = {json.dumps(url)}; return JSON.stringify('ok'); }})()", 8)
    elif not safari.open_background_tab(url):
        return False
    deadline = time.monotonic() + 25
    while time.monotonic() < deadline:
        time.sleep(1.5)
        here = _js("JSON.stringify([location.href, document.readyState])", 8)
        if isinstance(here, list) and len(here) == 2 and str(here[0]).startswith(url) and here[1] == "complete":
            return True
    _close_tab(url)      # a page that never loaded is not left open for the next step to wait on
    if _signed_out():
        raise SignedOut("redothat is signed out in Safari: someone must log in again")
    return False


def _close_tab(prefix: str) -> bool:
    """Close redothat's tab when the step is done (2026-12-05: ten redothat tabs had piled up in Safari); the
    front tab is never closed here."""
    return safari.close_background_tab(prefix)


def _wait(check, seconds: float, what: str):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        require_active()
        value = check()
        if value:
            return value
        time.sleep(1.5)
    raise RedothatError(f"{what} did not appear")


# The remake form only: the "Previously sent videos" list below it holds other clips' titles
# (2026-12-05: a title with "couldn't" in it was read as a fetch error).
_FORM = r"""const all = document.body.innerText; const cut = all.indexOf('Previously sent videos');
  const text = cut > 0 ? all.slice(0, cut) : all;"""
_STEP = r"""(() => {
  const vis = e => !!e && e.getClientRects().length > 0;
  """ + _FORM + r"""
  const step = (text.match(/Step (\d) of 3/) || [])[1] || '';
  const found = text.match(/(\d+) (?:person|people|persons) found/) || (/No (?:one|person|people) found/i.test(text) ? [0, 0] : null);
  const far = text.match(/filmed from far away:?\s*([\d.]+)\s*s/i);
  const rendered = text.match(/Rendered video: ([\d.]+) s/);
  const start = [...document.querySelectorAll('button')].filter(vis).find(b => b.innerText.trim() === 'Start');
  return JSON.stringify({host: location.hostname, path: location.pathname + location.search, step,
    faces: found ? Number(found[1]) : null, far: far ? Number(far[1]) : 0,
    seconds: rendered ? Number(rendered[1]) : null,
    checking: /Checking the video|Wait for the video to be checked/.test(text),
    start: !!start && !start.disabled, error: /couldn.t|could not|cannot|error|unavailable/i.test(
      (document.querySelector('[role="alert"]') || {}).innerText || '')});
})()"""


_REPLACE = r"""(() => {
  const vis = e => !!e && e.getClientRects().length > 0;
  const hit = [...document.querySelectorAll('label, button, [role="radio"]')].filter(vis)
    .filter(e => /replace them anyway/i.test(e.innerText || e.getAttribute('aria-label') || ''));
  if (!hit.length) return 'not offered';
  const el = hit[hit.length - 1];
  const input = el.tagName === 'LABEL' ? (el.control || el.querySelector('input')) : null;
  el.click();
  if (input && !input.checked) input.click();
  return input ? (input.checked ? 'picked' : 'not picked') : (el.getAttribute('aria-checked') === 'false' ? 'not picked' : 'picked');
})()"""


_PROBLEM = r"""(() => { """ + _FORM + r""" return JSON.stringify(text.split('\n').map(l => l.trim())
  .filter(l => /too large|too long|too big|couldn.t|could not|cannot|unavailable|private|not supported|failed to|no video|link to a list|single video|invalid|unsupported|not a video|too short/i.test(l))
  .slice(0, 5)); })()"""


def _problems() -> list:
    value = _js(_PROBLEM)
    return value if isinstance(value, list) else []


# Step 3's own verdict while its Start stays disabled: the alerts, the "Heads-up" block and any line about the start
# of the video, its faces or an error (2026-12-09: redothat's start check, plusieurs_visages_au_debut and
# visage_absent_au_debut, cannot be forced from the page).
_STEP3_SAID = r"""(() => { """ + _FORM + r"""
  const vis = e => !!e && e.getClientRects().length > 0;
  const i = text.indexOf('Step 3 of 3');
  const body = i >= 0 ? text.slice(i) : text;
  const alerts = [...document.querySelectorAll('[role="alert"], [role="status"]')].filter(vis)
    .map(e => (e.innerText || '').trim()).filter(Boolean);
  const lines = body.split('\n').map(l => l.trim()).filter(l => l.length > 3 && l.length < 240 &&
    /heads-up|impossible|cannot|can.t|could not|couldn.t|several|more than one|no face|no one|not found|start of the video|at the start|too |error|failed|unavailable|refus/i.test(l));
  return JSON.stringify([...new Set([...alerts, ...lines])].map(l => l.replace(/\s+/g, ' ').slice(0, 160)).slice(0, 4)); })()"""


# Step 3's own text, when its check neither finishes nor says why (2026-12-09, 17:16: the first link carrying a "#t="
# start ended "video check did not appear" with nothing to tell a "#t=" problem from chance).
_STEP3_TEXT = r"""(() => { """ + _FORM + r"""
  const i = text.indexOf('Step 3 of 3');
  return JSON.stringify((i >= 0 ? text.slice(i) : text.slice(-700)).replace(/\s+/g, ' ').trim().slice(0, 500)); })()"""


# The default recipe's newest Viggle version, picked the way the page picks one (read in redothat's code,
# public/ecran-remake.js: one change listener on #feuille-recette records the choice and re-runs the start check;
# the versions come default recipe first, Auto last as #choix-auto).
_MANUAL_VIGGLE = r"""(() => {
  const r = document.querySelector('#feuille-recette .ligne-version[data-famille="viggle"]:not(#choix-auto) input[name="versionDeRecette"]');
  if (!r || r.value === 'auto') return JSON.stringify({});
  r.checked = true;
  r.dispatchEvent(new Event('change', {bubbles: true}));
  const name = r.closest('label') && r.closest('label').querySelector('.ligne-version-nom');
  return JSON.stringify({value: r.value, name: name ? name.innerText.trim() : ''}); })()"""
# 2026-12-09, 16:26: "Auto cannot confirm a single target in the video." (`auto_cible` in redothat's recette-auto.mjs:
# a frame without the face, a second face anywhere, or a cut it cannot follow) belongs to the same family.
# 2026-12-10, 00:46: "Auto analysis is temporarily unavailable. Try again or switch to manual selection." declined a
# clip for good; the manual choice the page offers is the default Viggle version.
_VIGGLE_TAKES = ("no auto version", "nothing to render", "cannot replace a face in isolation",
                 "cannot confirm a single target", "ne peut pas confirmer une cible unique",
                 "auto analysis is temporarily unavailable", "switch to manual selection")
_RECIPE_SHOWN = "JSON.stringify(((document.querySelector('#recette-choisie') || {}).innerText || '').trim())"
# 2026-12-10, 19:22: Benoit, after the day's Viggle remakes came back unrecognizable, "we use to have something working
# really well in past": Le Tres Poli Bot's method (MiniMax H3 Ref2VA at 736, measured likeness 0.59 against 0.39 at 480),
# which redothat seeds as the "Ref2VA" recipe (read in redothat's code by the redothat session). A named version is
# picked on step 3 the way the page picks one: its radio in #feuille-recette, checked, then a change event.
_PICK_VERSION = r"""(() => {
  const want = %s.toLowerCase();
  const rows = [...document.querySelectorAll('#feuille-recette .ligne-version:not(#choix-auto)')];
  const names = rows.map(l => (l.dataset.famille || '') + ':' + ((l.querySelector('.ligne-version-nom') || {}).innerText || '').trim());
  // A row reads "{recipe} · v{n}" (redothat's ecran-remake.js); the recipe's own name is matched whole, so "Ref2VA"
  // never takes a "Ref2VA 1344 · v1" row (2026-12-10: step 3 lists six Ref2VA recipes). The newest version comes first.
  const row = rows.find(l => ((l.querySelector('.ligne-version-nom') || {}).innerText || '').trim().toLowerCase()
    .replace(/\s*·\s*v\d+$/, '') === want);
  const r = row && row.querySelector('input[name="versionDeRecette"]');
  if (!r) return JSON.stringify({names});
  r.checked = true;
  r.dispatchEvent(new Event('change', {bubbles: true}));
  return JSON.stringify({value: r.value, name: (row.querySelector('.ligne-version-nom') || {}).innerText.trim(), names}); })()"""


# What the page says when Start leads nowhere: its alerts and toasts, and any line about a limit or an error.
_AFTER_START = r"""(() => { """ + _FORM + r"""
  const vis = e => !!e && e.getClientRects().length > 0;
  const alerts = [...document.querySelectorAll('[role="alert"], [role="status"], [data-sonner-toast], [class*="toast"]')]
    .filter(vis).map(e => (e.innerText || '').trim()).filter(Boolean);
  const lines = text.split('\n').map(l => l.trim()).filter(l => l.length < 200 &&
    /limit|credit|quota|too many|already|try again|please wait|error|failed|couldn.t|could not|cannot|unavailable|not allowed|sign in|log in/i.test(l));
  const step = (text.match(/Step (\d) of 3/) || [])[1] || '';
  return JSON.stringify({path: location.pathname + location.search, step,
    said: [...new Set([...alerts, ...lines])].map(l => l.replace(/\s+/g, ' ').slice(0, 120)).slice(0, 4)}); })()"""


# After Start, redothat may ask to confirm the start (read live, 2026-12-06, 15:50): step 3 shows "Heads-up about
# the start of the video" ("Mouth movement could not be checked at the start of the video: it may stay frozen", or
# "the face is smaller than later on"), and Start then opens a dialog "Start anyway?" at
# /remake?feuille=confirmer-debut#lancer whose buttons are ×, "Start anyway" and "Change video"; the remake starts
# only on "Start anyway". Fourteen starts since the evening before were lost on it: the bot first clicked nothing,
# then the page's own Start again (it found the warning in the step-3 panel, not the dialog). The Operator,
# 2026-12-06: "always do replace them anyway". Only an "anyway" button is ever clicked here.
_CONFIRM_SHEET = r"""(() => {
  const vis = e => !!e && e.getClientRects().length > 0;
  const text = document.body.innerText;
  const open = /feuille=confirmer/.test(location.search) || /Start anyway\?|Heads-up about the start/i.test(text);
  if (!open) return JSON.stringify({open: false});
  const CLICK = 'button, a[href], [role="button"], input[type="submit"], input[type="button"]';
  const name = b => (b.innerText || b.value || b.getAttribute('aria-label') || '').trim().replace(/\s+/g, ' ').slice(0, 60);
  const no = /cancel|back|change|close|edit|not now|no thanks|annuler|retour|recipe|buy|purchase|top up|upgrade|pricing|delete|remove|sign out|log out/i;
  const all = [...document.querySelectorAll(CLICK)].filter(vis);
  const anyway = all.filter(b => /anyway/i.test(name(b)) && !no.test(name(b)));
  const pick = anyway.length ? anyway[anyway.length - 1] : null;
  const dialog = [...document.querySelectorAll('dialog, [role="dialog"], [role="alertdialog"], [aria-modal="true"]')].filter(vis).pop();
  const said = ((dialog && dialog.innerText) || (text.match(/Heads-up about the start[^\n]*\n[^\n]*/) || [''])[0])
    .replace(/\s+/g, ' ').trim().slice(0, 200);
  const page = all.map(b => b.tagName.toLowerCase() + ':' + name(b))
    .filter(x => !/:(⋯|Load more|\d+(\.\d+)? s )/.test(x)).slice(0, 30);
  if (pick) pick.click();
  return JSON.stringify({open: true, clicked: pick ? name(pick) : '', buttons: anyway.map(name), said, page});
})()"""


def _generation_page(seconds: float = 60) -> str:
    """The generation page's path after Start, through redothat's "Start anyway?" dialog when it opens one."""
    deadline = time.monotonic() + seconds
    confirmed, sheet = False, None
    while time.monotonic() < deadline:
        require_active()
        path = _step().get("path", "")
        if path.startswith("/generation?id="):
            return path
        if not confirmed:
            seen = _js(_CONFIRM_SHEET)
            if isinstance(seen, dict) and seen.get("open"):
                sheet = seen
                if seen.get("clicked"):
                    log.info("[FACESWAP] redothat asked to confirm the start (%s): clicked %r.",
                             str(seen.get("said") or "")[:160], seen["clicked"])
                    confirmed = True                      # never clicked twice
                    deadline = time.monotonic() + seconds
        time.sleep(1.5)
    if sheet and not confirmed:
        shown = ", ".join(sheet.get("page") or []) or "nothing"
        raise RedothatError(f'start sheet not confirmed: no "anyway" button; the page shows {shown[:700]}')
    said = _after_start()
    raise RedothatError("generation page did not appear" + (f"; {said}" if said else ""))


def _after_start() -> str:
    """Why Start led to no generation page, in the page's own words (2026-12-06: thirteen starts since the
    evening before ended "generation page did not appear" with nothing logged about why, and the home page
    showed no remake from them)."""
    value = _js(_AFTER_START)
    if not isinstance(value, dict):
        return ""
    said = " | ".join(value.get("said") or []) or "nothing"
    return f"still on {value.get('path') or '?'} (step {value.get('step') or '?'}), the page says: {said}"


def _started(seconds: float = 12) -> bool:
    """The fetch is under way (or already answered) after a Fetch click."""
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        text = _js("(() => { " + _FORM + " return JSON.stringify(text); })()") or ""
        if re.search(r"Fetching the video|Downloading|people found|person found|No (?:one|person|people) found", str(text)) \
                or [line for line in _problems()]:
            return True
        time.sleep(1.5)
    return False


def _step() -> dict:
    value = _js(_STEP)
    return value if isinstance(value, dict) else {}


def _click(label: str, *, tags: str = "button") -> bool:
    script = ("(() => { const vis=e=>!!e&&e.getClientRects().length>0;"
              " const all=[...document.querySelectorAll(%s)].filter(vis).filter(e=>e.innerText.trim()===%s);"
              " if(!all.length) return 'none'; all[all.length-1].click(); return 'ok'; })()"
              % (json.dumps(tags), json.dumps(label)))
    return _js(script) == "ok"


# 2026-12-13, 13:26: step 2 became "Who plays? Tap profiles in order: profile 1 replaces the person seen most in the
# video, profile 2 the next one": each profile is a checkbox (`input[name="fiche"]`, its value the profile's id) in a
# `label.carte-fiche-flux`, the name in `.carte-fiche-flux-nom` (a `small` inside it carries the order), and redothat's
# own profiles carry a badge ("Character", "Example"). The radio the bot looked for was gone: every start ended
# "profile ... not found" ("the page lists []"). The same afternoon a "Character" named Donald Trump and one named
# Jensen Huang joined the grid beside the Account's own profiles of those names.
_PROFILES = r"""(() => JSON.stringify([...document.querySelectorAll('input[name="fiche"]')].map(i => {
  const l = i.closest('label') || document.querySelector('label[for="' + i.id + '"]');
  const span = l && l.querySelector('.carte-fiche-flux-nom');
  let name = '';
  if (span) { const c = span.cloneNode(true); c.querySelectorAll('small').forEach(x => x.remove()); name = c.textContent; }
  const badge = l && l.querySelector('.carte-fiche-flux-badge');
  return {id: i.value, name: (name || '').trim(), badge: badge ? badge.textContent.trim() : '', checked: i.checked,
          lines: l ? l.innerText.split('\n').map(x => x.trim()).filter(Boolean) : []};
})))()"""
_ONLY = r"""(() => {
  const all = [...document.querySelectorAll('input[name="fiche"]')];
  const want = all.find(i => i.value === %s);
  if (!want) return JSON.stringify('missing');
  for (const i of all) if (i !== want && i.checked) (i.closest('label') || i).click();
  if (!want.checked) (want.closest('label') || want).click();
  return JSON.stringify(want.checked && all.every(i => i === want || !i.checked) ? 'ok' : 'unchecked');
})()"""
# The grid shows 24 profiles a page, alphabetically (35 that afternoon: "Trump" and "Sam Altman" past the first page),
# with the shared list's "Load more" under it (`button[data-liste-plus]`, public/liste.js).
_MORE = r"""(() => {
  const b = [...document.querySelectorAll('button[data-liste-plus]')].find(x => x.getClientRects().length && !x.hidden && !x.disabled);
  if (!b) return JSON.stringify('none');
  b.click();
  return JSON.stringify('more');
})()"""
_UUID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.I)


def _choose_profile(tiles: list, profile: str):
    """The tile to tick for `profile` (a profile's id, or its name) and why none, from step 2's tiles. Several tiles
    of that name: the Account's own one (no "Character" or "Example" badge), else none (never a guess)."""
    want = str(profile).strip().lower()
    if _UUID.match(want):
        hit = [t for t in tiles if str(t.get("id", "")).lower() == want]
    else:
        hit = [t for t in tiles if (t.get("name") or "").lower() == want
               or (not t.get("name") and want in [x.lower() for x in t.get("lines") or []])]
    if len(hit) > 1:
        own = [t for t in hit if not t.get("badge")]
        if len(own) != 1:
            return None, f"{len(hit)} profiles named {profile!r} ({', '.join(t.get('id', '')[:8] for t in hit)})"
        hit = own
    return (hit[0], "") if hit else (None, "no profile of that name")


def _pick_profile(profile: str) -> bool:
    """Tick `profile` (a name or an id) alone on step 2, once its tiles are drawn (they load from /api/fiches)."""
    tiles = []
    for _ in range(10):
        tiles = _js(_PROFILES)
        if isinstance(tiles, list) and tiles:
            break
        time.sleep(1)
    tiles = tiles if isinstance(tiles, list) else []
    # Every page before choosing: two profiles of one name may sit on either side of a page break.
    for _ in range(8):
        if not tiles or _js(_MORE) != "more":
            break
        before = len(tiles)
        for _ in range(10):
            time.sleep(1)
            now = _js(_PROFILES)
            if isinstance(now, list) and len(now) > before:
                tiles = now
                break
        else:
            break
    tile, why = _choose_profile(tiles, profile)
    if not tile:
        log.info("[FACESWAP] Profile %r not picked (%s); the page lists %s", profile, why,
                 [f"{t.get('name')}{' (' + t['badge'] + ')' if t.get('badge') else ''}" for t in tiles][:40])
        return False
    value = _js(_ONLY % json.dumps(tile["id"]))
    if value != "ok":
        log.info("[FACESWAP] Profile %r (%s) not ticked: %s", profile, tile["id"][:8], value)
    return value == "ok"


# 2026-12-09: redothat keeps what the source site gives its server; for music reels Instagram gave the video stream
# alone, and a Viggle remake of a source without sound is silent by design (read in redothat's code by the redothat
# session). The fetched source's measures say it: /api/videos-sources/mesures?id=<source> -> video.source.son. The
# source is the one id the form links to above "Previously sent videos"; none or several, nothing is decided.
_SOUND_START = r"""(() => { window.__rdtSon = null;
  const heading = [...document.querySelectorAll('h1,h2,h3,h4,p,div,span')].find(e => e.childElementCount === 0
    && e.textContent.trim() === 'Previously sent videos');
  const ids = new Set();
  for (const el of document.querySelectorAll('[src*="videos-sources/"],[href*="videos-sources/"],[poster*="videos-sources/"]')) {
    if (heading && !(heading.compareDocumentPosition(el) & Node.DOCUMENT_POSITION_PRECEDING)) continue;
    const m = (el.getAttribute('src') || el.getAttribute('href') || el.getAttribute('poster') || '')
      .match(/videos-sources\/[a-z-]+\?id=([0-9a-f-]{36})/);
    if (m) ids.add(m[1]);
  }
  if (ids.size !== 1) return JSON.stringify('sources ' + ids.size);
  const id = [...ids][0];
  fetch('/api/videos-sources/mesures?id=' + id, {cache: 'no-store', credentials: 'same-origin'})
    .then(r => r.ok ? r.json() : {error: 'status ' + r.status})
    .then(j => { window.__rdtSon = (j && j.error) ? j : {source: id, son: (((j || {}).video || {}).source || {}).son}; },
          e => { window.__rdtSon = {error: String(e).slice(0, 80)}; });
  return JSON.stringify('started'); })()"""


def _silent_source() -> bool:
    """True only when redothat's own measures of the fetched source say it has no sound; anything unread is False."""
    started = _js(_SOUND_START)
    if started != "started":
        if started not in (None, "ok"):
            log.info("[FACESWAP] Source sound not checked (%s).", started)
        return False
    deadline = time.monotonic() + 15
    while time.monotonic() < deadline:
        time.sleep(1)
        got = _js("JSON.stringify(window.__rdtSon)")
        if isinstance(got, dict):
            if got.get("error"):
                log.info("[FACESWAP] Source sound not read (%s).", got["error"])
                return False
            return got.get("son") is False
    return False


# 2026-12-10, 20:00: Le Tres Poli Bot's rules 2 and 3 (exact lyrics, a word-for-word outfit) go in the launch
# description: step 3's `textarea#description` (1000 code points, sent with the Start request; read in redothat's
# code by the redothat session). On a Ref2VA recipe it fills the prompt's "Scene description:" line; on Viggle it
# names the person to replace instead, so it is sent only with a named recipe.
DESCRIPTION_MAX = 1000
_DESCRIBE = r"""(() => {
  const d = document.querySelector('textarea#description');
  if (!d) return JSON.stringify('missing');
  Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value').set.call(d, %s);
  d.dispatchEvent(new Event('input', {bubbles: true}));
  return JSON.stringify(d.value === %s ? 'ok' : 'lost'); })()"""


# 2026-12-13: every launch on a version takes its default seed ("Seed 2" on the generation page), so a second take of
# Kaia's Trump on the same settings (e9a5c87d) came back nearly the same as the first (8e683575, average PSNR 30.6 dB,
# the same red ties on the same seconds): no redo. Step 3's advanced settings hold the seed, `input#graine`, a whole
# number from 0 to 2**31 - 1 that Start sends as typed (read in redothat's admin-flux-remake.html and
# regles-remake.js).
SEED_MAX = 2 ** 31 - 1
_SEED = r"""(() => {
  const g = document.querySelector('input#graine');
  if (!g) return JSON.stringify('missing');
  Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(g, %s);
  g.dispatchEvent(new Event('input', {bubbles: true}));
  g.dispatchEvent(new Event('change', {bubbles: true}));
  return JSON.stringify(g.value === %s ? 'ok' : 'lost'); })()"""


def _description(text: str) -> str:
    """One line, no control characters, at most DESCRIPTION_MAX code points."""
    return " ".join(str(text or "").split())[:DESCRIPTION_MAX]


def submit(link: str, profile: str, max_seconds: float = 0, recipe: str = "", description: str = "",
           seed: int | None = None) -> dict:
    """Start one remake of `link` with `profile`; returns {"id", "faces", "far", "seconds"}. `recipe` names the
    recipe to start on (its whole name on step 3, e.g. "Ref2VA 1344"), newest version first; none: Auto, then
    Viggle on its refusal. `description` (with a named recipe only) goes in step 3's launch description. `seed`, when
    given, replaces the version's default seed on step 3; a seed step 3 does not take starts nothing.

    Refuses before Start when the clip shows no face or more than two, or when more than
    `far_share` of it is filmed from far away (the Operator: "it cannot be from far away")."""
    if seed is not None and not (isinstance(seed, int) and 0 <= seed <= SEED_MAX):
        raise ValueError(f"seed must be a whole number from 0 to {SEED_MAX}, not {seed!r}")
    require_active()
    if not _open(HOST + "/remake"):
        raise RedothatError("remake page did not open")
    try:
        _wait(lambda: _step().get("step") == "1", 25, "remake step 1")
        if _step().get("faces") is not None:
            # 2026-12-05: the form can reopen on the last clip ("0 people found"), which would be read
            # as this clip's face count; "Change" clears it.
            _click("Change")
            _wait(lambda: _step().get("faces") is None and _js("JSON.stringify(!!document.querySelector('input[name=\"lien\"]'))"),
                  15, "an empty remake form")
        _FILL = ("(() => { const i=document.querySelector('input[name=\"lien\"]'); if(!i) return 'none';"
                 " Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set.call(i,%s);"
                 " i.dispatchEvent(new Event('input',{bubbles:true})); i.dispatchEvent(new Event('change',{bubbles:true}));"
                 " return i.value === %s ? 'ok' : 'lost'; })()" % (json.dumps(link), json.dumps(link)))
        before = set(_problems())
        # 2026-12-05: a link typed before the page finished loading was wiped and Fetch never started
        # (the form still read empty three minutes later); fill again until Fetch is under way.
        for attempt in range(3):
            time.sleep(2)
            if _js(_FILL) != "ok" or not _click("Fetch"):
                continue
            if _started():
                break
        else:
            raise RedothatError("Fetch did not start")

        def fetched():
            # 2026-12-05: "Video too large: 200 MB at most" showed under the link while the driver
            # waited 90 s for a face count; any new problem line ends the wait with its own words.
            new = [line for line in _problems() if line not in before]
            if new:
                raise RedothatError(new[0][:120])
            state = _step()
            return state.get("faces") is not None and state
        try:
            # A long clip can take minutes to fetch ("You can reload the page: fetching carries on").
            faces = _wait(fetched, 180, "face count")["faces"]
        except RedothatError as exc:
            if str(exc) != "face count did not appear":
                raise
            form = _js("(() => { " + _FORM + " const i = text.indexOf('Step 1 of 3');"
                       " return JSON.stringify(text.slice(i).replace(/\\n+/g, ' | ').slice(0, 400)); })()")
            log.info("[FACESWAP] No face count after Fetch; the form shows: %s", str(form)[:400])
            raise RedothatError("face count did not appear" + (" (still fetching)" if "Fetching" in str(form) else "")) from None
        # The Operator, 2026-12-09: "i want to be able ot do all face swap < 30s, from close up far away etc, with
        # small faces, with lots of characters" (until then one close face only, 2026-12-07): any clip with a person.
        if not faces:
            raise RedothatError("no face found")
        # 2026-12-09: a source without sound renders a silent remake 20 to 60 minutes later, which is never posted.
        if _silent_source():
            raise RedothatError("redothat got no sound for this clip")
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
        state, manual = None, False
        if recipe:
            pick = _PICK_VERSION % json.dumps(recipe)
            try:
                picked = _wait(lambda: (r := _js(pick)) and isinstance(r, dict) and r.get("value") and r, 20,
                               f"the {recipe} recipe on step 3")
            except RedothatError:
                shown = _js(pick)
                names = shown.get("names") if isinstance(shown, dict) else None
                raise RedothatError(f"no {recipe} recipe on step 3 (it shows: {', '.join(names or [])[:200]})") from None
            _wait(lambda: str(_js(_RECIPE_SHOWN) or "").strip().lower().startswith(recipe.lower()), 20, f"the {recipe} recipe")
            log.info("[FACESWAP] Recipe picked on step 3: %s.", picked.get("name"))
            manual = True
            text = _description(description)
            if text:
                said = _js(_DESCRIBE % (json.dumps(text), json.dumps(text)))
                if said != "ok":
                    raise RedothatError(f"launch description not taken ({said})")
                log.info("[FACESWAP] Launch description: %s", text[:300])
            time.sleep(2)
        while state is None:
            try:
                state = _wait(lambda: (s := _step()).get("start") and not s.get("checking") and s, 120, "video check")
            except RedothatError as exc:
                # 2026-12-09, 12:12: an Instagram goal celebration with several players ended "video check did not
                # appear": when redothat's start check finds the clip impossible (several faces or no face at its
                # start), Start stays disabled and step 3 says why. That verdict is the reason, not a timeout.
                said = _js(_STEP3_SAID)
                if not (isinstance(said, list) and said):
                    shown = _js(_STEP3_TEXT)
                    log.info("[FACESWAP] Step 3 never finished its check (%s); the page shows: %s", _step(), shown)
                    raise RedothatError(f"{exc}; step 3 shows: {str(shown or '')[:200]}") from None
                log.info("[FACESWAP] Step 3 kept Start disabled: %s", " | ".join(said))
                # 2026-12-09, 12:28: redothat's Auto recipe refuses any clip whose start asks for a confirmation
                # ("No Auto version is compatible with this video and these settings": a small face at the
                # start, a mouth moving or unreadable there), by design. The default Viggle version takes it with
                # the "Start anyway" the bot pressed before Auto (2026-12-06). Several faces or no face at the
                # start offer no "anyway" and stay declined.
                # 2026-12-09, 12:53: Auto keeps a shot unchanged unless a single face is in every frame of it ("All
                # shots will stay unchanged. There is nothing to render.", "this recipe cannot replace a face in
                # isolation here"), while the Operator asked for sports and dances "with lots of characters". The
                # Viggle version checks only the start and swaps the person it tracks from there.
                if not manual and any(cue in line.lower() for line in said for cue in _VIGGLE_TAKES):
                    picked = _js(_MANUAL_VIGGLE)
                    if isinstance(picked, dict) and picked.get("value"):
                        manual = True
                        _wait(lambda: str(_js(_RECIPE_SHOWN) or "Auto").strip().lower() not in ("", "auto"), 20,
                              "the Viggle recipe")
                        log.info("[FACESWAP] Auto refused the start; switched to %s.", _js(_RECIPE_SHOWN))
                        time.sleep(2)
                        continue
                raise RedothatError("redothat refused the start: " + "; ".join(said)[:300]) from None
        if max_seconds and state.get("seconds") and state["seconds"] > max_seconds:
            # The Operator, 2026-12-05: "only pick videos up to 30seconds max".
            raise RedothatError(f"clip is {state['seconds']:.0f} s, longer than {max_seconds:.0f} s")
        # The Operator, 2026-12-05: "click on replace them anyway"; 2026-12-06: "always do replace them anyway".
        # The option is picked whenever the page offers it, whatever the far-away reading says (every start of
        # December 6 read "0.0 s far away"), and the exact-text click it used could miss a label that carries
        # a second line.
        state["replaced"] = _js(_REPLACE)
        if seed is not None:
            said = _js(_SEED % (json.dumps(str(seed)), json.dumps(str(seed))))
            if said != "ok":
                raise RedothatError(f"seed not taken ({said})")
            log.info("[FACESWAP] Seed %s set on step 3.", seed)
        time.sleep(1)
        if not _click("Start"):
            raise RedothatError("Start button missing")
        # 60 s: the tab works in the background now (2026-12-06), and Safari slows a background page.
        page = _generation_page(60)
        ident = page.split("id=", 1)[1].split("&", 1)[0]
        if not _ID.match(ident):
            raise RedothatError("generation id unreadable")
        log.info("[FACESWAP] Remake %s started with %s: %d face(s), %.1f s far away of %s s; Replace them anyway: %s.",
                 ident, profile, faces, state.get("far") or 0, state.get("seconds"), state.get("replaced"))
        return {"id": ident, "faces": faces, "far": state.get("far") or 0, "seconds": state.get("seconds")}
    finally:
        _close_tab(HOST + "/")


# redothat's own words for a failed render, by generation id (2026-12-06: three in a row failed with "The painted
# face exceeds 110% of the source face width.", which the bot logged as a bare "failed").
_reasons: dict = {}


def status(ident: str) -> str:
    """queued, in progress, done, failed or unknown: read on the generation's own page. A failed render's reason
    (the line after "Failure" on that page) is kept for `failure_reason`."""
    if not _ID.match(ident):
        return "unknown"
    require_active()
    try:
        if not _open(f"{HOST}/generation?id={ident}"):
            return "unknown"
        time.sleep(5)
        value = _js("(() => { const t=document.body.innerText; const m=t.match(/video from [^\\n]*\\n(Queued|In progress|Done|Failed)/);"
                    " const f=t.match(/\\nFailure\\n([^\\n]+)/);"
                    " return JSON.stringify([m ? m[1].toLowerCase() : 'unknown', f ? f[1].trim().slice(0, 200) : '',"
                    " !!document.getElementById('visa-plans')]); })()")
        state, why, review = value if isinstance(value, list) and len(value) == 3 else ("unknown", "", False)
        if state == "failed" and why:
            _reasons[ident] = str(why)
        if state == "in progress" and review:
            got = accept_frames(ident)
            if got.get("accepted"):
                log.info("[FACESWAP] Remake %s: accepted its %d painted frame(s); it goes on to the animation.",
                         ident, got["accepted"])
        return state if state in ("queued", "in progress", "done", "failed") else "unknown"
    finally:
        _close_tab(f"{HOST}/generation?id={ident}")


# redothat's default recipe, Auto, paints one frame per shot and then waits, with no time limit, until the remake's
# owner accepts each painted frame (its "Review before animating" section, `#visa-plans`): the Operator, 2026-12-09,
# on a Trump remake cancelled before it started, "you need to tell bot he needs to accept the frames first". Read
# in redothat's code (serveur/orchestration/visas-plans-auto.mjs, public/admin-visa-plans.js): GET
# /api/admin/remake/cles?generation=<id> lists the frames waiting, POST /api/admin/remake/cles {generation, travail,
# empreinte, accepter: true} with the page's X-CSRF-Token accepts one; the last one sends the remake to the render
# queue. Our own review judges the finished remake before it is posted.
_ACCEPT_START = r"""(() => { window.__rdtVisa = null;
  const id = new URLSearchParams(location.search).get('id'); const token = document.body.dataset.jetonCsrf || '';
  (async () => {
    const r = await fetch('/api/admin/remake/cles?' + new URLSearchParams({generation: id}), {cache: 'no-store', credentials: 'same-origin'});
    if (!r.ok) return {error: 'list ' + r.status};
    const keys = ((await r.json()) || {}).cles || [];
    let accepted = 0, errors = [];
    for (const k of keys) {
      const p = await fetch('/api/admin/remake/cles', {method: 'POST', credentials: 'same-origin',
        headers: {'Content-Type': 'application/json', 'Accept': 'application/json', 'X-CSRF-Token': token},
        body: JSON.stringify({generation: id, travail: k.travail, empreinte: k.empreinte, accepter: true})});
      if (p.ok) accepted++; else errors.push(p.status);
    }
    return {waiting: keys.length, accepted, errors};
  })().then(v => { window.__rdtVisa = v; }, e => { window.__rdtVisa = {error: String(e).slice(0, 120)}; });
  return JSON.stringify('started'); })()"""


def accept_frames(ident: str) -> dict:
    """Accept every painted frame the remake waits on, on its page in redothat's own tab: {"waiting", "accepted"}
    ({} when none could be read)."""
    if not _ID.match(ident) or _js(_ACCEPT_START, 10) != "started":
        return {}
    deadline = time.monotonic() + 40
    while time.monotonic() < deadline:
        time.sleep(1)
        got = _js("JSON.stringify(window.__rdtVisa)", 8)
        if isinstance(got, dict):
            if got.get("error"):
                log.info("[FACESWAP] Remake %s: its painted frames could not be accepted (%s).", ident, got["error"])
                return {}
            return got
    return {}


def failure_reason(ident: str) -> str:
    """redothat's own words for a failed render, as its page showed them at the last status read; "" when none."""
    return _reasons.get(ident, "")


_RATE_FILL = r"""(() => {
  const note = document.querySelector('select[name="note"]');
  const box = document.querySelector('textarea[name="commentaire"]');
  const save = [...document.querySelectorAll('button')].find(b => b.getClientRects().length
    && (b.innerText || '').trim() === 'Save my rating');
  if (!note || !box || !save) return JSON.stringify('form missing');
  const set = (el, proto, value) => { Object.getOwnPropertyDescriptor(proto, 'value').set.call(el, value);
    el.dispatchEvent(new Event('input', {bubbles: true})); el.dispatchEvent(new Event('change', {bubbles: true})); };
  set(note, HTMLSelectElement.prototype, __NOTE__);
  set(box, HTMLTextAreaElement.prototype, __TEXT__);
  return JSON.stringify(note.value === __NOTE__ && box.value === __TEXT__ ? 'filled' : 'not filled');
})()"""

_RATINGS = r"""(() => { const t = document.body.innerText; const i = t.indexOf('Ratings');
  return JSON.stringify(i < 0 ? '' : t.slice(i, i + 600)); })()"""


def rate(ident: str, rating: int, comment: str) -> bool:
    """Our rating from 0 to 10 and our comment on the remake's own page (Operator, 2026-12-06: "when you
    get the redothat, please fill on the redothat.ai website the grade / note and put comments on why it
    was good or bad and what should have been changed"). True once the page shows the saved rating."""
    if not _ID.match(ident) or type(rating) is not int or not 0 <= rating <= 10:
        return False
    require_active()
    if not _open(f"{HOST}/generation?id={ident}"):
        return False
    try:
        _wait(lambda: _js("JSON.stringify(!!document.querySelector('select[name=\"note\"]'))") is True, 25, "the rating form")
        comment = " ".join(str(comment).split())[:900]
        filled = _js(_RATE_FILL.replace("__NOTE__", json.dumps(str(rating))).replace("__TEXT__", json.dumps(comment)))
        if filled != "filled":
            log.info("[FACESWAP] Rating form of %s: %s.", ident, filled)
            return False
        time.sleep(0.8)
        if not _click("Save my rating"):
            return False
        words = comment.split()[:4]
        saved = None
        for _ in range(8):
            time.sleep(1.5)
            saved = _js(_RATINGS)
            if isinstance(saved, str) and "No ratings yet" not in saved and all(w in saved for w in words):
                return True
        log.info("[FACESWAP] Rating of %s not shown after Save: %r", ident, str(saved)[:200])
        return False
    finally:
        _close_tab(f"{HOST}/generation?id={ident}")


_FETCH = """(() => { window.__rdb=null; window.__rde=null;
 fetch('/api/generations/telecharger?id=' + %s, {credentials: 'include'})
  .then(r => { if (!r.ok) throw new Error('http ' + r.status); return r.arrayBuffer(); })
  .then(b => { const u = new Uint8Array(b); let s = '';
    for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(null, u.subarray(i, i + 32768));
    window.__rdb = btoa(s); })
  .catch(e => { window.__rde = String(e); }); return 'ok'; })()"""
_CHUNK = 1_000_000


def download(ident: str, folder: Path, timeout: int = 180) -> Path:
    """Fetch a Done remake inside its own signed-in page and write it to `folder`.

    2026-12-05: the page's Save link now opens the macOS share sheet instead of downloading, and
    the file endpoint answers 401 without the session, so the page fetches it and hands it back
    in base64 slices."""
    import base64
    if not _ID.match(ident):
        raise RedothatError("generation id unreadable")
    target = Path(folder) / f"redothat-{ident}.mp4"
    if target.exists() and target.stat().st_size > 0:
        return target
    require_active()
    if not _open(f"{HOST}/generation?id={ident}"):
        raise RedothatError("generation page did not open")
    try:
        time.sleep(4)
        if _js(_FETCH % json.dumps(ident)) != "ok":
            raise RedothatError("page fetch did not start")
        deadline, size = time.monotonic() + timeout, 0
        while time.monotonic() < deadline:
            state = _js("JSON.stringify([window.__rdb ? window.__rdb.length : 0, window.__rde || ''])")
            if isinstance(state, list) and len(state) == 2:
                size, error = state
                if error:
                    raise RedothatError(f"remake fetch failed ({str(error)[:80]})")
                if size:
                    break
            time.sleep(1.5)
        else:
            raise RedothatError("remake fetch did not finish")
        parts = []
        for offset in range(0, size, _CHUNK):
            part = _js(f"JSON.stringify(window.__rdb.slice({offset}, {offset + _CHUNK}))", 30)
            if not isinstance(part, str):
                raise RedothatError("remake slice unreadable")
            parts.append(part)
        _js("(() => { window.__rdb = null; return 'ok'; })()")
        data = base64.b64decode("".join(parts))
        if len(data) < 10_000 or data[4:8] != b"ftyp":
            raise RedothatError("downloaded remake is not an MP4")
        Path(folder).mkdir(parents=True, exist_ok=True)
        partial = target.with_suffix(".part")
        partial.write_bytes(data)
        partial.replace(target)
        return target
    finally:
        _close_tab(f"{HOST}/generation?id={ident}")
