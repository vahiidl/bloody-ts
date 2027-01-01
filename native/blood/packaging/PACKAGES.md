# Linux x86-64 packages

The [builder](../../../.github/linux/build.Dockerfile) pins Blood 0.0.30 and
SDL 3.4.22 by SHA-256. Building on Debian 12 keeps the highest required
glibc symbol at 2.36. The oldest tested releases are Ubuntu 22.10, Debian 12
and Fedora 37. Use supported versions for normal use. Arch is rolling.
Minimal desktops need Fontconfig, libXi, libxkbcommon, curl, a sans font,
emoji fonts and an X11 or Wayland session. Use a PulseAudio, PipeWire or
ALSA desktop for voice. Wayland push to talk outside the app needs a
compatible portal.

From a clean checkout on x86-64, build into an empty output directory.
Use a rootless engine, or replace `podman` with `docker` on an isolated
builder. A Docker volume owned by root may need adjustment afterwards.

```sh
podman build -t builder -f .github/linux/build.Dockerfile .github/linux
mkdir dist
podman run --rm -v "$PWD:/work:ro" -v "$PWD/dist:/out" -e TMPDIR=/tmp builder bash -ec '
  bin/packages /out
  .github/linux/sources /out
'
```

`bin/packages` calls `bin/release` with generic CPU settings. Supply the
unpacked release directory as a second argument to reuse an existing
generic build. The DEB, RPM, AppImage, Arch archive with PKGBUILD and
portable local archive share the same executable pair and private library
directory. `SHA256SUMS` covers the downloads. The builder also collects
[notices and sources](../../../THIRD_PARTY.md). Use a fresh builder for
releases so Debian source versions are still available.

The [Linux workflow](../../../.github/workflows/linux.yml) runs the app,
helper and independent wire tests with no external network. Smoke tests
install packages inside disposable images, check both loaders, launch a
window in Xvfb with dummy sound and test the installer against an internal
loopback HTTP server. The published installer accepts HTTPS only.
AppImage tests use extraction without FUSE.

## Verify a download

Download the desired file and SHA256SUMS together. Use the GitHub CLI to check the attestation against the publisher before extracting.

```sh
file=bloody-ts-linux-x86_64.tar.gz
gh attestation verify "$file" --repo vahiidl/bloody-ts
awk -v file="$file" '$2 == file' SHA256SUMS | sha256sum -c -
```

## Release checklist

The [tag workflow](../../../.github/workflows/release.yml) accepts the
version in `native/blood/package.blood` prefixed with `v`. The app's
metadata and About value must agree. Protect the tag and main branch.
Enable Actions, private vulnerability reports and public repository
attestations. Confirm the repository slug and default branch in the README.
Review TeamSpeak terms, the source archive, notices, provenance and all
smoke results before manually publishing any draft. Keep platform-specific
workflows separate. No workflow automatically publishes a release.

## Update plan

The app makes no update requests. The proposed design would offer an opt-in daily check and a manual
check in About. Fetch one signed version manifest over HTTPS without
identifiers. Check the signature against a bundled release key, the
channel, architecture, minimum OS and monotonically increasing version.
Show release notes and let the user defer. Never run downloaded commands.

* DEB and RPM use signed distribution repositories and the system package
  manager for updates and elevation. The app opens its package page.
* Arch users rebuild the reviewed AUR recipe with makepkg or their own
  helper. Verify source hashes and release signatures before installation.
* For AppImage and the user tarball, verify signature, size and digest in
  a sibling temporary location. Ask to quit after saving drafts. Swap the
  whole version atomically, retaining one rollback copy. Offer a manual
  download for read-only locations. Leave profiles and identities alone.
* On Mac check Developer ID and notarization. Windows uses a signed
  installer with a verified publisher. Delegate replacement to the OS.
