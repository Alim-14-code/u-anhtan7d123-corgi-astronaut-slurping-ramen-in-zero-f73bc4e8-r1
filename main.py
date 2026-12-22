#!/usr/bin/env python3
"""Zero-G Ramen Break: ship the pre-rendered entry.png to the output dir.

Stdlib only. The artwork (a cheerful corgi astronaut slurping ramen in
zero gravity, chopsticks chasing floating noodles beside a window over
Earth) is bundled next to this file; the gate wants /output/entry.png,
PNG/JPEG, <= 1 MiB, <= 1024x1024. The bundled file is validated against
that gate (PNG signature, IHDR dimensions, byte size) before copying,
so a corrupt or oversized asset fails loudly instead of at grading.
"""

import os
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "entry.png"
MAX_BYTES = 1024 * 1024
MAX_DIM = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def output_dir() -> Path:
    for var in ("MAKEFUN_OUTPUT_DIR", "OUTPUT_DIR"):
        value = os.environ.get(var)
        if value:
            return Path(value)
    return Path("/output")


def validate_png(path: Path) -> tuple[int, int, int]:
    """Return (width, height, size) or raise ValueError on gate failure."""
    data = path.read_bytes()
    size = len(data)
    if not 0 < size <= MAX_BYTES:
        raise ValueError(f"entry.png size {size} outside 1..{MAX_BYTES}")
    if data[:8] != PNG_SIGNATURE or data[12:16] != b"IHDR":
        raise ValueError("entry.png is not a PNG with an IHDR header")
    width, height = struct.unpack(">II", data[16:24])
    if not (0 < width <= MAX_DIM and 0 < height <= MAX_DIM):
        raise ValueError(f"entry.png dimensions {width}x{height} exceed {MAX_DIM}")
    return width, height, size


def main() -> int:
    if not SOURCE.is_file():
        print(f"missing bundled artwork: {SOURCE}", file=sys.stderr)
        return 1
    try:
        width, height, size = validate_png(SOURCE)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    dest_dir = output_dir()
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / "entry.png"
    if SOURCE.resolve() != dest.resolve():
        shutil.copyfile(SOURCE, dest)
    print(f"wrote {dest} ({width}x{height}, {size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
