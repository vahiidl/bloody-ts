# Blood TS3 wire

Linux x86-64, Blood 0.0.30. This package implements the modern TS3 UDP
command transport through pinned identity verification, key negotiation
and reliable command delivery. It has no client version signature. The
combined unsigned client stops locally at the application credential gate.
See [what ran](docs/REVIEW.md) for official 3.13.9 and synthetic results.

## Build and test

Use an isolated HOME and TMPDIR under a fresh task directory. The scripts
need the local Blood compiler, a C compiler and system headers and libraries
for OpenSSL 3 or later, libsodium and Libgcrypt with EAX. The peer uses
Python 3.11+, cryptography with deterministic ECDSA support, PyNaCl and
the system Nettle 9 ABI. No package fetch is required.

```sh
command -v blood
D=$(mktemp -d "${TMPDIR:?set TMPDIR to a scratch directory}/blood-wire.XXXXXX")
mkdir "$D/home"
export HOME="$D/home" TMPDIR="$D" BLOOD_CACHE_DIR="$D/cache"
./test "$D/out"
```

`./build "$D/out"` alone builds an external consumer, wire-probe, against
production trust. It accepts a loopback UDP port and an expected server
pin. Exit 4 means verified proof awaiting clientinit, 1 means failure and
0 requires a keyed acknowledgment. No login is supplied. The synthetic
peer and its alternate root exist only in the isolated test build.
The official test is a separate opt-in procedure documented in REVIEW.
Remove the scratch directory after the run.

## Consumer contract

Add wire to the caller's Blood workspace. The calling package needs
`Dep {name:"wire",source:.Path {path:"../wire"},allow_ffi:true}` and
`ffi: Ffi {}`. See [the combined consumer](tests/combined.in) for service
wiring and cleanup. Keep calls serialized on one owner thread.

- Bind each linear Connection to one nonzero session generation. Call
  `open(host,port,pin)` with a bare numeric address, then regularly call
  `tick(mut c)`. Read `state(c)` and the sanitized `error(c)`. Never rebind
  or replay pending commands across connections. Init4 uses the canonical
  IP text from the same parsed socket address. If that text plus the
  escaped identity and nonce exceeds the 500-byte packet budget, open
  fails locally before dialing.
- The mandatory pin is the 64 lowercase hex characters of SHA-256 over
  the decoded, canonical TS3 DER public P-256 identity (omega). Obtain it
  via a trusted operator channel. It differs from the TS3 UID, which uses
  base64 of SHA-1 over the base64 identity. There is no trust-on-first-use.
- Handshaking has a 15 second total budget including key confirmation.
  Pinned proof and a public clientek ACK yield AwaitingClientInit.
  `server_pin(c)`, `uid(c)` and `key_offset(c)` expose only public metadata.
  Ask the session layer once for its authorized application login. On
  MissingVersionSignature close immediately. A client signature issued to
  Bloody TS for its actual version and platform is still required.
- `send_clientinit(mut c, bytes)` accepts one restricted login in this state
  only. The session owns signature authorization. The wire validates the
  session grammar, offset and optional canonical password digest, and encrypts the packet.
  No ordinary traffic is allowed until fresh keyed confirmation.
  Secure can also result from a directly keyed clientek ACK, which was
  seen only in a fixture. The unsigned session driver requires the
  AwaitingClientInit path and fails closed on other transitions.
- On Secure after authorized submission, notify the session before
  draining `receive(mut c) -> Option<std.bytes.Bytes>`. After authenticated
  initserver, bind `set_client_id(mut c,id)` before further sends. Reject a
  zero or conflicting ID. Only the session can publish application readiness.
  Transport acknowledgments never confirm a chat message.
- `send(mut c, command: [u8]) -> bool` borrows one complete command and
  copies it only on acceptance. Use ASCII letters, digits or underscores
  in the verb. Handshake and login verbs are reserved, including clientinit.
  Identical ordinary messages may be sent intentionally. Each direction holds at most 16 logical
  commands, each 1–65536 bytes of UTF-8 excluding raw CR, LF and NUL.
  Keep a single generation-bound pending buffer on temporary backpressure.
  Receive overflow terminates the connection. Reliable streams maintain
  independent ordering, with 16 packets of lookahead, at most 256 fragments
  per command, a 30-second budget per unresolved gap and a separate
  30-second limit per incomplete command. Duplicates more than 16 IDs
  behind are ignored. After the license passes verification, an exact
  repeat of its final datagram on this connection can elicit the original
  ACK up to ten times within 30 seconds of first receipt. This does not
  extend the setup or idle deadline. Outgoing normal commands use
  selective repeat in a 16-packet window. Inbound QuickLZ level 1 supports
  independent blocks. Outbound commands use uncompressed fragments.
- `close(mut c)` is idempotent. With a secure, idle stream and assigned ID
  it sends a best-effort encrypted clientdisconnect. Cancellation discards
  queued commands. Always call `release(move c)` once, even after failure
  or close. A release alone aborts the socket. Each open loads the shared identity using
  the environment and filesystem services provided by `std.sys.Host`.
  Only a missing file permits creation. Private signing and ephemeral
  key buffers are wiped on completion or teardown. See the [app guide](../../README.md#identity-and-passwords)
  and the [INI encoding specification](https://github.com/ReSpeak/tsdeclarations/blob/master/ts3protocol.md#45-importingdeobfuscating-identities-from-the-teamspeak3-client).

Scope excludes DNS, legacy pre-3.1 handshakes,
file transfer and ServerQuery. The [voice package](../voice/README.md) uses
the optional media queue in this transport. Only the credential-free path
has been tested against the official server. [Sources and licenses](docs/SOURCES.md)
describe the FFI boundary and public interoperability data.
