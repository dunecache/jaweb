#!/usr/bin/env python3
"""Generate the Jaweb showcase QR code from a single, exact source URL.

Reproducible: python3 docs/assets/generate_qr.py
Requires: segno (python3 -m pip install segno)
"""

from __future__ import annotations

import math
import struct
from pathlib import Path

import segno

# The public showcase root. This string is the only source of truth: do not add
# a trailing slash, a query string, or a tracking parameter.
QR_URL = "https://jaweb-olive.vercel.app/"

HERE = Path(__file__).resolve().parent
SVG_PATH = HERE / "jaweb-qr.svg"
PNG_PATH = HERE / "jaweb-qr.png"

DARK = "#342F2B"  # warm near-black foreground of the design system
LIGHT = "#FFFFFF"
BORDER = 4  # quiet zone, in modules (QR spec minimum is 4)
MIN_PNG_PX = 600


def png_size(path: Path) -> int:
    """Read PNG width from the IHDR chunk without an image dependency."""
    with path.open("rb") as fh:
        header = fh.read(24)
    if header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"Not a PNG: {path}")
    return struct.unpack(">I", header[16:20])[0]


def main() -> None:
    qr = segno.make(QR_URL, error="h")  # high error correction

    # Scale is computed so the PNG is comfortably above the requested size,
    # whatever QR version segno picks for the URL.
    matrix_size = qr.symbol_size(border=BORDER)[0]
    scale = max(12, math.ceil(MIN_PNG_PX / matrix_size))

    qr.save(SVG_PATH, scale=8, border=BORDER, dark=DARK, light=LIGHT)
    qr.save(PNG_PATH, scale=scale, border=BORDER, dark=DARK, light=LIGHT)

    width = png_size(PNG_PATH)
    print(f"URL encoded       : {QR_URL}")
    print(f"Error correction  : H (high), border {BORDER} modules")
    print(f"QR matrix         : {qr.version} / {matrix_size} modules incl. border")
    print(f"PNG scale / size  : {scale} px per module -> {width} x {width} px")
    print(f"Wrote             : {SVG_PATH.name}, {PNG_PATH.name}")
    if width < MIN_PNG_PX:
        raise SystemExit(f"PNG too small: {width}px < {MIN_PNG_PX}px")


if __name__ == "__main__":
    main()
