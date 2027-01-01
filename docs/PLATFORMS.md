# Bloody TS on other desktops

**Linux runs. Windows x64 links. macOS arm64 has target objects.**
The Windows and Mac builds are development previews. Neither has run on
its target yet. See the [package guide](../native/blood/packaging/PACKAGES.md)
for the tested Linux packages.

## Blood 0.0.30 build checks

Use a fresh scratch directory, Blood 0.0.30, Python, Clang and LLVM tools.
The normal Linux build reads no source from `native/blood/ports`. These
commands select providers in a temporary copy and reject Linux-only
imports in Blood's LLVM output.

```sh
native/blood/ports/build macos-arm64 "$D/mac" objects
native/blood/ports/build windows-x64 "$D/win" objects
native/blood/ports/windows "$D/windows" "$D/downloads"
```

The third command needs LLD, bsdtar, rsvg-convert, curl and sha256sum.
It builds the GUI, helper and offline driver consumer, resolves DLL
imports recursively and places assets and licences next to the binaries.
The output includes checkdriver.exe for testing. Exclude it from an install.
Keep the cache private. The build downloads immutable package filenames
and checks SHA-256 against `ports/ucrt64.sha256` before extracting anything.

For Mac, create `$D/mac/assets` and run `native/blood/ports/assets "$D/mac/assets"`
on the build host. Copy the assets and all three .objects directories
to Apple Silicon. On macOS 15+ with Python 3.14 and the existing Apple
command line tools, run `native/blood/ports/macos INPUT OUT`. The script
checks the downloads against `ports/osx-arm64.sha256`, links with the
runner's system libraries, signs the nested code and bundle ad hoc, then
runs the offline consumer. A disk image should be copied to the user's
Applications folder. The DMG and Windows setup scripts have not run yet.

Both preview workflows use the same pinned Linux Blood archive for cross
compilation. The Windows job runs the resulting PE files. The Mac job
links on Apple Silicon. They exercise the offline TS3 consumer, replay,
two identity reads in separate helper processes, a second launch and a
native window capture. These are smoke tests. The full Blood suites
currently run only on Linux. No TeamSpeak server is downloaded or run.
The workflows retain test inputs briefly for diagnosis and never publish
a release. Start them manually in Actions or push a version tag such as
`v0.1.0`. Ordinary branch pushes and pull requests skip both previews.

## What was checked on Linux

| Target | Verified here | Still needs a native machine |
|---|---|---|
| Windows x64 | Three PE32+ executables linked with MinGW-w64 UCRT. All 634 named imports from 28 bundled DLLs resolved. Compile-time checks cover FreeType's 32-bit long fields. | Loader and window startup, ACLs, helper pipe behavior, WASAPI, desktop integration and installation. Wine was absent. |
| macOS arm64 | Blood emitted 303 Mach-O objects across the three entries. All 22 selected library install names and their non-system dependencies were present. | C compilation against Darwin headers, native link, signing, launch, capture, microphone permissions and DMG installation. No Apple SDK was used here. |

## Services and release limits

Both ports use SDL3 for audio, timers, process management, clipboard, links,
file dialogs and focused push to talk. The Dock or taskbar can request
attention without exposing message text. Native notification banners and
actions are outstanding. Fontconfig reads system font directories.
FreeType, HarfBuzz, FriBidi and utf8proc perform text layout and rendering.
Both use OpenSSL, libgcrypt, libsodium and Opus as separate dynamic
libraries. The Windows packages come from [MSYS2 UCRT64](https://repo.msys2.org/mingw/ucrt64/)
and Mac packages from [conda-forge](https://conda.anaconda.org/conda-forge/osx-arm64/).
Keep notices and dynamic replacement rights, including the LGPL libraries.
Before public distribution retain corresponding sources and build recipes
for the exact redistributable versions and review signing and licensing.

The Windows helper uses Winsock and nonblocking standard pipes. It creates
owner-only stores under LocalAppData, validates private ACLs and uses
LockFileEx and same-directory replacement. Mac retains POSIX locks, pipes
and UDP, with profiles under Library/Application Support by default.
Validated launch requests reach the existing invitation review via a
per-user Windows mapping or a Unix datagram in a private Mac directory.
A native runner must still exercise both implementations.

First verify an address and port, identity persistence, changed-key warning,
guest chat and two-way audio with focus loss. Then verify settings, history,
several servers, draft isolation and device changes. Direct DNS is wired.
SRV, nickname lookup, transfers, web previews, global keys and full native
notifications remain incomplete. Windows recording and pad imports are
disabled. Check the existing signed client platform/version pair before
shipping. There is no Intel Mac build in this round.

Without notarization, Gatekeeper may block the downloaded Mac app or show
an unidentified developer warning. An unsigned Windows installer may
trigger SmartScreen and show an unknown publisher. The previews do not
alter either policy. Store manifests, one-line installers and verified
current signing prices remain release work.

## How close Linux is

- **GNOME and KDE on Wayland** can keep the fast path. Both [GNOME] and [KDE] list file and global shortcut portals. Check installed portal versions, permission prompts, actual key release, notification actions, fractional scaling and restored drafts. Use focused keys if the portal is unavailable. The app reads GTK, GNOME and Plasma preferences and resolves fonts with Fontconfig.
- **X11 and Xwayland** use SDL’s native XImage on packed XRGB8888 displays. The shared canvas tracks painted tiles and updates changed rectangles. A local fade updates the moving area. Full-window effects still update the whole window. Other pixel layouts use SDL conversion. Global push to talk is disabled. Restored drafts work as on Wayland. Enter sends to the displayed conversation.

## How much speed is at stake

Private Sway and Xwayland at 2560×1440, 240 Hz. Installed means `6b166e6`, which already used native rectangles. The older 14 ms and 260 MiB measurement used software GL. The client had 2,000 messages plus 48 emoji messages. Times are median milliseconds to the first SDL update return on X11 or surface commit on Wayland. Neither measures visible pixels.

| Size | Path | Type | Scroll | Menu | Find | RSS MiB |
|---|---|---:|---:|---:|---:|---:|
| Default | Installed X11 | 2.19 | 2.76 | 3.21 | 3.20 | 62.8 |
| Default | New X11 | 1.41 | 1.70 | 2.15 | 2.39 | 62.8 |
| Default | Wayland | 1.40 | 1.60 | 1.86 | 2.34 | 75.2 |
| Compact | Installed X11 | 2.27 | 2.79 | 3.26 | 3.06 | 62.7 |
| Compact | New X11 | 1.39 | 1.59 | 1.55 | 2.01 | 62.8 |
| Compact | Wayland | 1.51 | 1.75 | 1.17 | 2.69 | 74.8 |

Both orders on CPU 4, dark and light, gave 48 typing, 48 scroll, 16 menu and four Find samples per X11 build and size. Wayland has one run per theme. The 20 settled pictures matched across both X11 builds and Wayland with the pointer aligned. Native X events exercised copy and paste, parked and fresh sends to a synthetic helper, PNG drop and resize. No live server, native Xorg or hardware rendering test. For future ports, measure native rectangle updates against a retained texture on actual hardware.

---

## Appendix · Evidence and port checklist

### Blood 0.0.28

**Read.** The [release] ships Linux x64 and arm64, Mac arm64 and Windows x64 compilers. The [target table] gives macOS 15 as the floor. Intel Mac is cross-build only without CI. [Windows x64] is experimental with compiler CI. Windows arm64 has ABI checks only. Of those four Mac and Windows targets only Apple arm64 supports static libraries. All list executable and LLVM intermediate code (IR) output. Mobile and WebAssembly profiles have separate SDK and output limits.

**Tried on Linux x64.** Blood `#de7e0ab5`, Clang 23.1.5. Read `blood build --help` and `blood guide ffi`. Ran `blood build --release ENTRY --target TARGET --emit FORMAT -o OUT` with both `exe` and `ir` on a return-zero program, the TS3 library consumer `checkdriver.main` and `ts3helper.main`.

| Target | Observed result |
|---|---|
| `linux-x64` | All three linked and emitted IR. Tiny and the socket-free driver check exited 0. |
| `macos-arm64`, `macos-x64` | All three emitted IR. The helper manifest omitted the Linux-only C source. GNU ld rejected the link. Apple LLD could not find `libSystem` from the Mac SDK when linking tiny arm64. |
| `windows-x64`, `windows-arm64` | Tiny emitted IR. LLD lacked `kernel32.lib`, UCRT and other SDK/runtime libraries. Both TS3 entries failed even IR generation on POSIX `poll` in `wait_quiet` or `wait_fd`. |

**Retested after splitting the Linux code, based on `947e437`.** From the app directory for `sonora.main` and from `ts3` for `ts3helper.main` and `checkdriver.main`, run `blood build --dev ENTRY --target TARGET --emit ir -o DIR`, then `--emit exe` when IR succeeds.

- **macos-arm64** produced `aarch64-apple-darwin` IR for all three. GNU ld rejected all three links at `unrecognised emulation mode: llvm`. The app IR still imports epoll, eventfd, timerfd, inotify, memfd, Fontconfig and sd-bus. An Apple linker and SDK alone cannot fix that.
- **windows-x64** stopped before IR. The first rejected imports were `flock` in `mic_lock`, `poll` in `name_reply` and `poll` in `wait_input`, respectively. Each build stopped at its first error. Neither OS ran a binary.

### Lessons from other clients

[Switchblade at 77832ce](https://github.com/anomalyco/switchblade/tree/77832ce)
selects native host sources per target in `libs/switchblade_host/package.blood`.
Its Windows tray and hotkey code belongs to that host. Its Linux packaging
tool stages common files once and verifies a pinned AppImage runtime.
The release workflow stages the AUR recipe separately from publication,
signing and notarization. Its update policy and host dispatch are separate.
Bloody TS uses these boundaries while keeping the existing SDL event loop,
a local-only Arch recipe and no updater until public hosting exists.

[Hex at fabc187](https://github.com/anomalyco/hex/tree/fabc187) separates
microphone activity by OS in `src/microphone_activity` and keeps shortcut
state independent of input delivery. Its Mac microphone key remembers
which press owns a release even when bindings change. Bloody TS shares the
SDL focus and release checks in `focused_keys.blood`. Keep global holds
disabled until a native backend can account for both edges. A tray icon
by itself conveys no permission to listen or keep recording.

### Original port checklist (Blood 0.0.28)

Paths start at `native/blood`. Keep the same namespace and function signatures when selecting a different implementation. The event loop requests a deadline through `desktop_wait` and arms a helper stream through `arm_stream`. The helper owns pipe reads and writes. The wire package waits for cancellation or a datagram. Preserve bounded nonblocking I/O and close ownership. Front ends share tile comparisons, draft handling and ordinary SDL input.

| Current dependency | macOS | Windows |
|---|---|---|
| `linux_shm`, `linux_wayland`, `voice_layer`, `session_activation` — Wayland surfaces, memfd, mmap, buffer release | SDL Cocoa window and Metal texture, test Retina pixel sizes | SDL Win32 window and Direct3D texture or GDI, test mixed DPI |
| `linux_wait`, `linux_desktop` — epoll, eventfd, SDL pipe descriptor, Linux clocks and errno | Keep SDL process, kqueue and stop pipe. Use SDL clocks and platform errors on both | Blocking pipe worker with cancellation or custom overlapped pipes. Wake SDL by event, never idle polling |
| `linux_session` — private same-user launch requests | Local socket with peer checks and app activation | Private named pipe, user ACL and foreground activation |
| `ts3/helper/linux_io`, `ts3/wire/linux_io` — fd 0/1, SIGPIPE, fcntl, read/write, poll | POSIX pipes and sockets with Darwin constants and error codes | Binary standard handles, cancellable reads and writes, Winsock send/recv and socket events. Keep bounded queues and confirmed shutdown |
| `ts3/helper/linux_dns` — Linux addrinfo layout, resolver and randomness | Darwin address types, libresolv and arc4random | GetAddrInfoW, DnsQuery for SRV and system RNG |
| `ts3/wire/{package,primitives.c}`, `ts3/session/session`, `ts3/wire/login` | Link OpenSSL 3, libgcrypt and libsodium for target. Review the signed Linux platform/version pair before shipping either port | Same libraries for MSVC, keep the shared C build stamp. Changing the platform string alone breaks validation |
| `linux_storage` — executable, helper, XDG and local file metadata | Bundle resources, bundled helper, Application Support | Executable directory, helper.exe, LocalAppData. Verify Unicode drive and UNC paths, filename splitting and separators |
| `linux_storage`, `ts3/{wire,voice,clips}/linux_files` — ownership, locks, exclusive files | Keep restrictive POSIX modes, no-follow and atomic writes. Keychain for secrets | User ACLs, DPAPI, LockFileEx, reject reparse points, exclusive create and atomic replacement |
| `shortcut_bus`, `shortcut_portal` — sd-bus, XKB, global holds | Carbon hotkey press and release for supported chords | RegisterHotKey plus explicit release tracking. Disable unsupported holds on either OS |
| `notification_bus`, `linux_picker` — desktop notifications and portal dialogs | UserNotifications and SDL open/save dialogs | Windows app notifications and SDL open/save dialogs |
| `linux_desktop`, `appearance_{settings,keyfile,watch}`, `linux_fonts` — Omarchy, GIO, inotify and Fontconfig | SDL theme events and Core Text font lookup | SDL theme events and DirectWrite font lookup |
| `paint`, `linux_abi`, `abi.h` — native imports and offsets | Bundle fallback faces. Keep FreeType, HarfBuzz, FriBidi, utf8proc and libpng on both | Recheck every offset. Win64 long and FreeType long are 32-bit. Test emoji and right-to-left shaping |
| `sounds`, `ts3/voice/{package,sdl,streams,devices,opus}` | SDL Core Audio and Opus. Set NSMicrophoneUsageDescription, allow audio input and verify helper permission | SDL WASAPI and Opus. Test Windows microphone privacy and device changes |
| `linux_runtime`, `ts3/helper/linux_transfer` — curl, /proc/self/fd, Linux library names and optional heap trimming | Bundle libcurl, TurboJPEG and SQLite. Use directory-relative file operations | Same DLLs with checked ABI and handle-based files. Preserve URL confirmation, no redirects, 2 MiB and 10 s limits on both |
| `package`, `build`, `ts3/build`, `abi.h`, `bloody-ts.desktop` | Blood `Ffi.macos` links and ABI checks, prebuilt SVG assets, .app bundle and Info.plist | `Ffi.windows` links, ABI checks, PowerShell build, resources and DLL packaging. Replace GNU strip and shell paths |

### SDL source and measurement

[SDL 3.4.22 video] sends a full rectangle for `SDL_UpdateWindowSurface`. Its texture path combines rectangles into a [full-width band], then draws the texture. [GDI] defaults to one BitBlt per rectangle on Windows. The [renderer] accepts individual texture patches. Rebuild on resize or device reset. [Windows SDL processes] use ordinary pipes and handles, so overlapped I/O needs separately created pipes.

Used the chat portion of `benchmarks/wayland` in Default with a synthetic helper, private headless Sway at 240 Hz, software GL and cores 0,2,4,6. The second run hid the SDL Wayland display property in the benchmark interceptor to select the fallback in the same binary.

[release]: https://github.com/anomalyco/blood/releases/tag/v0.0.28
[target table]: https://github.com/anomalyco/blood/blob/v0.0.28/docs/targets.md
[Windows x64]: https://github.com/anomalyco/blood/blob/v0.0.28/docs/windows-bootstrap.md
[SDL 3.4.22 video]: https://github.com/libsdl-org/SDL/blob/release-3.4.22/src/video/SDL_video.c#L490
[full-width band]: https://github.com/libsdl-org/SDL/blob/release-3.4.22/src/video/SDL_rect.c
[GDI]: https://github.com/libsdl-org/SDL/blob/release-3.4.22/src/video/windows/SDL_windowsframebuffer.c
[renderer]: https://github.com/libsdl-org/SDL/blob/release-3.4.22/src/render/SDL_render.c#L2321
[Windows SDL processes]: https://github.com/libsdl-org/SDL/blob/release-3.4.22/src/process/windows/SDL_windowsprocess.c
[GNOME]: https://github.com/GNOME/xdg-desktop-portal-gnome/blob/main/data/meson.build
[KDE]: https://github.com/KDE/xdg-desktop-portal-kde/blob/master/data/kde.portal
