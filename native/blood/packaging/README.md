# Bloody TS for Linux

Bloody TS is unofficial and has no affiliation with TeamSpeak. It connects to
TeamSpeak 3 servers and compatible TeamSpeak 6 guest sessions. The client presents a published official version
signature. TeamSpeak did not issue this signature to Bloody TS. Its reuse
conflicts with TeamSpeak's client terms. Check the terms before use or
redistribution and connect only where you have permission.

## Install, update or remove

Use an x86-64 Linux desktop with glibc. See LIBRARIES.txt for this build's
requirements. The portable build bundles most libraries. It needs Fontconfig,
libxkbcommon and libXi on the host. For a build without a lib directory,
use your distribution's packages for SDL3, libopus,
libsystemd, libxkbcommon, libwayland, FreeType, HarfBuzz, Fontconfig, FriBidi,
utf8proc, libpng, zlib, OpenSSL, libgcrypt and libsodium. SQLite 3 enables local
history. GIO reads desktop font preferences and TurboJPEG enables JPEG decoding.
Web picture previews use curl. Install a sans-serif font, Noto Color Emoji and fonts for your writing systems.
The scripts use Bash and GNU coreutils. desktop-file-utils refreshes link handlers.

After checking the archive checksum and extracting the archive, open a terminal
in this directory. Use your regular account. Do not use sudo.

- Run `./run --check` to check the required libraries, or `./run --preview`
  to explore the sample without connecting.
- Run `./install` for a new installation. Start Bloody TS from the application
  menu or run `~/.local/bin/bloody-ts`. Your desktop can offer Bloody TS for
  ts3server:// links. It will ask you to review the invitation.
- On Omarchy the launcher icon follows your theme. The installer adds
  bloody-ts.svg.tpl to the icon sets in ~/.config/omarchy/icons. After adding
  another icon set, run `./install` again. Uninstall removes the templates.
- To update, quit the app and run `./install` from the newly extracted release.
  Settings and identities stay in the user configuration folder.
- To remove, quit and run `~/.local/opt/bloody-ts/uninstall`. Press Enter to
  keep your data. Removing data deletes your identities and local messages.
  Back up your private keys first if you need to keep server permissions.

At Home enter an address from a server operator, choose a nickname and connect.
The microphone starts muted. Open Settings → Voice before talking. Use Settings
→ About to copy a short, privacy-safe description of your build.

The client, helper and artwork use the MIT licence. See licences for the full
terms, Blood runtime notices and tsdeclarations notice. The release includes
no system libraries, TeamSpeak server, official client, fonts or user data.

## Omarchy and keyboard bindings

After installing, open **Settings → Appearance → Omarchy bar → Add** or
run `~/.local/bin/bloody-ts omarchy install` in your Omarchy session.
Use **Remove** or `~/.local/bin/bloody-ts omarchy remove` to take it off.
The plugin follows app updates. **Keep running in the bar when closed**
starts off. When enabled, clicking the window close button hides the app.
Choose **Open** on the card or launch Bloody TS again to bring it back.

Click the headset to start Bloody TS or open the card. Right-click toggles
the mic, middle-click toggles sound and the wheel adjusts playback volume.
The dot means unread messages. A coloured underline marks a connection
and grows when someone speaks.

The local commands work without Omarchy too. Run them in the same Linux
user, home, runtime directory and display as the app. Use `bloody-ts control`
with one command from this table.

| Command | Result |
| --- | --- |
| `status`, `watch` | One JSON snapshot or a stream of changes. Watch waits across restarts and requires XDG_RUNTIME_DIR. |
| `show`, `hide`, `quit` | Bring back, hide or close the main window. Quit still asks about unsent work. |
| `mic`, `sound`, `away`, `dnd` | Toggle, or append `on` or `off`. For example, `mic off` mutes the mic. |
| `volume 75`, `volume +5`, `volume -5` | Set playback to 0–200 percent or step it. |
| `ptt down`, `ptt up` | Press and release push to talk with an enabled microphone. Bind both edges. |
| `connect ID` | Use a bookmark ID from the status list. Finish any open form first. |
| `join ID`, `disconnect` | Join a numeric channel ID or leave the voice server. |

An OK response acknowledges a local action. The server may still refuse
a request or ask for a password in the app. Status includes the voice
server and channel, up to 128 people, talking flags, audio state, unread
count and bookmark titles. Hide private details suppresses names and
bookmarks. No chat text or passwords are included.
