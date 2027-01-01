"""Run both unit suites using the target's official Blood toolchain."""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile

windows = sys.platform == "win32"
inputs = Path("payload" if windows else "input").resolve()
work = Path(os.environ["RUNNER_TEMP"]) / "unit"
work.mkdir()
with tarfile.open(inputs / "suite.tar.gz") as tar:
    tar.extractall(work, filter="data")
(inputs / "suite.tar.gz").unlink()
source = work / "suite"
if windows:
    filename = "blood-0.0.30-windows-x86_64.zip"
    checksum = "cd2afe5aeeb4a63d72cf7800b27bb349a99b069ddbae7592852778dbf9fddbec"
    prefix = work / "suite-sdk"
    os.environ["INCLUDE"] = f"{prefix}/include;{prefix}/include/freetype2;" + os.getenv("INCLUDE", "")
    os.environ["LIB"] = f"{prefix}/lib;" + os.getenv("LIB", "")
    os.environ["PATH"] = str(inputs) + os.pathsep + os.environ["PATH"]
    for folder in (source, source / "ts3/wire"):
        package = folder / "package.blood"
        package.write_text(package.read_text().replace('libs: [', 'libs: ["advapi32", "dnsapi", "ws2_32", "user32", '))
else:
    filename = "blood-0.0.30-macos-arm64.tar.gz"
    checksum = "302e8fa1c7cdf15822870f8c4577eb7fd1f4796f06beedba6f545f2ac55007ed"
    prefix = Path("build-preview/prefix").resolve()
    os.environ.update(CPATH=str(prefix / "include"), LIBRARY_PATH=str(prefix / "lib"),
                      DYLD_LIBRARY_PATH=str(Path("build-preview/test/Frameworks").resolve()))
    wire = source / "ts3/wire/package.blood"
    wire.write_text(wire.read_text().replace('libs: [', 'libs: ["resolv", '))
    # Test executables run outside an app bundle.
    runtime = source / "runtime_port.blood"
    runtime.write_text(runtime.read_text().replace("@executable_path/../Frameworks/",
                                                   os.environ["DYLD_LIBRARY_PATH"] + "/"))

# Blood can invoke the platform compiler in-process, without CPATH.
# Give each package explicit relative paths to the same pinned headers
# and import libraries used for the shipping binaries.
for folder in (source, source / "ts3/wire", source / "ts3/voice"):
    package = folder / "package.blood"
    target = ("windows" if windows else "macos") if folder == source else "common"
    vendor = folder / "vendor"
    vendor.mkdir()
    dirs = 'lib_dirs: ["vendor/lib"], '
    if windows:
        shutil.copytree(prefix / "lib", vendor / "lib")
    else:
        (vendor / "lib").mkdir()
        for lib in (prefix / "lib").glob("*.dylib"):
            shutil.copy2(lib, vendor / "lib" / lib.name)
        # The pinned freetype runtime ships its versioned install name
        # only. Blood translates the package dependency to -lfreetype.
        if folder == source:
            shutil.copy2(vendor / "lib/libfreetype.6.dylib", vendor / "lib/libfreetype.dylib")
    if folder.name != "voice":
        shutil.copytree(prefix / "include", vendor / "include")
        dirs += 'include_dirs: ["vendor/include"' + (', "vendor/include/freetype2"' if windows else '') + '], '
    pattern = target + ": Link { "
    text = package.read_text()
    assert pattern in text
    package.write_text(text.replace(pattern, pattern + dirs))

archive = work / filename
url = f"https://github.com/anomalyco/blood/releases/download/v0.0.30/{filename}"
subprocess.run(["curl", "-fsSL", "--retry", "2", url, "-o", archive], check=True)
if hashlib.sha256(archive.read_bytes()).hexdigest() != checksum:
    sys.exit("Unexpected compiler checksum")
tools = work / "tools"
shutil.unpack_archive(archive, tools)
compiler, = tools.rglob("blood.exe" if windows else "blood")
home = work / "profile"
home.mkdir()
os.environ["BLOODY_TS_TEST_FONTS"] = (work / "test-fonts").as_posix()
os.environ.update(HOME=str(home), LOCALAPPDATA=str(home), XDG_CONFIG_HOME=str(home),
                  BLOOD_TOOLCHAIN_AUTO="0", BLOOD_TOOLCHAIN="local", BLOOD_OFFLINE="1",
                  BLOOD_CALLS="off", BLOOD_JOBS="4", SDL_AUDIO_DRIVER="dummy", SDL_VIDEO_DRIVER="dummy")
subprocess.run([compiler, "--version"], check=True)


result = 0
for folder in (source / "ts3", source):
    print(f"Running {folder.name} tests", flush=True)
    if not windows and folder == source:
        # A missing library otherwise forces hundreds of individual
        # relink attempts. Check one complete desktop link first.
        subprocess.run([compiler, "test", "--release", "-k", "24pt keeps its size"],
                       cwd=folder, check=True)
    if subprocess.run([compiler, "test", "--release"], cwd=folder).returncode:
        result = 1
sys.exit(result)
