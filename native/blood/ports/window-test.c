// Test-only link of the normal desktop objects. Put simulated input through
// the SDL event queue, including the native clipboard and physical F6 state.
#define bts_wait platform_wait
#define bts_keys platform_keys
#include "desktop.c"
#undef bts_wait
#undef bts_keys

static bool held;
static bool keys[SDL_SCANCODE_COUNT];

const bool *bts_keys(int *count) {
    const bool *state = platform_keys(count);
    if (!held || !state || *count > SDL_SCANCODE_COUNT) return state;
    SDL_memcpy(keys, state, *count * sizeof(bool));
    keys[SDL_SCANCODE_F6] = true;
    return keys;
}

static void key(SDL_WindowID id, SDL_Keycode code, bool primary, bool down) {
    SDL_Event e = {0};
    e.type = down ? SDL_EVENT_KEY_DOWN : SDL_EVENT_KEY_UP;
    e.key.windowID = id;
    e.key.key = code;
    e.key.down = down;
    e.key.scancode = SDL_GetScancodeFromKey(code, NULL);
#ifdef __APPLE__
    if (primary) e.key.mod = SDL_KMOD_LGUI;
#else
    if (primary) e.key.mod = SDL_KMOD_LCTRL;
#endif
    SDL_PushEvent(&e);
}

static void press(SDL_WindowID id, SDL_Keycode code, bool primary) {
    key(id, code, primary, true);
    key(id, code, primary, false);
}

static void type(SDL_WindowID id, const char *text) {
    SDL_Event e = {0};
    e.type = SDL_EVENT_TEXT_INPUT;
    e.text.windowID = id;
    e.text.text = text;
    SDL_PushEvent(&e);
}

bool bts_wait(SDL_Event *event, int timeout) {
    static Uint64 next;
    static int step;
    static char address[64];
    if (!next) next = SDL_GetTicks() + 1500;
    if (SDL_GetTicks() >= next && step < 17) {
        SDL_Window *window = SDL_GetKeyboardFocus();
        if (!window) {
            int n;
            SDL_Window **windows = SDL_GetWindows(&n);
            if (windows && n) SDL_RaiseWindow(windows[0]);
            SDL_free(windows);
            next = SDL_GetTicks() + 250;
        } else {
            SDL_WindowID id = SDL_GetWindowID(window);
            next = SDL_GetTicks() + 400;
            switch (step++) {
            case 0: type(id, "Cedar"); break;
            case 1: press(id, SDLK_TAB, false); break;
            case 2:
                SDL_snprintf(address, sizeof address, "127.0.0.1:%d", SDL_atoi(SDL_getenv("BLOODY_TS_TEST_PORT")));
                type(id, address);
                break;
            case 3: press(id, SDLK_TAB, false); break;
            case 4: press(id, SDLK_RETURN, false); next += 2800; break;
            case 5: press(id, SDLK_K, true); break;
            case 6: type(id, "Up"); break;
            case 7: press(id, SDLK_RETURN, true); next += 1300; break;
            case 8: type(id, "Hello"); break;
            case 9: press(id, SDLK_A, true); break;
            case 10: press(id, SDLK_C, true); break;
            case 11: press(id, SDLK_V, true); break;
            case 12: press(id, SDLK_RETURN, false); next += 500; break;
            case 13: press(id, SDLK_F2, false); next += 700; break;
            case 14: held = true; key(id, SDLK_F6, false, true); next += 700; break;
            case 15: held = false; key(id, SDLK_F6, false, false); break;
            case 16: press(id, SDLK_ESCAPE, false); break;
            }
        }
    }
    return platform_wait(event, step < 17 && (timeout < 0 || timeout > 50) ? 50 : timeout);
}
