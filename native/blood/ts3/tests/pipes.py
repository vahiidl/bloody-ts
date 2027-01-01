"""Anonymous-pipe integration. Only the socket-free build gets usable endpoints."""

import fcntl
import json
import os
import select
import subprocess
import sys
import time
import unittest

PRODUCTION, FIXTURE = sys.argv[1:3]
del sys.argv[1:3]
ARGS = ["--ts3", "--server-pin", "aa" * 32]
LOST = "UDP receive failed"
FRAME = 1 << 20


def record(op, session=7, **fields):
    return json.dumps(dict(op=op, session=session, **fields)).encode() + b"\n"


def connect(port=9987, session=7):
    return record("connect", session, address=f"127.0.0.1:{port}", name="PrivateName")


STOP = record("disconnect")
STALE = record("disconnect", 6)
JOIN = record("join", room=3, id=1)
SEND = record("send", kind="room", id=2, target="3", body="PrivateMessage")


def end(error="", session=7):
    return dict(event="disconnected", session=session, error=error)


class Pipes(unittest.TestCase):
    def spawn(self, binary=FIXTURE, args=ARGS, eof=None, broken=False):
        stdin = stdout = subprocess.PIPE
        if eof is not None:
            stdin, writer = os.pipe()
            self.assertEqual(os.write(writer, eof), len(eof))
            os.close(writer)
        if broken:
            reader, stdout = os.pipe()
            os.close(reader)
        try:
            p = subprocess.Popen([binary, *args], stdin=stdin, stdout=stdout,
                                 stderr=subprocess.PIPE, bufsize=0, pipesize=4096)
        finally:
            if eof is not None:
                os.close(stdin)
            if broken:
                os.close(stdout)
        self.addCleanup(self.cleanup_process, p)
        return p

    @staticmethod
    def cleanup_process(p):
        if p.poll() is None:
            p.kill()
        p.wait(timeout=2)
        for stream in (p.stdin, p.stdout, p.stderr):
            if stream:
                stream.close()

    def send(self, p, data):
        data = memoryview(data)
        while data:
            self.assertTrue(select.select([], [p.stdin], [], 2)[1])
            n = os.write(p.stdin.fileno(), data[:4096])
            self.assertGreater(n, 0)
            data = data[n:]

    def result(self, p, status, events=()):
        self.assertEqual(p.wait(timeout=4), status)
        self.assertEqual(p.stderr.read(), b"")
        if p.stdout:
            data = p.stdout.read()
            self.assertTrue(not data or data.endswith(b"\n"))
            self.assertEqual([json.loads(line) for line in data.splitlines()], list(events))

    def test_release_invocation_and_pre_dial_refusal(self):
        for args in ([], ["--test-relay"], ARGS[:2], ARGS + ["extra"],
                     ARGS[:2] + ["A" * 64], ARGS[:2] + ["a" * 63]):
            self.result(self.spawn(PRODUCTION, args, eof=b""), 2)
        for name, why in (("Local", "Enter a numeric IP address and port"),
                          ("", "Invalid address or name")):
            p = self.spawn(PRODUCTION)
            self.send(p, record("connect", name=name, address="invalid"))
            self.result(p, 3, [end(why)])

    def test_bad_input_and_generation(self):
        for data in (b"\n", b"\xff\n", b"a\x00b\n", b"{}\r\n", b"{",
                     b'{"op":0,"session":7}\n', connect(session=0)):
            self.result(self.spawn(eof=data), 2)
        for data in (JOIN, connect(9990).replace(b"}", b',"pin":"bad"}'),
                     connect(9990).replace(b"}", b',"name":"dup"}'),
                     connect(9990) + b"bad\n", connect(9990) + STOP + b"{"):
            self.result(self.spawn(eof=data), 2, [end("Invalid helper input")])

    def test_eof_and_coalesced_cancel_before_open(self):
        self.result(self.spawn(eof=b""), 0)
        for suffix in (b"", STALE, STOP, JOIN + SEND, JOIN + STOP + STOP):
            self.result(self.spawn(eof=connect(9990) + suffix), 0, [end()])
        for suffix in (STOP, JOIN + STALE + SEND + STOP, STOP + JOIN):
            p = self.spawn()
            self.send(p, connect(9990) + suffix)
            self.result(p, 0, [end()])

    def test_split_lost_stale_and_fresh_process(self):
        p = self.spawn()
        self.send(p, connect()[:20])
        time.sleep(0.03)
        self.send(p, connect()[20:] + STALE + connect(9990))
        self.result(p, 3, [end(LOST)])
        p = self.spawn()
        self.send(p, connect(session=8) + STOP)
        self.result(p, 3, [end(LOST, 8)])

    def test_exact_input_limit(self):
        p = self.spawn()
        self.send(p, connect().rjust(FRAME + 1))
        self.result(p, 3, [end(LOST)])
        p = self.spawn()
        self.send(p, connect().rjust(FRAME + 2))
        self.result(p, 2)

    def test_queue_overflow(self):
        p = self.spawn()
        self.send(p, connect(9990) + JOIN * 17)
        self.result(p, 4, [end("Helper input unavailable")])

    def test_busy_stale_cancel_and_hup(self):
        for suffix, code, error in ((STOP + STOP, 0, ""), (b"", 0, ""),
                                    (b"{", 2, "Invalid helper input")):
            p = self.spawn()
            self.send(p, connect(9988) + SEND)
            self.assertTrue(select.select([p.stdout], [], [], 2)[0])
            self.assertEqual(json.loads(os.read(p.stdout.fileno(), 4096)),
                             dict(event="failed", session=7, error="Busy", id=2))
            self.send(p, STALE)
            self.assertFalse(select.select([p.stdout], [], [], 0.05)[0])
            if suffix:
                self.send(p, suffix)
            p.stdin.close()
            self.result(p, code, [end(error)])

    def test_monotonic_start_and_partial_deadlines(self):
        start = time.monotonic()
        idle = self.spawn()
        trickle = self.spawn()
        self.send(trickle, connect(9988) + b"{")
        while time.monotonic() - start < 1.65:
            self.send(trickle, b" ")
            time.sleep(0.1)
        self.result(idle, 2)
        self.result(trickle, 2, [end("Invalid helper input")])
        self.assertTrue(1.9 < time.monotonic() - start < 3.3)

    def test_output_reader_loss(self):
        p = self.spawn(broken=True)
        self.send(p, connect())
        self.result(p, 4)

    def test_stalled_and_slow_output(self):
        # Final drain has a 1 s cap. A busy session has a 2 s head cap.
        for port, slow, lower, upper in ((9989, False, 0.45, 1.5),
                                         (9989, True, 0.9, 1.8),
                                         (9992, True, 1.9, 2.8)):
            p = self.spawn()
            self.send(p, connect(port))
            start = time.monotonic()
            if slow:
                while p.poll() is None and time.monotonic() - start < upper:
                    if select.select([p.stdout], [], [], 0.1)[0]:
                        os.read(p.stdout.fileno(), 4096)
                    time.sleep(0.08)
            self.assertEqual(p.wait(timeout=2), 4)
            self.assertEqual(p.stderr.read(), b"")
            elapsed = time.monotonic() - start
            self.assertTrue(lower <= elapsed < upper, elapsed)

    def drain(self, p):
        # Model a desktop turn of up to 16 reads, then immediately reschedule
        # on budget exhaustion. Wait for readiness only on EAGAIN.
        fd = p.stdout.fileno()
        os.set_blocking(fd, False)
        data = bytearray()
        deadline = time.monotonic() + 3
        while time.monotonic() < deadline:
            for _ in range(16):
                try:
                    chunk = os.read(fd, 16384)
                except BlockingIOError:
                    select.select([fd], [], [], 0.05)
                    break
                if not chunk:
                    self.assertTrue(data.endswith(b"\n"))
                    self.assertGreater(len(data), 2096000)
                    return [json.loads(line) for line in data.splitlines()]
                data.extend(chunk)
                self.assertLessEqual(len(data), 2 * FRAME + 1024)
        self.fail("no output EOF")

    def test_partial_writes_order_terminal_reserve_and_busy_cancel(self):
        for port, code, why in ((9989, 3, LOST), (9991, 4, "Helper output limit reached"),
                                (9992, 0, "")):
            p = self.spawn()
            self.send(p, connect(port))
            self.assertTrue(select.select([p.stdout], [], [], 2)[0])
            if port == 9992:
                # The child is in Handshaking with stdout full.
                self.send(p, STALE + JOIN + STOP)
            time.sleep(0.03)
            events = self.drain(p)
            self.assertEqual(len(events), 16)
            for i, event in enumerate(events[:-1]):
                self.assertEqual(event, dict(event="fixture", session=7, n=i, body="z" * 139700))
            self.assertEqual(events[-1], end(why))
            self.result(p, code)


if __name__ == "__main__":
    unittest.main()
