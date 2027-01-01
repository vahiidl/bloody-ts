# The independent wire fixture requires Nettle 9 and a newer Python
# cryptography than the compatibility builder supplies.
FROM archlinux:base
RUN pacman -Syu --noconfirm --needed base-devel clang lld openssl libgcrypt libsodium \
    python-cryptography python-pynacl nettle opus sdl3 && test -e /usr/lib/libnettle.so.9
COPY --from=builder /opt/blood /opt/blood
ENV PATH="/opt/blood:${PATH}" BLOOD_CPU=generic BLOOD_CALLS=off BLOOD_TOOLCHAIN_AUTO=0 BLOOD_TOOLCHAIN=local BLOOD_OFFLINE=1
WORKDIR /work/native/blood/ts3
