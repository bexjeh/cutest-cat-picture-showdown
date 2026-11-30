#!/usr/bin/env python3
"""Cutest Cat Picture Showdown entry.

Writes the AI-generated cat picture shipped with this repository
(cat.jpg) to /output/entry.png, the path the judge reads.

The picture: a tiny cream-and-ginger kitten, face filling the frame,
with a small orange butterfly perched on its nose, going adorably
cross-eyed looking up at it -- warm golden morning light, soft garden
bokeh. One cat, one clear idea, no text.

Deterministic: the same bytes are written on every run. The program
uses only the standard library and reads nothing outside this repo.

The picture is shipped as JPEG (quality 90, 1024x1024, 185,303 bytes):
a PNG at the same size was 1,242,353 bytes, over the 1 MiB gate, and
the rules accept a whole PNG or JPEG at /output/entry.png.
"""

import os
import shutil
import sys

SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cat.jpg")
OUTPUT = "/output/entry.png"
MAX_BYTES = 1_048_576
MAX_DIMENSION = 1024


def jpeg_dimensions(data):
    """Return (width, height) from a JPEG byte string, or None."""
    if len(data) < 4 or data[0:2] != b"\xff\xd8":
        return None
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            return None
        marker = data[pos + 1]
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        if marker == 0xDA:  # start of scan: no more headers after this
            return None
        length = int.from_bytes(data[pos + 2:pos + 4], "big")
        if marker in (0xC0, 0xC1, 0xC2):  # SOF: precision, height, width
            height = int.from_bytes(data[pos + 5:pos + 7], "big")
            width = int.from_bytes(data[pos + 7:pos + 9], "big")
            return (width, height)
        pos += 2 + length
    return None


def main():
    with open(SOURCE, "rb") as source_file:
        data = source_file.read()

    if not data.startswith(b"\xff\xd8") or not data.rstrip(b"\x00").endswith(b"\xff\xd9"):
        print("cat.jpg is not a whole JPEG", file=sys.stderr)
        return 1
    if len(data) > MAX_BYTES:
        print(f"image is {len(data)} bytes, over the {MAX_BYTES} limit",
              file=sys.stderr)
        return 1
    dimensions = jpeg_dimensions(data)
    if dimensions is None:
        print("could not read JPEG dimensions", file=sys.stderr)
        return 1
    if dimensions[0] > MAX_DIMENSION or dimensions[1] > MAX_DIMENSION:
        print(f"image is {dimensions[0]}x{dimensions[1]}, over the "
              f"{MAX_DIMENSION}x{MAX_DIMENSION} limit", file=sys.stderr)
        return 1

    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    with open(OUTPUT, "wb") as output_file:
        output_file.write(data)

    print(f"wrote {OUTPUT}: {dimensions[0]}x{dimensions[1]} JPEG, "
          f"{len(data)} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
