#include <stddef.h>
#include <stdint.h>
#include <fontconfig/fontconfig.h>
#include <SDL3/SDL.h>
#ifdef _WIN32
#include <windows.h>
#include <ft2build.h>
#include FT_FREETYPE_H
#include <zlib.h>

#define FIELD(t, f, n) _Static_assert(offsetof(t, f) == n, #f)
FIELD(FT_FaceRec, glyph, 120);
FIELD(FT_FaceRec, size, 128);
FIELD(FT_GlyphSlotRec, bitmap.rows, 104);
FIELD(FT_GlyphSlotRec, bitmap.width, 108);
FIELD(FT_GlyphSlotRec, bitmap.pitch, 112);
FIELD(FT_GlyphSlotRec, bitmap.buffer, 120);
FIELD(FT_GlyphSlotRec, bitmap.pixel_mode, 130);
FIELD(FT_GlyphSlotRec, bitmap_left, 144);
FIELD(FT_GlyphSlotRec, bitmap_top, 148);

void bts_transform(FT_Face face, FT_Matrix *matrix, const int64_t *xy) {
    FT_Vector shift = {(FT_Pos)xy[0], (FT_Pos)xy[1]};
    FT_Set_Transform(face, matrix, &shift);
}

int bts_unpack(Bytef *dst, uint64_t *size, const Bytef *src, uint64_t n) {
    if (*size > ULONG_MAX || n > ULONG_MAX) return Z_BUF_ERROR;
    uLongf len = (uLongf)*size;
    int status = uncompress(dst, &len, src, (uLong)n);
    *size = len;
    return status;
}
#endif

#include <stdbool.h>
#ifndef _WIN32
#include <unistd.h>
#include <errno.h>
#include <stdio.h>
#endif

bool bts_rename_new(const char *src, const char *dst) {
#ifdef _WIN32
    wchar_t a[4096], b[4096];
    if (!MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, src, -1, a, 4096) ||
        !MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, dst, -1, b, 4096)) return false;
    return MoveFileW(a, b) != 0;
#else
    return renamex_np(src, dst, RENAME_EXCL) == 0;
#endif
}

bool bts_missing(const char *path) {
#ifdef _WIN32
    wchar_t file[4096];
    if (!MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, path, -1, file, 4096)) return false;
    if (GetFileAttributesW(file) != INVALID_FILE_ATTRIBUTES) return false;
    DWORD error = GetLastError();
    return error == ERROR_FILE_NOT_FOUND || error == ERROR_PATH_NOT_FOUND;
#else
    return access(path, F_OK) == -1 && errno == ENOENT;
#endif
}

// The default Fontconfig configuration may point into the build machine.
// Load only native font directories, without a registry or /etc dependency.
FcConfig *bts_fonts(void) {
    FcConfig *config = FcConfigCreate();
    if (!config) return NULL;
#ifdef _WIN32
    wchar_t path[MAX_PATH];
    char utf8[4*MAX_PATH];
    UINT n = GetWindowsDirectoryW(path, MAX_PATH);
    if (!n || n >= MAX_PATH-7) goto fail;
    wcscpy(path+n, L"\\Fonts");
    if (!WideCharToMultiByte(CP_UTF8, 0, path, -1, utf8, sizeof utf8, NULL, NULL) ||
        !FcConfigAppFontAddDir(config, (const FcChar8 *)utf8)) goto fail;
    const char *base = SDL_GetBasePath();
    char *extra = NULL;
    if (base && SDL_asprintf(&extra, "%sfonts", base) >= 0) {
        FcConfigAppFontAddDir(config, (const FcChar8 *)extra);
        SDL_free(extra);
    }
#else
    if (!FcConfigAppFontAddDir(config, (const FcChar8 *)"/System/Library/Fonts")) goto fail;
    FcConfigAppFontAddDir(config, (const FcChar8 *)"/Library/Fonts");
#endif
    return config;
fail:
    FcConfigDestroy(config);
    return NULL;
}

#ifdef _WIN32
// SDL sizes the client area. Reserve space for the title and borders as
// well as the taskbar, including after moving to a smaller display.
SDL_Window *bts_window(const char *title, int w, int h, SDL_WindowFlags flags) {
    SDL_Rect work;
    RECT frame = {0};
    if (SDL_GetDisplayUsableBounds(SDL_GetPrimaryDisplay(), &work) &&
        AdjustWindowRectEx(&frame, WS_OVERLAPPEDWINDOW, FALSE, 0)) {
        int width = work.w - (frame.right - frame.left);
        int height = work.h - (frame.bottom - frame.top);
        if (width >= 320 && w > width) w = width;
        if (height >= 400 && h > height) h = height;
    }
    SDL_Window *window = SDL_CreateWindow(title, w, h, flags);
    if (window) {
        HWND hwnd = SDL_GetPointerProperty(SDL_GetWindowProperties(window),
                                            SDL_PROP_WINDOW_WIN32_HWND_POINTER, NULL);
        if (hwnd) {
            for (int i = 0; i < 2; ++i) {
                int size = GetSystemMetrics(i ? SM_CXICON : SM_CXSMICON);
                HICON icon = LoadImageW(GetModuleHandleW(NULL), MAKEINTRESOURCEW(1),
                                        IMAGE_ICON, size, size, LR_SHARED);
                if (icon) SendMessageW(hwnd, WM_SETICON, i ? ICON_BIG : ICON_SMALL, (LPARAM)icon);
            }
        }
    }
    return window;
}
#endif

// Dialog callbacks can arrive on another thread, including after a
// disconnect. Never hand a pointer to an App or a Blood buffer to SDL.
static SDL_SpinLock lock;
static uintptr_t generation;
static int result;
static char selected[4096];

static void SDLCALL chosen(void *user, const char *const *paths, int filter) {
    SDL_LockSpinlock(&lock);
    if ((uintptr_t)user == generation) {
        result = -2;
        if (paths && !paths[0]) result = 0;
        else if (paths && SDL_strlen(paths[0]) < sizeof selected) {
            result = (int)SDL_strlcpy(selected, paths[0], sizeof selected);
        }
    }
    SDL_UnlockSpinlock(&lock);
    SDL_Event wake = {0};
    wake.type = SDL_EVENT_USER;
    SDL_PushEvent(&wake);
}

uint64_t bts_choose(bool save, const char *path) {
    SDL_LockSpinlock(&lock);
    uintptr_t ticket = ++generation;
    result = -1;
    SDL_UnlockSpinlock(&lock);
    if (save) SDL_ShowSaveFileDialog(chosen, (void *)ticket, SDL_GetKeyboardFocus(), NULL, 0, path);
    else SDL_ShowOpenFileDialog(chosen, (void *)ticket, SDL_GetKeyboardFocus(), NULL, 0, NULL, false);
    return ticket;
}
int bts_selection(uint64_t ticket, char *out, size_t cap) {
    SDL_LockSpinlock(&lock);
    int n = ticket == generation ? result : -2;
    if (n > 0) {
        if ((size_t)n > cap) n = -2;
        else SDL_memcpy(out, selected, n);
    }
    SDL_UnlockSpinlock(&lock);
    return n;
}

// Chords are stored using the same primary modifier on every platform.
// Normalize only keyboard state. Text and IME events stay in SDL's layout.
static SDL_Keymod primary_modifiers(SDL_Keymod mods) {
#ifdef __APPLE__
    return (mods & ~(SDL_KMOD_CTRL | SDL_KMOD_GUI)) |
           ((mods & SDL_KMOD_CTRL) << 4) | ((mods & SDL_KMOD_GUI) >> 4);
#else
    return mods;
#endif
}
SDL_Keymod bts_modifiers(void) {
    return primary_modifiers(SDL_GetModState());
}
const bool *bts_keys(int *count) {
    return SDL_GetKeyboardState(count);
}
bool bts_wait(SDL_Event *event, int timeout) {
    if (!SDL_WaitEventTimeout(event, timeout)) return false;
    if (event->type == SDL_EVENT_KEY_DOWN || event->type == SDL_EVENT_KEY_UP)
        event->key.mod = primary_modifiers(event->key.mod);
    return true;
}
