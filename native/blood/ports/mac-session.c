#include <sys/file.h>
#include <fcntl.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/un.h>
#include <stdlib.h>
#include <stdio.h>
#include <unistd.h>
#include <errno.h>

static int listener = -1, guard = -1;
static struct sockaddr_un addr;

void bts_end_session(void) {
    if (listener >= 0) {
        unlink(addr.sun_path);
        close(listener);
        listener = -1;
    }
    if (guard >= 0) close(guard);
    guard = -1;
}

int bts_session(const char *msg, size_t n) {
    const char *home = getenv("HOME");
    if (!home || home[0] != '/' || !n || n > 8192) return -1;
    char dir[sizeof addr.sun_path];
    const char *config = getenv("XDG_CONFIG_HOME");
    int len = config && config[0] == '/' ? snprintf(dir, sizeof dir, "%s/bloody-ts", config)
        : snprintf(dir, sizeof dir, "%s/Library/Application Support/bloody-ts", home);
    if (len <= 0 || (size_t)len + sizeof "/inbox" > sizeof dir) return -1;
    if (mkdir(dir, 0700) && errno != EEXIST) return -1;
    guard = open(dir, O_RDONLY | O_CLOEXEC | O_DIRECTORY | O_NOFOLLOW);
    struct stat st;
    if (guard < 0 || fstat(guard, &st) || st.st_uid != geteuid() || (st.st_mode & 077)) goto fail;
    int lock = openat(guard, "instance.lock", O_RDWR | O_CLOEXEC | O_NOFOLLOW | O_CREAT, 0600);
    close(guard);
    guard = lock;
    if (guard < 0) goto fail;
    addr.sun_family = AF_UNIX;
    snprintf(addr.sun_path, sizeof addr.sun_path, "%s/inbox", dir);
    int fd = socket(AF_UNIX, SOCK_DGRAM, 0);
    if (fd < 0) goto fail;
    if (fcntl(fd, F_SETFD, FD_CLOEXEC) || fcntl(fd, F_SETFL, O_NONBLOCK)) {
        close(fd);
        goto fail;
    }
    if (flock(guard, LOCK_EX | LOCK_NB)) {
        ssize_t sent = errno == EWOULDBLOCK ? sendto(fd, msg, n, 0, (void *)&addr, sizeof addr) : -1;
        close(fd);
        bts_end_session();
        return sent == (ssize_t)n ? -2 : -1;
    }
    unlink(addr.sun_path);
    if (bind(fd, (void *)&addr, sizeof addr)) { close(fd); goto fail; }
    listener = fd;
    return 0;
fail:
    bts_end_session();
    return -1;
}

int bts_take(char *out, size_t cap) {
    return (int)recv(listener, out, cap, 0);
}
