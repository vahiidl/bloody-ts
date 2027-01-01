"""Small, checked substitutions in the private non-Linux source tree."""
from pathlib import Path
import sys

target, root = sys.argv[1], Path(sys.argv[2])
ports = Path(__file__).parent


def change(name, old, new):
    path = root / (name + ".blood")
    text = path.read_text()
    if old not in text:
        raise ValueError(f"{path}: missing {old}")
    path.write_text(text.replace(old, new))


bar = (root / "bar_settings.blood").read_text()
change("bar_settings", bar[bar.index("priv fn bar_available"):bar.index("priv fn bar_card")], "")
change("linux_abi", "service Native {", 'service Native {\n    fn missing(path:std.ffi.CStr) -> bool = "bts_missing";')
change("linux_abi", "service Native {", 'service Native {\n    fn move_new(src:std.ffi.CStr,dst:std.ffi.CStr) -> bool = "bts_rename_new";')
change("linux_abi", '"SDL_GetModState"', '"bts_modifiers"')
change("linux_abi", '"SDL_WaitEventTimeout"', '"bts_wait"')
change("linux_abi", '"wmemset"', '"SDL_memset4"')
change("linux_abi", '"FcInitLoadConfigAndFonts"', '"bts_fonts"')
change("linux_fonts", 'if shared {Native.fc_reference(0)} else {Native.fc_config()}', 'Native.fc_config()')
# Fontconfig has no system aliases in the standalone bundle.
family = "Segoe UI" if target == "windows-x64" else "Helvetica Neue"
change("typography", 'family: str = "system-ui"', f'family: str = "{family}"')
change("paint", 'face_patterns("Liberation Sans"', f'face_patterns("{family}"')
change("package", 'symbols: [', 'symbols: ["bts_*", ')
change("package", target.split("-")[0]+": Link {", target.split("-")[0]+': Link { c_sources: ["desktop.c"],')
(root / "desktop.c").write_bytes((ports / "desktop.c").read_bytes())

# Reuse the same reserved-key, mute, whisper and hold gates as Linux.
portal = (ports.parent / "shortcut_portal.blood").read_text()
edge = portal[portal.index("priv fn global_edge("):portal.index("priv fn receive_portal(")]
(root / "talk_port.blood").write_text((ports / "talk.in").read_text() + "\n" + edge)
(root / "talk.c").write_bytes((ports / "talk.c").read_bytes())
change("package", '"desktop.c"', '"desktop.c", "talk.c"')
change("voice", "struct VoicePanel {", "struct VoicePanel {\n    request_talk:bool = false,")
change("voice", "!a.audio.prefs.activation && a.audio.binding.is_empty()", "!a.audio.prefs.activation")
# Permission requests are transient UI actions. Restoring settings, switching
# servers and reading a saved shortcut must never trigger the system prompt.
for file, assignment in (("mic_hint", "true"), ("mute_keys", "!a.audio.prefs.global_ptt"),
                         ("voice_screen", "!a.audio.prefs.global_ptt && !back")):
    line = "a.audio.prefs.global_ptt = " + assignment
    change(file, line, line + "\n        a.audio.request_talk = a.audio.prefs.global_ptt")

change("ts3/helper/package", "symbols: [", 'symbols: ["bts_resolve", "bts_query", "bts_ticket", "bts_curl", ')
change("ts3/wire/package", '"primitives.c"', '"primitives.c", "network.c"')
(root / "ts3/wire/network.c").write_bytes((ports / "network.c").read_bytes())
(root / "ts3/wire/discovery.h").write_bytes((ports / "discovery.h").read_bytes())

# Reuse the transfer protocol and stream loop. Portable directory
# descriptors replace the Linux-only file descriptor path.
transfer = root / "ts3/helper/linux_transfer.blood"
text = transfer.read_text()
text = text[:text.index("    let dir = std.os.open(parent,")]
text = text.replace("code == 11 || code == 4", "code == std.os.EAGAIN || code == std.os.EINTR")
text = text.replace("needs {std.os.Libc,std.sys.Clock}", "needs {std.os.Libc,std.sys.Clock,wire.Native}")
text = text.replace('!t.local.starts_with("/")', '!std.path.is_abs_in(std.path.host_flavor(),t.local)')
for op in ("parent", "file_name"):
    text = text.replace(f"std.path.{op}(", f"std.path.{op}_in(std.path.host_flavor(),")
transfer.write_text(text + (ports / "transfer.in").read_text())

if target == "macos-arm64":
    change("package", "macos: Link {", 'macos: Link { frameworks: ["ApplicationServices", "AppKit"],')
    change("package", 'libs: ["SDL3"', 'libs: ["objc", "SDL3"')
    change("talk_key", 's.push("CTRL+")', 's.push("CMD+")')
    change("talk_key", 's.push("LOGO+")', 's.push("CTRL+")')
    # SDL sends Apple URL events as drops. Consume invitation URLs before
    # a file picker, an identity import or an upload can see them.
    change("events", "        let mini_changed = false", """        let mini_changed = false
        if available && ev[0]&0xffffffff == 0x1000 {
            let url = dropped_path(ev[5])
            if invite_url(url) {
                if inbox.reviews.len() < 16 && launch_value(url,"","") is .Some(request) {
                    inbox.reviews.push(request)
                    mini_changed = true
                }
                available = false
            }
        }""")
    change("keymap", 's.push("Ctrl+")', 's.push("Cmd+")')
    change("keymap", 's.push("Super+")', 's.push("Ctrl+")')
    change("edit_commands", 'Ctrl+', 'Cmd+')
    change("l10n", "priv fn tr(l:Language,key:str) -> str {", """priv fn tr(l:Language,key:str) -> str {
    let label = translated(l,key)
    if label.contains("Ctrl+") {return label.replace("Ctrl+","Cmd+")}
    label
}
priv fn translated(l:Language,key:str) -> str {""")
    change("package", '"desktop.c"', '"desktop.c", "mac-session.c"')
    (root / "mac-session.c").write_bytes((ports / "mac-session.c").read_bytes())
    # SDL reports Contents/Resources in a bundle, but the helper lives
    # next to the executable. Leave unbundled development paths alone.
    change("linux_storage", 'if teamspeak {"$folder/bloody-ts-helper"}',
           'if teamspeak && folder.ends_with("/Contents/Resources") {return "$folder/../MacOS/bloody-ts-helper"}\n    if teamspeak {"$folder/bloody-ts-helper"}')
    for name in ("linux_storage", "ts3/wire/linux_files"):
        change(name, '/.config"', '/Library/Application Support"')
    sys.exit()

# Older Windows curl versions do not support --fail-with-body.
# named_reply already checks the exact HTTP status, including 404.
change("ts3/helper/discovery", '"--fail-with-body",', '')
# A URL dispatched by Windows is one argument, never additional options.
if "let flag = args[i].clone()" in (root / "main.blood").read_text():
    change("main", 'if flag == "--preview"', """if flag == "--invite" {
                    if i != 1 || args.len() != 2 || !invite_url(args[1]) {return 2}
                    continue
                }
                if flag == "--preview" """.rstrip())
change("ts3/voice/wave", '!path.starts_with("/")', '!std.path.is_abs_in(std.path.host_flavor(),path)')
change("ts3/voice/wave", 'p.name.replace("/","_")', 'p.name.replace("/","_").replace("\\\\","_").replace(":","_")')
change("ts3/voice/linux_files", '(std.os.Libc.write(raw,bytes) ?? -1) == bytes.len().to_i64()', """let fd = std.os.from_raw(raw)
    let ok = true
    std.os.write_all(fd,bytes) ?? {ok = false}
    let _ = std.os.into_raw(move fd)
    ok""")

# Validate each filename below the drive root, keeping the original
# spelling for the native file APIs.
change("recorder_row", 'name.contains("/")', r'name.contains("/") || name.contains("\\") || name.contains(":")')
change("recorder_row", 'let uri = "file://${encoded_path(folder).replace("%2F","/")}"',
       r'''let escaped = encoded_path(folder.replace("\\","/")).replace("%2F","/").replace("%3A",":")
            let uri = "file:///$escaped"''')
change("file_picker", 'let i = 7u64', '''let i = 7u64
    if uri.len() > 10 && uri.byte(9) == 58 && uri.byte(10) == 47 {i = 8}''')
change("upload", 'for part in value.split("/")', r'''let path = value.replace("\\","/")
    let pieces = path.split(":")
    if pieces.len() != 2 || pieces[0].len() != 1 || !pieces[1].starts_with("/") || path.ends_with("/") {return false}
    for part in pieces[1].split("/")''')
for variable in ("home", "config"):
    change("migration_source", f'{variable}.starts_with("/")', f"std.path.is_abs_in(std.path.host_flavor(),{variable})")
change("migration_source", 'let escaped = path.replace("%"', r'let escaped = path.replace("\\","/").replace("%"')

# Windows LLP64, checked against the exact target headers in desktop.c.
for name in ("emoji", "paint"):
    change(name, "f.face+152", "f.face+120")
    for a, b in [(152,104),(156,108),(160,112),(168,120),(178,130)]:
        change(name, f"slot+{a}", f"slot+{b}")
change("paint", "slot+192", "slot+144")
change("paint", "slot+196", "slot+148")
change("font_sizes", "face+160", "face+128")
change("linux_abi", '"SDL_CreateWindow"', '"bts_window"')
change("linux_abi", '"FT_Set_Transform"', '"bts_transform"')
change("linux_abi", '"uncompress"', '"bts_unpack"')

# These services are already provided at the process boundary. Pass
# the same capability down to the Windows I/O operations.
import re
def native_effect(name, effect):
    path = root / (name + ".blood")
    def add(match):
        if effect in match[0]:
            return match[0]
        return match[0].replace("std.os.Libc", effect + ",std.os.Libc")
    path.write_text(re.sub(r"needs\s*\{[^}]*\}", add, path.read_text()))


change("ts3/wire/native", "service Native {", "service Native {\n" + (ports / "wire-native.in").read_text())
for name in ("srv", "tsdns", "nickname", "resolve"):
    native_effect("ts3/helper/" + name, "std.sys.Clock")
change("ts3/helper/tsdns", """        let p = std.os.poll_batch(fd.borrow().raw_fd(),1)
        if (std.os.Libc.poll(mut p,std.ffi.CNfds.from_u64(1),250) ?? 0) <= 0 {break}
        let n = std.os.recv(fd,mut data[used..])""", """        let n = read_name(fd,mut data[used..])""")
for name in ("connection", "idle", "license_ack", "passwords", "pump"):
    native_effect("ts3/wire/" + name, "Native")
for name in ("input", "output", "main", "passwords", "resolve", "transfer"):
    native_effect("ts3/helper/" + name, "wire.Native")

common = (ports / "private-native.in").read_text()
change("ts3/wire/native", "service Native {", "service Native {\n" + common)
change("linux_abi", "service Native {", "service Native {\n" + common + """
    fn upgrade(fd:i32) -> bool = "btw_upgrade";
    fn hardlink(src:[u8],dst:[u8]) -> bool = "btw_link";
    fn file_size(path:[u8]) -> i64 = "btw_size";
""")
change("package", '"bts_*"', '"bts_*", "btw_*"')
change("package", '"desktop.c"', '"desktop.c", "private.c"')
change("package", "windows: Link {", 'windows: Link { c_flags: ["-DBTS_DESKTOP"],')
change("ts3/wire/package", '"network.c"', '"network.c", "private.c"')
for directory in (root, root / "ts3/wire"):
    (directory / "private.c").write_bytes((ports / "private.c").read_bytes())
change("ts3/wire/private_files", "file ownership and permissions (0600)", "the owner and private Windows permissions")
for path in root.glob("*.blood"):
    if "std.os.Libc" in path.read_text():
        native_effect(path.stem, "Native")

# The unqualified std.path helpers in 0.0.30 parse POSIX paths even on
# Windows. SDL returns backslashes, including after the executable folder.
for path in root.glob("*.blood"):
    text = path.read_text()
    for op in ("parent", "file_name"):
        text = text.replace(f"std.path.{op}(", f"std.path.{op}_in(std.path.host_flavor(),")
    path.write_text(text)
