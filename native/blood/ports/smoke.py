"""Private, offline runner acceptance. Never provide an address or access an audio device."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

app, picture = (Path(arg).resolve() for arg in sys.argv[1:3])
here = Path(__file__).parent.resolve()
windows = sys.platform == "win32"
helper = app.with_name("bloody-ts-helper" + app.suffix)
with tempfile.TemporaryDirectory() as home:
    os.environ.update(HOME=home, LOCALAPPDATA=home, XDG_CONFIG_HOME=home, SDL_AUDIO_DRIVER="dummy")
    with subprocess.Popen([app]) as ui:
        try:
            time.sleep(5)
            if ui.poll() is not None:
                sys.exit(f"Window exited during startup ({ui.returncode})")
            if windows:
                subprocess.run(["pwsh", "-NoProfile", "-File", here / "window.ps1",
                                str(ui.pid), picture], timeout=30, check=True)
            else:
                window = subprocess.check_output(["swift", here / "window.swift", str(ui.pid)],
                                                  text=True, timeout=90).strip()
                if not window.isdigit():
                    sys.exit("No native window")
                subprocess.run(["screencapture", "-x", "-l", window, picture], timeout=15, check=True)
            if not picture.is_file() or picture.stat().st_size < 4096:
                sys.exit("Empty window capture")
            subprocess.run([app], timeout=10, check=True)
        finally:
            ui.terminate()
            try:
                ui.wait(timeout=5)
            except subprocess.TimeoutExpired:
                ui.kill()
    if windows and "--installed" not in sys.argv:
        subprocess.run([app.with_name("checkdriver.exe")], timeout=30, check=True)
    subprocess.run([sys.executable, here.parent / "check-replay", app], check=True, timeout=90)
    def identity():
        return subprocess.check_output([helper, "--identity", "show", ""], timeout=30)
    first = identity()
    if b"UID " not in first or identity() != first:
        sys.exit("Identity did not survive a fresh helper process")
