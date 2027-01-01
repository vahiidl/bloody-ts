"""Extract only pinned conda-forge headers, libraries and notices (Python 3.14)."""
import hashlib
import io
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import zipfile

here = Path(__file__).parent
cache, prefix, bundle = map(Path, sys.argv[1:])
frameworks = bundle / "Frameworks"
frameworks.mkdir(parents=True, exist_ok=True)
cache.mkdir(parents=True, exist_ok=True)
for record in (here / "osx-arm64.sha256").read_text().splitlines():
    digest, filename = record.split()
    archive = cache / filename
    if not archive.exists():
        url = f"https://conda.anaconda.org/conda-forge/osx-arm64/{filename}"
        subprocess.run(["curl", "-fsSL", "--retry", "2", url, "-o", archive], check=True)
    if hashlib.sha256(archive.read_bytes()).hexdigest() != digest:
        sys.exit(f"Checksum mismatch for {filename}")
    notices = bundle / "Resources/licences" / filename.removesuffix(".conda")
    with zipfile.ZipFile(archive) as z:
        for name in z.namelist():
            if not name.endswith(".tar.zst"):
                continue
            with tarfile.open(fileobj=io.BytesIO(z.read(name)), mode="r|zst") as tar:
                for m in tar:
                    if m.name.startswith("info/licenses/"):
                        tar.extract(m, notices, filter="data")
                    elif m.name.startswith(("include/", "lib/")):
                        tar.extract(m, prefix, filter="data")
    if not notices.exists():
        sys.exit(f"No licence for {filename}")

# Copy the real file under the install name, without symlink chains.
for lib in (here / "dylibs.txt").read_text().splitlines():
    shutil.copy2(prefix / "lib" / lib, frameworks / lib)
    (frameworks / lib).chmod(0o755)
