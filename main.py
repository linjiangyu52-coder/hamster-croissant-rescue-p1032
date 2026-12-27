#!/usr/bin/env python3
"""Write the wordless hamster-and-croissant picture to /output/entry.png.

The artwork (entry-art.png, made with an image model for this entry) shows
a tiny scarf-wearing hamster, cheeks stuffed with a stolen crumb, hauling a
giant bakery croissant on a red-and-white checkered tea towel across a
cozy kitchen counter, floury pawprints and skid marks trailing behind it.

Before copying, the program checks the picture against the competition
gate: a whole PNG, at most 1024 by 1024 pixels and at most 1 MiB. It uses
only the standard library and no network, so it runs the same in the
grading sandbox as it does here.
"""

import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "entry-art.png"
DEFAULT_OUTPUT = Path("/output/entry.png")

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576  # 1 MiB gate
MAX_SIDE = 1024


def check_png(path: Path) -> tuple[int, int, int]:
    """Return (width, height, size) after verifying the gate limits."""
    data = path.read_bytes()
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError(f"{path.name} is not a PNG file")
    if len(data) > MAX_BYTES:
        raise ValueError(f"{path.name} is {len(data)} bytes, over the 1 MiB gate")
    # The IHDR chunk follows the 8-byte signature: length(4) + "IHDR"(4),
    # then width and height as big-endian unsigned 32-bit integers.
    if data[12:16] != b"IHDR":
        raise ValueError(f"{path.name} has no IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError(f"{path.name} is {width}x{height}, over 1024x1024")
    return width, height, len(data)


def main(argv: list[str]) -> int:
    output = Path(argv[1]) if len(argv) > 1 else DEFAULT_OUTPUT
    width, height, size = check_png(SOURCE)
    output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE, output)
    written = output.stat().st_size
    if written != size:
        raise IOError(f"copied {written} bytes, expected {size}")
    print(f"wrote {output}: {width}x{height} PNG, {size} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
