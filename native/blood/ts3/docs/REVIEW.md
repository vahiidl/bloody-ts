# Combined SDK review

The coordinator approved a driver for one generation in a dedicated helper
context, with required endpoint and pin validation, bounded waits,
cancellation, sink failure cleanup and the existing unsigned refusal.
Independent offline packaging review passed for the driver at `f67fc5c`.

## Imported revisions

The application base is `79c09bb5990c31fcfe00f1e329a698dde00cd2aa`.
The original repositories use separate Git object stores. The five
session and nine wire commits were replayed locally in order with their
original authors, author dates, messages and source commit trailers.
Every intermediate package tree was compared with the source commit.
The final tree IDs below are independent of the changed parent commits.

| Package | Source revision | Git tree |
| --- | --- | --- |
| session | `3d11eabbf256a56250d91be57c730b2fd225afab` | `f1e96633c6dde083f2e84332d2e473893e3e12ad` |
| wire | `64c912ff3682f5addf33382aa6d7e4e8e1c3b1f9` | `8f91c2ed4391d8a85d091178ec293735143de277` |

Both reviewed subtrees and notices are unchanged. Verify with
`git rev-parse HEAD:native/blood/ts3/session HEAD:native/blood/ts3/wire`.
The [session evidence](../session/docs/REVIEW.md) and
[wire evidence](../wire/docs/REVIEW.md) describe their own test contexts.
The prior official server observation belongs to wire. This integration
did not contact a server.

## Local verification

Linux x86-64, Blood 0.0.23, disposable home, caches and output directories.
The root test command passed in the checkout and in a clean export of
the staged package files.

* C syntax checks with warnings as errors, Blood check and zero lint
  findings. The parent Blood app also passed `blood check`.
* 40 release cases covering 25 session, 13 selected in-memory wire and
  two driver boundary tests. The two UDP socket cases and the Python
  peer were deliberately excluded. The external release consumer built
  and exited 0 without dialing.
* Eight driver tests passed in the staged fixture workspace, including
  the two boundary tests. The same eight passed in separate release
  ASan and UBSan runs. The linker warned about address-significance
  tables in the system Clang archives. No sanitizer errors were reported.
* The disposable fixture constructs an in-memory wire state with no
  descriptor or keys. It tests control flow after a simulated proof,
  conflicting pin, early Secure, wire errors, a monotonic timeout,
  generation filtering, rejected events, disconnect and cancellation.
  A full real wire outbox plus a synthetic held buffer checks that
  cancellation cannot flush an ordinary command. Scope exit checks
  count terminal callbacks. The unsigned path ended with the session's
  explicit version-signature reason and zero application bytes queued.

The fixture does not establish authentication, interoperability, signed
login, post-login driver delivery or a hard cancellation latency. It is
absent from the production package and consumer. No trust roots or
credentials were changed. The UI, helper process and app manifest remain
untouched. No Rust builds, installation, publication or push.

## Separate helper process

The approved follow-up adds the opt-in Linux process and
[desktop handoff](../helper/README.md) under this workspace only. The
desktop at `e589551` was read for its existing frame contract, status
handling and timing. Neither desktop nor relay was changed. The driver
and reviewed session and wire trees are unchanged.

The child uses nonblocking pipes, a bounded request queue, a bounded
output queue and a separate 1 KiB terminal allowance. It checks for
buffered cancellation before open. The handoff specifies bounded parent
reads with immediate rescheduling, a 35 s outer setup deadline and
graceful cancellation during busy operations. Integration and independent
review of this new process remain pending.

Offline checks used a disposable home on Linux x86-64, Blood 0.0.23
and Python 3.14.10. Local pkg-config versions were OpenSSL and libcrypto
4.1.1, Libgcrypt 1.12.4 and libsodium 1.0.22. The release executable's
dynamic dependencies include `libcrypto.so.4`, `libgcrypt.so.20` and
`libsodium.so.26`.

* `./test` passed C syntax checks, Blood check and lint, 43 selected
  release tests (the previous 40 plus three helper tests), the external
  consumer, eight staged driver tests and 11 subprocess tests. The
  same run passed from a clean Git export of the staged workspace.
  The parent Blood package also passed `blood check`.
* Separate `blood test --release --asan -k 'ts3helper.'` and
  `blood test --release --ubsan -k 'ts3helper.'` passed all three
  helper unit tests. The previous linker warnings recurred with no
  sanitizer errors. Subprocess tests used release binaries.
* [Anonymous-pipe tests](../tests/pipes.py) used production only for
  invalid invocation and invalid endpoint/name cases. A disposable
  build replaces the driver open call with the existing in-memory wire
  fixture. A sentinel event detects unwanted open on cancellation. Tests
  cover preloaded EOF/HUP, coalescing, split records, stale generations,
  active cancellation, duplicate keys, partial EOF, input bounds, startup
  and trickle timeouts, the exact local refusal and a fresh process.
* With a 4 KiB pipe, the bounded multi-read parent received 15 ordered
  frames totaling over 2,096,000 bytes plus one terminal. The test
  also checks overflow and cancellation with output pending. Missing,
  blocked and slow readers produced exit 4. Slow progress could not
  extend either the 1 s final drain or the 2 s active head deadline.
  The measured bounds are test tolerances on this host.

The fixture exercises process and driver behavior only. It verifies
neither network interoperability nor desktop behavior. No valid endpoint
was dialed, no trust or credential input changed and no login succeeded.
The installed system libraries are the only native dependencies used.
No new third-party sources were imported.

## Disconnect framing follow-up

Independent review of `c5f01cf` found a clean exit on truncated input
when the disconnect LF landed in read four. I reproduced this in the
reviewer's `boundaries.py` with both startup and active handshakes. All
30 partial EOF runs at bytes 65,534 through 65,536 incorrectly exited
0. All ten controls at 65,537 exited 2. A complete malformed line at
65,536 also produced a clean exit.

The helper now latches stop immediately and continues the same input
check without waiting, up to 256 total read attempts. EOF classifies an
unfinished suffix as malformed. Would-block ends the check without
waiting for later data. Exhausting the cap fails closed. No ordinary
request can be returned after stop. Driver, session, wire, output
handling and the existing multi-read test reader are unchanged.

Verification ran under `unshare -Urn` with only loopback present and
down. The test scripts used disposable directories, anonymous pipes and
the staged descriptor-free fixture. No production binary ran.

* All 40 independent boundary checks returned 2 after the fix. The
  independent cases, timers and drain scripts passed. No mismatches
  remained. The legacy slow-reader controls still exited 4 as expected.
* [New pipe regressions](../tests/stop.py) exercise 64 startup and active
  combinations at all four byte offsets with EOF or an open writer.
  Exact event lists check the open sentinel, absence of subsequent Busy
  events and one terminal. Eight packet-mode cases force either 255
  or 256 data reads, leaving room for EOF or would-block only at 255.
  Broken output overrides a malformed final line. The baseline failed
  22 checks. All 73 passed on the fix.
* In a clean Git export, the combined test script built both production
  targets. The disposable runner omitted the external consumer launch
  and used the staged helper in both executable positions in
  `tests/pipes.py`. C syntax, Blood check and lint, 43 selected release
  cases, eight staged driver cases, the existing 11 pipe tests and
  three new test methods passed. Separate ASan and UBSan runs each
  passed the three helper unit cases with the same system linker warnings.

Independent re-review remains pending. These results cover framing and
process behavior only. Desktop integration and login prerequisites are
unchanged.

## Offline consumer acceptance

The coordinator approved an isolated example, test fixtures and documentation.
Parent `ffa7c33eb2f805ebf07d5e2764ee316086c83612` contains driver
`f67fc5c8430011058a9d7f45281aaada8e0bfea1`. Production trees are unchanged.
The session and wire match the original source revisions in the table above.
The driver tree is `f11c4e890bf1e8abd3040c930d98169673213014` and the
helper tree is `780a49736b9d8d8d5b5c95138e2a6b73fdcfa83d`. Verify with

```sh
git rev-parse HEAD:native/blood/ts3/{driver,helper,session,wire}
```

[Run the focused checks](../README.md#focused-offline-acceptance).
Blood 0.0.23 builds the external consumer against the public packages.
A second build runs only four named fixture cases.
The staged driver replaces open with the reviewed descriptor-free
constructor. Both wire send functions trap on entry and the driver checks
the queue before close. On matching proof the exact local error is
“Bloody TS requires its own TeamSpeak-issued version signature”.
The command tests separately use the existing login test fixture. It
marks the stream secure in memory. All following calls use public session
operations with the existing fabricated identities and commands.
A callback from generation 1 cannot supply generation 2's move or receipt.
Cancellation with a submitted send leaves its outcome unknown.

### Provenance and notices

* [Project MIT license](../../../../LICENSE). No vendor library, protocol
  list, signing material or third-party source was imported.
  [Wire sources and notices](../wire/docs/SOURCES.md)
  identify the pinned community protocol reference and the retained
  [MIT notice](../wire/docs/tsdeclarations-LICENSE-MIT).
* The local [Blood](https://github.com/anomalyco/blood) v0.0.23 toolchain
  records archive SHA-256 `22bc7b4896607dfc0d69dab91db54416b94367b81646e77d12054f682866ec9a`.
  Its LICENSE and UNICODE-LICENSE.txt match the [retained copies](../session/docs/licenses).
  Keep THIRD-PARTY-NOTICES.md with redistributed toolchain material.
* The consumer's Linux ELF dependencies and installed package records
  identify OpenSSL libcrypto 4.1.1 (Apache-2.0), Libgcrypt 1.12.4
  (LGPL-2.1-or-later library and additional notices), libsodium 1.0.22
  (ISC) and glibc 2.44 (LGPL-2.1-or-later library). Libgcrypt also loads
  libgpg-error 1.61 (LGPL library). OpenSSL also loads zlib 1.4 (Zlib),
  Brotli 1.2.1 (MIT) and Zstandard 1.6.0 (BSD-3-Clause or GPL-2.0).
  Preserve applicable package notices including Libgcrypt COPYING.LIB
  and LICENSES before any distribution. The test runner uses Python's
  standard library (PSF), Bash and existing system tools. Nothing is
  bundled. Local metadata and checksums establish local provenance only.

### What remains for an ordinary server

1. Confirm a supported independent-client route and applicable terms.
   The [TeamSpeak FAQ](https://support.teamspeak.com/hc/en-us/articles/360002711618)
   distinguishes the separate [business SDK](https://www.teamspeak.com/en/solutions/business-sdk/)
   ecosystem. A plugin needs the official client. The
   [prior review of licensing and downloads](../session/README.md#evidence-and-prerequisites)
   did not establish a public signing program for independent ordinary
   TS3 clients. The version-signature field is described in the
   [community protocol document](https://github.com/ReSpeak/tsdeclarations/blob/8c89c5cc0b049e5516137a5abb056eefc313a221/ts3protocol.md).
   The [3.13.9 announcement](https://community.teamspeak.com/t/65759)
   does not establish version-specific enforcement. References reflect
   the existing record. No external lookup or vendor contact occurred.
2. The current build lacks authorized issuer metadata for Bloody TS's
   own actual version and platform. Obtain and verify it through a
   supported route or document an explicitly supported alternative before
   separately implementing and reviewing that path. The local disposable
   user identity, its security level and the operator's server pin serve
   different purposes. None authorizes the application. No credential
   input exists here.
3. Only after approval of the software, license and isolated server test,
   obtain the trusted server identity pin independently. Use a permitted
   test identity and appropriate server permissions and security level.
   Check rejection of an incorrect pin and verified proof on a match.
   The [earlier 3.13.9 wire run](../wire/docs/REVIEW.md) reached
   AwaitingClientInit and the local stop. A public bootstrap ACK gives
   no fresh key confirmation. No server login rejection was observed.
4. Real acceptance still needs an authorized one-shot login, fresh
   authenticated key confirmation, client ID binding, verified self and
   membership before connected, correlated move and join result, tagged
   text outcomes and independent receiver checks for all three scopes.
   Verify permission refusal, disconnect, loss with unknown delivery and
   stale generation isolation. This work covers no audio, desktop,
   real-server, account or transport integration.

See `$REPORTS/sdk686-509125` for local test evidence, negative
controls, dependency inventory and remaining limitations.

The isolated Linux run passed check, lint, both original driver boundary
cases, the release consumer and all four release fixture cases. Separate
disposable mutations made the consumer reject an incorrect expected
reason (exit 4), the mismatch case fail on a matching pin and the stale
move assertion fail when deliberately given a current-generation move.
Only loopback was present and it remained down. Independent implementation
review is pending.
