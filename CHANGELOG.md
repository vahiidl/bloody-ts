# Changelog

## 0.1.1

- Windows and macOS now connect to servers by short name, by a name with TeamSpeak service records and through TSDNS, as Linux does.
- On Windows and macOS, push to talk can work while a game or another app is in front. Turn on **Voice → Push to talk → Use in games and other apps**. macOS asks for Input Monitoring first. See [how it works and its limits](docs/PLATFORMS.md#talking-in-games-and-other-apps).

## 0.1.0

The first release targets Linux x86-64 on Wayland or X11 and includes previews for Windows 10/11 x64 and macOS 15 or later on Apple silicon.

- Talk on TeamSpeak 3 and compatible TeamSpeak 6 guest servers. Use push to talk, voice activation, whispers, recording and per-person volume.
- Keep several servers open, group bookmarks into folders and import supported TS3 profiles.
- Read channel and private messages, search history locally, and follow mentions and reminders across servers.
- Share files, manage channels and groups, and use server permissions where allowed.
- Choose Default or Compact, dark or light, and one of 34 interface languages. Translations are drafts.
- Install for your account on all three platforms. Linux also offers DEB, RPM, AppImage, an Arch recipe and optional Omarchy bar controls.
- Choose a Windows installer or portable ZIP, or install the Mac disk image. The previews need the window in front for push to talk. See [first launch and platform limits](docs/PLATFORMS.md).
- Verify downloads with a shared SHA-256 manifest and GitHub build provenance.

Read the [compatibility and signature note](native/blood/ts3/README.md#license-and-terms-note) before connecting.
