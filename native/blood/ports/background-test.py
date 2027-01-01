"""A separate foreground window on the private Windows runner desktop."""
import ctypes
from ctypes import wintypes as w
import time
import sys

side = int(sys.argv[1])
assert side in (0, 4, 5)

api = ctypes.windll.user32
api.CreateWindowExW.restype = w.HWND
api.GetForegroundWindow.restype = w.HWND
# STATIC defaults to HTTRANSPARENT, so pointer messages would go to the
# window underneath. SS_NOTIFY makes this test window a mouse target.
window = api.CreateWindowExW(0, "STATIC", "Foreground test", 0x10CF0000 | 0x100,
                             20, 20, 300, 180, None, None, None, None)
if not window:
    raise ctypes.WinError()
handle = w.HWND(window)
api.SetForegroundWindow(handle)
received = set()


def pump(seconds):
    end = time.monotonic() + seconds
    msg = w.MSG()
    while time.monotonic() < end:
        while api.PeekMessageW(ctypes.byref(msg), handle, 0, 0, 1):
            if side and msg.message in (0x20B, 0x20C) and (msg.wParam >> 16) & 0xffff == side-3:
                received.add(msg.message)
            if not side and msg.message in (0x100, 0x101) and msg.wParam == 0x75:
                received.add(msg.message)
            api.DispatchMessageW(ctypes.byref(msg))
        time.sleep(0.01)


try:
    pump(0.8)
    if api.GetForegroundWindow() != window:
        raise RuntimeError("The test window could not take focus")
    if side:
        # Keep the test press and release in our own foreground window
        # even on a virtual display without a physical mouse.
        api.SetCapture(handle)
        api.GetCapture.restype = w.HWND
        assert api.GetCapture() == window
        api.SetCursorPos(145, 110)
        pump(0.1)
    try:
        # Simulate the test binding only, on our own foreground window.
        if side:
            api.mouse_event(0x80, 0, 0, side-3, 0)
        else:
            api.keybd_event(0x75, 0, 0, 0)
        pump(0.75)
    finally:
        if side:
            api.mouse_event(0x100, 0, 0, side-3, 0)
        else:
            api.keybd_event(0x75, 0, 2, 0)
    pump(0.65)
    assert api.GetForegroundWindow() == window, "Test app lost focus"
    assert received == ({0x20B, 0x20C} if side else {0x100, 0x101}), f"Received {len(received)} edges"
    print("PASS foreground application received both edges", "mouse" if side else "keyboard")
finally:
    if side:
        api.ReleaseCapture()
    api.DestroyWindow(handle)
