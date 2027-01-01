"""Resolve direct, transitive and SDL_LoadObject imports from one locked prefix."""
from pathlib import Path
import re
import shutil
import subprocess
import sys

prefix, out = map(Path, sys.argv[1:])
system = set("""advapi32 dnsapi bcrypt crypt32 dwrite gdi32 imm32 kernel32 ole32 oleaut32
rpcrt4 setupapi shell32 user32 usp10 version winmm ws2_32""".split())
libs = {x.name.lower(): x for x in prefix.glob("*.dll")}
pending = [out / (name + ".exe") for name in ("bloody-ts", "bloody-ts-helper", "checkdriver")]
pending.extend(libs[name] for name in ("libturbojpeg.dll", "libsqlite3-0.dll", "libsodium-26.dll"))
exports = {}
checked = 0
seen = set()
while pending:
    path = pending.pop()
    if path in seen:
        continue
    seen.add(path)
    if path.suffix == ".dll":
        shutil.copy2(path, out)
    data = subprocess.check_output(["llvm-readobj", "--coff-imports", path], text=True)
    for block in data.split("Import {")[1:]:
        name = re.search(r"^  Name: (.+)$", block, re.M)[1].lower()
        if name.startswith("api-ms-win-") or name.removesuffix(".dll") in system:
            continue
        if name not in libs:
            sys.exit(f"{path.name} requires missing {name}")
        if name not in exports:
            table = subprocess.check_output(["llvm-readobj", "--coff-exports", libs[name]], text=True)
            exports[name] = set(re.findall(r"^  Name: (.*)$", table, re.M))
        for symbol in re.findall(r"^  Symbol: (\S+) ", block, re.M):
            if symbol not in exports[name]:
                sys.exit(f"{path.name} requires {symbol} from {name}")
            checked += 1
        pending.append(libs[name])
print(f"Verified {checked} named imports across {len(seen)} PE files")
