# Bloody TS

A desktop voice and text client for TeamSpeak servers, written in [Blood](https://github.com/anomalyco/blood). Stay in a voice channel while catching up on messages from several servers in one inbox.

![Bloody TS in Default mode with a fictional stargazing group](docs/screenshots/default-dark.png)

[Default light](docs/screenshots/default-light.png) · [Compact dark](docs/screenshots/compact-dark.png) · [Compact light](docs/screenshots/compact-light.png)

## Status

**Early and unofficial.** Bloody TS is independent of TeamSpeak. It has no client version signature of its own and uses a published official one. This conflicts with [TeamSpeak’s client terms](native/blood/ts3/README.md#license-and-terms-note). Some servers may refuse access.

Linux has automated tests and limited real-world use. TS3 is the main target. Guest login works on some TS6 servers. TeamSpeak accounts, cloud sync and screen sharing are unsupported.

## Install

Run the command for your system as a regular user. The [installers](docs/PLATFORMS.md#install-from-a-release) check the downloaded package against the latest release’s `SHA256SUMS`.

### Linux x86-64

Use Wayland or X11, glibc 2.36 or later, curl and Bash. [DEB, RPM, AppImage and Arch packages](native/blood/packaging/PACKAGES.md) are also available.

```sh
curl -fsSL https://github.com/vahiidl/bloody-ts/releases/latest/download/install.sh | sh
```

### Windows x64 · Preview

Use PowerShell on Windows 10 or 11. SmartScreen may warn about the unsigned installer. [Check the warning before continuing](docs/PLATFORMS.md#windows).

```powershell
& ([scriptblock]::Create((Invoke-RestMethod -UseBasicParsing https://github.com/vahiidl/bloody-ts/releases/latest/download/install.ps1)))
```

### macOS · Preview

Use Terminal on an Apple silicon Mac with macOS 15 or later. Apple has not notarized the app. [What to do if macOS cannot verify the developer](docs/PLATFORMS.md#macos).

```sh
curl -fsSL https://github.com/vahiidl/bloody-ts/releases/latest/download/install.sh | sh
```

To talk while a game is in front, turn on [Use in games and other apps](docs/PLATFORMS.md#talking-in-games-and-other-apps). Real-device testing is limited. See [platform limits](docs/PLATFORMS.md#verification-and-limitations) and [update and removal](docs/PLATFORMS.md#update-or-uninstall).

## What you can do

On Home, choose a nickname, enter a server address or invitation and select **Connect**. Double-click a channel to join. The microphone starts muted. Press **F4** to test your audio and **F2** to enable the microphone. In push-to-talk mode, hold **F6** to speak.

- Join multiple servers, whisper, and adjust each person’s volume.
- Send messages and files, track mentions and set reminders. Optional local message history starts off.
- Import TeamSpeak 3 bookmarks and identities, manage channels and groups, and back up your settings.

See the [feature comparison](docs/FEATURES.md), [user guide](native/blood/README.md) and [Omarchy bar controls](native/blood/packaging/README.md#omarchy-and-keyboard-bindings).

## Build

On Linux, install [Blood 0.0.30](https://github.com/anomalyco/blood/releases/tag/v0.0.30) and the [development libraries](native/blood/README.md#build-and-check). From the repository root, build and open the offline sample.

```sh
native/blood/build build
build/bloody-ts --preview
```

## Help

[Report a bug or suggest a feature](https://github.com/vahiidl/bloody-ts/issues/new/choose). Keep personal data out of reports and [report security problems privately](SECURITY.md). New contributors can start with the [architecture guide](docs/ARCHITECTURE.md) and [test instructions](CONTRIBUTING.md).

Choose **Settings → Appearance → Language**. The 33 translations are AI-written and have not been checked by native speakers. [Translation corrections](docs/TRANSLATING.md) are welcome.

## Licence

[MIT](LICENSE) · [Third-party notices](THIRD_PARTY.md) · [Changelog](CHANGELOG.md)
