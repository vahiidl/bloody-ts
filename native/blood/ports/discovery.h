// Adapt the platform resolver to the bounded answer consumed by srv_records.
// No local search suffix, multicast or fallback to a third-party resolver.
#include <sodium.h>
#include <stdlib.h>

uint32_t bts_ticket(void) { return randombytes_random(); }

int bts_curl(char *out, size_t cap) {
#ifdef _WIN32
    wchar_t file[MAX_PATH];
    UINT n = GetSystemDirectoryW(file, MAX_PATH);
    if (!n || n > MAX_PATH-10) return -1;
    wcscpy(file+n, L"\\curl.exe");
    return WideCharToMultiByte(CP_UTF8, 0, file, -1, out, (int)cap, NULL, NULL)-1;
#else
    if (cap < sizeof "/usr/bin/curl") return -1;
    memcpy(out, "/usr/bin/curl", sizeof "/usr/bin/curl");
    return sizeof "/usr/bin/curl"-1;
#endif
}

#if defined(_WIN32) || defined(BTS_PEER)
// Windows supplies typed records. Encode just the answer chain. Leave
// validation, target selection and weighting to the shared Blood parser.
struct answer { unsigned char *buf; int size, pos, count; };
static void put16(unsigned char *p, unsigned v) { p[0] = v >> 8; p[1] = v; }
static bool label(struct answer *a, const char *name) {
    if (!name) return false;
    while (*name && strcmp(name, ".")) {
        const char *dot = strchr(name, '.');
        size_t n = dot ? (size_t)(dot-name) : strlen(name);
        if (!n || n > 63 || a->size-a->pos < (int)n+2) return false;
        a->buf[a->pos++] = (unsigned char)n;
        memcpy(a->buf+a->pos, name, n);
        a->pos += (int)n;
        if (!dot) break;
        name = dot+1;
    }
    if (a->pos >= a->size) return false;
    a->buf[a->pos++] = 0;
    return true;
}
static bool record(struct answer *a, const char *owner, int kind, const char *host,
                   unsigned priority, unsigned weight, unsigned port) {
    if (!label(a, owner) || a->size-a->pos < 17 || !host || !*host) return false;
    unsigned char *rr = a->buf+a->pos;
    put16(rr, kind);
    put16(rr+2, 1);
    a->pos += 10;
    if (kind == 33) {
        put16(rr+10, priority);
        put16(rr+12, weight);
        put16(rr+14, port);
        a->pos += 6;
    }
    if (!label(a, host)) return false;
    put16(rr+8, (unsigned)(a->buf+a->pos-rr-10));
    ++a->count;
    return true;
}
#ifdef _WIN32
#include <windns.h>
static bool pack_records(struct answer *a, DNS_RECORDA *r) {
    for (; r; r = r->pNext) {
        if (r->Flags.S.Section != DnsSectionAnswer) continue;
        if (r->wType == DNS_TYPE_CNAME &&
            !record(a, r->pName, 5, r->Data.CNAME.pNameHost, 0, 0, 0)) return false;
        if (r->wType == DNS_TYPE_SRV &&
            !record(a, r->pName, 33, r->Data.SRV.pNameTarget, r->Data.SRV.wPriority,
                    r->Data.SRV.wWeight, r->Data.SRV.wPort)) return false;
    }
    return true;
}
#endif
int bts_query(const char *name, int cls, int kind, unsigned char *buf, int size) {
    if (size < 20 || cls != 1 || kind != 33) return -1;
    memset(buf, 0, size);
    struct answer a = {buf, size, 12, 0};
    buf[2] = 128;
    buf[5] = 1;
    if (!label(&a, name) || size-a.pos < 4) return -1;
    put16(buf+a.pos, kind);
    put16(buf+a.pos+2, cls);
    a.pos += 4;
#ifdef BTS_PEER
    const char *port = getenv("BLOODY_TS_TEST_PORT");
    if (!port || (strcmp(name, "_ts3._udp.voice.invalid") &&
                  strcmp(name, "_tsdns._tcp.lookup.invalid"))) return -1;
#ifdef _WIN32
    DNS_RECORDA srv = {0};
    srv.pName = (char *)name;
    srv.Flags.S.Section = DnsSectionAnswer;
    srv.wType = DNS_TYPE_SRV;
    srv.Data.SRV.pNameTarget = "loop.invalid.";
    srv.Data.SRV.wPort = (WORD)atoi(port);
    if (!pack_records(&a, &srv)) return -1;
#else
    if (!record(&a, name, 33, "loop.invalid.", 0, 0, atoi(port))) return -1;
#endif
#else
    DNS_RECORDA *records = NULL;
    if (DnsQuery_A(name, DNS_TYPE_SRV, DNS_QUERY_TREAT_AS_FQDN | DNS_QUERY_NO_MULTICAST,
                   NULL, &records, NULL)) return -1;
    bool ok = pack_records(&a, records);
    DnsRecordListFree(records, DnsFreeRecordList);
    if (!ok) return -1;
#endif
    put16(buf+6, a.count);
    return a.pos;
}
#else
#include <resolv.h>
int bts_query(const char *name, int cls, int kind, unsigned char *buf, int size) {
    return res_query(name, cls, kind, buf, size);
}
#endif
