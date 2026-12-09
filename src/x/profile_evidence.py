"""Read an exact author's public profile counters, without likes or follows."""
import json
import re
import time

from . import safari


def count(raw):
    match = re.fullmatch(r"((?:\d{1,3}(?:[, \u00a0\u202f]\d{3})+|\d+)(?:\.\d+)?)\s*([KMB]?)", str(raw).strip(), re.I)
    if not match:
        return None
    value = float(re.sub(r"[, \u00a0\u202f]", "", match[1]))
    if not match[2] and not value.is_integer():
        return None
    value *= {"": 1, "k": 1000, "m": 1000000, "b": 1000000000}[match[2].lower()]
    return int(value) if 0 <= value <= 2**53 - 1 else None


_SCRIPT = r"""(() => {
  const handle = __HANDLE__;
  if (!['x.com','www.x.com','twitter.com','www.twitter.com'].includes(location.hostname)
    || location.pathname.toLowerCase().replace(/\/$/,'') !== '/' + handle) return '{}';
  const primary = document.querySelector('[data-testid="primaryColumn"]');
  if (!primary || !primary.querySelector('[data-testid="UserName"]')) return '{}';
  const links = [...primary.querySelectorAll('a[href]')].filter(a =>
    !a.closest('article') && ['/'+handle+'/followers','/'+handle+'/verified_followers']
      .includes(a.pathname.toLowerCase().replace(/\/$/,'')));
  if (!links.length) return '{}';
  const values = links.map(a => (a.textContent || '').trim()
    .replace(/\s+(?:Followers|Abonnés)$/i,'').trim());
  if (new Set(values).size !== 1) return '{}';
  return JSON.stringify({handle, followers: values[0],
    bio: primary.querySelector('[data-testid="UserDescription"]')?.innerText || ''});
})()"""


def _parse(raw, handle) -> dict:
    try:
        data = json.loads(raw or "{}")
    except (TypeError, ValueError):
        return {}
    if not isinstance(data, dict) or data.get("handle") != handle:
        return {}
    data["followers"] = count(data.get("followers"))
    if data["followers"] is None:
        return {}
    data["observed_at"] = time.time()
    return data


def _hidden(handle) -> dict:
    """2026-12-09: the read in the front tab waited a fixed 3 s and read once: 71 posts that morning were dropped
    as "author follower count unavailable" when X drew the profile later. A hidden tab of its own takes no turn of
    the front tab and is read until X draws the profile (about 10 s at most)."""
    url = "https://x.com/" + handle
    with safari.background_tab(url) as opened:
        if not opened:
            return {}
        time.sleep(1.5)
        script = _SCRIPT.replace("__HANDLE__", json.dumps(handle))
        for _ in range(10):
            if data := _parse(safari.run_js_in_tab(script, url, 8), handle):
                return data
            time.sleep(1)
    return {}


def read(handle):
    handle = handle.lower().lstrip("@")
    if not re.fullmatch(r"[a-z0-9_]{1,15}", handle):
        return {}
    from ..core import settings
    if settings.get("X_BACKGROUND_READS") and (data := _hidden(handle)):
        return data
    with safari._safari_lock:
        try:
            if not safari.open_url("https://x.com/" + handle):
                return {}
            script = _SCRIPT.replace("__HANDLE__", json.dumps(handle))
            for _ in range(5):
                time.sleep(2)
                if data := _parse(safari._run_js(script, 10, log_prefix="[AUDIENCE]"), handle):
                    return data
            return {}
        finally:
            safari.close_front_tab()
