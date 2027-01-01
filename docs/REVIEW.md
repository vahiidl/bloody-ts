# Linux release checks

The demo directory and five illustrations now live in `native/blood/assets/demo`.
The app, helper, tests and Linux packages build without the retired Rust and Qt project.

The compatibility build uses Debian 12, Clang 19 and SDL 3.4.22. Older SDL
crashed while starting X11 on a minimal Fedora image. Host Fontconfig needs
the host Expat on Arch. The compositor tests use Noto Sans Mono for combining
marks because the generic monospace alias can select a face without mark stacking.

For each release, run the [Linux checks](../.github/workflows/linux.yml).
The networkless window tests use Xvfb and dummy audio. They cover startup,
package loaders, checksum rejection and update preservation. They do not
establish microphone quality, device switching or live server compatibility.
The [Wayland harness](../native/blood/benchmarks/wayland) uses simulated
sessions. The [voice harness](../native/blood/benchmarks/voice) requires
a separate, authorized local test environment.

Before publishing, review the [terms](../native/blood/ts3/README.md#license-and-terms-note),
the [notices](../THIRD_PARTY.md) and the tag's source and binary assets together.

## 0.1.0 preflight

The local container run passed 824 app and 184 TS3 tests, replay, the
independent peer and the helper checks. The installer rejected damaged
and truncated archives and preserved the profile on update and removal.
DEB windows opened on Debian 12 and Ubuntu 22.10 and 24.04, RPM on
Fedora 37 and 42, the local recipe on Arch, and extracted AppImage on
Debian 12. Checks also cover the system and user plugin launcher paths
and the absence of an installable widget in the temporary AppImage mount.
Actionlint passed. The hosted workflows, release, attestation and public
installer endpoints still need a real repository.
