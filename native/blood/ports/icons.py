"""Render platform icons from the same artwork as the Linux launcher."""
from pathlib import Path
import struct
import subprocess
import sys

source = Path(__file__).resolve().parents[1] / "assets/bloody-ts.svg"
output = Path(sys.argv[1])


def png(size):
    return subprocess.check_output(["rsvg-convert", "-w", str(size), source])


if output.suffix == ".ico":
    sizes = [16, 20, 24, 28, 32, 40, 48, 56, 64, 72, 80, 96, 128, 256]
    header = bytearray(struct.pack("<HHH", 0, 1, len(sizes)))
    data = bytearray()
    for size in sizes:
        bitmap = png(size)
        header.extend(struct.pack("<BBBBHHII", size % 256, size % 256, 0, 0, 1, 32,
                                  len(bitmap), 6 + 16 * len(sizes) + len(data)))
        data.extend(bitmap)
    output.write_bytes(header + data)
elif output.suffix == ".iconset":
    output.mkdir()
    for size in (16, 32, 128, 256, 512):
        for factor, suffix in [(1, ""), (2, "@2x")]:
            (output / f"icon_{size}x{size}{suffix}.png").write_bytes(png(size * factor))
else:
    raise ValueError("Expected .ico or .iconset")
