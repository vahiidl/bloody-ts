# Platform support

| Desktop | Package | Checks |
| --- | --- | --- |
| Linux x86-64, Wayland or X11, glibc 2.36 or newer | [Linux packages](../native/blood/packaging/PACKAGES.md) | [Linux workflow](../.github/workflows/linux.yml) |
| Windows 10/11 x64 | Per-user installer or portable ZIP, preview | [Windows Server 2025 x64](../.github/workflows/windows.yml) |
| macOS 15 or newer, Apple silicon | Disk image, preview | [macOS 15 arm64](../.github/workflows/macos.yml) |

Intel Macs, macOS 14 and Windows on Arm are unsupported. Preview builds use a local test peer and simulated audio on hosted runners. We still need feedback from people using real microphones, speakers and servers.

## Trying a preview

Download the artifact from a successful run of the relevant workflow and extract it first. You may need to sign in to GitHub. Keep the included `SHA256SUMS` next to the files. Check the download source before opening it. A checksum catches damage but cannot prove who published a file.

### Windows

1. In PowerShell, run `Get-FileHash .\Bloody-TS-Setup-x64.exe` and compare the SHA256 value with the installer entry in `SHA256SUMS`.
2. Double-click **Bloody-TS-Setup-x64.exe**. The app installs for your account without administrator privileges. For a portable copy, verify **Bloody-TS-windows-x64.zip** instead, extract the entire ZIP and run **bloody-ts.exe** from that folder.
3. The app has no publisher certificate. If [Microsoft Defender SmartScreen](https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/smartscreen-reputation) says **Windows protected your PC**, choose **More info**, check the filename and publisher, then choose **Run anyway** only if you trust this download. Windows 11 Smart App Control and managed PCs can block unsigned software entirely. If the option is missing, leave security settings enabled and stop.
4. To remove an installed copy, open **Settings → Apps → Installed apps** (**Apps & features** on Windows 10), find **Bloody TS**, then choose **Uninstall**. For a portable copy, quit and remove the extracted folder. Both keep your profile.

### macOS

1. In Terminal, run `shasum -a 256 Bloody-TS-macos-arm64.dmg` in the download folder and compare with `SHA256SUMS`.
2. Open **Bloody-TS-macos-arm64.dmg**, copy **Bloody TS** to **Applications** in your home folder and eject the disk image. Double-click the copied app.
3. The app is ad-hoc signed. Apple has not notarized it. If macOS cannot verify the developer, dismiss the warning. Only if you trust this copy, open **System Settings → Privacy & Security**, scroll to **Security**, click **Open Anyway** beside Bloody TS, authenticate if asked, then confirm **Open**. Try opening the app again if the button has expired. If macOS says the app is damaged or contains malware, stop. See [Apple's instructions](https://support.apple.com/en-us/102445).
4. When you enable voice, allow **Microphone** access if requested. To uninstall, quit and move the app to Trash. Your profile remains in Application Support.

### One-command installation from a release

These commands need the matching package, installer scripts and `SHA256SUMS` on a published release. Until then use the workflow artifacts above. The scripts fetch and check the package before installation. Read [install.sh](../install.sh) or [install.ps1](../install.ps1) first.

macOS, in Terminal

```sh
curl -fsSL https://github.com/vahiidl/bloody-ts/releases/latest/download/install.sh | sh
```

Windows, in PowerShell

```powershell
& ([scriptblock]::Create((Invoke-RestMethod https://github.com/vahiidl/bloody-ts/releases/latest/download/install.ps1)))
```

## Verification and limitations

Both desktop previews cross-compile the shared app and helper on Linux. Each native runner opens and captures a window, checks single instance, replay and identity reload, tests chat and dummy voice in both directions, and exercises profile storage and automatic reconnection. Only test helpers trust the synthetic peer. Install checks exercise the packaged programs without simulating browser quarantine or SmartScreen.

Use push to talk with the window in front. System-wide shortcuts are unavailable in these previews. Desktop alerts can flash the taskbar or bounce the Dock icon. The [platform adapters](../native/blood/ports) supply Windows and macOS services at build time. Include the OS version, architecture and build when [reporting problems](../CONTRIBUTING.md).
