// Native bindings for operations that need opaque library objects, C macros or
// a native build stamp. No networking, protocol state or trust configuration.
#define _GNU_SOURCE
#include <gcrypt.h>
#include <openssl/core_names.h>
#include <openssl/evp.h>
#include <openssl/params.h>
#include <sodium.h>
#include <stdbool.h>
#include <stdint.h>
#include <time.h>
#include <stdio.h>
#include <string.h>

uint64_t btw_stamp(void) {
    struct tm build = {0};
    // Compiler dates are always English, independent of the runtime locale.
    const char months[] = "JanFebMarAprMayJunJulAugSepOctNovDec";
    const char short_month[] = {__DATE__[0], __DATE__[1], __DATE__[2], 0};
    const char *month = strstr(months, short_month);
    if (!month || sscanf(&__DATE__[4], "%d %d", &build.tm_mday, &build.tm_year) != 2 ||
        sscanf(__TIME__, "%d:%d:%d", &build.tm_hour, &build.tm_min, &build.tm_sec) != 3) return 0;
    build.tm_mon = (int)(month - months) / 3;
    build.tm_year -= 1900;
    build.tm_isdst = -1;
    return (uint64_t)mktime(&build);
}

bool btw_init(void) {
    return sodium_init() >= 0 && gcry_check_version("1.8.0") != NULL;
}

void btw_wipe(unsigned char *p, size_t n) { if (n) sodium_memzero(p, n); }
void btw_random(unsigned char *p, size_t n) { if (n) randombytes_buf(p, n); }

bool btw_hash(const unsigned char *p, size_t n, unsigned char *out, size_t len) {
    const EVP_MD *md = len == 20 ? EVP_sha1() : len == 32 ? EVP_sha256() :
                       len == 64 ? EVP_sha512() : NULL;
    return md && EVP_Digest(p, n, out, NULL, md, NULL) == 1;
}

// No secret exponent here. Limit allocations and runtime before calling BN.
bool btw_modexp(const unsigned char *x, size_t nx, const unsigned char *m,
                size_t nm, uint32_t level, unsigned char *out, size_t len) {
    if (nx != 64 || nm != 64 || len != 64 || level > 100000) return false;
    BN_CTX *ctx = BN_CTX_new();
    BIGNUM *a = BN_bin2bn(x, 64, NULL), *b = BN_bin2bn(m, 64, NULL);
    BIGNUM *e = BN_new(), *r = BN_new();
    bool ok = ctx && a && b && e && r && BN_is_odd(b) && !BN_is_one(b) &&
              BN_set_bit(e, (int)level) && BN_mod_exp(r, a, e, b, ctx) &&
              BN_bn2binpad(r, out, 64) == 64;
    BN_free(a); BN_free(b); BN_free(e); BN_free(r); BN_CTX_free(ctx);
    return ok;
}

int32_t btw_generate(unsigned char *priv, size_t cap, unsigned char *point, size_t n) {
    if (n != 65 || cap < 256) return 0;
    EVP_PKEY *p = EVP_PKEY_Q_keygen(NULL, NULL, "EC", "prime256v1");
    if (!p) return 0;
    size_t written = 0;
    int len = i2d_PrivateKey(p, NULL);
    bool ok = len > 0 && (size_t)len <= cap && i2d_PrivateKey(p, &priv) == len &&
              EVP_PKEY_get_octet_string_param(p, OSSL_PKEY_PARAM_PUB_KEY, point,
                                              n, &written) && written == n && point[0] == 4;
    EVP_PKEY_free(p);
    return ok ? len : 0;
}

int32_t btw_sign(const unsigned char *priv, size_t len, const unsigned char *msg,
                 size_t n, unsigned char *sig, size_t cap) {
    if (!len || len > 256 || cap < 72) return 0;
    EVP_PKEY *key = d2i_AutoPrivateKey(NULL, &priv, (long)len);
    EVP_MD_CTX *ctx = EVP_MD_CTX_new();
    bool ok = key && ctx && EVP_PKEY_is_a(key, "EC") &&
              EVP_DigestSignInit(ctx, NULL, EVP_sha256(), NULL, key) == 1 &&
              EVP_DigestSign(ctx, sig, &cap, msg, n) == 1;
    EVP_MD_CTX_free(ctx); EVP_PKEY_free(key);
    return ok ? (int32_t)cap : 0;
}

bool btw_verify(const unsigned char *point, size_t np, const unsigned char *msg,
                size_t n, const unsigned char *sig, size_t ns) {
    if (np != 65 || point[0] != 4 || ns < 8 || ns > 72) return false;
    char group[] = "prime256v1";
    OSSL_PARAM params[] = {
        OSSL_PARAM_construct_utf8_string(OSSL_PKEY_PARAM_GROUP_NAME, group, 0),
        OSSL_PARAM_construct_octet_string(OSSL_PKEY_PARAM_PUB_KEY, (void *)point, np),
        OSSL_PARAM_construct_end()
    };
    EVP_PKEY_CTX *imp = EVP_PKEY_CTX_new_from_name(NULL, "EC", NULL);
    EVP_PKEY *key = NULL;
    EVP_MD_CTX *ctx = EVP_MD_CTX_new();
    bool ok = imp && ctx && EVP_PKEY_fromdata_init(imp) == 1 &&
              EVP_PKEY_fromdata(imp, &key, EVP_PKEY_PUBLIC_KEY, params) == 1;
    EVP_PKEY_CTX *check = ok ? EVP_PKEY_CTX_new(key, NULL) : NULL;
    ok = check && EVP_PKEY_public_check(check) == 1 &&
         EVP_DigestVerifyInit(ctx, NULL, EVP_sha256(), NULL, key) == 1 &&
         EVP_DigestVerify(ctx, sig, ns, msg, n) == 1;
    EVP_PKEY_CTX_free(check); EVP_MD_CTX_free(ctx); EVP_PKEY_free(key);
    EVP_PKEY_CTX_free(imp);
    return ok;
}

bool btw_base(const unsigned char *scalar, size_t ns, unsigned char *out, size_t n) {
    return ns == 32 && n == 32 && crypto_scalarmult_ed25519_base(out, scalar) == 0;
}

bool btw_multiply(const unsigned char *scalar, size_t ns, const unsigned char *p,
                  size_t np, unsigned char *out, size_t n) {
    return ns == 32 && np == 32 && n == 32 && crypto_core_ed25519_is_valid_point(p) &&
           crypto_scalarmult_ed25519(out, scalar, p) == 0;
}

bool btw_add(const unsigned char *a, size_t na, const unsigned char *b, size_t nb,
             unsigned char *out, size_t n) {
    return na == 32 && nb == 32 && n == 32 && crypto_core_ed25519_is_valid_point(a) &&
           crypto_core_ed25519_is_valid_point(b) && crypto_core_ed25519_add(out, a, b) == 0 &&
           crypto_core_ed25519_is_valid_point(out);
}

bool btw_eax(bool encrypt, const unsigned char *kn, size_t nk,
             const unsigned char *aad, size_t na, const unsigned char *in, size_t ni,
             unsigned char *out, size_t no, unsigned char *tag, size_t nt) {
    if (nk != 32 || !ni || ni != no || nt != 8) return false;
    gcry_cipher_hd_t h = NULL;
    if (gcry_cipher_open(&h, GCRY_CIPHER_AES128, GCRY_CIPHER_MODE_EAX, 0)) return false;
    bool ok = !gcry_cipher_setkey(h, kn, 16) && !gcry_cipher_setiv(h, kn + 16, 16) &&
              !gcry_cipher_authenticate(h, aad, na);
    if (ok && encrypt) {
        ok = !gcry_cipher_encrypt(h, out, no, in, ni) && !gcry_cipher_gettag(h, tag, nt);
    } else if (ok) {
        ok = !gcry_cipher_decrypt(h, out, no, in, ni) && !gcry_cipher_checktag(h, tag, nt);
        if (!ok) sodium_memzero(out, no);
    }
    gcry_cipher_close(h);
    return ok;
}

// Validate imported SEC1 key material with the same provider used to sign.
bool btw_check_pair(const unsigned char *priv, size_t len) {
    if (len != 121) return false;
    const unsigned char *end = priv + len;
    EVP_PKEY *key = d2i_AutoPrivateKey(NULL, &priv, (long)len);
    EVP_PKEY_CTX *ctx = key ? EVP_PKEY_CTX_new(key, NULL) : NULL;
    bool ok = ctx && priv == end && EVP_PKEY_is_a(key, "EC") &&
              EVP_PKEY_public_check(ctx) == 1 && EVP_PKEY_private_check(ctx) == 1 &&
              EVP_PKEY_pairwise_check(ctx) == 1;
    EVP_PKEY_CTX_free(ctx);
    EVP_PKEY_free(key);
    return ok;
}
