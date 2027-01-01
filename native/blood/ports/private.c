// UTF-8 Blood paths, wide Win32 calls. Private stores are owned solely by
// the interactive user. Never repair an existing, untrusted ACL in place.
#include <windows.h>
#include <wchar.h>
#include <stdio.h>
#include <aclapi.h>
#include <sddl.h>
#include <io.h>
#include <fcntl.h>
#include <stdint.h>
#include <stdbool.h>
#include <stdlib.h>

#define PATH_CAP 4096
static bool decode(const char *s, size_t n, WCHAR *out) {
    if (!n || n >= PATH_CAP || memchr(s, 0, n)) return false;
    int len = MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, s, (int)n, out, PATH_CAP-1);
    out[len] = 0;
    for (int i = 0; i < len; ++i) if (out[i] == '/') out[i] = '\\';
    return len > 3 && iswalpha(out[0]) && out[1] == ':' && out[2] == '\\' && !wcschr(out+2, ':');
}

static INIT_ONCE init = INIT_ONCE_STATIC_INIT;
static SECURITY_ATTRIBUTES private_acl;
static BYTE user[SECURITY_MAX_SID_SIZE];
static BOOL CALLBACK init_security(PINIT_ONCE once, PVOID arg, PVOID *ctx) {
    HANDLE token;
    if (!OpenProcessToken(GetCurrentProcess(), TOKEN_QUERY, &token)) return FALSE;
    union { TOKEN_USER u; BYTE data[sizeof(TOKEN_USER)+SECURITY_MAX_SID_SIZE]; } info;
    DWORD length;
    BOOL ok = GetTokenInformation(token, TokenUser, &info, sizeof info, &length);
    CloseHandle(token);
    if (!ok || !CopySid(sizeof user, user, info.u.User.Sid)) return FALSE;
    LPWSTR sid;
    if (!ConvertSidToStringSidW(user, &sid)) return FALSE;
    WCHAR sddl[512];
    int n = swprintf(sddl, 512, L"O:%lsD:P(A;OICI;FA;;;%ls)", sid, sid);
    LocalFree(sid);
    private_acl.nLength = sizeof private_acl;
    return n > 0 && ConvertStringSecurityDescriptorToSecurityDescriptorW(
        sddl, SDDL_REVISION_1, &private_acl.lpSecurityDescriptor, NULL);
}

static bool trusted(HANDLE h, bool folder) {
    BY_HANDLE_FILE_INFORMATION st;
    if (!GetFileInformationByHandle(h, &st) || (st.dwFileAttributes & FILE_ATTRIBUTE_REPARSE_POINT) ||
        !!(st.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) != folder || (!folder && st.nNumberOfLinks != 1))
        return false;
    PSECURITY_DESCRIPTOR sd = NULL;
    PSID owner;
    PACL acl;
    if (GetSecurityInfo(h, SE_FILE_OBJECT, OWNER_SECURITY_INFORMATION | DACL_SECURITY_INFORMATION,
                        &owner, NULL, &acl, NULL, &sd) != ERROR_SUCCESS) return false;
    ACCESS_ALLOWED_ACE *ace = NULL;
    bool ok = owner && EqualSid(user, owner) && acl && acl->AceCount == 1 &&
        GetAce(acl, 0, (void **)&ace) && ace->Header.AceType == ACCESS_ALLOWED_ACE_TYPE &&
        EqualSid(user, &ace->SidStart) && (ace->Mask & FILE_ALL_ACCESS) == FILE_ALL_ACCESS &&
        (!folder || (ace->Header.AceFlags & 3) == 3);
    LocalFree(sd);
    return ok;
}

static HANDLE private_open(const WCHAR *name, DWORD mode, DWORD disposition, bool folder) {
    if (!InitOnceExecuteOnce(&init, init_security, NULL, NULL)) return INVALID_HANDLE_VALUE;
    if (folder && disposition == OPEN_ALWAYS && !CreateDirectoryW(name, &private_acl) &&
        GetLastError() != ERROR_ALREADY_EXISTS) return INVALID_HANDLE_VALUE;
    HANDLE h = CreateFileW(name, mode | READ_CONTROL | FILE_READ_ATTRIBUTES, FILE_SHARE_READ | FILE_SHARE_WRITE,
        &private_acl, folder ? OPEN_EXISTING : disposition,
        FILE_FLAG_OPEN_REPARSE_POINT | (folder ? FILE_FLAG_BACKUP_SEMANTICS : 0), NULL);
    if (h != INVALID_HANDLE_VALUE && !trusted(h, folder)) {
        CloseHandle(h);
        SetLastError(ERROR_ACCESS_DENIED);
        return INVALID_HANDLE_VALUE;
    }
    return h;
}

bool btw_secure(const char *s, size_t n, bool folder, bool create) {
    WCHAR path[PATH_CAP];
    if (!decode(s,n,path)) return false;
    HANDLE h = private_open(path, 0, create ? OPEN_ALWAYS : OPEN_EXISTING, folder);
    return h != INVALID_HANDLE_VALUE && CloseHandle(h);
}

int btw_lock(const char *s, size_t n, bool shared) {
    WCHAR path[PATH_CAP];
    if (!decode(s,n,path)) return -1;
    HANDLE h = private_open(path, GENERIC_READ | GENERIC_WRITE, OPEN_ALWAYS, false);
    if (h == INVALID_HANDLE_VALUE) return -1;
    OVERLAPPED pos = {0};
    DWORD flags = LOCKFILE_FAIL_IMMEDIATELY | (shared ? 0 : LOCKFILE_EXCLUSIVE_LOCK);
    if (LockFileEx(h, flags, 0, 1, 0, &pos)) {
        int fd = _open_osfhandle((intptr_t)h, _O_RDWR | _O_NOINHERIT);
        if (fd >= 0) return fd;
    }
    CloseHandle(h);
    return -1;
}
bool btw_upgrade(int fd) {
    if (fd < 0) return false;
    HANDLE h = (HANDLE)_get_osfhandle(fd);
    OVERLAPPED pos = {0};
    return UnlockFileEx(h, 0, 1, 0, &pos) &&
        LockFileEx(h, LOCKFILE_FAIL_IMMEDIATELY | LOCKFILE_EXCLUSIVE_LOCK, 0, 1, 0, &pos);
}
void btw_unlock(int fd) { if (fd >= 0) _close(fd); }

int btw_load(const char *s, size_t n, bool secret, char *out, size_t cap) {
    WCHAR path[PATH_CAP];
    if (!decode(s,n,path)) return -1;
    HANDLE h = secret ? private_open(path, GENERIC_READ, OPEN_EXISTING, false) :
        CreateFileW(path, GENERIC_READ, FILE_SHARE_READ, NULL, OPEN_EXISTING, FILE_FLAG_OPEN_REPARSE_POINT, NULL);
    if (h == INVALID_HANDLE_VALUE) return GetLastError() == ERROR_FILE_NOT_FOUND ? 0 : -1;
    LARGE_INTEGER size;
    DWORD read;
    int result = -1;
    if (GetFileType(h) == FILE_TYPE_DISK && GetFileSizeEx(h, &size)) {
        if (size.QuadPart <= 0 || size.QuadPart > (int64_t)cap) result = -2;
        else if (ReadFile(h, out, (DWORD)cap, &read, NULL) && read == size.QuadPart) result = (int)read;
    }
    CloseHandle(h);
    return result;
}

bool btw_remove(const char *s, size_t n) {
    WCHAR path[PATH_CAP];
    return decode(s,n,path) && DeleteFileW(path);
}
bool btw_write_new(const char *s, size_t n, const char *data, size_t len, bool sync) {
    WCHAR path[PATH_CAP];
    if (!decode(s,n,path) || len > MAXDWORD) return false;
    HANDLE h = private_open(path, GENERIC_WRITE, CREATE_NEW, false);
    if (h == INVALID_HANDLE_VALUE) return false;
    DWORD count;
    bool ok = WriteFile(h, data, (DWORD)len, &count, NULL) && count == len && (!sync || FlushFileBuffers(h));
    if (!CloseHandle(h) || !ok) { DeleteFileW(path); return false; }
    return true;
}
bool btw_publish(const char *s, size_t n, const char *dest, size_t len, bool replace) {
    WCHAR a[PATH_CAP], b[PATH_CAP];
    return decode(s,n,a) && decode(dest,len,b) &&
        MoveFileExW(a,b,MOVEFILE_WRITE_THROUGH | (replace ? MOVEFILE_REPLACE_EXISTING : 0));
}
bool btw_link(const char *s, size_t n, const char *dest, size_t len) {
    WCHAR a[PATH_CAP], b[PATH_CAP];
    return decode(s,n,a) && decode(dest,len,b) && CreateHardLinkW(b,a,NULL);
}
int64_t btw_size(const char *s, size_t n) {
    WCHAR name[PATH_CAP];
    WIN32_FILE_ATTRIBUTE_DATA st;
    if (!decode(s,n,name)) return -2;
    if (!GetFileAttributesExW(name, GetFileExInfoStandard, &st)) {
        DWORD err = GetLastError();
        return err == ERROR_FILE_NOT_FOUND || err == ERROR_PATH_NOT_FOUND ? -1 : -2;
    }
    if (st.dwFileAttributes & (FILE_ATTRIBUTE_DIRECTORY | FILE_ATTRIBUTE_REPARSE_POINT)) return -3;
    return ((int64_t)st.nFileSizeHigh << 32) | st.nFileSizeLow;
}

#ifdef BTS_DESKTOP
// One bounded invitation in the current user's session. A second launch
// must never overwrite a pending invitation or send it to a different user.
typedef struct { LONG state; DWORD length; char bytes[8192]; } Mailbox;
static HANDLE mapping;
static Mailbox *box;

void bts_end_session(void) {
    if (box) UnmapViewOfFile(box);
    if (mapping) CloseHandle(mapping);
    box = NULL;
    mapping = NULL;
}

int bts_session(const char *msg, size_t n) {
    if (!n || n > sizeof box->bytes || !InitOnceExecuteOnce(&init, init_security, NULL, NULL)) return -1;
    LPWSTR sid;
    if (!ConvertSidToStringSidW(user, &sid)) return -1;
    WCHAR name[512];
    swprintf(name, 512, L"Local\\BloodyTS-%ls", sid);
    LocalFree(sid);
    mapping = CreateFileMappingW(INVALID_HANDLE_VALUE, &private_acl, PAGE_READWRITE, 0, sizeof *box, name);
    if (!mapping) return -1;
    bool existing = GetLastError() == ERROR_ALREADY_EXISTS;
    if (existing) {
        PSID owner;
        PSECURITY_DESCRIPTOR sd = NULL;
        if (GetSecurityInfo(mapping, SE_KERNEL_OBJECT, OWNER_SECURITY_INFORMATION,
                            &owner, NULL, NULL, NULL, &sd) != ERROR_SUCCESS) goto fail;
        bool ok = owner && EqualSid(user, owner);
        LocalFree(sd);
        if (!ok) goto fail;
    }
    box = MapViewOfFile(mapping, FILE_MAP_WRITE, 0, 0, sizeof *box);
    if (!box) goto fail;
    if (!existing) return 0;
    for (int i = 0; i < 50; i++) {
        if (InterlockedCompareExchange(&box->state, 1, 0) == 0) {
            memcpy(box->bytes, msg, n);
            box->length = (DWORD)n;
            InterlockedExchange(&box->state, 2);
            bts_end_session();
            return -2;
        }
        Sleep(10);
    }
fail:
    bts_end_session();
    return -1;
}

int bts_take(char *out, size_t cap) {
    if (!box || InterlockedCompareExchange(&box->state, 3, 2) != 2) return 0;
    DWORD n = box->length;
    if (n > sizeof box->bytes || n > cap) n = 0;
    memcpy(out, box->bytes, n);
    InterlockedExchange(&box->state, 0);
    return (int)n;
}
#endif
