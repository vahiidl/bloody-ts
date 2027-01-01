// Test interposer for the SDL dummy driver. Only the injected input thread
// touches the control FIFO. All frame and read counters are video-thread local.
#define _GNU_SOURCE
#include <SDL3/SDL.h>
#include <dlfcn.h>
#include <fcntl.h>
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

static int log_fd;
static unsigned records, inputs, reported;
static long long last_read;

static long long now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1000000000LL + t.tv_nsec;
}

static SDL_Window *active;
SDL_Window *SDL_CreateWindow(const char *title, int w, int h, SDL_WindowFlags flags) {
    typeof(SDL_CreateWindow) *next = dlsym(RTLD_NEXT, "SDL_CreateWindow");
    active = next(title, w, h, flags);
    return active;
}

SDL_Window *SDL_GetKeyboardFocus(void) {
    return active;
}

// Check the final draft without accessing a desktop clipboard.
bool SDL_SetClipboardText(const char *text) {
    dprintf(log_fd, "copy %s\n", text);
    return true;
}

static void *inject(void *unused) {
    int fd = open("input", O_RDONLY);
    char c;
    while (read(fd, &c, 1) == 1) {
        SDL_Event e = {0};
        if (c == 't') {
            e.type = SDL_EVENT_KEY_DOWN;
            e.key.key = SDLK_X;
            e.key.scancode = SDL_SCANCODE_X;
            e.key.down = true;
            SDL_PushEvent(&e);
            e = (SDL_Event){0};
            e.type = SDL_EVENT_TEXT_INPUT;
            e.text.text = "x";
        } else if (c == 's' || c == 'h') {
            e.type = SDL_EVENT_MOUSE_WHEEL;
            e.wheel.mouse_x = c == 's' ? 100 : 650;
            e.wheel.mouse_y = 300;
            e.wheel.y = c == 's' ? -1 : 96;
        } else {
            e.type = SDL_EVENT_KEY_DOWN;
            e.key.key = c == 'e' ? SDLK_RETURN : (SDL_Keycode)c;
            e.key.mod = c == 'e' ? 0 : SDL_KMOD_CTRL;
            e.key.down = true;
            SDL_PushEvent(&e);
            e.type = SDL_EVENT_KEY_UP;
            e.key.down = false;
        }
        SDL_PushEvent(&e);
        if (c == 't') {
            e = (SDL_Event){0};
            e.type = SDL_EVENT_KEY_UP;
            e.key.key = SDLK_X;
            e.key.scancode = SDL_SCANCODE_X;
            SDL_PushEvent(&e);
        }
    }
    close(fd);
    return NULL;
}

bool SDL_WaitEventTimeout(SDL_Event *event, Sint32 timeout) {
    static typeof(SDL_WaitEventTimeout) *next;
    if (!next) next = dlsym(RTLD_NEXT, "SDL_WaitEventTimeout");
    // A queued wheel can be fenced off by a roster change. Do not
    // attribute the next unrelated repaint to an unpainted event.
    if (inputs != reported) {
        dprintf(log_fd, "0 %u %u %lld\n", records, inputs, last_read);
        reported = inputs;
    }
    bool ok = next(event, timeout);
    if (ok && (event->type == SDL_EVENT_TEXT_INPUT || event->type == SDL_EVENT_MOUSE_WHEEL))
        inputs++;
    return ok;
}

size_t SDL_ReadIO(SDL_IOStream *stream, void *data, size_t size) {
    static typeof(SDL_ReadIO) *next;
    if (!next) next = dlsym(RTLD_NEXT, "SDL_ReadIO");
    size_t n = next(stream, data, size);
    if (log_fd && n) {
        const char *p = data, *end = p + n;
        while ((p = memchr(p, '\n', end - p))) {
            records++;
            last_read = now();
            p++;
        }
    }
    return n;
}

bool SDL_UpdateWindowSurface(SDL_Window *window) {
    static typeof(SDL_UpdateWindowSurface) *next;
    if (!next) next = dlsym(RTLD_NEXT, "SDL_UpdateWindowSurface");
    bool ok = next(window);
    long long finish = now();
    if (!log_fd) {
        log_fd = open("frames", O_WRONLY);
        pthread_t thread;
        if (pthread_create(&thread, NULL, inject, NULL)) abort();
        pthread_detach(thread);
    }
    if (ok) reported = inputs;
    if (ok) dprintf(log_fd, "%lld %u %u %lld\n", finish, records, inputs, last_read);
    return ok;
}
