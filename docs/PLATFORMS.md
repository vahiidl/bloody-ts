# Platform support

| Desktop | Package | Checks |
| --- | --- | --- |
| Linux x86-64, Wayland or X11, glibc 2.36 or newer | [Linux packages](../native/blood/packaging/PACKAGES.md) | [Linux workflow](../.github/workflows/linux.yml) |
| Windows 10/11 x64 | Per-user installer or portable ZIP, preview | [Windows Server 2025 x64](../.github/workflows/windows.yml) |
| macOS 15 or newer, Apple silicon | Disk image, preview | [macOS 15 arm64](../.github/workflows/macos.yml) |

Intel Macs, macOS 14 and Windows on Arm are unsupported. Preview builds use a local test peer and simulated audio on hosted runners. We still need feedback from people using real microphones, speakers and servers.

## Install from a release

Use the [latest release](https://github.com/vahiidl/bloody-ts/releases/latest) for all downloads. Run the command for your system as a regular user. Review [install.sh](https://github.com/vahiidl/bloody-ts/releases/latest/download/install.sh) or [install.ps1](https://github.com/vahiidl/bloody-ts/releases/latest/download/install.ps1) first. Both check the package against the release’s `SHA256SUMS`. This catches damaged downloads. To check the publisher, see [provenance verification](../native/blood/packaging/PACKAGES.md#verify-a-download).

### Linux and macOS

In Terminal, run

```sh
curl -fsSL https://github.com/vahiidl/bloody-ts/releases/latest/download/install.sh | sh
```

Linux installs into `~/.local`. It needs curl, Bash, GNU coreutils, awk, tar and gzip. See [desktop libraries and other packages](../native/blood/packaging/PACKAGES.md). On a Mac the app goes into your home folder’s Applications folder. See the [macOS instructions](#macos) for first launch.

### Windows

In PowerShell, run

```powershell
& ([scriptblock]::Create((Invoke-RestMethod -UseBasicParsing https://github.com/vahiidl/bloody-ts/releases/latest/download/install.ps1)))
```

The installer runs for your account. For a manual installation or portable copy, download the package and `SHA256SUMS` from the same release.

1. In PowerShell, run `Get-FileHash .\Bloody-TS-Setup-x64.exe` and compare the SHA256 value with the installer entry in `SHA256SUMS`.
2. Double-click **Bloody-TS-Setup-x64.exe**. The app installs for your account without administrator privileges. For a portable copy, verify **Bloody-TS-windows-x64.zip** instead, extract the entire ZIP and run **bloody-ts.exe** from that folder.
3. The app has no publisher certificate. If [Microsoft Defender SmartScreen](https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/smartscreen-reputation) says **Windows protected your PC**, choose **More info**, check the filename and publisher, then choose **Run anyway** only if you trust this download. Windows 11 Smart App Control and managed PCs can block unsigned software entirely. If the option is missing, leave security settings enabled and stop.

### macOS

For a manual installation, download the disk image and `SHA256SUMS` from the same release. If you already ran the command, open the app and continue at step 3.

1. In Terminal, run `shasum -a 256 Bloody-TS-macos-arm64.dmg` in the download folder and compare with `SHA256SUMS`.
2. Open **Bloody-TS-macos-arm64.dmg**, copy **Bloody TS** to **Applications** in your home folder and eject the disk image. Double-click the copied app.
3. The app is ad-hoc signed. Apple has not notarized it. If macOS cannot verify the developer, dismiss the warning. Only if you trust this copy, open **System Settings → Privacy & Security**, scroll to **Security**, click **Open Anyway** beside Bloody TS, authenticate if asked, then confirm **Open**. Try opening the app again if the button has expired. If macOS says the app is damaged or contains malware, stop. See [Apple's instructions](https://support.apple.com/en-us/102445).
4. When you enable voice, allow **Microphone** access if requested.

## Update or uninstall

Quit Bloody TS first. Updates and removal keep your profile.

- **Linux and macOS** — update with `curl -fsSL https://github.com/vahiidl/bloody-ts/releases/latest/download/install.sh | sh -s -- update`.
- **Linux and macOS** — uninstall with `curl -fsSL https://github.com/vahiidl/bloody-ts/releases/latest/download/install.sh | sh -s -- uninstall`. On Linux, to delete local data as well, run `~/.local/opt/bloody-ts/uninstall` directly and confirm. Back up your identity first.
- **Windows** — run the installer again to update. To remove it, choose **Settings → Apps → Installed apps** (**Apps & features** on Windows 10), find **Bloody TS**, then choose **Uninstall**. For a portable copy, replace or delete the extracted folder.

## Verification and limitations

Both desktop previews cross-compile the shared app and helper on Linux. Each native runner opens and captures a window, checks single instance, replay and identity reload, tests chat and dummy voice in both directions, and exercises profile storage and automatic reconnection. Only test helpers trust the synthetic peer. Install checks exercise the packaged programs without simulating browser quarantine or SmartScreen.

Use push to talk with the window in front. System-wide shortcuts are unavailable in these previews. Desktop alerts can flash the taskbar or bounce the Dock icon. The [platform adapters](../native/blood/ports) supply Windows and macOS services at build time. Include the OS version, architecture and build when [reporting problems](../CONTRIBUTING.md).
