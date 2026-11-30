# Sourced helper: PIDs of this repo's bot only.
# 2026-11-29: a bare `pkill -f "python.*main.py"` also matched the video
# pipeline's ComfyUI server (~/ai-twitter-videos-repo/.runtime/comfy/ComfyUI,
# "python main.py --port 8188") and killed it mid-render at 22:33. Every
# launcher and stop script selects the bot by its working directory instead.
BOT_PIDS_REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

bot_pids() {
  local pid cwd
  for pid in $(pgrep -f 'python.*main\.py' 2>/dev/null); do
    cwd=$(lsof -a -p "$pid" -d cwd -Fn 2>/dev/null | sed -n 's/^n//p')
    [ "$cwd" = "$BOT_PIDS_REPO" ] && echo "$pid"
  done
  return 0
}

# bot_signal SIGNAL: send SIGNAL to this repo's bot processes; true when any existed.
bot_signal() {
  local pids
  pids="$(bot_pids)"
  [ -n "$pids" ] || return 1
  kill "-$1" $pids 2>/dev/null || true
  return 0
}
