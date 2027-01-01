# Contributing to Bloody TS

A small fix, a clearer translation or a reproducible bug report is welcome. See the [architecture guide](docs/ARCHITECTURE.md), [design rules](docs/design/README.md) and [code of conduct](CODE_OF_CONDUCT.md).

## Build and test

On Linux x86-64, put [Blood 0.0.30](https://github.com/anomalyco/blood/releases/tag/v0.0.30) on PATH with its standard store and licence files. Install the [development libraries](native/blood/README.md#build-and-check). From the repository root, run

```sh
export BLOOD_TOOLCHAIN_AUTO=0 BLOOD_TOOLCHAIN=local BLOOD_CALLS=off BLOOD_OFFLINE=1
mkdir -p build/scratch
export TMPDIR="$PWD/build/scratch"
native/blood/build build
build/bloody-ts --preview
bin/test "$PWD/build/bloody-ts"
```

Close the sample window to continue. Tests use disposable profiles and need user namespaces and iproute2. For the same fonts, libraries and independent protocol tests as CI, use the [Linux workflow](.github/workflows/linux.yml) and [package guide](native/blood/packaging/PACKAGES.md).

For Windows x64 or Apple Silicon, see [platform status and preview workflows](docs/PLATFORMS.md). Include the OS version, architecture and build you tried. A report from one platform is useful even if you cannot test the others.

## Translations

Follow the [translation guide](docs/TRANSLATING.md). Keep the English key and placeholders intact. To check a single file, substitute its name in `python3 native/blood/locales/pack.py --file native/blood/locales/pl.txt`.

## Send a change

Explain what a user will notice and how you tested it. Add a regression test for a bug fix. Use fictional names and disposable profiles, including in screenshots. Leave out personal paths, server details, logs, identities and credentials. [Report security issues privately](SECURITY.md).

## Release checks

A version tag such as `v0.1.0` must match `native/blood/package.blood`. The [release workflow](.github/workflows/release.yml) runs all three platform workflows, verifies their packages and combines them with the tagged installation scripts. It attests every asset, including `SHA256SUMS`, then creates a draft for manual review.

To rehearse locally, download the three final workflow artifacts from the same commit into `artifacts/`, keeping their directory names `linux-x86_64`, `Bloody-TS-windows-x64` and `Bloody-TS-macos-arm64`. From that checkout run `.github/assemble-release artifacts dist` with a new output directory. Review the packages, notices and checksums before publishing. The install commands use GitHub’s **Latest** release, so a draft or prerelease alone will not update them.
