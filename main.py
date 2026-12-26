#!/usr/bin/env python3
"""Hamster vs. Croissant: The Wordless Rescue — make.fun entry.

Writes the one wordless comedy picture (entry.png, shipped in this repo)
to /output/entry.png, exactly as the competition gate requires.
Deterministic, stdlib only, no network, no secrets.
"""
import os
import shutil
import sys


def source_path():
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "entry.png")


def destination_path():
    # The grader reads /output/entry.png. OUTPUT_DIR exists only so the
    # same program can be clean-room tested outside the sandbox.
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    return os.path.join(out_dir, "entry.png")


MAX_BYTES = 1_048_576  # gate cap: 1 MiB
MAX_SIDE = 1024         # gate cap: 1024 x 1024 pixels


def jpeg_dimensions(data):
    """(width, height) from the first JPEG SOF segment, else None."""
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            return None
        marker = data[i + 1]
        length = int.from_bytes(data[i + 2:i + 4], "big")
        if marker in (0xC0, 0xC1, 0xC2):  # SOF0/1/2 carry the frame size
            height = int.from_bytes(data[i + 5:i + 7], "big")
            width = int.from_bytes(data[i + 7:i + 9], "big")
            return width, height
        i += 2 + length
    return None


def check_gate(path):
    """Refuse to ship anything the sealed gate would score Valid=0."""
    data = open(path, "rb").read()
    if not data or len(data) > MAX_BYTES:
        raise ValueError(f"size {len(data)} outside 1..{MAX_BYTES}")
    if data[:3] == b"\xff\xd8\xff":  # JPEG (allowed inside entry.png)
        dims = jpeg_dimensions(data)
    elif data[:8] == b"\x89PNG\r\n\x1a\n":
        dims = (int.from_bytes(data[16:20], "big"),
                int.from_bytes(data[20:24], "big"))
    else:
        raise ValueError("picture is neither PNG nor JPEG")
    if dims is None or max(dims) > MAX_SIDE or min(dims) < 1:
        raise ValueError(f"dimensions {dims} outside gate caps")
    return dims


def main():
    src = source_path()
    dst = destination_path()
    if not os.path.isfile(src):
        print(f"missing shipped picture: {src}", file=sys.stderr)
        return 1
    width, height = check_gate(src)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(src, dst)
    print(f"wrote {dst} ({os.path.getsize(dst)} bytes, {width}x{height})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
