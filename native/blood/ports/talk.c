// The UI asks for one configured chord. No hooks, hotkey registration,
// event taps, raw input, keyboard buffers or key history.
#include <SDL3/SDL.h>
#include <stdint.h>
#include <stdbool.h>

enum { UNSUPPORTED = -1, DENIED = -2, PAUSED = -3, UP = 0, DOWN = 1, PARTIAL = 2 };
enum { BACK_BUTTON = 0x50000004, FORWARD_BUTTON = 0x50000005 };

#ifdef _WIN32
#include <windows.h>
static int virtual_key(uint32_t code) {
    if (code == BACK_BUTTON) return VK_XBUTTON1;
    if (code == FORWARD_BUTTON) return VK_XBUTTON2;
    if (code < 0x40000000) {
        if (code > 0xffff) return -1;
        SHORT vk = VkKeyScanW((WCHAR)code);
        return vk == -1 ? -1 : vk & 255;
    }
    int scan = code - 0x40000000;
    if (scan >= 58 && scan <= 69) return VK_F1 + scan-58;
    if (scan >= 104 && scan <= 115) return VK_F13 + scan-104;
    if (scan >= 89 && scan <= 97) return VK_NUMPAD1 + scan-89;
    switch (scan) {
    case 57: return VK_CAPITAL;
    case 70: return VK_SNAPSHOT;
    case 71: return VK_SCROLL;
    case 72: return VK_PAUSE;
    case 73: return VK_INSERT;
    case 83: return VK_NUMLOCK;
    case 84: return VK_DIVIDE;
    case 85: return VK_MULTIPLY;
    case 86: return VK_SUBTRACT;
    case 87: return VK_ADD;
    case 98: return VK_NUMPAD0;
    case 99: return VK_DECIMAL;
    case 101: return VK_APPS;
    default: return -1;
    }
}
static uint64_t foreground(void) {
    HWND window = GetForegroundWindow();
    DWORD pid = 0;
    if (!window || !GetWindowThreadProcessId(window, &pid) || pid == GetCurrentProcessId()) return 0;
    // The secure desktop (lock screen or UAC) must never inherit a hold.
    HDESK desktop = OpenInputDesktop(0, FALSE, DESKTOP_READOBJECTS);
    if (!desktop) return 0;
    wchar_t name[64];
    DWORD size;
    bool ok = GetUserObjectInformationW(desktop, UOI_NAME, name, sizeof name, &size)
              && !_wcsicmp(name, L"Default");
    CloseDesktop(desktop);
    return ok ? (uintptr_t)window : 0;
}
static bool pressed(int vk) { return (GetAsyncKeyState(vk) & 0x8000) != 0; }
static bool modifiers(unsigned mods) {
    return (!(mods & 1) || pressed(VK_SHIFT)) && (!(mods & 2) || pressed(VK_CONTROL)) &&
           (!(mods & 4) || pressed(VK_MENU)) && (!(mods & 8) || pressed(VK_LWIN) || pressed(VK_RWIN));
}
static uint64_t clock_ms(void) { return GetTickCount64(); }
#else
#include <ApplicationServices/ApplicationServices.h>
#include <objc/message.h>
#include <objc/runtime.h>
#include <time.h>
#include <unistd.h>

// SDL physical scancodes to the macOS virtual key positions. Resolve the
// requested symbol against SDL's current layout before the translation.
static int virtual_key(uint32_t code) {
    if (code == BACK_BUTTON || code == FORWARD_BUTTON) return code;
    int scan = SDL_GetScancodeFromKey(code, NULL);
    static const int letters[] = {0,11,8,2,14,3,5,4,34,38,40,37,46,45,31,35,12,15,1,17,32,9,13,7,16,6};
    static const int digits[] = {18,19,20,21,23,22,26,28,25,29};
    static const int symbols[] = {49,27,24,33,30,42,-1,41,39,50,43,47,44,57};
    static const int fn[] = {122,120,99,118,96,97,98,100,101,109,103,111};
    static const int keypad[] = {71,75,67,78,69,76,83,84,85,86,87,88,89,91,92,82,65};
    static const int high[] = {105,107,113,106,64,79,80,90};
    if (scan >= 4 && scan <= 29) return letters[scan-4];
    if (scan >= 30 && scan <= 39) return digits[scan-30];
    if (scan >= 44 && scan <= 57) return symbols[scan-44];
    if (scan >= 58 && scan <= 69) return fn[scan-58];
    if (scan >= 83 && scan <= 99) return keypad[scan-83];
    if (scan == 100) return 10;
    if (scan >= 104 && scan <= 111) return high[scan-104];
    return -1;
}
static id object(id receiver, const char *name) {
    return ((id (*)(id, SEL))objc_msgSend)(receiver, sel_registerName(name));
}
static uint64_t foreground(void) {
    CFDictionaryRef session = CGSessionCopyCurrentDictionary();
    if (!session) return 0;
    bool active = CFDictionaryGetValue(session, kCGSessionOnConsoleKey) == kCFBooleanTrue &&
        CFDictionaryGetValue(session, CFSTR("CGSSessionScreenIsLocked")) != kCFBooleanTrue;
    CFRelease(session);
    if (!active || CGDisplayIsAsleep(CGMainDisplayID())) return 0;
    // Only the front application identity is needed, never window titles.
    id pool = object((id)objc_getClass("NSAutoreleasePool"), "new");
    id space = object((id)objc_getClass("NSWorkspace"), "sharedWorkspace");
    id app = object(space, "frontmostApplication");
    pid_t pid = ((pid_t (*)(id, SEL))objc_msgSend)(app, sel_registerName("processIdentifier"));
    ((void (*)(id, SEL))objc_msgSend)(pool, sel_registerName("drain"));
    return pid > 0 && pid != getpid() ? (uint64_t)pid : 0;
}
static bool pressed(int key) {
    if (key == BACK_BUTTON || key == FORWARD_BUTTON)
        return CGEventSourceButtonState(kCGEventSourceStateCombinedSessionState, key == BACK_BUTTON ? 3 : 4);
    return CGEventSourceKeyState(kCGEventSourceStateCombinedSessionState, (CGKeyCode)key);
}
static bool modifiers(unsigned mods) {
    // Primary and Logo are exchanged by the SDL adapter on macOS.
    return (!(mods & 1) || pressed(56) || pressed(60)) && (!(mods & 2) || pressed(55) || pressed(54)) &&
           (!(mods & 4) || pressed(58) || pressed(61)) && (!(mods & 8) || pressed(59) || pressed(62));
}
static uint64_t clock_ms(void) { return clock_gettime_nsec_np(CLOCK_MONOTONIC) / 1000000; }
#endif

// mode 0 checks support, 1 is an explicit opt-in, 2 samples in the
// background. Both native clocks advance during system sleep.
int bts_talk(uint32_t code, unsigned mods, int mode, uint64_t *front) {
    int key = virtual_key(code);
    if (key < 0) return UNSUPPORTED;
#ifndef _WIN32
    if (!CGPreflightListenEventAccess()) {
        if (mode == 1) {
            SDL_ShowSimpleMessageBox(SDL_MESSAGEBOX_INFORMATION, "Push to talk in other apps",
                "Allow Input Monitoring so Bloody TS can check your talk key while another app is in front. "
                "Only your chosen shortcut is checked. Nothing you type is recorded. "
                "If you decline, you can still talk in the Bloody TS window.", SDL_GetKeyboardFocus());
            CGRequestListenEventAccess();
        }
        if (!CGPreflightListenEventAccess()) return DENIED;
    }
#endif
    if (mode != 2) return UP;
    static uint64_t last;
    uint64_t now = clock_ms();
    bool gap = now-last > 350;
    last = now;
    *front = foreground();
    if (gap || !*front) return PAUSED;
    if (!pressed(key)) return UP;
    return modifiers(mods) ? DOWN : PARTIAL;
}
