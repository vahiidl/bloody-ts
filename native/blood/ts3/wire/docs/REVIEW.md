# Native TS3 wire review

Base 8246249c5200fa34c603b4cdb69e51ea1ff42319. The coordinator reviewed the
plan and required independent reliable streams, 16 commands per queue,
65536 bytes after decompression, no generation reuse, a pin, fresh key
confirmation and distinct fixture trust. The caller owns the nonzero
generation and never rebinds a connection.

## Identity and crypto boundary

Blood 0.0.23 checked the library and ran two release tests for canonical
identity encoding, ECDSA proof verification, altered data and truncated-tag
EAX with authenticated metadata. The system C bindings also passed
`cc -Wall -Wextra -Werror -fsyntax-only primitives.c`. This stage alone
does not exercise the handshake or establish server compatibility.

## UDP and interoperability milestone

`./test ABSOLUTE_SCRATCH_DIRECTORY` passed seven release tests, the C warning
check, Blood check and lint, two independent consumer builds, and three
Python loopback test groups. The synthetic server verified the identity
signature, challenge result, independent key derivation and encrypted
traffic with Nettle. It exercised keyed and public clientek acknowledgments,
loss, out-of-order acknowledgments, retransmission, wrong-key rejection,
fragmentation, duplicate suppression, separate CommandLow sequencing and
one QuickLZ level-one block. Rejections covered a wrong pin, signature,
invalid point, expired chain and excessive puzzle cost.

After owner authorization, server 3.13.9 from archive SHA-256
`35049b080d23b001d32079eff0be1404f2d9784fbc7457887422ec134c095d5a`
ran on 127.0.0.1:9987 in an isolated Linux user/network namespace with
only loopback. A disposable diagnostic build rejected an incorrect pin and
reported the public identity hash and UID privately. The UID matched
`virtualserver_unique_identifier` in the operator's fresh local database
before using the SHA-256 pin. A clean release consumer reached
`AwaitingClientInit` and exited 4 with that pin. The server was terminated
and the entire disposable profile removed.

Observed on 3.13.9 with no client login

- Init1 replies, server command 0 without the Newprotocol flag, a bare
  tvd field and time, valid pinned P-256 proof and a valid parsed chain.
- ACK 0 for clientek 1 used public framing. It cannot confirm session keys.
  A diagnostic ping did not elicit a reply during the short observation.
- No clientinit, encrypted application response, credential rejection,
  roster, chat, voice media or logged-in disconnect was tested against
  the official server. No readiness was inferred. The signed version
  prerequisite belongs to the application and remains unsatisfied.
- Key confirmation after an authorized login and interoperability of
  subsequent encrypted traffic are supported by synthetic evidence only.

## Combined unsigned check

Pinned wire `e46322f788ed7835a518d0e614b1a9e902082006` and session
`e34c6457f32fe1c7162f566dcce16c4e0090cba8`. The external Blood release
consumer built from their committed package sources ran with official
3.13.9 in the loopback-only namespace. The diagnostic negative attempt
failed the wrong pin and its candidate UID matched the local public
operator UID. The second connection used the expected pin with no diagnostic
changes. A helper connect for generation 7 reached AwaitingClientInit.
The session received the public identity once and returned
`MissingVersionSignature` locally. Generation reset to zero, ready stayed
false, both command queues were empty and the only event was disconnected
with the application signature prerequisite. Closed and released. The
server stopped and the temporary profile was purged. No login attempt
or network rejection occurred.

With the approved archive already available, Blood 0.0.23 on PATH and
a private TMPDIR below $SCRATCH, run from this directory only
when explicitly authorized for the official server and license.

```sh
python3 tests/official.py --authorized-local "$ARCHIVE" "$SESSION_REPO"
```

This separate opt-in check uses the pinned commits above, including the
wire package from the current repository. Both commits must remain locally
available. It never uses the synthetic root or synthetic clientinit.

## Teardown and trust audit

An additional same-process cancellation and reopen test checks the fresh
disposable identity, empty queues and reset counters. Explicit close now
makes a best-effort encrypted clientdisconnect on an idle, confirmed
connection with a bound client ID. The independent peer verified this
packet. The production consumer rejected the synthetic server's keyed
ACK and timed out, despite a correct synthetic identity pin and P-256
proof. A test root is never selected by a production runtime flag.

The full local suite passed again with eight release tests, four Python
loopback groups, both consumer builds, C warnings as errors, Blood check
and zero lint findings. All eight unit tests also passed with
`blood test --release --asan` and `blood test --release --ubsan`.
The linker reported ignored address-significance metadata in system
sanitizer archives. No sanitizer errors were reported. The official
combined evidence above remains pinned to the original two package
snapshots. The post-login disconnect has synthetic coverage only.

Independent implementation review was requested through the coordinator
against the UDP milestone. Findings were pending at handoff.

## Independent reliability review and gap correction

The reviewer passed teardown at 0003e86 and requested corrections for
progress timeouts, repeat login submissions and IPv6 spelling. Reproduced
all three on that pin using the reviewer's Blood release consumer and
Python peer in a network namespace with only loopback.

The independent moving-gap case failed after 30 deliveries at baseline.
Each stream now ages its current missing position and its incomplete
command separately. Progress to a new gap starts a new 30-second budget.
A partial command retains its own absolute 30-second budget. Future
arrivals, duplicates and the other stream cannot extend either deadline.

Ten Blood release tests passed at this step. With a future packet held
continuously and each missing packet supplied every 1.95 seconds, the
independent test survived the original deadline. I appended the missing
packet 34 and terminator 36 to its schedule. The consumer reported all
34 lines once and exited 0 after 31.6 seconds. The stationary-gap control
still timed out despite pong activity, observed at 31.02 seconds.

## Exclusive login submission

The review consumer originally observed the same synthetic clientinit at
IDs 2, 3 and 4 via the dedicated and ordinary methods, or IDs 2 and 3
after direct confirmation. Both ordinary calls now return false without
queueing. The peer observed only the dedicated packet at ID 2, and no
login after direct confirmation. The ordinary method checks the first
ASCII verb only and reserves handshake and login names regardless of case.
The synthetic encrypted peer received two intentionally identical chat
messages containing login words at IDs 6 and 7. Eleven unit tests and all
four loopback groups passed. No credential or real login was used.

## Numeric endpoint representation

The independent expanded IPv6 loopback check reached a valid challenge
and originally returned "Invalid or unsupported Init1 challenge". The
compact address succeeded. Init4 now formats the very same parsed address
used for the UDP socket. The client preflights the escaped fields against
the 186 bytes left after fixed overhead, before opening UDP. A canonical
address that does not fit with this disposable identity gets a specific
500-byte Init4 error. The final datagram guard remains in place.

I extended the scratch copy of consumer.py to read and validate the
successful puzzle response instead of expecting a failure. The captured
packet measured 475 bytes and ended with ip=::1. Both IPv6 spellings
also completed a synthetic handshake with that canonical field. Tests
covered exactly 500, over 500, slash escaping and an unrepresentable
long numeric IPv6 address in memory. Twelve unit tests and five Python
loopback groups passed.

## Combined synthetic retest and remaining retry limits

The corrected code pin is `f90aad7e28a69b0432d5a7524cb7a4da66ea3cab`.
Blood 0.0.23 passed check, lint, twelve release tests and the same twelve
under ASan and UBSan. Both release consumers and five loopback groups
passed. Retested the independent probes against a scratch Git archive in
a Linux user/network namespace with only loopback, using a private home
and offline compiler. There was no new official server run.

- consumer.py exercised both login paths, IPv6, ordering and duplicates,
  128 opens, a keyed response and the 16-command outbound limit across
  2,160 packets. Plain and QuickLZ inputs at 65,536 bytes passed and
  65,537 closed the connection. Eight fresh identity checks and eight
  teardown/reopen modes passed. The paced wrap case verified 65,539
  ordered commands and matching keyed ACKs across the 16-bit rollover.
- reliability.py with the end-of-stream extension above passed after
  31.6 seconds. timers.py confirmed cancellation, the 15-second setup
  deadline and the 30-second idle, persistent-gap and pending ACK limits.
  In two additional real-time checks, one peer repeated a held packet and
  the other slowly advanced a never-ending fragmented command. Each also
  delivered a new CommandLow packet every two seconds. Both connections
  expired at 30.0 seconds with only the 14 low-stream messages delivered.
  The combined synthetic consumer with session e34c645 verified local
  MissingVersionSignature, one disconnected event and no post-ACK packet.

The two additional retry limits from independent review were reproduced
separately. They remain outside the three corrections and are relevant to
a sender waiting for an ACK. These are synthetic observations only.

1. Repeating the final license fragment while waiting for confirmation
   produced the scheduled clientek retry (type 2, ID 1). The client did
   not repeat the bootstrap ACK. The original signed license was processed
   only once and the peer could continue by confirming clientek.
2. With the next ID at 20, retrying delivered ID 4 produced another ACK.
   IDs 3 and 2, respectively 17 and 18 behind, received no ACK. The receive
   window remains 16 packets. All 18 original commands were delivered
   exactly once and the following terminator was delivered normally.

## Final license ACK recovery

The coordinator approved the bounded fix for the first retry limitation
above. The ordinary 16-packet window and its handling of old duplicates
remain unchanged. Before the fix, the new synthetic regression failed on
99359cf for an unfragmented license and two-fragment licenses arriving in
either order. The peer received a clientek retry instead of the lost ACK.

One fixed-size slot in each connection stores the highest accepted license
packet, its original ACK and its first receipt time. The slot remains inert
until complete reassembly, pinned proof and license validation, key setup,
successful clientek transmission and a final sequence check. An exact match
can resend only those original 15 ACK bytes. Attempts are best effort and
consume the ten-attempt budget even on a write failure. No packet number,
key, delivery, transport phase or deadline advances on replay. The first
poll at or after 30 seconds clears the slot before receiving any packets.
Exhaustion, failure and teardown also clear it. There is no shared cache.

### Verification

Ran in a private loopback-only namespace with Blood 0.0.23 and disposable
synthetic identities. No new official server test or real login was made.

- `./test` passed the C warning check, Blood check and lint, 15 release
  tests, both consumer builds and six Python peer groups. The same 15
  tests passed under both ASan and UBSan.
- `Loopback.test_license_ack_recovery` validated byte-identical ACKs before
  and after key confirmation for each arrival order and a single packet.
  Altered content, length or tag, a non-final fragment and a different
  connection's previous datagram received no cached response. The eleventh
  replay received no ACK. Two keyed test commands arrived once each and
  used the expected unchanged ACK sequence.
- Blood tests bound the slot to at most 560 bytes on this target with
  embedded 500-byte and 15-byte arrays. They exercised 256 replacements
  and 8,192 equal or lower sequence submissions, the exact expiry boundary
  including a clock origin of zero, failed verification, shutdown, and
  preservation of timers, counters, keys and delivery.
- Reran the prior eleven synthetic loss and control scenarios with the
  expected recovery checks, plus one wall-clock expiry run. Strict and
  deferred responders both recovered on the first retry at 0.25 seconds.
  The pipelined case advanced from 15 to 16 delivered commands and the
  terminator. The public ACK case and no-loss control both remained
  unconfirmed and timed out at 15 seconds without submission. Ordinary
  loss still recovered at distance 16 in both directions. A delayed copy
  18 behind caused no second delivery. All consumers closed and released
  with no trailing datagram observed during the 80 ms check.
- With ping/pong maintaining idle activity, retries at 0.25, 28.5 and
  30.25 seconds elicited respectively one, one and zero replies. A fresh
  keyed command and terminator still arrived normally. These peer policies
  and timings are fixture evidence only. Independent review is pending.
