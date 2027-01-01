"""A separate foreground window on the private Windows runner desktop."""
import ctypes
from ctypes import wintypes as w
import time

api = ctypes.windll.user32
api.CreateWindowExW.restype = w.HWND
api.GetForegroundWindow.restype = w.HWND
window = api.CreateWindowExW(0, "STATIC", "Foreground test", 0x10CF0000,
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
            if msg.message in (0x100, 0x101) and msg.wParam == 0x75:
                received.add(msg.message)
            api.DispatchMessageW(ctypes.byref(msg))
        time.sleep(0.01)


try:
    pump(0.8)
    if api.GetForegroundWindow() != window:
        raise RuntimeError("The test window could not take focus")
    try:
        # Simulate the test binding only, on our own foreground window.
        api.keybd_event(0x75, 0, 0, 0)
        pump(0.75)
    finally:
        api.keybd_event(0x75, 0, 2, 0)
    pump(0.65)
    assert received == {0x100, 0x101} and api.GetForegroundWindow() == window
    print("PASS foreground application received both edges")
finally:
    api.DestroyWindow(handle)
