"""Exercise the stop boundary with preloaded anonymous pipes on Linux."""

import fcntl
import json
import os
from pathlib import Path
import select
import signal
import subprocess
import sys
import unittest


FIXTURE = Path(sys.argv.pop(1)).resolve()
driver = (FIXTURE.parent / "driver/main.blood").read_text()
if "let c = fixture_connection(" not in driver or "wire.open(" in driver:
    raise RuntimeError("requires the staged descriptor-free helper")


def record(op, **fields):
    return json.dumps(dict(op=op, session=7, **fields)).encode() + b"\n"


def connect(port):
    return record("connect", address=f"127.0.0.1:{port}", name="Local")


STOP = record("disconnect")
JOIN = record("join", room=3, id=1)
INVALID = "Invalid helper input"


class Stop(unittest.TestCase):
    def check_pipe(self, active, chunks, closed, status, error="", packet=False, broken=False):
        # Packet mode lets each small write consume exactly one read attempt.
        r, w = os.pipe2(os.O_DIRECT if packet else 0)
        p = None

        def write(data):
            self.assertEqual(os.write(w, data), len(data))

        def preload():
            nonlocal w
            for chunk in chunks:
                write(chunk)
            if closed:
                os.close(w)
                w = None

        try:
            fcntl.fcntl(w, fcntl.F_SETPIPE_SZ, 1048576 if packet else 131072)
            os.set_blocking(w, False)
            if not active:
                preload()
            p = subprocess.Popen([FIXTURE, "--ts3", "--server-pin", "aa" * 32],
                                 stdin=r, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            os.close(r)
            r = None
            if active:
                write(connect(9988) + JOIN)
                self.assertTrue(select.select([p.stdout], [], [], 2)[0])
                self.assertEqual(json.loads(p.stdout.readline()),
                                 dict(event="failed", session=7, id=1, error="Busy"))
                # Freeze this fixture only while loading the suffix and HUP.
                # Its next read sees the same bytes independent of scheduling.
                p.send_signal(signal.SIGSTOP)
                self.assertTrue(os.WIFSTOPPED(os.waitpid(p.pid, os.WUNTRACED)[1]))
                if broken:
                    p.stdout.close()
                preload()
                p.send_signal(signal.SIGCONT)
            # Keep an open writer alive until exit in would-block cases.
            self.assertEqual(p.wait(timeout=1), status)
            self.assertEqual(p.stderr.read(), b"")
            if not broken:
                data = p.stdout.read()
                self.assertTrue(data.endswith(b"\n"))
                self.assertEqual([json.loads(line) for line in data.splitlines()],
                                 [dict(event="disconnected", session=7, error=error)])
        finally:
            for fd in (r, w):
                if fd is not None:
                    os.close(fd)
            if p is not None:
                if p.poll() is None:
                    p.kill()
                p.wait(timeout=2)
                p.stdout.close()
                p.stderr.close()

    def test_disconnect_across_fourth_read(self):
        for active in (False, True):
            # Port 9990 emits an unexpected_open event on any dial attempt.
            prefix = b"" if active else connect(9990)
            for n in range(65534, 65538):
                data = prefix + STOP.rjust(n - len(prefix))
                for closed in (False, True):
                    for suffix in (b"", b"{", b"bad\n", JOIN + STOP):
                        with self.subTest(active=active, byte=n, closed=closed, suffix=suffix):
                            bad = suffix == b"bad\n" or (closed and suffix == b"{")
                            self.check_pipe(active, [data + suffix], closed,
                                            2 if bad else 0, INVALID if bad else "")

    def test_read_budget_includes_eof_or_would_block(self):
        for active in (False, True):
            first = STOP if active else connect(9990) + STOP
            for closed in (False, True):
                for n in (255, 256):
                    with self.subTest(active=active, closed=closed, reads=n):
                        chunks = [first] + [JOIN] * (n - 1)
                        self.check_pipe(active, chunks, closed, 0 if n == 255 else 4,
                                        "" if n == 255 else "Helper input unavailable",
                                        packet=True)

    def test_broken_output_overrides_framing(self):
        self.check_pipe(True, [STOP.rjust(65536) + b"bad\n"], True, 4, broken=True)


if __name__ == "__main__":
    unittest.main()
