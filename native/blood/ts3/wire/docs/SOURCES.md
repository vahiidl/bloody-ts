# Sources and dependency inventory

## Protocol facts

- [ReSpeak tsdeclarations, revision 8c89c5cc](https://github.com/ReSpeak/tsdeclarations/blob/8c89c5cc0b049e5516137a5abb056eefc313a221/ts3protocol.md)
  sections 1–4 describe packet layout, generation counters, selective
  repeat, Init1, the public bootstrap key and nonce, DER identities,
  ECDSA proofs, license block fields, public root and key agreement,
  UID and identity level. The project offers MIT or Apache 2.0. Its
  [MIT notice](tsdeclarations-LICENSE-MIT) is retained here.
- The separate [published tsproto public API](https://docs.rs/tsproto/0.2.0/tsproto/constant.ROOT_KEY.html)
  names the license root and [its algorithms index](https://docs.rs/tsproto/0.2.0/tsproto/algorithms/)
  distinguishes pre-key framing from established traffic. The fixed
  framing parameters are published constants used before either party
  can compute session keys. Their purpose was confirmed independently
  during the authorized 3.13.9 test. They confer no trust. The built-in
  public root is checked as an Edwards point when adding the first
  block. Full possession of the resulting secret remains unconfirmed
  until authenticated traffic under the negotiated key.
- The official 3.13.9 loopback observations in [REVIEW](REVIEW.md) informed
  the handling of optional metadata and ACK order. No client source,
  generated declarations, borrowed identity, vendor binary or packet capture
  is bundled. The session layer uses a [published version tuple and signature](../../README.md#version-signature-provenance).

## System bindings

All protocol logic, transport state, parsing, packet scheduling and
application-facing decisions are in Blood. The C translation unit has no
networking, command handling, credentials, trust anchor or application
state. It exposes build time from compiler macros and small operations
with size-checked buffers for native calls.

| Dynamic dependency | Binding and purpose | License |
| --- | --- | --- |
| [OpenSSL libcrypto](https://docs.openssl.org/3.0/man7/crypto/) | EVP digests, P-256 generation, validation, ECDSA sign/verify, private DER I/O, BN modular exponentiation for bounded public Init1 work | Apache-2.0 |
| [Libgcrypt](https://www.gnupg.org/documentation/manuals/gcrypt/) | Library initialization and AES-128 EAX with associated header and 8-byte tag | LGPL-2.1-or-later with additional notices |
| [libsodium](https://doc.libsodium.org/advanced/point-arithmetic) | Library initialization, random bytes, memory erasure, Ed25519 point checks, addition and clamped scalar multiplication | ISC |

Blood 0.0.23 is MIT licensed. System libraries and toolchain are used
in place and remain unmodified. Keep the toolchain LICENSE,
THIRD-PARTY-NOTICES.md and UNICODE-LICENSE.txt with redistributed runtime
material. Preserve the system packages' license files when distributing
libraries, including Libgcrypt COPYING.LIB and LICENSES, OpenSSL LICENSE.txt
and libsodium LICENSE. This task distributes no binaries.

Tests only use Python (PSF), PyNaCl (Apache-2.0), cryptography (Apache-2.0
or BSD-3-Clause), and Nettle EAX (LGPL-3.0-or-later or GPL-2.0-or-later).
The separately provided TeamSpeak server is proprietary and subject to
its own terms. Its use is isolated, opt-in and external to this package.
