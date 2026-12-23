#!/usr/bin/env python3
"""Hand over the innocent-cat illustration, after checking it.

Scene being delivered: an orange tabby on a kitchen counter, one
paw still raised, a tipped coffee mug beside it and a trail of
coffee paw prints leading straight back to the only suspect.
The artwork ships as entry.png next to this file; running the
script validates that PNG and places a copy in the output folder
(MAKEFUN_OUTPUT_DIR relocates it, /output is the default home).
"""

import hashlib
import os
import sys
from pathlib import Path

HEADLINE = "THE PAW IS STILL IN THE AIR"
CAPTION = "A cat, a tipped mug, and coffee paw prints leading home."
MAGIC = bytes([137, 80, 78, 71, 13, 10, 26, 10])
ONE_MEBIBYTE = 1 << 20
CANVAS = 1024
ARTWORK = Path(__file__).resolve().parent / "entry.png"


class GateFailure(Exception):
    """Raised when the shipped picture breaks a submission rule."""


def inspect(picture):
    """Check signature, square canvas and size; return a facts dict."""
    payload = picture.read_bytes()
    if not payload.startswith(MAGIC):
        raise GateFailure("file does not open with the PNG signature")
    if len(payload) > ONE_MEBIBYTE:
        raise GateFailure(f"{len(payload)} bytes is over the 1 MiB ceiling")
    wide = int.from_bytes(payload[16:20], "big")
    tall = int.from_bytes(payload[20:24], "big")
    if wide != CANVAS or tall != CANVAS:
        raise GateFailure(f"canvas is {wide}x{tall}, expected {CANVAS}x{CANVAS}")
    return {
        "bytes": len(payload),
        "width": wide,
        "height": tall,
        "sha256": hashlib.sha256(payload).hexdigest(),
        "payload": payload,
    }


def deliver(facts):
    """Write the verified payload into the output directory."""
    folder = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / "entry.png"
    if target.resolve() != ARTWORK.resolve():
        target.write_bytes(facts["payload"])
    return target


def run():
    try:
        facts = inspect(ARTWORK)
    except (OSError, GateFailure) as problem:
        print(f"cannot deliver entry.png: {problem}", file=sys.stderr)
        return 1
    target = deliver(facts)
    reread = hashlib.sha256(target.read_bytes()).hexdigest()
    if reread != facts["sha256"]:
        print("delivered copy failed its checksum re-read", file=sys.stderr)
        return 1
    print(HEADLINE)
    print(CAPTION)
    print(f"{facts['width']}x{facts['height']} PNG, {facts['bytes']} bytes")
    print(f"sha256 {facts['sha256']}")
    print(f"copied to {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
