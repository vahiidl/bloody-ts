"""Keep portable state-machine tests, adapting OS-specific checks in the test tree only."""
from pathlib import Path
import re
import sys

source = Path(__file__).resolve().parents[1]
root = Path(sys.argv[1])
(root / "native_recording_tests.blood").write_bytes((source / "ports/recording-test.in").read_bytes())


def section(name, start, end):
    text = (source / (name + ".blood")).read_text()
    i = text.index(start)
    return text[i:text.index(end, i)]


def replace(name, old, new):
    path = root / (name + ".blood")
    text = path.read_text()
    if old not in text:
        raise ValueError(f"{name}: missing {old}")
    path.write_text(text.replace(old, new))


# These pure functions have no D-Bus, socket, Wayland or inotify calls.
# Include them to exercise the same data and transitions on every host.
parts = [
    section("appearance_watch", "struct EntryWatch", "struct Monitors"),
    section("appearance_watch", "priv fn word(", "priv fn earlier("),
    section("linux_session", "priv fn session_address(", "priv fn session_peer("),
    section("shortcut_portal", "priv fn reset_binding(", "priv fn portal_response("),
    section("shortcut_portal", "priv fn global_edge(", "priv fn receive_portal("),
    section("shortcut_portal", "priv fn check_desktop(", "priv fn login_signal("),
    section("notification_bus", "priv fn open_pending(", "// Address only"),
]
services = (root / "services_port.blood").read_text()
replace("services_port", services[services.index("priv fn global_edge("):], "")
replace("services_port", "priv struct ShortcutPortal {", "priv struct ShortcutPortal {locked:bool=false,saver:bool=false,sleeping:bool=false,down:bool=false,")
replace("services_port", "priv struct Notifier {", "priv struct Notifier {pending:Option<AlertTarget> = .None,until:u64=0,")
(root / "state_tests.blood").write_text("namespace bloody_ts\n" + "\n".join(parts))

# Swap the Linux-specific operations for the corresponding native contracts.
replace("background_voice_tests", 'uses XKB trigger spelling', 'keeps printable keys local')
for label, code in [("ALT+slash", "47"), ("eacute", "0xe9")]:
    replace("background_voice_tests", f'assert (portal_trigger(v.prefs) ?? "") == "{label}"',
            f'assert talk_code(v.prefs) == {code} && portal_trigger(v.prefs) is .None')
replace("background_voice_tests", section("background_voice_tests", 'test "portal descriptor', 'test "a repeated desktop'), '''
test "SDL waits for a posted event and consumes it once" {
    provide { Native,Changes } {
        assert Native.init(0x4000)
        defer Native.quit()
        let event = [0u64;16]
        event[0] = 0x8000
        assert Changes.post_event(mut event)
        assert Native.timeout(mut event,100) && event[0].to_u32() == 0x8000
        assert !Native.timeout(mut event,0)
    }
}

''')
replace("quiet_tests", section("quiet_tests", "        let poller =", "    }\n}"), '''        let alarm = QuietAlarm {}
        let delay = quiet_wait(mut alarm,quiet_deadline(p),-1)
        assert delay > 0 && delay <= 900000 && alarm.until == t+900
        assert quiet_wait(mut alarm,0,-1) == -1 && alarm.until == 0
''')
replace("shared_render_tests", section("shared_render_tests", 'test "a resize invalidates', 'test "dialog dimming'), '''
test "the SDL surface follows a resize in both directions" {
    provide { Native,std.Unsafe } {
        assert Native.init(32)
        defer Native.quit()
        let c = Canvas {}
        let a = App {manager:true,d:Directory {}}
        for width in [720i32,512,720] {
            let win = Native.window(c"Surface",width,720,8)
            assert win != 0
            defer Native.destroy(win)
            assert resize(mut a,mut c,win)
            assert c.width == width && c.height > 0 && c.pixels.len() >= (width*c.height).to_u64()
        }
    }
}
''')
replace("linux_desktop_tests", section("linux_desktop_tests", "        let n = Notifier", "    }\n}"), '''        let n = Notifier {}
        a.alerts.desktop_missing = true
        a.alerts.retry_desktop = true
        assert desktop_events(mut n,mut a,0)
        assert !a.alerts.desktop_missing && a.alerts.prefs.desktop && !a.alerts.retry_desktop
        assert !desktop_events(mut n,mut a,0)
''')
if (root / "private.c").exists():
    replace("file_tests", '"/data', '"C:/data')
    replace("file_tests", 'file:///data/', 'file:///C:/data/')
    replace("file_tests", '"/dir/', '"C:/dir/')
    replace("file_tests", '"/photo', '"C:/photo')
    replace("backup_tests", 'tmp.path().starts_with("/")', 'std.path.is_abs_in(std.path.host_flavor(),tmp.path())')
    replace("backup_tests", 'let root = tmp.path()', '''let root = "${tmp.path()}/private"
        assert ensure_private_dir(root)''')
    replace("backup_tests", 'std.sys.Fs.make_dir_all("$root/profile-$id")?', 'assert ensure_private_dir("$root/profile-$id")')
    replace("hypr_config", 'path.starts_with("/")', 'std.path.is_abs_in(std.path.host_flavor(),path)')
    replace("hypr_config", 'std.os.fchmod(raw,std.sys.stat_mode(st).to_u32()&511) ?? {return false}',
            'if !Native.secure(std.bytes.of_str(temp),false,false) {return false}')
    replace("ts3/wire/profile_tests", 'std.sys.Fs.write(path,[])?', '''assert delete_private(path)
                assert Native.write_new(std.bytes.of_str(path),[],true)''')
    # Exercise the same socket handle as the shipping Winsock adapter.
    for name in ("ts3/wire/ping_tests", "ts3/wire/license_ack_tests"):
        replace(name, """let fd = std.sys.dial_udp(std.sys.SocketAddr.localhost(port))?
            defer std.sys.Net.close_quiet(move fd)""", """let raw = open_datagram(std.sys.SocketAddr.localhost(port))
            assert raw >= 0
            defer close_datagram(raw)""")
    replace("ts3/wire/ping_tests", "fd:fd.borrow().raw_fd()", "fd:raw")
    replace("ts3/wire/license_ack_tests", "let raw = fd.borrow().raw_fd()", "")
    replace("ts3/wire/profile_tests", """let st = std.os.lstat(path)?
                assert std.sys.stat_mode(st) & 511 == 384""",
            "assert Native.secure(std.bytes.of_str(path),false,false)")
    for name in ("board_tests", "file_tests", "hypr_config_tests"):
        replace(name, "provide {std.sys.Host,", "provide {Native,std.sys.Host,")

else:
    replace("reading_tests", 'contains("Ctrl+I")', 'contains("Cmd+I")')
    # Darwin can deliver a loopback datagram after send returns. Wait
    # only at positive receive assertions, leaving the silence checks
    # nonblocking and the packet count and content assertions intact.
    for name in ("ts3/wire/ping_tests", "ts3/wire/license_ack_tests"):
        replace(name, 'assert std.os.recv(peer,mut buf)? == 15', '''let fds = std.os.poll_batch(peer.borrow().raw_fd(),1)
                assert (std.os.Libc.poll(mut fds,std.ffi.CNfds.from_u64(1),1000) ?? -1) == 1
                assert std.os.recv(peer,mut buf)? == 15''')

# Pixel goldens use the Linux suite's specific faces. Provide them only
# to the test process. Window and installer checks use system fonts.
family = "Segoe UI" if (root / "private.c").exists() else "Helvetica Neue"
replace("paint", f'face_patterns("{family}"', 'face_patterns("Liberation Sans"')
desktop = root / "desktop.c"
desktop.write_text(desktop.read_text().replace('if (!config) return NULL;', '''
    if (!config) return NULL;
    const char *fixtures = getenv("BLOODY_TS_TEST_FONTS");
    if (fixtures) {
        if (!FcConfigAppFontAddDir(config, (const FcChar8 *)fixtures)) goto fail;
        return config;
    }
''').replace('#include <stddef.h>', '#include <stddef.h>\n#include <stdlib.h>'))


# Even a pure case may link a native library from its package. Blood's
# isolated pure tier has no DLL search path or test font directory.
# Check the host fixture before each test so all native executables
# inherit the private dependency paths and never use physical audio.
for path in root.rglob("*.blood"):
    if path.parent != root and path.parent.name not in ("driver", "helper", "wire", "voice"):
        continue
    text = path.read_text()
    checked = re.sub(r'^test ".*" \{$', lambda m: m[0] +
                     '\n    provide {std.sys.Host} {assert (std.os.env("SDL_AUDIO_DRIVER") ?? "") == "dummy"}',
                     text, flags=re.M)
    if checked != text:
        path.write_text(checked)
