// Minimal test peer for Sway's input-method-v2. Only the exercised wire
// requests and the incoming event signatures are needed. Register one seat
// and read "p<text>" or "c<text>" from the private runner, one per line.
#include <poll.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <wayland-client.h>
static const struct wl_message methods[] = {{"commit_string", "s", NULL},
                                            {"set_preedit_string", "sii", NULL},
                                            {"delete_surrounding_text", "uu", NULL},
                                            {"commit", "u", NULL}};
static const struct wl_message events[] = {{"activate", "", NULL},
                                           {"deactivate", "", NULL},
                                           {"surrounding_text", "suu", NULL},
                                           {"text_change_cause", "u", NULL},
                                           {"content_type", "uu", NULL},
                                           {"done", "", NULL},
                                           {"unavailable", "", NULL}};
static const struct wl_interface ime = {"zwp_input_method_v2", 1, 4, methods, 7, events};
static const struct wl_interface *types[] = {&wl_seat_interface, &ime};
static const struct wl_message req = {"get_input_method", "on", types};
static const struct wl_interface mgr = {"zwp_input_method_manager_v2", 1, 1, &req, 0, NULL};
static struct wl_proxy *m, *seat, *im;
static uint32_t serial;
static int active;
static void global(void *arg, struct wl_registry *r, uint32_t name, const char *iface,
                   uint32_t version) {
    if (!strcmp(iface, mgr.name))
        m = wl_registry_bind(r, name, &mgr, 1);
    if (!seat && !strcmp(iface, "wl_seat"))
        seat = wl_registry_bind(r, name, &wl_seat_interface, 1);
}
static void removed(void *a, struct wl_registry *r, uint32_t n) {}
static const struct wl_registry_listener reg = {global, removed};
static int dispatch(const void *imp, void *target, uint32_t opcode, const struct wl_message *msg,
                    union wl_argument *args) {
    if (opcode == 0)
        active = 1;
    if (opcode == 1)
        active = 0;
    if (opcode == 5)
        serial++;
    return 0;
}
int main(void) {
    struct wl_display *d = wl_display_connect(NULL);
    if (!d)
        return 1;
    struct wl_registry *r = wl_display_get_registry(d);
    wl_registry_add_listener(r, &reg, NULL);
    wl_display_roundtrip(d);
    if (!m || !seat)
        return 2;
    im = wl_proxy_marshal_flags(m, 0, &ime, 1, 0, seat, NULL);
    wl_proxy_add_dispatcher(im, dispatch, NULL, NULL);
    wl_display_roundtrip(d);
    struct pollfd fds[] = {{wl_display_get_fd(d), POLLIN, 0}, {0, POLLIN, 0}};
    while (poll(fds, 2, 8000) > 0) {
        if (fds[0].revents && wl_display_dispatch(d) < 0)
            return 3;
        if (fds[1].revents) {
            char line[256];
            if (!fgets(line, sizeof line, stdin))
                return 0;
            line[strcspn(line, "\n")] = 0;
            if (!active)
                return 4;
            // The cursor follows the first (three-byte) ideograph in the sample.
            if (*line == 'p')
                wl_proxy_marshal(im, 1, line + 1, 3, 3);
            else
                wl_proxy_marshal(im, 0, line + 1);
            wl_proxy_marshal(im, 3, serial);
            wl_display_flush(d);
        }
    }
}
