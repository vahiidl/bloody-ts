FROM debian:12
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
    clang-19 lld-19 fonts-liberation2 fonts-noto-core fonts-noto-cjk pkg-config libsystemd-dev libwayland-dev libxkbcommon-dev libfreetype-dev libharfbuzz-dev \
    libopus-dev libutf8proc-dev libpng-dev zlib1g-dev libfribidi-dev libfontconfig-dev libssl-dev \
    libgcrypt20-dev libsodium-dev librsvg2-bin rpm squashfs-tools desktop-file-utils libsqlite3-0 \
    libturbojpeg0 curl ca-certificates patchelf musl fuse3 libsquashfuse0 python3 iproute2 \
    fonts-dejavu-core fonts-noto-color-emoji cmake ninja-build build-essential libx11-dev libxext-dev \
    libxrandr-dev libxcursor-dev libxi-dev libxfixes-dev libxss-dev libxtst-dev \
    wayland-protocols libdecor-0-dev libasound2-dev libpulse-dev libpipewire-0.3-dev \
    libdrm-dev libgbm-dev libegl-dev libgl-dev libdbus-1-dev libudev-dev && rm -rf /var/lib/apt/lists/*

# Bookworm predates SDL3. Build the shared library here to retain its glibc ABI.
RUN curl -fsSL https://www.libsdl.org/release/SDL3-3.4.22.tar.gz -o sdl.tgz && \
    echo '60311d7eb782ba4db8dcf29c01c25e04071973a464a31dd96016dcdbe3ec9427  sdl.tgz' | sha256sum -c - && \
    tar xf sdl.tgz && cmake -S SDL3-3.4.22 -B obj -G Ninja -DCMAKE_BUILD_TYPE=Release \
    -DSDL_TEST_LIBRARY=OFF -DSDL_TESTS=OFF && cmake --build obj -j4 && cmake --install obj && \
    cp SDL3-3.4.22/LICENSE.txt /usr/local/share/SDL3-LICENSE && ldconfig && rm -rf SDL3-3.4.22 obj sdl.tgz

RUN curl -fsSL https://github.com/anomalyco/blood/releases/download/v0.0.30/blood-0.0.30-linux-x86_64.tar.gz -o blood.tgz && \
    echo '634709a5df3dcea0b6922ad6d48c426cfe92987f1457c4a13e678ab4915cf1ab  blood.tgz' | sha256sum -c - && \
    mkdir /opt/blood && tar xf blood.tgz -C /opt/blood && rm blood.tgz
RUN ln -s /usr/local/lib/libSDL3.so /usr/lib/x86_64-linux-gnu/libSDL3.so
ENV PATH="/opt/blood:/usr/lib/llvm-19/bin:${PATH}" BLOOD_CPU=generic BLOOD_CALLS=off BLOOD_TOOLCHAIN_AUTO=0 BLOOD_TOOLCHAIN=local BLOOD_OFFLINE=1
WORKDIR /work
