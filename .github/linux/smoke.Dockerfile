ARG OS
FROM ${OS}
RUN if command -v apt-get; then \
        apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
        python3 curl xvfb x11-utils libxi6 libxkbcommon0 fontconfig fonts-dejavu-core fonts-noto-color-emoji; \
    elif command -v dnf; then \
        dnf -y install python3 curl-minimal xorg-x11-server-Xvfb xwininfo libXi libxkbcommon fontconfig dejavu-sans-fonts google-noto-color-emoji-fonts; \
    else \
        pacman -Syu --noconfirm --needed base-devel python curl xorg-server-xvfb xorg-xwininfo libxi libxkbcommon fontconfig ttf-dejavu noto-fonts-emoji; \
    fi
