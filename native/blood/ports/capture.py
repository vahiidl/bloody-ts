from pathlib import Path
import subprocess
import sys


def capture(pid, picture):
    here = Path(__file__).parent.resolve()
    windows = sys.platform == "win32"
    if windows:
        subprocess.run(["pwsh", "-NoProfile", "-File", here / "window.ps1",
                        str(pid), picture], timeout=30, check=True)
    else:
        window = subprocess.check_output([Path("build-preview/window-id").resolve(), str(pid)],
                                          text=True, timeout=90).strip()
        if not window.isdigit():
            sys.exit("No native window")
        subprocess.run(["screencapture", "-x", "-l", window, picture], timeout=15, check=True)
    if not picture.is_file() or picture.stat().st_size < 4096:
        sys.exit("Empty window capture")
