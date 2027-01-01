// Input, timestamps and optional CPU counters only. The client owns its unmodified Wayland window.
#define _GNU_SOURCE
#include <SDL3/SDL.h>
#include <stdlib.h>
#include <dlfcn.h>
#include <pthread.h>
#include <stdio.h>
#include <time.h>
#include <unistd.h>

#define NEXT(f) ((typeof(f)*)dlsym(RTLD_NEXT, #f))

#ifdef COUNT_INSTRUCTIONS
#include <linux/perf_event.h>
#include <sys/syscall.h>
#include <string.h>
#include <wayland-client.h>

// Count client-thread work from SDL dequeue through the application
// surface commit. Cursor and compositor work belong to other surfaces.
static _Thread_local int counter = -1;
static _Thread_local const char *action;
static _Thread_local uint64_t start;
static _Thread_local struct wl_proxy *attached;

static uint64_t instructions(void) {
    uint64_t n;
    if (read(counter, &n, sizeof(n)) != sizeof(n)) abort();
    return n;
}

static void begin(SDL_Event *e) {
    const char *name = NULL;
    if (e->type == SDL_EVENT_MOUSE_BUTTON_UP) name = "menu";
    if (e->type == SDL_EVENT_KEY_DOWN && e->key.key == SDLK_K) name = "find_open";
    if (e->type == SDL_EVENT_TEXT_INPUT) name = e->text.text[0]=='x' ? "typing" : "find";
    if (e->type == SDL_EVENT_MOUSE_WHEEL && e->wheel.y > 0)
        name = e->wheel.y == 0.25f ? "burst" : "scroll";
    if (!name || action) return;
    if (counter < 0) {
        struct perf_event_attr a = {.size=sizeof(a), .type=PERF_TYPE_HARDWARE,
            .config=PERF_COUNT_HW_INSTRUCTIONS, .exclude_kernel=1, .exclude_hv=1, .pinned=1};
        counter = syscall(SYS_perf_event_open, &a, 0, -1, -1, 0);
        if (counter < 0) {perror("perf_event_open"); abort();}
    }
    action = name;
    start = instructions();
}

struct wl_proxy *wl_proxy_marshal_array_flags(struct wl_proxy *p, uint32_t op,
        const struct wl_interface *i, uint32_t v, uint32_t f, union wl_argument *a) {
    if (action && op == 1 && !strcmp(wl_proxy_get_class(p), "wl_surface")) attached = p;
    struct wl_proxy *result = NEXT(wl_proxy_marshal_array_flags)(p,op,i,v,f,a);
    if (action && op == 6 && p == attached) {
        dprintf(2, "instructions %u %s %llu\n", wl_proxy_get_id(p), action,
                (unsigned long long)(instructions()-start));
        action = NULL;
        attached = NULL;
    }
    return result;
}
#endif

static void mark(const char *name) {
    struct timespec ts;
    clock_gettime(CLOCK_REALTIME, &ts);
    dprintf(2, "bench %s %lld\n", name, (ts.tv_sec%86400)*1000000LL + ts.tv_nsec/1000);
}

// Read back the selected draft through the application's normal Copy path.
bool SDL_SetClipboardText(const char *text) {
    dprintf(2, "draft %s\n", text);
    return true;
}

// SDL allocates IDs for more than just windows. Use the actual target
// of this single-window fixture, just like a compositor-generated event.
static SDL_WindowID target;
static void *inject(void *unused) {
    FILE *f = fopen("input", "r");
    char name[32], key;
    float x,y,delta;
    while (fscanf(f,"%31s %c %f %f %f",name,&key,&x,&y,&delta) == 5) {
        SDL_Event e = {0};
        e.key.windowID = target;
        mark(name);
        switch (key) {
        case 'k':
        case 'f':
            e.type = SDL_EVENT_KEY_DOWN;
            e.key.key = key == 'k' ? SDLK_SLASH : SDLK_K;
            e.key.mod = SDL_KMOD_CTRL;
            e.key.down = true;
            SDL_PushEvent(&e);
            e.type = SDL_EVENT_KEY_UP;
            e.key.down = false;
            break;
        case 'q': {
            static const char *letters[] = {"m","e","m","e","b","r"};
            const char *letter = letters[(int)x];
            e.type = SDL_EVENT_KEY_DOWN;
            e.key.key = *letter;
            e.key.scancode = SDL_SCANCODE_A + *letter - 'a';
            e.key.down = true;
            SDL_PushEvent(&e);
            SDL_Event input = {.type = SDL_EVENT_TEXT_INPUT};
            input.text.text = letter;
            SDL_PushEvent(&input);
            e.type = SDL_EVENT_KEY_UP;
            e.key.down = false;
            break;
        }
        case 't':
            e.type = SDL_EVENT_KEY_DOWN;
            e.key.key = SDLK_X;
            e.key.scancode = SDL_SCANCODE_X;
            e.key.down = true;
            SDL_PushEvent(&e);
            SDL_Event text = {.type = SDL_EVENT_TEXT_INPUT};
            text.text.text = "x";
            SDL_PushEvent(&text);
            e.type = SDL_EVENT_KEY_UP;
            e.key.down = false;
            break;
        case 'w':
            e.type = SDL_EVENT_MOUSE_WHEEL;
            e.wheel.mouse_x = x;
            e.wheel.mouse_y = y;
            e.wheel.y = delta;
            break;
        case 'd':
        case 'u':
            e.type = key == 'd' ? SDL_EVENT_MOUSE_BUTTON_DOWN : SDL_EVENT_MOUSE_BUTTON_UP;
            e.button.button = SDL_BUTTON_LEFT;
            e.button.clicks = 1;
            e.button.x = x;
            e.button.y = y;
            e.button.down = key == 'd';
            break;
        case 'm':
        case 'h':
            e.motion.state = key == 'm' ? SDL_BUTTON_LMASK : 0;
            e.type = SDL_EVENT_MOUSE_MOTION;
            e.motion.x = x;
            e.motion.y = y;
            break;
        case 'c':
            e.type = SDL_EVENT_MOUSE_BUTTON_DOWN;
            e.button.button = SDL_BUTTON_LEFT;
            e.button.clicks = 1;
            e.button.x = x;
            e.button.y = y;
            e.button.down = true;
            SDL_PushEvent(&e);
            e.type = SDL_EVENT_MOUSE_BUTTON_UP;
            e.button.down = false;
            break;
        default:
            e.type = SDL_EVENT_KEY_DOWN;
            e.key.key = key == 'e' ? SDLK_RETURN : key == 'b' ? SDLK_ESCAPE : SDLK_TAB;
            if (key == 's' || key == 'p') {
                e.key.key = key == 's' ? SDLK_A : SDLK_C;
                e.key.mod = SDL_KMOD_CTRL;
            }
            e.key.down = true;
            SDL_PushEvent(&e);
            e.type = SDL_EVENT_KEY_UP;
            e.key.down = false;
        }
        SDL_PushEvent(&e);
    }
    fclose(f);
    return NULL;
}

bool SDL_WaitEventTimeout(SDL_Event *e, Sint32 ms) {
    static int started;
    if (!started) {
        int n = 0;
        SDL_Window **windows = SDL_GetWindows(&n);
        if (!windows || n != 1) abort();
        target = SDL_GetWindowID(windows[0]);
        SDL_free(windows);
        started = 1;
        pthread_t thread;
        if (pthread_create(&thread, NULL, inject, NULL)) abort();
        pthread_detach(thread);
    }
    bool ok = NEXT(SDL_WaitEventTimeout)(e,ms);
#ifdef COUNT_INSTRUCTIONS
    if (ok) begin(e);
#endif
    // A timer can also cause a commit between or after wheel events.
    // Identify which frame actually consumed each paced sample.
    if (ok && e->type == SDL_EVENT_MOUSE_WHEEL && e->wheel.y == 0.25f)
        mark("wheel_read");
    if (ok && e->type == SDL_EVENT_WINDOW_RESIZED) mark("resize");
    return ok;
}

size_t SDL_ReadIO(SDL_IOStream *s, void *p, size_t n) {
    size_t r = NEXT(SDL_ReadIO)(s,p,n);
    static unsigned records;
    for (size_t i=0; i<r; i++) if (((char*)p)[i]=='\n') records++;
    if (r) dprintf(2,"records %u\n",records);
    return r;
}

SDL_Surface *SDL_GetWindowSurface(SDL_Window *w) {
    SDL_Surface *s = NEXT(SDL_GetWindowSurface)(w);
    mark("surface");
    return s;
}

// Only mark the first application copy, to avoid timing thousands of
// small row writes individually. wl_surface.attach ends the copy phase.
#undef SDL_memcpy
static _Thread_local int awaiting_copy;
void *SDL_memcpy(void *dst, const void *src, size_t n) {
    static _Thread_local typeof(SDL_memcpy) *next;
    if (!next) next = dlsym(RTLD_NEXT, "SDL_memcpy");
    if (awaiting_copy) {
        awaiting_copy = 0;
        mark("copy");
    }
    return next(dst,src,n);
}

bool SDL_GetWindowSizeInPixels(SDL_Window *w,int *x,int *y) {
    bool ok = NEXT(SDL_GetWindowSizeInPixels)(w,x,y);
    awaiting_copy = 1;
    mark("surface");
    return ok;
}

bool SDL_ConvertPixels(int w,int h,SDL_PixelFormat f,const void *src,int pitch,
                       SDL_PixelFormat dst,void *pixels,int stride) {
    mark("convert");
    bool ok = NEXT(SDL_ConvertPixels)(w,h,f,src,pitch,dst,pixels,stride);
    mark("upload");
    return ok;
}
