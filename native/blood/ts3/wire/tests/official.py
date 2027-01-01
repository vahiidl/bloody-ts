"""Explicitly authorized 3.13.9 unsigned integration check, never run by ./test."""
import hashlib
import os
from pathlib import Path
import re
import shutil
import sqlite3
import subprocess as sp
import sys
import tempfile
import time

WIRE = "e46322f788ed7835a518d0e614b1a9e902082006"
SESSION = "e34c6457f32fe1c7162f566dcce16c4e0090cba8"
ARCHIVE = "35049b080d23b001d32079eff0be1404f2d9784fbc7457887422ec134c095d5a"
HERE = Path(__file__).resolve().parent


def snapshot(repo, rev, name, dst):
    folder = f"native/blood/ts3/{name}"
    files = sp.check_output(["git", "-C", repo, "ls-tree", "--full-tree", "--name-only", f"{rev}:{folder}"])
    dst.mkdir()
    for path in files.decode().splitlines():
        if path.endswith((".blood", ".c")) and path != "workspace.blood":
            (dst / path).write_bytes(sp.check_output(["git", "-C", repo, "show", f"{rev}:{folder}/{path}"]))


def compile_clients(root, session):
    # A private diagnostic copy reports only hashes of the public omega on
    # a failing pin check. It cannot change the release client's trust.
    for name in ("diagnostic", "combined"):
        stage = root / name
        stage.mkdir()
        snapshot(HERE, WIRE, "wire", stage / "wire")
        snapshot(session, SESSION, "session", stage / "session")
        probe = stage / "probe"
        probe.mkdir()
        (stage / "workspace.blood").write_text('Workspace {members:["wire","session","probe"]}\n')
        (probe / "package.blood").write_text('''Package {
    name: "probe"
    entry: "probe.main"
    deps: [
        Dep {name:"wire",source:.Path {path:"../wire"},allow_ffi:true}
        Dep {name:"ts3session",source:.Path {path:"../session"},caps:[]}
    ]
    ffi: Ffi {}
}
''')
        mode = "--release"
        if name == "diagnostic":
            src = stage / "wire/license.blood"
            marker = "    if pin != pin_of(der)"
            code = """    let digest = [0u8;20]
    if Native.hash(b64(der),mut digest) {
        dbg("owner-uid=${b64(digest)}")
        dbg("owner-pin=${pin_of(der)}")
    }
"""
            if src.read_text().count(marker) != 1:
                raise RuntimeError("Missing public fingerprint check")
            src.write_text(src.read_text().replace(marker, code + marker))
            mode = "--dev"
        shutil.copyfile(HERE / ("driver.in" if name == "diagnostic" else "combined.in"), probe / "main.blood")
        sp.run(["blood", "build", mode, "-o", stage / "client"], cwd=probe, check=True)


def check(root, archive):
    if hashlib.file_digest(archive.open("rb"), "sha256").hexdigest() != ARCHIVE:
        raise RuntimeError("Incorrect archive")
    live = root / "server"
    live.mkdir()
    sp.run(["tar", "-xjf", archive, "--strip-components=1"], cwd=live, check=True)
    env = dict(os.environ, LD_LIBRARY_PATH=str(live))
    args = ["./ts3server", "license_accepted=1", "voice_ip=127.0.0.1",
            "filetransfer_ip=127.0.0.1", "query_ip=127.0.0.1", "query_protocols=raw"]
    log = root / "private"
    with log.open("wb") as stream:
        server = sp.Popen(args, cwd=live, env=env, stdout=stream, stderr=sp.STDOUT)
        try:
            for _ in range(150):
                if b"listening on 127.0.0.1:9987" in log.read_bytes():
                    break
                time.sleep(0.1)
            else:
                raise RuntimeError("Server startup failed")
            attempt = sp.run([root / "diagnostic/client", "9987", "0"*64],
                             capture_output=True, timeout=20)
            if attempt.returncode != 1 or b"Server authentication failed" not in attempt.stderr:
                raise RuntimeError("Incorrect pin was not rejected as expected")
            uid, = re.findall(rb"owner-uid=([A-Za-z0-9+/]{27}=)", attempt.stderr)
            pin, = re.findall(rb"owner-pin=([0-9a-f]{64})", attempt.stderr)
            db = sqlite3.connect(f"file:{live}/ts3server.sqlitedb?mode=ro", uri=True)
            try:
                [(owner,)] = db.execute("SELECT value FROM server_properties WHERE server_id=1 "
                                        "AND ident='virtualserver_unique_identifier'").fetchall()
            finally:
                db.close()
            if owner.encode() != uid:
                raise RuntimeError("Local operator UID mismatch")
            print("Wrong pin rejected. Operator UID matched.", flush=True)
            status = sp.run([root / "combined/client", pin.decode()], timeout=20)
            if status.returncode != 0:
                raise RuntimeError(f"Combined check failed at step {status.returncode}")
        finally:
            server.terminate()
            try:
                server.wait(timeout=10)
            except sp.TimeoutExpired:
                server.kill()
                server.wait()
                raise
            print("Server stopped.", flush=True)


def main():
    if len(sys.argv) != 4 or sys.argv[1] != "--authorized-local":
        raise SystemExit("usage: official.py --authorized-local ARCHIVE SESSION_REPO")
    os.umask(0o077)
    # Enter the new network namespace before the server can be extracted.
    if not os.environ.get("WIRE_OUTER_NS"):
        os.environ["WIRE_OUTER_NS"] = os.readlink("/proc/self/ns/net")
        os.execvp("unshare", ["unshare", "--user", "--map-root-user", "--net",
                              sys.executable, *sys.argv])
    if os.environ["WIRE_OUTER_NS"] == os.readlink("/proc/self/ns/net"):
        raise RuntimeError("Network namespace did not change")
    sp.run(["ip", "link", "set", "lo", "up"], check=True)
    if sp.check_output(["ip", "-o", "link", "show"]).count(b"\n") != 1:
        raise RuntimeError("Expected loopback alone")
    with tempfile.TemporaryDirectory(dir=os.environ["TMPDIR"], prefix="official.") as temp:
        root = Path(temp)
        (root / "home").mkdir()
        os.environ.update(HOME=str(root / "home"), TMPDIR=temp, BLOOD_OFFLINE="1",
                          BLOOD_CACHE_DIR=str(root / "cache"), BLOOD_CALLS="off",
                          BLOOD_TOOLCHAIN_AUTO="0", BLOOD_TOOLCHAIN="local")
        print("Wire", WIRE, "session", SESSION, flush=True)
        compile_clients(root, Path(sys.argv[3]).resolve())
        check(root, Path(sys.argv[2]).resolve())
    print("Disposable profile removed.", flush=True)


if __name__ == "__main__":
    main()
