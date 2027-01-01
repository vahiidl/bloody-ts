"""Generate MSVC-compatible import libraries for the native Windows test compiler."""
from pathlib import Path
import re
import shutil
import subprocess
import sys

sdk, payload, output = map(Path, sys.argv[1:])
include = output / "include"
lib = output / "lib"
include.mkdir(parents=True)
lib.mkdir()
for name in ["openssl", "sodium", "SDL3", "fontconfig", "freetype2"]:
    shutil.copytree(sdk / "include" / name, include / name)
for name in ["gcrypt.h", "gpg-error.h", "sodium.h", "zlib.h", "zconf.h"]:
    shutil.copy2(sdk / "include" / name, include)

# The MinGW zconf.h expects POSIX declarations from unistd.h.
# MSVC provides the equivalent declarations in io.h and sys/types.h.
(include / "unistd.h").write_text("#include <io.h>\n#include <sys/types.h>\n")

for name in "SDL3 crypto gcrypt sodium freetype harfbuzz opus utf8proc png16 fribidi fontconfig z".split():
    if name == "z":
        dll = payload / "zlib1.dll"
    elif name == "SDL3":
        dll = payload / "SDL3.dll"
    else:
        dll, = payload.glob("lib" + name + "*.dll")
    exports = subprocess.check_output(["llvm-readobj", "--coff-exports", dll], text=True)
    symbols = re.findall(r"^  Name: (\S+)$", exports, re.M)
    if not symbols:
        raise ValueError(f"No exports in {dll.name}")
    definition = output / (name + ".def")
    definition.write_text(f"LIBRARY {dll.name}\nEXPORTS\n" + "\n".join(symbols) + "\n")
    subprocess.run(["llvm-dlltool", "-m", "i386:x86-64", "-d", definition,
                    "-l", lib / (name + ".lib")], check=True)
    definition.unlink()
