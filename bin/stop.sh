#!/usr/bin/env bash
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/bot_pids.sh"
# Stop the bot cleanly.

set -euo pipefail

if [ -n "$(bot_pids)" ]; then
  echo "[stop] Sending SIGTERM..."
  bot_signal TERM || true
  sleep 3
  if [ -n "$(bot_pids)" ]; then
    echo "[stop] Forcing remaining processes..."
    bot_signal KILL || true
    sleep 1
  fi
  echo "[stop] Bot stopped."
else
  echo "[stop] No bot process running."
fi
