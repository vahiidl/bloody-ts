# Contributing to Bloody TS

Start with a small, reproducible change. Explain the user-visible problem and include a focused regression test. Follow the [code of conduct](CODE_OF_CONDUCT.md) and use [private disclosure](SECURITY.md) for security issues.

## Build and test on Linux

The [desktop app](native/blood) includes the UI. Its [TS3 packages](native/blood/ts3) implement the protocol, audio and helper. Keep the executable, helper, artwork and demo JSON together.

Install [Blood 0.0.30](https://github.com/anomalyco/blood/releases/tag/v0.0.30) with the full standard store and licence files. Put its directory first on PATH. The [build guide](native/blood/README.md#build-and-check) lists native dependencies. Use Clang 19 and SDL 3.4.22 for parity with CI. Rendering tests also use DejaVu, Liberation Sans, Noto Sans, Noto Sans Mono, Noto Sans Arabic, Noto CJK and Noto Color Emoji.

```sh
export BLOOD_TOOLCHAIN_AUTO=0 BLOOD_TOOLCHAIN=local BLOOD_CALLS=off BLOOD_OFFLINE=1
mkdir -p build/scratch
export TMPDIR="$PWD/build/scratch"
native/blood/build build
bin/test "$PWD/build/bloody-ts"
```

`bin/test` creates a disposable profile, checks translations, runs both Blood suites and exercises the helper, the protocol consumer and replay. Network namespace isolation needs Linux user namespaces and iproute2. For the independent wire peer use `native/blood/ts3/wire/test "$TMPDIR/wire"` with Nettle 9, PyNaCl and Python cryptography supporting deterministic ECDSA. The [Linux workflow](.github/workflows/linux.yml) shows how to run these checks and [build packages](native/blood/packaging/PACKAGES.md) in disposable containers instead.

Use fictional names, fresh identities, mock records and dummy audio for tests. Keep live servers, real microphones, personal profiles and desktop settings out of automated checks. For UI work compare Default and Compact in light and dark. See the [design notes](docs/design/README.md). Include screenshots only after checking for private information.

## Translation fixes

Edit the right side of the tab in `native/blood/locales/LANGUAGE.txt`. Preserve placeholders and plural forms. Include the language, screen and reason for your wording. For example, check a Polish change and refresh generated files with

```sh
python3 native/blood/locales/pack.py --file native/blood/locales/pl.txt
python3 native/blood/locales/pack.py
```

Include the regenerated files with your change. See [Translating Bloody TS](docs/TRANSLATING.md) for new languages, catalogue rules and visual checks.
