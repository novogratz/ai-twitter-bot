"""Safari hygiene — proactive + reactive restart to keep x.com loading.

After a few hours of automation, Safari itself wedges: x.com pages stop
loading, and other tabs (Telegram Web, etc.) also freeze. So it's not an
x.com session-state issue — it's a Safari memory / process-state issue
that takes everything down with it.

Manual fix that works: "Clear History + relogin." The actual mechanism
that fixes it is the implicit Safari restart, not the cookie wipe.

So this module just quits + relaunches Safari, which:
  - Drops every wedged tab (Safari reopens to start page, not last tabs)
  - Releases accumulated memory / network / WebKit process state
  - PRESERVES cookies (file-based in ~/Library/Cookies) so login survives
  - PRESERVES localStorage / IndexedDB (file-based)

Two trigger paths:
  1. Preventive — main.py schedules safe_run_session_refresh() every ~2h
     so we restart BEFORE Safari wedges.
  2. Reactive — health.py calls into this when a cycle fails. Already
     wired through health.record_failure / _restart_safari.

This is intentionally a thin wrapper over the same restart logic that
health.py uses, so callers can request a fresh Safari without going
through the consecutive-failure counter.
"""
import subprocess
import time
import traceback
from datetime import datetime

from ..core.logger import log
from ..core.state_store import DISPOSABLE, StateFile
from ..guards.active_hours import OutsideActiveHours, require_active
from . import safari

# Disposable: losing it only allows one earlier Safari restart.
HYGIENE_STATE = StateFile("safari_hygiene_state.json", {}, DISPOSABLE)

# Don't restart Safari more than once in this window. The preventive
# scheduler tick is every ~2h; reactive recovery has its own cooldown
# in health.py. This guards against a flapping bot causing rapid bounces.
MIN_GAP_SECONDS = 30 * 60  # 30 min


def _last_run_ts() -> float:
    try:
        return float(HYGIENE_STATE.read().get("last_run_ts", 0) or 0)
    except (TypeError, ValueError):
        return 0.0


def _mark_ran():
    HYGIENE_STATE.write({
        "last_run": datetime.now().isoformat(),
        "last_run_ts": time.time(),
    })


def _quit_safari() -> bool:
    """Quit Safari gracefully, then force-kill if it didn't go down.

    Cookies / localStorage / IndexedDB are file-based so login persists
    across the restart. Only volatile WebKit process state is lost — which
    is the whole point.
    """
    # Direct, not _run_applescript: the Safari being quit may be wedged, and
    # only this timeout guarantees the pkill below still runs.
    try:
        subprocess.run(
            ["osascript", "-e", 'tell application "Safari" to quit'],
            capture_output=True, text=True, timeout=15,
        )
    except Exception as e:
        log.warning(f"[HYGIENE] Graceful Safari quit failed: {e}")

    time.sleep(3)

    # Force-kill any lingering Safari processes (incl. WebKit helpers that
    # sometimes survive a graceful quit when a tab is mid-network).
    for proc in ("Safari", "com.apple.WebKit.Networking", "com.apple.WebKit.WebContent"):
        try:
            subprocess.run(["pkill", "-x", proc], capture_output=True, text=True, timeout=5)
        except Exception:
            pass

    time.sleep(2)
    return True


_CLEAR_SW_AND_RELOAD_JS = """
(async () => {
  if ('serviceWorker' in navigator) {
    const regs = await navigator.serviceWorker.getRegistrations();
    for (let r of regs) { await r.unregister(); }
  }
  if (window.caches) {
    const keys = await caches.keys();
    for (let k of keys) { await caches.delete(k); }
  }
  location.reload(true);
})();
""".strip()

_RENDER_CHECK_JS = """
(() => {
  const articles = document.querySelectorAll('article[data-testid="tweet"]').length;
  const main = document.querySelector('main');
  const bodyText = (document.body && document.body.innerText || '').trim();
  const url = location.href;
  if (articles > 0) return 'READY:articles:' + articles;
  if (main && bodyText.length > 300 && /Home|Following|For you|Accueil|Abonnements|Notifications|Search|Recherche/i.test(bodyText)) {
    return 'READY:shell:' + bodyText.length;
  }
  if (/login|i\\/flow\\/login/i.test(url) || /Sign in|Log in|Se connecter/i.test(bodyText)) {
    return 'LOGIN_REQUIRED';
  }
  return 'BLANK:' + bodyText.length + ':' + url;
})();
""".strip()


def _warm_up_xcom() -> bool:
    """Navigate to x.com, clear service workers/caches, hard reload.

    Prevents the 'black screen' where Safari restarts with stale SW cache
    and renders an empty app shell. Must run after Safari is fully up.
    """
    safari._run_applescript('''
tell application "Safari"
  activate
  if (count of windows) = 0 then make new document
  tell window 1
    set URL of current tab to "https://x.com/home"
  end tell
end tell
''', timeout_s=20)
    time.sleep(8)

    if not safari._run_js(_CLEAR_SW_AND_RELOAD_JS, 45, log_prefix="[HYGIENE]", activate=True):
        log.warning("[HYGIENE] x.com SW clear JS failed; the render check decides.")
    time.sleep(12)

    for attempt in range(3):
        status = safari._run_js(_RENDER_CHECK_JS, 20, log_prefix="[HYGIENE]", activate=True)
        if status.startswith("READY:"):
            log.info(f"[HYGIENE] x.com warmed up — service workers cleared, render verified ({status}).")
            return True
        if status == "LOGIN_REQUIRED":
            log.warning("[HYGIENE] x.com warm-up reached login page; manual login may be required.")
            return False

        log.warning(f"[HYGIENE] x.com still blank after warm-up attempt {attempt + 1}/3: "
                    f"{status[:200] or 'no answer'}")
        cache_bust = int(time.time())
        safari._run_applescript(f'''
tell application "Safari"
  activate
  tell window 1
    set URL of current tab to "https://x.com/home?bot_recover={cache_bust}"
  end tell
end tell
''', timeout_s=20)
        time.sleep(10)

    log.warning("[HYGIENE] x.com warm-up failed render verification after 3 attempts.")
    return False


def _launch_safari() -> bool:
    try:
        subprocess.run(
            ["open", "-a", "Safari"],
            capture_output=True, text=True, timeout=15,
        )
        time.sleep(4)
        # Bring it to the front so subsequent AppleScript `front window`
        # calls in src/x land on the right surface.
        safari._run_applescript('tell application "Safari" to activate', timeout_s=10)
        time.sleep(2)
        # Clear stale service workers and warm up x.com so the first scrape
        # hits a rendered page, not a black-screen app shell.
        return _warm_up_xcom()
    except Exception as e:
        log.warning(f"[HYGIENE] Safari launch failed: {e}")
        return False


def restart_safari(reason: str = "") -> bool:
    """Quit + relaunch Safari. Returns True on success.

    Cooldown-guarded — refuses to bounce more than once per MIN_GAP_SECONDS,
    UNLESS reason is 'black_screen_recovery' which uses a shorter 5-min gap
    so reactive recovery isn't blocked by the 30-min preventive cooldown.
    Login session survives because cookies live on disk. Outside waking
    hours, or once a stop was requested, it does nothing.
    """
    try:
        require_active()
    except OutsideActiveHours:
        log.info(f"[HYGIENE] Skipping restart outside waking hours. reason={reason}")
        return False
    from . import page_loads
    if reason != "preventive_schedule" and page_loads.spent() and not page_loads.dead():
        # 2026-12-09, 14:01: X's 100 app loads a quarter of an hour were spent and every X page stayed on X's splash;
        # a restart's warm-up only spends more. Pages wait for X's window instead.
        log.warning("[HYGIENE] X's page-load budget is spent (%d used); Safari is not restarted, X answers again "
                    "in %d s. reason=%s", page_loads.used(), page_loads.resumes_in(), reason)
        return False
    last = _last_run_ts()
    gap = time.time() - last
    effective_gap = 5 * 60 if reason == "black_screen_recovery" else MIN_GAP_SECONDS
    if gap < effective_gap:
        log.info(f"[HYGIENE] Skipping restart (last was {int(gap)}s ago, < {effective_gap}s cooldown). reason={reason}")
        return False

    log.warning(f"[HYGIENE] Restarting Safari. reason={reason or 'preventive'}")
    try:
        require_active()
        page_loads.drew()   # a fresh count: one attempt, then the next one needs its own evidence
        _quit_safari()
        require_active()
        ok = _launch_safari()
    except OutsideActiveHours:
        log.info("[HYGIENE] Recovery interrupted by stop or active-window expiry.")
        return False
    if ok:
        _mark_ran()
        log.info("[HYGIENE] Safari restarted cleanly. Login session preserved.")
    return ok


def run_tab_care() -> None:
    """Every five minutes: restart a Safari that draws no X page any more (`page_loads.dead`, 2026-12-16), else close
    a few leftover X tabs. It asks on its own: that night no reader's blank count ever reached a restart."""
    from . import account_hold, page_loads
    if account_hold.look():
        return
    if page_loads.dead():
        log.warning("[HYGIENE] No X page has drawn for 20 minutes; restarting Safari.")
        with safari._safari_lock:
            restart_safari(reason="no X page drawn")
        return
    safari.close_spare_x_tabs()
    from ..core import settings
    coach = (settings.get("COACH_CHAT_URL") or "").strip().rstrip("/")
    if coach:
        safari.close_extra_tabs(coach)


def run_session_refresh() -> dict:
    """Preventive hygiene pass — restarts Safari to clear wedged state.

    Called by the scheduler every ~2h. Cooldown ensures back-to-back ticks
    don't bounce Safari twice.
    """
    log.info("[HYGIENE] Running preventive session refresh.")
    ok = restart_safari(reason="preventive_schedule")
    return {"restarted": ok, "ts": datetime.now().isoformat()}


def safe_run_session_refresh():
    """Scheduler wrapper. Logs failures but never crashes the scheduler.

    Does NOT call health.record_failure on a no-op (cooldown skip) — only on
    actual restart attempts. This avoids the preventive scheduler tripping
    the failure counter when it's working as designed.
    """
    from ..core import health
    try:
        result = run_session_refresh()
        if result.get("restarted"):
            health.record_success("hygiene")
    except Exception:
        log.info("[HYGIENE] Error during session refresh:")
        traceback.print_exc()
        health.record_failure("hygiene")
