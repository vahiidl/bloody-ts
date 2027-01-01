"""Loopback acceptance of the disposable file helper with ordinary user paths."""
import json
from pathlib import Path
import socket
import subprocess
import sys
import tempfile


def exchange(path, put, data, reject=False):
    key = b"fixture"
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen(1)
        listener.settimeout(8)
        request = dict(local=str(path), address="127.0.0.1:9987", port=listener.getsockname()[1],
                       key=key.decode(), size=len(data), put=put, replace=False)
        with subprocess.Popen([sys.argv[1], "--transfer"], stdin=subprocess.PIPE, stdout=subprocess.PIPE) as child:
            try:
                child.stdin.write(json.dumps(request).encode() + b"\n")
                child.stdin.flush()
                with listener.accept()[0] as stream, stream.makefile("rb") as reader:
                    stream.settimeout(5)
                    assert reader.read(len(key)) == key
                    if put:
                        assert reader.read(len(data)) == data
                    else:
                        stream.sendall(data)
                assert child.wait(timeout=8) == 0
                done = json.loads(child.stdout.readlines()[-1])
                assert done["done"] and bool(done["error"]) == reject, done["error"]
            finally:
                if child.poll() is None:
                    child.kill()


with tempfile.TemporaryDirectory() as folder:
    file = Path(folder) / "Round trip.txt"
    data = b"audio\x00chat" * 15000
    exchange(file, False, data)
    assert file.read_bytes() == data
    exchange(file, True, data)
    exchange(file, False, b"wrong", reject=True)
    assert file.read_bytes() == data and list(file.parent.iterdir()) == [file]
    print("PASS download, upload and refusal to overwrite")
