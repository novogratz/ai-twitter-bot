#!/usr/bin/env bash
# 2026-11-08: no automatic startup post. News is off; only ultra-qualified videos.
# The existing video publisher can post exceptional finds after all checks pass.
# Startup requests are an explicit opt-in and cannot enable disabled features.
STARTUP_PUBLICATIONS="${STARTUP_PUBLICATIONS:-0}"
# 2026-11-23: POST_ONLY=1 starts without any Reply job (videos only while the Operator is away).
POST_ONLY="${POST_ONLY:-0}"
# Run the configured Account's bot in the FOREGROUND of this terminal.
#
# Press Ctrl-C to stop it cleanly (graceful shutdown via SIGTERM).
# Close the terminal → bot stops too. Manual control, no system service.
#
# NO self-improvement loop (operator 2026-06-21: "disactivate the self
# improvement stuff, keep it static"). This script ONLY runs the bot — no
# headless Claude auto_improve, no autonomous code edits. auto_improve.sh is
# gated off and the launchd agent is disabled.

set -euo pipefail
case "$STARTUP_PUBLICATIONS" in
  0|1) ;;
  *) echo "[run] STARTUP_PUBLICATIONS must be 0 or 1." >&2; exit 2 ;;
esac

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_DIR"
# 2026-12-04: a start with a bare PATH found no grok CLI and every Reply failed (rc=127).
export PATH="$PATH:$HOME/.grok/bin:$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin"

# Resolve startup settings before touching a running process. A bad .env
# must fail visibly, not be mistaken for disabled video support.
RUN_CONFIG="$(uv run --with-requirements requirements.txt python -c '
from src.core import config, settings
print(config.BOT_HANDLE, int(settings.get("VIDEO_ENABLED") and not settings.get("REPLY_REVIEW_ONLY") and (not settings.get("REPLY_INVITED_ONLY") or settings.get("VIDEO_WITH_REPLIES"))), int(settings.get("VIDEO_SHARE_ENABLED") or settings.get("FACESWAP_ENABLED")))')"
read -r RUN_HANDLE RUN_VIDEO_ENABLED RUN_VIDEO_SHARE <<< "$RUN_CONFIG"
REQUIREMENTS_FILE=requirements.txt
# 2026-11-25: video shares review frames with the video modules even when our own uploads are off;
# so do face swaps (2026-12-05: the first review died on a missing module).
if [[ "$RUN_VIDEO_ENABLED" == "1" || "$RUN_VIDEO_SHARE" == "1" ]]; then
  REQUIREMENTS_FILE=requirements-video.txt
fi

# Make sure no other instance is already running (would race on Safari).
# Only this repo's bot: see bin/bot_pids.sh.
source "$REPO_DIR/bin/bot_pids.sh"
if [[ -n "$(bot_pids)" ]]; then
  echo "[run] Another bot is already running. Stopping it first..."
  bot_signal TERM || true
  sleep 2
  if [[ -n "$(bot_pids)" ]]; then
    bot_signal KILL || true
    sleep 1
  fi
fi

# Clear stale bytecode so code changes take effect immediately.
find "$REPO_DIR" -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true

echo "[run] Starting @$RUN_HANDLE bot. Press Ctrl-C to stop."
set --
if [[ "$STARTUP_PUBLICATIONS" == "1" ]]; then
  set -- --startup-publications
  echo "[run] Startup: news + video requested first; actual receipts confirm publication."
fi
if [[ "$POST_ONLY" == "1" ]]; then
  set -- "$@" --post-only
  echo "[run] Post-only: no Reply jobs; inspected video posts only."
fi
echo "[run] Logs are also written to bot.log (tail -F bot.log)."
echo "────────────────────────────────────────"

# Keep the terminal attached: the logger owns both console output and bot.log.
# A scalar requirements path also works with Bash 3.2's nounset handling.
exec uv run --with-requirements "$REQUIREMENTS_FILE" python -u main.py "$@"
