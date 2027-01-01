// Invoked only by the disposable helper process. Never resolve on the UI thread.
#include <stdbool.h>
#include <stdint.h>
#include <string.h>
#ifdef _WIN32
#include <winsock2.h>
#include <ws2tcpip.h>
#include <windows.h>
static INIT_ONCE ready = INIT_ONCE_STATIC_INIT;
static BOOL CALLBACK start_winsock(PINIT_ONCE once, PVOID arg, PVOID *ctx) {
    WSADATA data;
    return WSAStartup(MAKEWORD(2, 2), &data) == 0;
}
static bool init(void) { return InitOnceExecuteOnce(&ready, start_winsock, NULL, NULL); }
#else
#include <sys/socket.h>
#include <netdb.h>
static bool init(void) { return true; }
#endif

#include "discovery.h"

int bts_resolve(const char *host, char *out, size_t cap) {
    if (!init() || cap < 64) return -1;
#ifdef BTS_PEER
    if (!strcmp(host, "loop.invalid.")) host = "127.0.0.1";
    if (strcmp(host, "127.0.0.1")) return -1;
#endif
    struct addrinfo hints = {0}, *list = NULL;
    hints.ai_socktype = SOCK_DGRAM;
    if (getaddrinfo(host, NULL, &hints, &list)) return -1;
    int n = -1;
    for (int pass = 0; pass < 2 && n < 0; ++pass) {
        for (struct addrinfo *a = list; a; a = a->ai_next) {
            if (a->ai_family != (pass ? AF_INET6 : AF_INET)) continue;
            if (!getnameinfo(a->ai_addr, (socklen_t)a->ai_addrlen, out, 64, NULL, 0, NI_NUMERICHOST)) {
                n = (int)strlen(out);
                break;
            }
        }
    }
    freeaddrinfo(list);
    return n;
}

#ifdef _WIN32
// One driver per child. Keep the opaque pointer-sized SOCKET here, and
// give Blood an index rather than truncating it to a POSIX descriptor.
static SOCKET channel = INVALID_SOCKET;
int btw_connect_udp(const char *host, uint16_t port) {
    if (!init() || channel != INVALID_SOCKET) return -1;
    struct sockaddr_storage storage = {0};
    struct sockaddr_in *v4 = (void *)&storage;
    struct sockaddr_in6 *v6 = (void *)&storage;
    int size;
    if (inet_pton(AF_INET, host, &v4->sin_addr) == 1) {
        v4->sin_family = AF_INET;
        v4->sin_port = htons(port);
        size = sizeof *v4;
    } else if (inet_pton(AF_INET6, host, &v6->sin6_addr) == 1) {
        v6->sin6_family = AF_INET6;
        v6->sin6_port = htons(port);
        size = sizeof *v6;
    } else return -1;
    SOCKET s = WSASocketW(storage.ss_family, SOCK_DGRAM, IPPROTO_UDP, NULL, 0, WSA_FLAG_NO_HANDLE_INHERIT);
    if (s == INVALID_SOCKET) return -1;
    u_long mode = 1;
    if (connect(s, (struct sockaddr *)&storage, size) || ioctlsocket(s, FIONBIO, &mode)) {
        closesocket(s);
        return -1;
    }
    channel = s;
    return 0;
}

void btw_disconnect_udp(void) {
    if (channel != INVALID_SOCKET) closesocket(channel);
    channel = INVALID_SOCKET;
}

int64_t btw_receive(char *buf, size_t n) {
    int r = recv(channel, buf, (int)n, 0);
    if (r >= 0) return r;
    int err = WSAGetLastError();
    return err == WSAEWOULDBLOCK || err == WSAEINTR ? -1 : -2;
}

bool btw_transmit(const char *buf, size_t n) {
    return send(channel, buf, (int)n, 0) == (int)n;
}

// SDL provides byte-mode pipes. Peek before reading, so the helper can
// always drain UDP and notice a closed parent even without input.
static bool polling;
bool btw_async(bool output) {
    DWORD mode = PIPE_NOWAIT;
    polling = true;
    return !output || SetNamedPipeHandleState(GetStdHandle(STD_OUTPUT_HANDLE), &mode, NULL, NULL);
}

int64_t btw_read(char *buf, size_t n) {
    HANDLE h = GetStdHandle(STD_INPUT_HANDLE);
    DWORD count = 0;
    if (polling) {
        if (!PeekNamedPipe(h, NULL, 0, NULL, &count, NULL))
            return GetLastError() == ERROR_BROKEN_PIPE ? 0 : -3;
        if (!count) return -1;
        if (count < n) n = count;
    }
    if (ReadFile(h, buf, (DWORD)n, &count, NULL)) return count;
    return GetLastError() == ERROR_BROKEN_PIPE ? 0 : -3;
}

int64_t btw_write(const char *buf, size_t n) {
    DWORD count = 0;
    if (!WriteFile(GetStdHandle(STD_OUTPUT_HANDLE), buf, (DWORD)n, &count, NULL)) return -2;
    return count ? (int64_t)count : -1;
}

void btw_pause(void) { Sleep(1); }
bool btw_wait_udp(int ms) {
    DWORD pending = 0;
    if (!PeekNamedPipe(GetStdHandle(STD_INPUT_HANDLE), NULL, 0, NULL, &pending, NULL) || pending) return true;
    // WSAPoll cannot also wait on a pipe. Bound command/cancel latency.
    WSAPOLLFD poll = {channel, POLLRDNORM, 0};
    return WSAPoll(&poll, 1, ms < 10 ? ms : 10) >= 0;
}
#endif
