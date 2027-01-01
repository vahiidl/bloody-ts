# Blood TS3 driver

## Login status

**Bloody TS is an independent, unofficial project.** It has no TeamSpeak-issued
build signature of its own. Like every other third-party TS3 client
(ReSpeak/tsclientlib, TS3J, HoneyBBQ), it presents the public version signature
TeamSpeak ships with its official client so that an ordinary TS3 server accepts
`clientinit`. The command driver and the [voice package](voice/README.md) share a
TS3 connection. The desktop sends [voice controls](helper/README.md#voice-controls) to the helper after joining.
TeamSpeak 6 servers accept the same login for guests. Features that only the TeamSpeak 6 client has, such as streams, are missing.

### Version signature provenance

The SDK sends a fixed, published version triple in `clientinit`:

- `client_version=3.?.? [Build: 5680278000]`
- `client_platform=Linux`
- `client_version_sign=` the matching published signature
  (`Hjd+N58Gv3ENhoKmGYy2bNRBsNNgm5kpiaQWxOj5HN2DXttG6REjymSwJtpJ8muC2gSwRuZi0R+8Laan5ts5CQ==`)

The triple is a public constant taken verbatim from
[ReSpeak/tsdeclarations `Versions.csv`](https://github.com/ReSpeak/tsdeclarations/blob/master/Versions.csv)
(row `3.?.? [Build: 5680278000],Linux`). The server verifies the signature over
the version string and platform, so all three are sent exactly as published. The
far-future build number clears a server’s minimum-version check. This signature
is a published constant, not a per-user credential, and carries no myTeamSpeak
account. The [local identity](wire/private_files.blood) is shared across servers.

### License and terms note

This version signature was issued by TeamSpeak for its official client, not for
Bloody TS. Reusing it to connect is how the third-party clients above
interoperate, but it is contrary to TeamSpeak’s client terms of service and may
be restricted in some jurisdictions. Bloody TS is distributed clearly marked as
unofficial. Connect only to servers you are authorized to use.

### What is verified

In an [isolated TS3 server 3.13.9 check](wire/docs/REVIEW.md#combined-unsigned-check),
the client verified the server’s identity. The former local
`MissingVersionSignature` self-block is removed: the public path now builds and
emits a signed `clientinit`, confirmed by the SDK tests and the external
consumer checks. A separate [voice test](../benchmarks/voice) verified
login, membership and two-way channel audio on a local TS3 3.13.7 server.
The `MissingVersionSignature` result remains only as a defensive branch if no credential is supplied.

`ts3.run` combines the [session](session/README.md) and [wire](wire/README.md)
packages on a dedicated helper thread. The desktop launches this
[helper](helper/README.md) for TS3 chat and audio. Microphone capture requires explicit opt-in.

## Guest access and sign-in

**Guest connection is the primary path.** The SDK now builds a complete
guest `clientinit` (nickname, address, local identity, published version
signature). TeamSpeak server 3.13.7 accepted it in local tests with two guests exchanging room and private messages.

- **Guest identity.** The helper loads a single local identity, creating it on first use. The security-level challenge can trigger one retry before membership, pinned to the original verified server.
- **Server and channel passwords.** Connect and join may carry a canonical TS3 digest and an explicit remember preference. The desktop asks after a refusal. See the [helper protocol](helper/README.md) for storage and scope. No myTeamSpeak account is needed.
- **TS6.** Guest login, channels, people and permissions were checked on two
  official servers running 6.0.0-beta15 on 31 December 2026. These servers
  acknowledge `clientek` with the negotiated keys and name identities by a
  SHA-256 digest (44 characters). Chat, voice and file transfer were not
  tried there. Accounts, communities and streams are not supported.

### What TeamSpeak documents for its own clients

On TS3 servers that admit guests, a nickname and address can be used
without signing in to myTeamSpeak. The client still uses a
[local identity for permissions](https://support.teamspeak.com/hc/en-us/articles/360002712398-How-does-TeamSpeak-3-user-authentication-work).
The server can impose [access restrictions](https://support.teamspeak.com/hc/en-us/articles/360002711657-How-can-I-restrict-access-to-my-TeamSpeak-3-Servers)
and a [minimum identity security level](https://support.teamspeak.com/hc/en-us/articles/360002713758-Im-trying-to-connect-to-my-TeamSpeak-3-server-but-it-says-Could-not-validate-client-identity).

TeamSpeak’s [TS6 getting-started guide](https://www.teamspeak.com/en/support/get-started/)
and [staff explanation](https://community.teamspeak.com/t/allow-using-the-client-without-myteamspeak/62629/2)
describe myTeamSpeak sign-in for the official TS6 beta client. That
client requirement does not establish a universal TS6 server rule.
[Cross-version access](https://support.teamspeak.com/hc/en-us/articles/360002743677-Can-TS3-and-or-the-app-connect-to-TeamSpeak-6)
depends on server configuration. TeamSpeak issues no build signature for
Bloody TS; instead the SDK presents the published official version signature
(see [version signature provenance](#version-signature-provenance)).

## Focused offline acceptance

From this directory on Linux x86-64, use the toolchain and libraries below,
Bash, iproute2 and util-linux with unprivileged user and network namespaces.
The check requires that the namespace contain only a down loopback interface.
It uses no credentials, network peers, relay or running desktop.

```sh
(
  set -eu
  scratch=$(mktemp -d "${TMPDIR:?set TMPDIR to a scratch directory}/sdk-check.XXXXXX")
  trap 'rm -rf -- "$scratch"' EXIT
  mkdir "$scratch/home"
  tool=$(dirname "$(command -v blood)")
  env -i HOME="$scratch/home" TMPDIR="$scratch" PATH="$tool:/usr/bin" \
    BLOOD_CACHE_DIR="$scratch/cache" unshare -Urn ./acceptance
)
```

1. The [external example](tests/consumer/main.blood) builds against the
   original packages. It checks endpoint and operator pin input, cancels
   before dialing, then passes synthetic public identity fields to
   `ts3session.awaiting_clientinit`. It expects the `.Queued` result and a
   `clientinit` carrying the published version string and signature, with no
   disconnected event.
2. In a separate temporary workspace, [driver cases](tests/proof.in) call
   `ts3.run` with the existing socket-free wire fixture reporting a fixed
   pin. A mismatch fails identity verification. Only this staged session
   lacks the application signature. A match reaches that guard. The fixture fails on any attempt to submit bytes. This
   simulates the state after identity proof and never verifies a real key.
3. The [command walkthrough](tests/walkthrough.in) starts after the existing
   session test setup at each marked boundary. It consumes synthetic
   plaintext notifications through public calls, checks membership and
   both join orders, sends and receives room, direct and server text,
   handles a permission error, rejects stale replies and disconnects.
   Its synthetic acceptance of commands exercises the session contract
   alone, after the signed `clientinit` is emitted.

Exit zero means those offline checks passed. See the [package provenance,
licenses and remaining acceptance steps](docs/REVIEW.md#offline-consumer-acceptance).

## Build and test offline

Use Linux x86-64, Blood 0.0.30, a host C toolchain and the existing OpenSSL
3 or later, libsodium and Libgcrypt development libraries. This checkout
was tested with OpenSSL 4.1.1, libsodium 1.0.22 and Libgcrypt 1.12.4.
The combined tests use Python 3.10+ and its standard library. See the [dependency
inventory](wire/docs/SOURCES.md) and [session notices](session/docs/licenses).
Run from this directory with a fresh scratch directory.

```sh
command -v blood
D=$(mktemp -d "${TMPDIR:?set TMPDIR to a scratch directory}/blood-driver.XXXXXX")
mkdir "$D/home"
export HOME="$D/home" TMPDIR="$D" BLOOD_CACHE_DIR="$D/cache"
export XDG_CONFIG_HOME="$HOME/config" XDG_CACHE_HOME="$HOME/cache" XDG_DATA_HOME="$HOME/data"
./build "$D/out"
./test "$D/out"
```

The build produces `bloody-ts-helper` and `check-ts3-driver`, a separate
public API consumer. The latter checks validation, pre-dial
cancellation and the signed `clientinit` build. Exit 0 from that consumer means these checks
passed. The test command also builds and runs this consumer. It selects
socket-free package tests, then stages an in-memory wire fixture under the
output directory for driver and subprocess pipe tests. Only the staged
process receives valid test endpoints. The standalone wire test script and
unfiltered workspace tests include socket cases and are outside this run.
Remove the scratch directory after the run.

## Helper integration

Use [the external consumer](tests/consumer/main.blood) and
[its manifest](tests/consumer/package.blood) as the wiring example. Add
`driver`, `wire`, `session` and your helper package as workspace members.
The helper depends on `ts3` and `wire` with `allow_ffi: true` and declares
`ffi: Ffi {}`. Supply `std.sys.Host`, `std.os.Libc`, `wire.Native` and a
layer implementing `ts3.Helper`.

Call `ts3.run(connect: [u8], pin: str) -> ts3.Outcome` once per generation.
The call blocks until termination. Never run it on the UI thread.
Use one complete UTF-8 helper connect object without LF, for example

```json
{"op":"connect","session":7,"name":"Local","address":"127.0.0.1:9987"}
```

The endpoint must be canonical numeric IPv4 with port or bracketed IPv6
with port, for example `[::1]:9987`. No DNS, scope ID or default port.
Supply a separate trusted operator pin, exactly 64 lowercase hexadecimal
characters representing SHA-256 of the server's canonical DER identity.
Never derive it from the incoming connection or accept it in the frame.
The wire verifies identity. Boundary validation only checks syntax.

The helper layer owns bounded, nonblocking I/O. All three calls must
return immediately and must not reenter the driver.

* `cancelled() -> bool` includes EOF and explicit cancellation, independent
  of the request queue. The driver polls between wire operations. `run` uses
  a 5 ms sleep per turn. The desktop helper uses `run_with_wake` and
  provides a nonblocking `Wake.input_fd()` callback. It returns -1 when
  busy or the input descriptor when idle. At a quiet packet boundary the
  driver waits for UDP or pipe input until the next keepalive. Synchronous wire work and scheduling can add
  latency. The sleep bound does not guarantee real-time cancellation.
* `request() -> Option<std.bytes.Bytes>` transfers at most one complete
  helper request per turn, up to 1 MiB excluding LF.
  Return None when idle. Provide send, join and disconnect requests for
  the bound generation. Other generations are ignored. Drain or discard
  old inputs before starting a fresh generation.
* `event(json: str) -> bool` accepts a borrowed helper event without LF.
  Copy it into a bounded queue before returning true. False ends the run.
  Reserve capacity for a final disconnected event. The driver attempts
  it once after closing and releasing the connection, even if a previous
  event failed. No retry or asynchronous callback follows return.

The other request shapes also use one frame each.

```json
{"op":"join","session":7,"id":1,"room":4}
{"op":"send","session":7,"id":2,"kind":"room","target":"4","body":"hello"}
{"op":"disconnect","session":7}
```

Wait for connected and allow one pending operation. Use fresh positive
request IDs. Direct targets are opaque roster UIDs and server targets
are empty strings. See [message limits](session/README.md#messaging-and-limits).

`Outcome.session` identifies the generation. A missing or unreadable
generation returns zero with no callback. `Outcome.error` carries a
sanitized explanation, empty on ordinary cancellation or disconnect.
`Outcome.terminal_delivered` records acceptance of the final event.
Use the result as fallback when the sink fails. Never infer a successful
send from shutdown. Retain unresolved drafts as unknown.

The driver owns one held ordinary command on backpressure. It never
reuses a connection, held bytes, timer or callback across runs. Provide
a fresh nonzero session ID and fresh helper queues per call. Monotonic
clocks govern deadlines. Wall time is used only for message timestamps.
The session alone publishes connected after confirmed membership.

The desktop app launches this helper for TeamSpeak servers. The test relay remains a separate mode.
See the [desktop handoff](helper/README.md) for mode
selection, trusted input, pipe scheduling, deadlines and terminal errors.
See [review evidence and source pins](docs/REVIEW.md).
