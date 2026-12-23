#!/usr/bin/env python3
"""THE PAW IS STILL IN THE AIR: a cat, a tipped mug, paw prints.

One-image entry: a plump orange tabby sits bolt upright on a sunlit
kitchen counter beside a freshly tipped, still-steaming coffee mug,
wearing huge innocent eyes, one paw frozen mid-air, a coffee droplet
on its nose, and a paw-print trail in the spill leading directly to
its neatly curled tail. The gag lands at a glance: every piece of
evidence points at the only suspect, who is looking at the ceiling.

This script copies the shipped entry.png (1024x1024, 672905 bytes)
to /output/entry.png, verifying PNG magic, IHDR dimensions, the
1 MiB cap, and sha256 equality of source and copy.
MAKEFUN_OUTPUT_DIR overrides the destination for local testing.
Run-verified locally: the copy's sha256 matches exactly.
"""
import hashlib
import os
import struct
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024
EXPECTED_SIZE = (1024, 1024)


def check_png(data: bytes, label: str) -> None:
    if len(data) > MAX_BYTES:
        raise SystemExit(f"{label}: {len(data)} bytes exceeds 1 MiB cap")
    if not data.startswith(PNG_MAGIC):
        raise SystemExit(f"{label}: missing PNG magic bytes")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != EXPECTED_SIZE:
        raise SystemExit(f"{label}: {width}x{height}, expected 1024x1024")


def main() -> int:
    source = Path(__file__).resolve().with_name("entry.png")
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    dest = out_dir / "entry.png"
    data = source.read_bytes()
    check_png(data, "source")
    digest = hashlib.sha256(data).hexdigest()
    out_dir.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    copied = dest.read_bytes()
    check_png(copied, "copy")
    if hashlib.sha256(copied).hexdigest() != digest:
        raise SystemExit("copy sha256 mismatch")
    print(f"wrote {dest} ({len(data)} bytes, 1024x1024, sha256={digest})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
