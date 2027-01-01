"""Independent deterministic TS3 peer. No server, network or identity input."""
import base64
import ctypes as C
import hashlib
import hmac
from pathlib import Path
import socket
import struct
import subprocess
import sys
import time
import unittest

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from nacl import bindings as ed

OUT = Path(sys.argv.pop(1)) if __name__ == "__main__" else None
if sys.platform == "linux":
    NETTLE = C.CDLL("libnettle.so.9")
else:
    from Crypto.Cipher import AES
    NETTLE = None
BOOT = b"c:\\windows\\system\\firewall32.cpl"
INIT = b"TS3INIT1\x00e"
EPOCH = 1356998400
BETA = bytes(range(54))
SERVER = ec.derive_private_key(123456789, ec.SECP256R1())
SIGN = ec.ECDSA(hashes.SHA256(), deterministic_signing=True)


def eax(kn, header, data, encrypt):
    if NETTLE is None:
        cipher = AES.new(kn[:16], AES.MODE_EAX, nonce=kn[16:], mac_len=8)
        cipher.update(header)
        ciphertext, tag = cipher.encrypt_and_digest(data)
        return tag, ciphertext
    # Nettle 9, distinct from production's Libgcrypt EAX.
    ctx = (C.c_uint64 * 256)()
    output = C.create_string_buffer(len(data))
    tag = C.create_string_buffer(16)
    NETTLE.nettle_eax_aes128_set_key(ctx, kn[:16])
    NETTLE.nettle_eax_aes128_set_nonce(ctx, C.c_size_t(16), kn[16:])
    NETTLE.nettle_eax_aes128_update(ctx, C.c_size_t(len(header)), header)
    transform = NETTLE.nettle_eax_aes128_encrypt if encrypt else NETTLE.nettle_eax_aes128_decrypt
    transform(ctx, C.c_size_t(len(data)), output, data)
    NETTLE.nettle_eax_aes128_digest(ctx, tag)
    return tag.raw[:8], output.raw


def key(meta, iv):
    if iv is None:
        return BOOT
    prefix = b"0" if len(meta) == 3 else b"1"
    digest = hashlib.sha256(prefix + bytes([meta[-1] % 16]) + bytes(4) + iv).digest()
    return bytes(x ^ y for x, y in zip(meta[:2], digest)) + digest[2:]


def packet(seq, flags, body, iv=None):
    meta = struct.pack(">HB", seq, flags)
    tag, out = eax(key(meta, iv), meta, body, True)
    return tag + meta + out


def decrypt(d, iv=None):
    meta = d[8:13]
    if NETTLE is None:
        kn = key(meta, iv)
        cipher = AES.new(kn[:16], AES.MODE_EAX, nonce=kn[16:], mac_len=8)
        cipher.update(meta)
        return (*struct.unpack(">HHB", meta), cipher.decrypt_and_verify(d[13:], d[:8]))
    tag, data = eax(key(meta, iv), meta, d[13:], False)
    assert hmac.compare_digest(tag, d[:8])
    return (*struct.unpack(">HHB", meta), data)


def arm(data):
    return base64.b64encode(data).replace(b"/", b"\\/")


def fields(line):
    return {k: base64.b64decode(v.replace(b"\\/", b"/"), validate=True)
            for kv in line.split()[1:] for k, v in [kv.split(b"=", 1)] if k not in (b"ot", b"ip")}


def integer(x):
    octets = x.to_bytes((x.bit_length() + 8) // 8, "big")
    return bytes([2, len(octets)]) + octets


def der():
    numbers = SERVER.public_key().public_numbers()
    body = bytes([3, 2, 7, 0, 2, 1, 32]) + integer(numbers.x) + integer(numbers.y)
    return bytes([48, len(body)]) + body


def point(d):
    assert d[0] == 48 and len(d) == d[1] + 2
    y = 11 + d[10]
    nums = ec.EllipticCurvePublicNumbers(int.from_bytes(d[11:y]), int.from_bytes(d[y+2:]), ec.SECP256R1())
    return nums.public_key()


def scalar(n):
    return n.to_bytes(32, "little")


def base(n):
    return ed.crypto_scalarmult_ed25519_base_noclamp(scalar(n))


def license_data(case):
    # Work on known synthetic private scalars. Production uses public points only.
    private = scalar(314159)
    chain = bytearray([1])
    for n, kind in [(101, 2), (103, 32)]:
        end = 1 if case == "expired" else 2400000000
        stamp = struct.pack(">BII", kind, 2 if kind == 32 else 0, end)
        block = base(n) + stamp + (b"\x00\x00\x00\x00\x20private\x00" if kind == 2 else b"")
        if case == "point":
            block = bytes(32) + block[32:]
        chain += b"\x00" + block
        factor = bytearray(hashlib.sha512(block).digest()[:32])
        factor[0] &= 248
        factor[31] = 64 | (factor[31] & 63)
        private = ed.crypto_core_ed25519_scalar_add(private, ed.crypto_core_ed25519_scalar_mul(scalar(n), bytes(factor)))
    return bytes(chain), private


def start(sock, case, captured=None):
    d, peer = sock.recvfrom(1024)
    host = "::1" if case.startswith("v6") else "127.0.0.1"
    assert peer[0] == host
    sock.connect(peer)
    assert d[:13] == INIT + b"\x00\x00\x88" and len(d) == 34 and d[17] == 0
    assert abs(int.from_bytes(d[18:22])-time.time()) < 60
    assert 0 < int.from_bytes(d[13:17]) < int(time.time()) - EPOCH + 120
    cookie = bytes(range(16)) + d[22:26][::-1]
    sock.send(INIT + b"\x88\x01" + cookie)
    assert sock.recv(1024) == d[:17] + b"\x02" + cookie
    level = 100001 if case == "cost" else 7
    offer = (19).to_bytes(64) + (257).to_bytes(64) + level.to_bytes(4) + bytes(range(100))
    sock.send(INIT + b"\x88\x03" + offer)
    if case == "cost":
        return
    answer = sock.recv(1024)
    assert len(answer) <= 500
    assert answer[:314] == d[:17] + b"\x04" + offer + pow(19, 2**level, 257).to_bytes(64)
    assert answer[314:].startswith(b"clientinitiv ") and answer.endswith(b"ot=1 ip=" + host.encode())
    identity = fields(answer[314:])
    license, private = license_data(case)
    proof = SERVER.sign(license + (b"!" if case == "proof" else b""), SIGN)
    msg = (b"initivexpand2 l=" + arm(license) + b" beta=" + arm(BETA) + b" omega=" + arm(der())
           + b" ot=1 proof=" + arm(proof) + b" tvd time=1790000000")
    if case == "reversed":
        msg = msg.replace(b"time=1790000000", b"time=1790000001")
    frames = [packet(i, 0x12, part) for i, part in enumerate([msg[:250], msg[250:]])]
    order = [1, 0] if case == "reversed" else [0, 1]
    if case == "single":
        assert len(msg) <= 489
        frames, order = [packet(0, 2, msg)], [0]
    for ack_id, seq in enumerate(order):
        sock.send(frames[seq])
        response = sock.recv(1024)
        assert decrypt(response) == (ack_id, 0, 6, seq.to_bytes(2))
        if captured is not None:
            captured[seq] = (frames[seq], response)
    if case in ("proof", "pin", "expired", "point"):
        return
    seq, cid, flags, ek = decrypt(sock.recv(1024))
    assert (seq, cid, flags) == (1, 0, 0x22)
    assert ek.startswith(b"clientek ")
    values = fields(ek)
    point(identity[b"omega"]).verify(values[b"proof"], values[b"ek"] + BETA, SIGN)
    shared = ed.crypto_scalarmult_ed25519_noclamp(private, values[b"ek"])
    digest = hashlib.sha512(shared).digest()
    return bytes(x ^ y for x, y in zip(digest, identity[b"alpha"] + BETA))


class Loopback(unittest.TestCase):
    def run_peer(self, case):
        path = OUT / ("wire-probe" if case == "root" else "fixture/wire-probe")
        pin = "0"*64 if case == "pin" else hashlib.sha256(der()).hexdigest()
        ipv6 = case.startswith("v6")
        with socket.socket(socket.AF_INET6 if ipv6 else socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.bind(("::1" if ipv6 else "127.0.0.1", 0))
            sock.settimeout(3)
            args = [path, str(sock.getsockname()[1]), pin]
            if case != "root":
                args.append(case)
            proc = subprocess.Popen(args, stderr=subprocess.PIPE)
            try:
                iv = start(sock, case)
                if iv:
                    self.traffic(sock, case, iv)
                _, err = proc.communicate(timeout=18 if case == "root" else 4)
                if case == "root":
                    self.assertIn(b"Encrypted clientek acknowledgment timeout", err)
                elif case == "cost":
                    self.assertIn(b"Invalid or unsupported", err)
                elif case in ("proof", "pin", "expired", "point"):
                    self.assertIn(b"Server authentication failed", err)
                else:
                    self.assertEqual(proc.returncode, 0, err)
                    return
                self.assertEqual(proc.returncode, 1, err)
            finally:
                if proc.poll() is None:
                    proc.kill()
                proc.communicate()

    def confirm_login(self, sock, iv):
        # Even a negotiated clientek ACK only opens the login step.
        seq, cid, flags, login = decrypt(sock.recv(1024), iv)
        self.assertEqual((seq, cid, flags), (2, 0, 34))
        self.assertTrue(login.startswith(b"clientinit client_nickname=Private\\sFixture "))
        sock.send(packet(1, 6, b"\x00\x02", iv))

    def traffic(self, sock, case, iv):
        if case in ("direct", "root", "v6compact", "v6expanded"):
            sock.send(packet(0, 6, b"\x00\x01", iv))
            if case != "root":
                self.confirm_login(sock, iv)
            return
        # The public bootstrap acknowledgment observed on 3.13.9.
        sock.send(packet(0, 6, b"\x00\x01"))
        first = sock.recv(1024)
        seq, cid, flags, login = decrypt(first, iv)
        self.assertEqual((seq, cid, flags), (2, 0, 34))
        self.assertTrue(login.startswith(b"clientinit client_nickname=Private\\sFixture "))
        # Neither bootstrap tags nor a different IV may confirm this command.
        sock.send(packet(1, 6, b"\x00\x02"))
        sock.send(packet(1, 6, b"\x00\x02", bytes(64)))
        self.assertEqual(sock.recv(1024), first)
        sock.send(packet(1, 6, b"\x00\x02", iv))
        segments = [sock.recv(1024) for _ in range(3)]
        for idx, d in enumerate(segments):
            n, cid, flags, payload = decrypt(d, iv)
            self.assertEqual((n, cid, flags), (idx+3, 17, [50, 34, 50][idx]))
            self.assertEqual(payload, b"a" * [487, 487, 16][idx])
        for n in (3, 5):
            sock.send(packet(n, 6, n.to_bytes(2), iv))
        self.assertEqual(sock.recv(1024), segments[1])
        sock.send(packet(4, 6, b"\x00\x04", iv))
        for seq in (6, 7):
            self.assertEqual(decrypt(sock.recv(1024), iv),
                             (seq, 17, 34, b"sendtextmessage targetmode=3 msg=clientinit\\sclientek"))
            ack_id = seq.to_bytes(2)
            sock.send(packet(seq, 6, ack_id, iv))
        # Command 0 and 1 already carried the license. Each stream has its
        # own sequence and fragmented, duplicated and delayed packets.
        bad = packet(2, 2, b"forged", iv)
        sock.send(bytes([bad[0] ^ 1]) + bad[1:])
        for n, f, body in [(3, 2, b"normal-two"), (3, 2, b"normal-two"),
                           (1, 3, b"low-two"), (0, 3, b"low-one"),
                           (2, 2, b"normal-one"), (2, 2, b"normal-one")]:
            sock.send(packet(n, f, body, iv))
            _, cid, kind, ack = decrypt(sock.recv(1024), iv)
            self.assertEqual((cid, kind, ack), (17, f+4, n.to_bytes(2)))
        triple = int.from_bytes(b"abc", "little")
        slot = (triple ^ (triple >> 12)) & 4095
        compressed = (bytes([0x45, 18, 15]) + struct.pack("<I", 0x80000040)
                      + b"abcdef" + struct.pack("<H", (slot << 4) + 4) + b"ghi")
        sock.send(packet(4, 0x52, compressed[:9], iv))
        sock.send(packet(5, 0x12, compressed[9:], iv))
        for seq in (4, 5):
            _, cid, kind, ack = decrypt(sock.recv(1024), iv)
            self.assertEqual((cid, kind, ack), (17, 6, seq.to_bytes(2)))
        self.assertEqual(decrypt(sock.recv(1024), iv), (8, 17, 34, b"clientdisconnect"))

    def test_license_ack_recovery(self):
        previous = None
        for case in ("normal", "reversed", "single"):
            with self.subTest(case=case), socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
                sock.bind(("127.0.0.1", 0))
                sock.settimeout(2)
                args = [OUT / "fixture/wire-probe", str(sock.getsockname()[1]),
                        hashlib.sha256(der()).hexdigest(), "retry"]
                proc = subprocess.Popen(args, stderr=subprocess.PIPE)
                try:
                    captured = {}
                    iv = start(sock, case, captured)
                    n = len(captured)
                    final, original = captured[n-1]
                    # Lose only the original final ACK. Wait for its exact
                    # replacement before acknowledging clientek.
                    sock.send(final)
                    self.assertEqual(sock.recv(1024), original)
                    sock.send(packet(0, 6, b"\x00\x01", iv))
                    self.confirm_login(sock, iv)
                    if previous is not None:
                        self.assertNotEqual(previous, final)
                        sock.send(previous)
                    previous = final
                    if n > 1:
                        sock.send(captured[0][0])
                    # Same ID, valid public encoding, different content.
                    sock.send(packet(n-1, final[10], b"changed"))
                    sock.send(final[:-1])
                    sock.send(final + b"!")
                    sock.send(bytes([final[0] ^ 1]) + final[1:])
                    # A keyed command acts as a barrier. No unrelated ACK,
                    # changed key or sequence advance may precede it.
                    sock.send(packet(n, 2, b"one", iv))
                    self.assertEqual(decrypt(sock.recv(1024), iv), (n, 0, 6, n.to_bytes(2)))
                    for _ in range(9):
                        sock.send(final)
                        self.assertEqual(sock.recv(1024), original)
                    sock.send(final)
                    sock.send(packet(n+1, 2, b"end", iv))
                    self.assertEqual(decrypt(sock.recv(1024), iv), (n+1, 0, 6, (n+1).to_bytes(2)))
                    _, err = proc.communicate(timeout=3)
                    self.assertEqual(proc.returncode, 0, err)
                finally:
                    if proc.poll() is None:
                        proc.kill()
                    proc.communicate()

    def test_login_and_reliability(self):
        self.run_peer("reliable")

    def test_ipv6_canonical_address(self):
        for case in ("v6compact", "v6expanded"):
            with self.subTest(case=case):
                self.run_peer(case)

    def test_authenticated(self):
        self.run_peer("direct")

    def test_production_does_not_trust_synthetic_root(self):
        self.run_peer("root")

    def test_rejections(self):
        for case in ("cost", "proof", "pin", "expired", "point"):
            with self.subTest(case=case):
                self.run_peer(case)


if __name__ == "__main__":
    unittest.main()
