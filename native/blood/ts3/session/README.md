# Blood TS3 session

A capability-free Blood 0.0.30 package for the voice client's command layer.
There is no socket, audio, account access, general command interface or
ServerQuery endpoint. The wire package owns UDP and cryptography. The
session builds `clientinit` using the [published official version signature](../README.md#version-signature-provenance).
Bloody TS has no signature of its own. This package tests that command in memory.

## Build and run

From this directory on Linux x86-64, use a fresh scratch directory and the
Blood toolchain on PATH. The test script runs check, lint, release tests,
then builds and runs a separate consumer of the public interface.

```sh
command -v blood
D=$(mktemp -d "${TMPDIR:?set TMPDIR to a scratch directory}/session.XXXXXX")
mkdir -p "$D/home"
export HOME="$D/home" TMPDIR="$D" BLOOD_CACHE_DIR="$D/cache"
export XDG_CONFIG_HOME="$HOME/config" XDG_CACHE_HOME="$HOME/cache" XDG_DATA_HOME="$HOME/data"
export BLOOD_CALLS=off BLOOD_TOOLCHAIN_AUTO=0 BLOOD_TOOLCHAIN=local BLOOD_OFFLINE=1
./test "$D/out"
blood test --release -k 'helper to TS3 command'
```

The last command selects the positive helper → command → helper integration
test. `./build "$D/out"` alone builds `check-ts3-session`. Exit 0 from that
consumer verifies the queued login without sending a packet. Delete the fresh
scratch directory after testing.

## Driver contract

Use the library as a workspace member. From a sibling package declare
`Dep { name: "ts3session", source: .Path { path: "../session" }, caps: [] }`.
The standalone workspace here includes a consumer example. In an enclosing
workspace run Blood from the driver's directory. The driver owns the wire
dependency, its FFI permission, clocks, framing, thread serialization and
connection cleanup.

1. Keep one `ts3session.new()` per helper. Give `helper(mut s, data: [u8])`
   a complete UTF-8 [helper request](../helper/README.md) without LF.
   False means fatal input or overflow. Stop the helper, closing any wire.
   Drain `take_event(mut s) -> Option<str>` in order and add one LF per event.
   A new nonzero `generation(s)` requests a new wire for `address(s)`. Bind
   that generation permanently. Validate host, port and expected server pin
   before opening. Never derive trust from a peer's display name.
2. On the bound wire's transition to `.AwaitingClientInit` after identity
   proof call `awaiting_clientinit(mut s, g, Identity {pin,uid,key_offset}) -> Login`
   once. The bootstrap ACK gives no fresh key confirmation. Do not wait
   for Secure to prepare the login. Use the verified server identity
   from `wire.server_pin(c)` (64 lowercase SHA256 hex characters), local
   `wire.uid(c)` (base64 SHA1 public identity UID) and `wire.key_offset(c)`.
   Only `.Queued` prepares a login. `.Stale` ignores an inactive or repeated
   callback. `.InvalidIdentity` and `.MissingVersionSignature` terminate
   locally. Application credentials are separate from all three inputs.
3. On `.Queued`, use
   `take_clientinit(mut s,g) -> Option<std.bytes.Bytes>` once. Verify the
   binding and `.AwaitingClientInit` again, then call
   `wire.send_clientinit(mut c, bytes)` once. Only on acceptance call
   `submitted(mut s,g)` immediately. Discard the buffer. A missing login,
   refused submission or failed handoff requires `lost(mut s,g)` and
   teardown. Never retry a login or pass it to ordinary `wire.send`.
4. Wait for the same wire to transition to `.Secure` after submission.
   Call `secure(mut s,g) -> bool` before draining even the first command.
   Early, duplicate and stale callbacks return false and cannot advance
   setup. A false result on the expected transition requires teardown.
   Calling `receive` for the active generation before confirmation closes
   it. Keep ticking throughout. Secure alone emits no connected event.
5. Drain wire's authenticated, reassembled UTF-8 commands, preserving
   Command and CommandLow order independently. Supply exactly one payload
   per `receive(mut s, g, bytes: [u8], unix_seconds: i64)`, with no raw LF,
   CR or NUL. The session consumes synchronously. After each call, on the
   first `client_id(s) -> Option<u16>`, immediately call
   `wire.set_client_id(mut c, id)` before any further sends. On conflict
   or failure call `lost(mut s, g)` and close. A usable roster requires
   initserver, the channel list terminator, the local user with matching
   UID and channel, and valid channel references for all visible users.
   `ready(s)` and the connected event signal this point.
6. Only after membership, `take_command(mut s) -> Option<std.bytes.Bytes>`
   transfers one ordinary command to the driver. Before each send attempt,
   including retries, check `channel_current(mut s,g)`. On false, discard the
   buffer and deliver pending events. The server may have moved the selected
   person or changed the channel while the transport was busy. Call `wire.send(mut c, bytes)`
   only if still bound and Secure. On false retain that single buffer through
   backpressure while servicing deadlines. On true call `submitted(mut s,g)`
   immediately and drop the buffer. Tear down on failed handoff. A packet
   ACK never produces a helper receipt.
7. Call `tick(mut s, g, monotonic_ns: u64)` immediately on activation, after
   dispatching each request, and regularly even when blocked. Setup has a
   single 30-second budget across proof, login, key confirmation and
   membership. A text message, including any recipient lookup, gets the
   same 30 seconds as the wire for retransmission. Other operations have
   10 seconds from their first tick.
   Supply Unix seconds separately for event timestamps. Use `cancel(mut s,g)`
   for explicit cancellation and `lost(mut s,g)` on wire failure or closure.
   Disconnect is immediate local teardown. It does not wait for a server
   reply. Whenever generation changes or becomes zero, discard held bytes,
   close the old wire and always `wire.release(move c)`. Never relabel a
   connection, reuse a generation, reconnect or replay automatically.
   An unresolved operation gets disconnected alone. Preserve the draft
   with unknown outcome.

### Messaging and limits

A peer target is the exact opaque UID from this server's roster, formed
from pin and public UID. Resolution to a transient client ID happens at
dispatch. Direct replies target the sender UID. Room targets are the
canonical decimal joined channel ID. Server targets are empty. Only
visible, unambiguous people can be addressed. The roster carries parent IDs, sibling order and channel password flags.
Connect and join accept optional password digests. See the [helper protocol](../helper/README.md).
Conflicting identities, unresolvable membership and untrusted senders
terminate the generation. Both local and peer UIDs must be canonical
Base64 for exactly 20 bytes, including zero unused bits (RFC 4648 §3.5).
Self echoes are ignored only when the UID is absent or matches the local
identity. An explicit conflict closes the session.

One operation can be pending per session. A matching `error id=0` with
the request's `return_code` confirms acceptance. Joining also requires
the matching self move, in either order. Errors report a numeric code
and a fixed permission message when applicable. Server-supplied diagnostic
text is never forwarded. No delivery receipt from a recipient is implied.

If the self move arrives first, the session validates every membership
change immediately and holds roster and text events until the tagged
success. Consecutive roster changes coalesce until a message uses that
roster. The first roster carries the join request ID. Each message follows
the roster that validated its author, even if the author subsequently left,
changed names or had their numeric ID reassigned. Later rosters carry no
request ID. The driver must drain events in order. Duplicate moves to the
same room and repeated receipts do not repeat a confirmation. Equal text
payloads can represent separate messages. Wire owns packet deduplication.

If a rejection contradicts a self move, the session closes. Loss,
cancellation, timeout, invalid membership and overflow also discard the
entire unpublished history. A rejection before the move returns a failed
event and leaves the existing membership intact.

Wire queues must cap each direction at 16 complete commands, 65,536 bytes
each after decompression. Receive overflow requires `lost`. This layer
limits its outbox to 16, parses up to 512 rows and 256 fields per row,
retains 512 channels, 1,024 visible users, 65,536 generation IDs per
helper and 65,536 request IDs per generation. It reserves one of 16 event
slots for disconnection. Published and held events share the other 15
slots, including the pending roster. Helper records are limited to 1 MiB and message
bodies to 1,024 UTF-8 bytes. Blank messages and unsupported control
characters are rejected. No truncation.

## Evidence and prerequisites

* [ReSpeak protocol notes](https://github.com/ReSpeak/tsdeclarations/blob/master/ts3protocol.md)
  §§1.8–1.11, 3.3–3.5, 4.2 and 4.8 describe packet boundaries and ACKs,
  client identification, bootstrap, UIDs and channel visibility. These
  are community interoperability notes under MIT or Apache-2.0. They
  describe a TeamSpeak-issued version signature. See [provenance and terms](../README.md#license-and-terms-note).
* [TeamSpeak FAQ 360002711618](https://support.teamspeak.com/hc/en-us/articles/360002711618)
  distinguishes the separate SDK ecosystem from ordinary clients and
  servers. The plugin SDK requires the vendor client.
  [Licensing FAQ](https://support.teamspeak.com/hc/en-us/articles/26033788383261),
  [business SDK](https://www.teamspeak.com/en/solutions/business-sdk/) and
  [downloads](https://www.teamspeak.com/en/downloads/) revealed no public
  independent-client signing program for ordinary TS3.
  The [3.13.9 release announcement](https://community.teamspeak.com/t/65759)
  does not specify whether this version requires the signature.
* Runtime dependency is the Blood standard library supplied with Blood
  0.0.30, [MIT](docs/licenses/Blood-MIT.txt), with the toolchain's
  [Unicode notice](docs/licenses/Unicode-V3.txt). No linked client
  libraries or external packages. The build uses the host linker.

See [review evidence](docs/REVIEW.md).
