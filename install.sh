#!/bin/sh
# Usage: sh install.sh [install|update|uninstall]
# BLOODY_TS_REPO=OWNER/PROJECT installs from another GitHub repository.
set -eu
fail() { echo "Bloody TS: $*" >&2; exit 1; }
[ "$(id -u)" != 0 ] || fail "Run as your regular user, without sudo."
if [ "$(uname -s)" = Darwin ]; then
    target="$HOME/Applications/Bloody TS.app"
    check_app() {
        [ ! -L "$1" ] && [ -f "$1/Contents/Info.plist" ] &&
            [ "$(/usr/libexec/PlistBuddy -c 'Print CFBundleIdentifier' "$1/Contents/Info.plist")" = org.bloody-ts.desktop ] &&
            codesign --verify --deep --strict "$1" || fail "Could not verify Bloody TS."
    }
    case ${1-install} in
        uninstall)
            check_app "$target"
            rm -rf -- "$target"
            echo "Removed Bloody TS. Your profile is unchanged."
            exit ;;
        install|update) ;;
        *) fail "Use install, update or uninstall." ;;
    esac
    [ "$(uname -m)" = arm64 ] && [ "$(sw_vers -productVersion | cut -d. -f1)" -ge 15 ] ||
        fail "Use an Apple silicon Mac with macOS 15 or later."
    mkdir -p "$HOME/Applications"
    work=$(mktemp -d "$HOME/Applications/.bloody-ts.XXXXXXXX")
    mounted=
    cleanup() {
        if [ -n "$mounted" ]; then hdiutil detach "$work/image" -quiet || return 1; fi
        if [ -d "$work/previous" ] && [ ! -e "$target" ]; then mv "$work/previous" "$target" || return 1; fi
        rm -rf -- "$work"
    }
    trap cleanup EXIT
    trap 'exit 1' HUP INT TERM
    cd "$work"
    repo=${BLOODY_TS_REPO:-vahiidl/bloody-ts}
    archive=Bloody-TS-macos-arm64.dmg
    for asset in SHA256SUMS "$archive"; do
        curl --proto '=https' --proto-redir '=https' -fsSL "https://github.com/$repo/releases/latest/download/$asset" -o "$asset"
    done
    hash=$(awk -v file="$archive" '$2 == file {print $1}' SHA256SUMS)
    [ "$hash" = "$(shasum -a 256 "$archive" | cut -d' ' -f1)" ] || fail "Checksum mismatch."
    mkdir image
    hdiutil attach -readonly -nobrowse -mountpoint "$work/image" "$archive" -quiet
    mounted=yes
    ditto "image/Bloody TS.app" "new.app"
    check_app "$work/new.app"
    if [ -e "$target" ] || [ -L "$target" ]; then
        check_app "$target"
        mv "$target" "$work/previous"
    fi
    mv "new.app" "$target"
    echo "Installed Bloody TS in your Applications folder."
    exit
fi
case ${1-install} in
    # Never read a deletion confirmation from a downloaded script.
    uninstall) exec "$HOME/.local/opt/bloody-ts/uninstall" </dev/null ;;
    install|update) ;;
    *) fail "Use install, update or uninstall." ;;
esac
case "$(uname -sm)" in
    'Linux x86_64') archive=bloody-ts-linux-x86_64.tar.gz ;;
    *) fail "The installer supports x86-64 Linux." ;;
esac
for tool in bash curl tar gzip sha256sum getconf; do
    command -v "$tool" >/dev/null || fail "Install $tool and try again."
done
libc=$(getconf GNU_LIBC_VERSION 2>/dev/null || :)
case $libc in
    'glibc 2.'*) [ "${libc##*.}" -ge 36 ] || fail "Please use glibc 2.36 or later." ;;
    *) fail "This build needs glibc 2.36 or later." ;;
esac
repo=${BLOODY_TS_REPO:-vahiidl/bloody-ts}
base=https://github.com/$repo/releases/latest/download
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
trap 'exit 1' HUP INT TERM
cd "$work"
fetch() { curl --proto '=https' --proto-redir '=https' -fsSL "$base/$1" -o "$1"; }
fetch SHA256SUMS
fetch "$archive"
awk -v name="$archive" '$2 == name {print $1 "  " name}' SHA256SUMS | sha256sum -c -
tar -xzf "$archive"
"./${archive%.tar.gz}/install"
