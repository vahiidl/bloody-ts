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

## Release builds

The [tag workflow](../../../.github/workflows/release.yml) checks the version in `native/blood/package.blood`, runs all three platform workflows and [assembles a single draft](../../../CONTRIBUTING.md#release-checks) with checksums and provenance. The app does not fetch updates. Install new releases using the same method you used for your current version.
