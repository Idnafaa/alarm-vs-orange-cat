#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Alarm vs Orange Cat — one caption-free picture for the judge.

The bundled picture.jpg shows a tiny, sweating twin-bell alarm clock
blasting a trumpet and banging a frying pan at a giant orange tabby who
sleeps belly-up through all of it, one paw lazily holding the snooze
button down. This program checks the picture against the gate
(1024x1024, PNG or JPEG, at most 1 MiB) and copies it to the output
directory as entry.png.
"""

import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PICTURE = os.path.join(HERE, "picture.jpg")
GATE_SIDE = 1024
GATE_BYTES = 1_048_576


def jpeg_size(data):
    """Walk JPEG segments until a start-of-frame marker gives the size."""
    if data[:2] != b"\xff\xd8":
        return None
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            return None
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[pos + 5 : pos + 9])
            return width, height
        seg_len = struct.unpack(">H", data[pos + 2 : pos + 4])[0]
        pos += 2 + seg_len
    return None


def png_size(data):
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", data[16:24])


def check_gate(data):
    """Return the picture size, or raise if it would fail the gate."""
    if not data:
        raise ValueError("picture is empty")
    if len(data) > GATE_BYTES:
        raise ValueError(f"picture is {len(data)} bytes, over the 1 MiB gate")
    size = jpeg_size(data) or png_size(data)
    if size is None:
        raise ValueError("picture is neither a whole JPEG nor a whole PNG")
    if size != (GATE_SIDE, GATE_SIDE):
        raise ValueError(f"picture is {size[0]}x{size[1]}, gate wants 1024x1024")
    return size


def output_dir():
    for var in ("MAKEFUN_OUTPUT_DIR", "OUTPUT_DIR"):
        value = os.environ.get(var)
        if value:
            return value
    return "/output"


def main():
    with open(PICTURE, "rb") as fh:
        data = fh.read()
    width, height = check_gate(data)
    dest_dir = output_dir()
    os.makedirs(dest_dir, exist_ok=True)
    dest = os.path.join(dest_dir, "entry.png")
    with open(dest, "wb") as fh:
        fh.write(data)
    print(f"wrote {dest}: {width}x{height}, {len(data)} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
