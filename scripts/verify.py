#!/usr/bin/env python3
"""
verify.py — Sanity-check a rendered poster/thumbnail image.

Checks:
  1. Reports exact pixel dimensions and aspect ratio vs an expected ratio.
  2. "Squint test": downscales the image to a tiny thumbnail (e.g. 200px wide)
     and back up, to simulate how it looks in a feed / proceedings list. Saves
     the squint preview next to the original as <name>.squint.png so the design
     can be judged at small size (text should still be readable, focal point
     should still pop).

Usage:
  python verify.py out.png --expect-ratio 16:9
  python verify.py thumb.png            # ratio check skipped if not given

Requires Pillow. Install into the managed venv if missing:
  <venv>/bin/pip install Pillow
"""
import argparse
import os
import sys

try:
    from PIL import Image
except ImportError:
    sys.exit("Pillow is required: pip install Pillow")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("--expect-ratio", help="e.g. 16:9, 1:1, 4:3, 3:4")
    ap.add_argument("--squint-width", type=int, default=200,
                    help="width (px) for the small-size readability preview")
    args = ap.parse_args()

    if not os.path.exists(args.image):
        sys.exit(f"not found: {args.image}")

    im = Image.open(args.image)
    w, h = im.size
    ratio = w / h
    print(f"file       : {args.image}")
    print(f"pixels     : {w} x {h}")
    print(f"ratio      : {ratio:.3f} ({w}:{h})")

    if args.expect_ratio:
        a, b = args.expect_ratio.split(":")
        target = int(a) / int(b)
        diff = abs(ratio - target) / target
        status = "OK" if diff < 0.01 else "MISMATCH"
        print(f"expected   : {args.expect_ratio} ({target:.3f}) -> {status} (off by {diff*100:.1f}%)")

    # squint test
    sw = args.squint_width
    sh = max(1, round(sw / ratio))
    small = im.convert("RGB").resize((sw, sh), Image.LANCZOS)
    big = small.resize((w, h), Image.NEAREST)
    out = os.path.splitext(args.image)[0] + ".squint.png"
    big.save(out)
    print(f"squint test: simulated {sw}x{sh} thumbnail -> {out}")
    print("           : open it — title/takeaway must still be readable, focal point must pop.")


if __name__ == "__main__":
    main()
