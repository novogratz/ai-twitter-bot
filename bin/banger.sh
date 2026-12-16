#!/usr/bin/env bash
# Daily Banger Factory controls. This does not start or stop the reply bot.
#   bin/banger.sh status
#   bin/banger.sh pause [reason]
#   bin/banger.sh resume
#   bin/banger.sh dry-run
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_DIR"
export PATH="$HOME/.grok/bin:$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
exec uv run --with-requirements requirements.txt python -m src.banger.ctl "$@"
