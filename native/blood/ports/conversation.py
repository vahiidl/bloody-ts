"""Drive two test-only helper processes through a shared local TS3 peer."""
import hashlib
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
from queue import Queue, Empty
import select
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import wave

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ts3/wire/tests"))
import peer

window_mode = len(sys.argv) > 2

helper = Path(sys.argv[1]).resolve()
pin = hashlib.sha256(peer.der()).hexdigest()


class Lookup(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        assert self.path == "/lookup?name=eu-east"
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"voice.invalid")


class Client:
    def __init__(self, root, name, cid):
        home = root / name
        home.mkdir()
        self.env = dict(os.environ, HOME=str(home), LOCALAPPDATA=str(home),
                        XDG_CONFIG_HOME=str(home), SDL_AUDIO_DRIVER="dummy")
        self.name, self.cid = name, cid
        self.uid = self.identity()
        self.process = None

    def identity(self):
        line = subprocess.check_output([helper, "--identity", "show", ""], env=self.env, timeout=10)
        assert b"UID " in line, "Cannot read private identity"
        return line.split(b"UID ")[1].strip().decode().replace("/", r"\/")

    def send(self, op, **args):
        data = json.dumps(dict(op=op, session=1, **args)).encode() + b"\n"
        self.process.stdin.write(data)
        self.process.stdin.flush()

    def audio(self, action, on=True, **args):
        self.send("voice", room=4, action=action, on=on, **args)

    def start(self, expected, address=None):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.bind(("127.0.0.1", 0))
        self.sock.settimeout(5)
        port = self.sock.getsockname()[1]
        if address == "chat.lookup.invalid":
            # Parent-domain _tsdns._tcp discovery, then a real TCP exchange.
            listener = socket.socket()
            listener.bind(("127.0.0.1", 0))
            listener.listen(1)
            listener.settimeout(4)
            self.env["BLOODY_TS_TEST_PORT"] = str(listener.getsockname()[1])
            def answer():
                with listener, listener.accept()[0] as conn:
                    conn.settimeout(2)
                    with conn.makefile("rb") as stream:
                        assert stream.read(len(address)) == address.encode()
                    conn.sendall(f"127.0.0.1:{port}\r\n".encode())
            threading.Thread(target=answer, daemon=True).start()
        else:
            self.env["BLOODY_TS_TEST_PORT"] = str(port)
        self.process = subprocess.Popen([helper, "--ts3", "--server", expected],
                                        env=self.env, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        self.events = Queue()
        def collect(pipe, events):
            for line in pipe:
                events.put(json.loads(line))
        self.reader = threading.Thread(target=collect, args=(self.process.stdout, self.events), daemon=True)
        self.reader.start()
        self.send("connect", address=address or f"127.0.0.1:{port}", name=self.name)
        self.login(expected == "0"*64)

    def login(self, changed=False):
        self.iv = peer.start(self.sock, "pin" if changed else "normal")
        if not self.iv:
            return
        self.cmd, self.ack, self.frames = 2, 0, 0
        self.confirm(1)
        seq, _, _, login = peer.decrypt(self.sock.recv(1024), self.iv)
        assert login.startswith(f"clientinit client_nickname={self.name} ".encode())
        self.confirm(seq)

    def confirm(self, seq):
        self.sock.send(peer.packet(self.ack, 6, seq.to_bytes(2), self.iv))
        self.ack += 1

    def command(self, text):
        self.sock.send(peer.packet(self.cmd, 2, text.encode(), self.iv))
        self.cmd += 1

    def enter(self, other):
        self.command(f"initserver aclid={self.cid} virtualserver_name=Local virtualserver_codec_encryption_mode=2")
        self.command("channellist cid=4 channel_name=Main channel_codec=4|cid=7 channel_name=Up channel_codec=4")
        self.command("channellistfinished")
        for user in (other, self):
            self.command(f"notifycliententerview clid={user.cid} ctid=4 client_nickname={user.name} client_unique_identifier={user.uid}")

    def relay(self, other):
        data = self.sock.recv(1024)
        if data[12] == 0x84:
            self.sock.send(data[:10] + b"\x85" + data[8:10])
            return
        seq, cid, flags, body = peer.decrypt(data, self.iv)
        kind = flags & 15
        if kind == 2:
            self.confirm(seq)
            parts = dict(p.split(b"=", 1) for p in body.split()[1:] if b"=" in p)
            if body.startswith(b"clientupdate ") and b"client_is_recording" in parts:
                value = parts[b"client_is_recording"].decode()
                self.command(f"notifyclientupdated clid={cid} client_is_recording={value}")
            if body.startswith(b"clientmove ") and window_mode:
                assert parts[b"cid"] == b"7"
                self.command(f"notifyclientmoved clid={cid} ctid=7")
                self.joined = True
                print("PASS channel selected", flush=True)
            if body.startswith(b"sendtextmessage "):
                assert parts[b"targetmode"] == b"2"
                if window_mode:
                    assert self.joined and parts[b"msg"] == b"Hello"
                    self.posted = True
                    print("PASS text and Enter", flush=True)
                else:
                    other.command(f"notifytextmessage invokerid={cid} invokername={self.name} invokeruid={self.uid} targetmode=2 msg={parts[b'msg'].decode()}")
            if b"return_code" in parts:
                self.command("error id=0 return_code=" + parts[b"return_code"].decode())
        elif kind == 0:
            assert cid == self.cid and body[:2] == seq.to_bytes(2)
            payload = body[:2] + cid.to_bytes(2) + body[2:]
            if not window_mode:
                other.sock.send(peer.packet(seq, 0, payload, other.iv))
            if len(body) > 3:
                self.frames += 1

    def close(self):
        if self.process is None:
            return
        self.process.stdin.close()
        try:
            self.process.wait(timeout=4)
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.wait()
            raise
        finally:
            self.reader.join(timeout=2)
            self.process.stdout.close()
            self.sock.close()
            self.process = None


def service(seconds):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        sockets = [c.sock for c in clients if c.process]
        ready = select.select(sockets, [], [], 0.01)[0]
        for c in clients:
            if c.process and c.sock in ready:
                c.relay(b if c is a else a)


def wait(c, name, timeout=6, **fields):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        try:
            event = c.events.get_nowait()
        except Empty:
            service(0.02)
            continue
        if event["event"] == name and all(event.get(k) == v for k, v in fields.items()):
            return event
        if event.get("error"):
            raise AssertionError(event["error"])
    raise TimeoutError(f"{c.name} waiting for {name} {fields}")


if not window_mode:
    with tempfile.TemporaryDirectory() as root:
        clients = a, b = Client(Path(root), "Aster", 42), Client(Path(root), "Birch", 9)
        try:
            assert a.uid != b.uid
            a.start("0"*64, "voice.invalid")
            reason = a.events.get(timeout=5)
            assert reason["event"] == "disconnected" and "identity changed" in reason["error"], reason["error"]
            a.close()
            print("PASS changed server key refused", flush=True)
            with HTTPServer(("127.0.0.1", 0), Lookup) as lookup:
                lookup.timeout = 5
                a.env["BLOODY_TS_LOOKUP_PORT"] = str(lookup.server_port)
                reply = threading.Thread(target=lookup.handle_request, daemon=True)
                reply.start()
                a.start("first-use", "eu-east")
                reply.join(6)
                assert not reply.is_alive()
            b.start(pin, "chat.lookup.invalid")
            print("PASS offline SRV, short name and parent TSDNS over TCP", flush=True)
            for c, other in ((a,b),(b,a)):
                c.enter(other)
                joined = wait(c, "connected")
                assert joined["joined"] == 4 and [r["id"] for r in joined["rooms"]] == [4,7]
                assert joined["self"] == pin + ":" + c.uid.replace(r"\/", "/"), "Guest identity mismatch"
            print("PASS two guest logins and channel lists", flush=True)
            for c, other in ((a,b),(b,a)):
                c.send("send", id=18, kind="room", target="4", body=c.name)
                wait(c, "sent", id=18)
                wait(other, "message", body=c.name, author=c.name)
                c.audio("setup")
                wait(c, "voice", sound=True)
                c.audio("mic")
                wait(c, "voice", mic=True)
                c.audio("quality")
                wait(c, "quality_history")
            print("PASS chat and dummy audio setup in both directions", flush=True)
            recording = Path(root) / "Capture.wav"
            a.audio("record", record_id=1, path=str(recording), include_mic=True)
            wait(a, "voice", record_state=2)
            for c, other in ((a,b),(b,a)):
                service(0.2)
                assert c.frames == 0, "Audio sent before push to talk"
                c.audio("ptt", hold_id=1)
                service(0.4)
                assert c.frames >= 3, "Missing focused voice packets"
                c.audio("focus", False)
                service(0.15)
                count = c.frames
                service(0.2)
                assert count == c.frames, "Capture continued after loss of focus"
            for c in clients:
                wait(c, "quality", heard=True)
            print("PASS verified incoming voice in both directions and focus loss", flush=True)
            a.audio("record", False, record_id=2)
            wait(a, "voice", record_id=2, record_state=0)
            with wave.open(str(recording), "rb") as wav:
                assert wav.getframerate() == 48000 and wav.getnframes() >= 960
                assert len(wav.readframes(1)) > 0
            print("PASS announced recording and finalized WAV", flush=True)
        finally:
            for c in clients:
                c.close()



class Endpoint:
    """One loopback port survives a dropped client and its fresh helper."""
    def __init__(self):
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.socket.bind(("127.0.0.1", 0))
        self.address = "127.0.0.1:" + str(self.socket.getsockname()[1])

    def recvfrom(self, limit):
        return self.socket.recvfrom(limit)

    def connect(self, address):
        self.remote = address

    def recv(self, limit):
        while True:
            data, address = self.socket.recvfrom(limit)
            if address == self.remote:
                return data

    def send(self, data):
        return self.socket.sendto(data, self.remote)

    def await_login(self, ui, timeout):
        until = time.monotonic() + timeout
        while time.monotonic() < until:
            if ui.poll() is not None:
                raise RuntimeError(f"Desktop test exited before login ({ui.returncode})")
            if select.select([self.socket], [], [], 0.1)[0]:
                data = self.socket.recvfrom(1024, socket.MSG_PEEK)[0]
                if data.startswith(peer.INIT) and len(data) == 34:
                    self.socket.settimeout(4)
                    return
                self.socket.recvfrom(1024)
        raise TimeoutError("Waiting for desktop login")


def stage_desktop(root):
    # Exercise production helper discovery in an isolated copy of the
    # package layout. Never replace anything in the shipping directory.
    folder = root / "Test Desktop"
    if sys.platform == "darwin":
        bundle = root / "Test Desktop.app/Contents"
        (bundle / "Resources").mkdir(parents=True)
        (bundle / "Frameworks").symlink_to((helper.parent.parent / "Frameworks").resolve())
        shutil.copy2(Path(__file__).with_name("Info.plist"), bundle)
        folder = bundle / "MacOS"
    folder.mkdir()
    if sys.platform == "win32":
        for library in helper.parent.glob("*.dll"):
            shutil.copy2(library, folder)
    desktop = folder / ("bloody-ts" + helper.suffix)
    name = "window-test" if window_mode else "desktop-test"
    shutil.copy2(helper.with_name(name + helper.suffix), desktop)
    if window_mode:
        mac = sys.platform == "darwin"
        assets = helper.parent.parent.parent / "Bloody TS.app/Contents/Resources" if mac else helper.parent
        for image in assets.glob("bloody-ts.*.png"):
            shutil.copy2(image, bundle / "Resources" if mac else folder)
    shutil.copy2(helper, folder / ("bloody-ts-helper" + helper.suffix))
    return desktop


def desktop_case(client, endpoint, expected, mode):
    client.sock = endpoint
    with subprocess.Popen([desktop, endpoint.address, expected, mode], env=client.env) as ui:
        try:
            for i in range(2 if mode == "retry" else 1):
                # Stop answering completely after the welcome. The real
                # transport times out and the desktop must start a new child.
                endpoint.await_login(ui, 45 if i else 10)
                client.login(mode == "changed")
                if mode != "changed":
                    client.enter(b)
            if ui.wait(timeout=10):
                raise RuntimeError(f"Desktop test {mode} returned {ui.returncode}")
        finally:
            if ui.poll() is None:
                ui.kill()


def background_talk(client, endpoint, side):
    def drain(seconds):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            if select.select([endpoint.socket], [], [], 0.02)[0]:
                client.relay(None)
    drain(0.4)
    start = client.frames
    if side:
        assert start == 0, "Unbound key started talk"
    windows = sys.platform == "win32"
    if windows:
        command = [sys.executable, Path(__file__).with_name("background-test.py"), str(side)]
    else:
        saved = json.loads((Path(client.env["HOME"]) / "bloody-ts/voice.json").read_text())
        if not saved.get("global_ptt"):
            print("PASS focused fallback without Input Monitoring")
        command = ["build-preview/window-id", "foreground", "talk" if saved.get("global_ptt") else "local"]
    with subprocess.Popen(command) as front:
        end = time.monotonic() + 8
        while front.poll() is None and time.monotonic() < end:
            drain(0.1)
        if front.poll() is None:
            front.kill()
        status = front.wait()
    if not windows and status == 78:
        assert client.frames == start
        print("SKIP Mac background input because the runner retained app focus")
        return
    if not windows and status == 77 and client.frames == start:
        print("PASS silent with a different Mac app in front")
        return
    assert status == 0, f"Foreground application exited with {status}"
    assert client.frames >= start+3, "Missing background talk packets"
    stopped = client.frames
    drain(0.5)
    assert client.frames == stopped, "Voice still active after key release"
    print("PASS voice while another app has focus, silence on release")


def exercise_window(ui, client, endpoint, other, side):
    from capture import capture
    client.sock = endpoint
    client.joined = client.posted = False
    try:
        endpoint.await_login(ui, 24)
        client.login()
        client.enter(other)
        print("PASS guest login from Home", flush=True)
        end = time.monotonic() + 16
        while time.monotonic() < end and ui.poll() is None:
            if select.select([endpoint.socket], [], [], 0.1)[0]:
                client.relay(None)
            if client.posted and (side or client.frames >= 3):
                # Allow the scripted foreground key press and release to finish.
                time.sleep(4 if side else 1.7)
                break
        assert client.joined, "No request to join Up"
        assert client.posted, "Missing channel message"
        if not side:
            assert client.frames >= 3, "Missing F6 voice packets"
            print("PASS talk key in the foreground window")
        background_talk(client, endpoint, side)
    finally:
        if not side and ui.poll() is None:
            capture(ui.pid, Path(sys.argv[2]).resolve())


def window_case(side):
    with tempfile.TemporaryDirectory() as root:
        desktop = stage_desktop(Path(root))
        c = Client(Path(root), "Cedar", 73)
        other = Client(Path(root), "Birch", 9)
        endpoint = Endpoint()
        c.env["BLOODY_TS_TEST_PORT"] = endpoint.address.split(":")[1]
        config = Path(c.env["HOME"]) / "bloody-ts"
        config.mkdir(mode=0o700, exist_ok=True)
        (config / "voice.json").write_text(json.dumps(dict(global_ptt=True, asked_shortcut=True,
                                                      code=0x50000000 + side if side else 0)))
        with subprocess.Popen([desktop], env=c.env) as ui:
            try:
                try:
                    exercise_window(ui, c, endpoint, other, side)
                finally:
                    close_window(ui)
            finally:
                if ui.poll() is None:
                    ui.kill()
                endpoint.socket.close()


def close_window(ui):
    # TerminateProcess skips the SDL shutdown path and leaves
    # Windows holding the helper executable during cleanup.
    if sys.platform == "win32":
        subprocess.run(["pwsh", "-NoProfile", "-Command",
                        f"$app = Get-Process -Id {ui.pid}; if (-not $app.CloseMainWindow()) {{ exit 1 }}"],
                       check=True, timeout=10)
    else:
        ui.terminate()
    if ui.wait(timeout=10) != 0:
        raise RuntimeError(f"Unexpected desktop exit ({ui.returncode})")
    print("PASS window close and helper shutdown")


if window_mode:
    window_case(0)
    if sys.platform == "win32":
        for side in (4, 5):
            window_case(side)
    sys.exit(0)


with tempfile.TemporaryDirectory() as root:
    desktop = stage_desktop(Path(root))
    c = Client(Path(root), "Cedar", 73)
    one, two = Endpoint(), Endpoint()
    try:
        desktop_case(c, one, pin, "first")
        original = peer.SERVER
        peer.SERVER = peer.ec.generate_private_key(peer.ec.SECP256R1())
        second = hashlib.sha256(peer.der()).hexdigest()
        desktop_case(c, two, second, "second")
        desktop_case(c, one, pin, "changed")
        print("PASS restored settings, two saved servers and changed-key warning", flush=True)
        peer.SERVER = original
        desktop_case(c, one, pin, "retry")
        assert c.identity() == c.uid
        print("PASS connection timeout, automatic pinned reconnect and draft isolation")
    finally:
        one.socket.close()
        two.socket.close()
