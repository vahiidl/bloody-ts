# Blood TS3 session review

Base 8246249c5200fa34c603b4cdb69e51ea1ff42319. The coordinator reviewed
the plan before implementation. Use a generation per wire connection,
authenticated complete commands, separate packet and operation acknowledgements,
bounded queues with room for termination, explicit deadlines, stale generation
isolation and a distinct prerequisite for a signed application. The local user
identity and server pin have separate origins.

## Codec milestone

Blood 0.0.23 on Linux x86-64 passed check, lint and two release tests for
Unicode and delimiter round trips, row boundaries, bare fields, duplicate
rejection, invalid bytes and malformed commands. No sockets or server used.
See README for factual sources and limits.

## Session and helper milestone

The external consumer built and ran with no capabilities. Six release tests
passed, including synthetic out-of-order membership, both join orderings,
three text modes, permission denial, stale receipts and local refusal before
a login packet. Blood check and lint passed. The coordinator confirmed
the server pin, local UID and offset API. The wire operator alone handles
server testing. The session package never opened a network connection.

## Isolation and limits milestone

Blood check and lint passed with zero findings. All 14 tests passed in
release, release with ASan and release with UBSan. The sanitizer builds
reported linker warnings about address-significance tables in the system
Clang runtime archives. No sanitizer errors were reported. The unsigned
consumer exited 0 both in the standalone workspace and a scratch parent
workspace with a sibling driver. The focused command integration test
also passed on its own.

Faults covered include losing a submitted send, cancellation, timeout from
a zero monotonic origin, explicit disconnect and stale replies during a
fresh send with the same request ID. Two independent sessions used the
same IDs with opposite outcomes. Additional checks exercise held command
ownership, terminal event capacity, a 65,537-byte input, malformed helper
records, channel and user changes, and use of an obsolete recipient.

The adapter must close and release wire itself. Positive login is test-only
and all commands are original synthetic examples. No actual 3.13.9 login,
packet exchange, cross-client interoperability or delivery was established
by this work. Independent implementation review is pending with the
coordinator. No Rust or Qt changes, builds, installations or publication.

## Follow-up to 9bb8487

The coordinator reported an isolated 3.13.9 bootstrap ACK without fresh
key confirmation and specified a separate AwaitingClientInit transition.
The session now prepares one generation-bound login at that transition.
Only submission followed by Secure enables bootstrap parsing. Membership
is still required before connected. The field schema and encoder are
unchanged. The capability-free consumer tests the unsigned path through
the public API, including MissingVersionSignature and empty login and
ordinary queues. The test-only wire double accepts one synthetic marker
or refuses the submission. It performs no cryptography or network I/O.

Blood 0.0.23 check and lint passed with zero findings. All 18 tests
passed in release, ASan and UBSan builds. The external release consumer
exited 0. New tests exercise premature and stale callbacks, pre-Secure
traffic, refused submission, a single setup deadline across phases,
cancellation, fresh generations and reordered bootstrap membership.
The combined wire test and independent review are separate coordinator
work. This package contacted no server and established no real login.

## Membership and identity review corrections

The independent review at
`$REPORTS/bloody-ts-session-review-9bb8487-e34c645/REVIEW.md`
identified four defects. In an isolated copy of e34c645 the four
characterizations passed and all four desired expectations failed at
lines 10, 17, 24 and 32. The move-first path skipped room resolution and
allowed messages to precede a confirmed roster. The UID validator allowed
nonzero Base64 pad bits. Self echoes suppressed explicit UID conflicts.

The corrected move-first path validates and retains the exact roster
before accepting dependent messages. A later departure, rename or reuse
of a numeric client ID cannot reassign an earlier message. The matching
success releases the ordered history together. All held events count
toward the existing 15 ordinary slots. Overflow and teardown discard
unpublished state. The UID and self-echo checks now reject the conflicting
forms. See `membership_tests.blood` for seven focused regression groups.

Blood 0.0.23 check and lint passed with zero findings. The bundled
`./test` passed 25 release tests and its external consumer. The sibling
consumer from the independent review also exited 0. In a separate scratch
copy the unchanged `expectations_tests.blood` passed all four cases with
the helper function from `observations_tests.blood`. The expanded suite
included those four cases, the package tests and the independent review,
limits and transition tests. All 43 passed separately under release,
release with ASan and release with UBSan. The system linker repeated
the Clang archive warnings noted above. No sanitizer errors were reported.

Only synthetic in-memory fixtures ran. No network activity, login field
or signature changes, Rust builds or other worktrees were involved.
Independent verification of this follow-up remains pending.
