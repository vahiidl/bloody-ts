"""Private, offline runner acceptance. Never provide an address or access an audio device."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from capture import capture

app, picture = (Path(arg).resolve() for arg in sys.argv[1:3])
here = Path(__file__).parent.resolve()
windows = sys.platform == "win32"
helper = app.with_name("bloody-ts-helper" + app.suffix)


def cpu_seconds(process):
    if windows:
        import ctypes
        times = [ctypes.c_ulonglong() for _ in range(4)]
        ok = ctypes.windll.kernel32.GetProcessTimes(ctypes.c_void_p(int(process._handle)),
                                                   *(ctypes.byref(t) for t in times))
        if not ok:
            raise ctypes.WinError()
        return (times[2].value + times[3].value) / 10_000_000
    value = subprocess.check_output(["ps", "-p", str(process.pid), "-o", "time="], text=True)
    total = 0.0
    for part in value.strip().split(":"):
        total = 60 * total + float(part)
    return total


with tempfile.TemporaryDirectory() as home:
    os.environ.update(HOME=home, LOCALAPPDATA=home, XDG_CONFIG_HOME=home, SDL_AUDIO_DRIVER="dummy")
    with subprocess.Popen([app]) as ui:
        try:
            time.sleep(5)
            if ui.poll() is not None:
                sys.exit(f"Window exited during startup ({ui.returncode})")
            try:
                capture(ui.pid, picture)
            except BaseException:
                print(f"Window process exit status: {ui.poll()}", flush=True)
                raise
            if "--installed" not in sys.argv:
                start = time.monotonic()
                cpu = cpu_seconds(ui)
                time.sleep(4)
                busy = (cpu_seconds(ui) - cpu) / (time.monotonic() - start)
                print(f"Idle Home CPU over four seconds: {busy:.2%} of one core", flush=True)
            subprocess.run([app], timeout=10, check=True)
            if windows:
                invitation = "ts3server://127.0.0.1?cid=2"
                subprocess.run([app, "--invite", invitation], timeout=10, check=True)
                malformed = subprocess.run([app, "--invite", invitation, "--preview"], timeout=10)
                if malformed.returncode != 2:
                    sys.exit("Unexpected invitation arguments accepted")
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
