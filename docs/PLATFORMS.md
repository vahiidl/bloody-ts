# Platform support

| Desktop | Status | Build and test |
| --- | --- | --- |
| Linux x86-64 | Primary target. Wayland or X11, glibc 2.36 or newer. | [Build instructions](../CONTRIBUTING.md) and [Linux packages](../native/blood/packaging/PACKAGES.md) |
| Windows x64 | Development preview. Portable ZIP and per-user installer targets. | [Windows workflow](../.github/workflows/windows.yml) |
| macOS on Apple Silicon | Development preview. App bundle and disk image targets. | [macOS workflow](../.github/workflows/macos.yml) |

## What the tests cover

The [Linux workflow](../.github/workflows/linux.yml) runs the Blood suites, checks the protocol against a local test peer and opens packaged clients on a virtual display. The installer runs on Debian 12, Ubuntu 24.04, Fedora 42 and Arch Linux.

The native preview workflows run manually or on version tags. They cross-compile the shared Blood code on Linux and test startup, replay, identity persistence and window creation on the target OS. These checks do not cover a live voice conversation, microphone permissions or desktop integration. Check the workflow results for the revision you want to try.

## Porting

The [platform adapters](../native/blood/ports) replace Linux-specific services during a build. Windows uses Winsock and local app data. macOS uses POSIX sockets and Application Support. The UI, chat state and TS3 session logic are shared. Global shortcuts, notifications, file transfers and name resolution can differ from Linux. Report your OS version, architecture and build when [reporting problems](../CONTRIBUTING.md).
