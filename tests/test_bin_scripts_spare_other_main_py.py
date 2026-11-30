"""2026-11-29: bin/run.sh's bare `pkill -f "python.*main.py"` killed the video
pipeline's ComfyUI server ("python main.py --port 8188") mid-render. Every
script selects the bot by its working directory through bin/bot_pids.sh."""
import re
import subprocess
from pathlib import Path

BIN = Path(__file__).resolve().parents[1] / "bin"


def test_no_script_kills_main_py_by_name():
    for script in BIN.glob("*.sh"):
        code = "\n".join(l for l in script.read_text().splitlines() if not l.lstrip().startswith("#"))
        assert not re.search(r"pkill\b[^\n]*main", code), script.name


def test_bot_pids_skips_a_main_py_outside_the_repo(tmp_path):
    other = tmp_path / "main.py"
    other.write_text("import time\ntime.sleep(30)\n")
    proc = subprocess.Popen(["python3", "main.py", "--port", "8188"], cwd=tmp_path)
    try:
        out = subprocess.run(["bash", "-c", f'source "{BIN}/bot_pids.sh"; bot_pids'],
                             capture_output=True, text=True, check=True).stdout.split()
        assert str(proc.pid) not in out
    finally:
        proc.kill()
