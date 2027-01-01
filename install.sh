#!/bin/sh
# Usage: sh install.sh [install|update|uninstall]
# BLOODY_TS_REPO=OWNER/PROJECT installs from another GitHub repository.
set -eu
fail() { echo "Bloody TS: $*" >&2; exit 1; }
[ "$(id -u)" != 0 ] || fail "Run as your regular user, without sudo."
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
