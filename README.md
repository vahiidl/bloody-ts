# Bloody TS

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/design/logo/wordmark-on-dark.svg">
  <img alt="Bloody TS logo: a headset whose microphone is a drop" src="docs/design/logo/wordmark.svg" height="52">
</picture>

**Bloody TS** is a Linux voice and text client for TeamSpeak servers. Talk in one channel while you read several servers, search messages locally and catch up in one inbox. The desktop app and its TeamSpeak protocol implementation are written in [Blood](https://github.com/anomalyco/blood).

**Unofficial.** Bloody TS is independent of TeamSpeak and has no client version signature of its own. It uses a published official signature. That conflicts with [TeamSpeak’s client terms](native/blood/ts3/README.md#license-and-terms-note).

**Early version.** The Linux app runs and its automated tests pass, but it has had little use outside the developer's own computer. Expect rough edges and please [report them](https://github.com/vahiidl/bloody-ts/issues). macOS and Windows versions are in progress and cannot be installed yet. Help is welcome.

![Default dark view of the Northstar group planning an evening of stargazing](docs/screenshots/default-dark.png)

[Default light](docs/screenshots/default-light.png) · [Compact dark](docs/screenshots/compact-dark.png) · [Compact light](docs/screenshots/compact-light.png)

## Install on Linux

Use an **x86-64** desktop with Wayland or X11 and **glibc 2.36 or later**. The oldest versions tested are Debian 12, Ubuntu 22.10 and Fedora 37. Use a supported release, such as Ubuntu 24.04 LTS. Arch Linux is also tested. [Other platforms](docs/PLATFORMS.md) are work in progress.

### For your account

Once the first release is published, run this in a terminal as your regular user. It needs curl, Bash, GNU coreutils, awk, tar and gzip. Install Fontconfig, libxkbcommon, libXi, a sans font and a color emoji font if your desktop lacks them.

```sh
curl -fsSL https://raw.githubusercontent.com/vahiidl/bloody-ts/main/install.sh | sh
```

[Read the installer](install.sh) before running it. It downloads the portable archive from GitHub Releases and checks its SHA-256 against the release manifest. This detects a damaged download. Trust in both files still depends on the publisher. For independent build provenance, use [GitHub CLI verification](native/blood/packaging/PACKAGES.md#verify-a-download).

Start **Bloody TS** from the applications menu or run `~/.local/bin/bloody-ts`. Quit the app before updating or removing it.

- **Update** and keep your settings with `curl -fsSL https://raw.githubusercontent.com/vahiidl/bloody-ts/main/install.sh | sh -s -- update`.
- **Uninstall** and keep your data with `curl -fsSL https://raw.githubusercontent.com/vahiidl/bloody-ts/main/install.sh | sh -s -- uninstall`.

To remove local data too, run `~/.local/opt/bloody-ts/uninstall` directly instead and confirm deletion. Back up your identity first to keep your server permissions.

On Omarchy, use the per-user or system package and choose **Settings → Appearance → Omarchy bar → Add**. The [bar and local commands](native/blood/packaging/README.md#omarchy-and-keyboard-bindings) can show the channel, mute the microphone and adjust volume. Remove the bar widget before uninstalling a system package. AppImage mounts are temporary and do not offer the widget.

### Other release downloads

Choose one format from the repository’s **Releases** section. Run these commands in the download directory after checking the matching entry in `SHA256SUMS`.

| System | Installation |
| --- | --- |
| Debian or Ubuntu | `sudo apt install ./bloody-ts_0.1.0-1_amd64.deb` |
| Fedora | `sudo dnf install ./bloody-ts-0.1.0-1.x86_64.rpm` |
| Arch Linux | Put `PKGBUILD` and `bloody-ts-0.1.0-arch.tar.gz` together. Review the recipe and run `makepkg -si` as a regular user with base-devel. |
| AppImage | `chmod +x bloody-ts-0.1.0-x86_64.AppImage && ./bloody-ts-0.1.0-x86_64.AppImage`. Add `--appimage-extract-and-run` without FUSE. |
| Manual local install | Extract `bloody-ts-linux-x86_64.tar.gz`, enter the folder and run `./install`. |

Use your package manager to remove a system package. AppImage users can replace or delete the file. The app does not fetch updates.

## Join your first conversation

1. Ask the server operator for an address or invitation and whether guests can join. On Home, choose a nickname, enter the address or paste the invitation, and choose **Connect**. Review any invitation before confirming it.
2. Enter a password if asked. Bloody TS creates a local identity and remembers the server’s identity. If the server’s identity changes, check with its operator before trusting the replacement.
3. Double-click a channel to join. Type in the message field and press Enter. Press **Ctrl+K** to find a person or channel.
4. The mic starts muted. Open **Voice** with **F4**, choose your devices and try **Start test** with headphones. Stop the test, press **F2** to enable the mic and hold **F6** to talk in push-to-talk mode.

![Compact light view with the channel details panel open](docs/screenshots/compact-light.png)

The screenshots use fictional people, messages and channels. Change the theme, density and message text size in **Settings → Appearance**.

## How it compares

| Task | Bloody TS | TeamSpeak 3 client | TeamSpeak 6 client |
| --- | --- | --- | --- |
| Join a TS3 server for voice and text | Yes, including guest access where allowed | Yes | Yes |
| Work with channels, private chats, files and server groups | Yes, subject to server permissions | Yes | Features depend on the server and client version |
| Keep up across servers | One inbox, mentions, reminders and local message search | Server tabs and chat logs | Server and community views |
| Share a screen or camera | No | No | Available on supported services |
| Connect to a TS6 server without an account | Guest login tested on two 6.0.0-beta15 servers | Depends on server settings | The official beta client requires sign-in |
| Use TeamSpeak accounts, communities and streams | No | No | Yes |

Bloody TS has no myTeamSpeak sign-in or cloud sync. Optional message history stays on this computer and starts off. Reactions and channel typing indicators require another Bloody TS client. Sending typing notices starts off. Global shortcuts depend on your desktop. Some servers may refuse unofficial clients. See the [feature comparison and sources](docs/FEATURES.md) and [full user guide](native/blood/README.md).

## Languages

Choose **Settings → Appearance → Language** or follow the desktop language. The [catalogues](native/blood/locales) cover English and 33 translations, including Arabic, Brazilian Portuguese, Chinese (Simplified), French, German, Japanese, Korean, Persian, Polish, Spanish and Ukrainian. **The translations are AI-written and have not been checked by native speakers.** [Corrections are welcome](docs/TRANSLATING.md).

## Build and contribute

Use [Blood 0.0.30](https://github.com/anomalyco/blood/releases/tag/v0.0.30) with its standard store and the [Linux development libraries](native/blood/README.md#build-and-check). From the repository root, run `native/blood/build build` and then `build/bloody-ts --preview` for an offline sample. The [contributor guide](CONTRIBUTING.md) covers tests, translations and building the Linux packages in a container.

For a bug report, **Settings → About → Copy details** gives a short build summary. Keep identities, messages, credentials and server addresses private. [Report security problems privately](SECURITY.md).

## Licence

Bloody TS uses the [MIT licence](LICENSE). See [third-party notices and library sources](THIRD_PARTY.md) and the [changelog](CHANGELOG.md).
