#!/usr/bin/env python3
"""
render.py — Render an HTML file to a pixel-exact PNG or a print-ready PDF
using headless Chrome. This is the rendering engine for conference posters
and paper thumbnails/teasers.

Why Chrome headless: posters/thumbnails are essentially a single, precisely
sized "page". HTML/CSS gives full control over typography, gradients, flexbox/
grid layout and web fonts; Chrome reproduces it exactly and exports both a
high-DPI raster (PNG) and a vector-quality print (PDF for large-format
printing).

Examples
--------
# Thumbnail / teaser → PNG at exact pixel size (1200x675, 16:9), 2x sharp
python render.py poster.html out.png --width 1200 --height 675 --scale 2

# Square graphical-abstract thumbnail (1080x1080)
python render.py thumb.html thumb.png --width 1080 --height 1080

# Large-format poster → print-ready PDF (physical size in inches @ 300 DPI)
python render.py poster.html poster.pdf --pdf --paper-width 36 --paper-height 48

# A0 portrait poster PDF
python render.py poster.html poster.pdf --pdf --paper-width 33.1 --paper-height 46.8

Notes
-----
* For PNG: --width/--height are CSS pixels of the viewport. Final image pixels
  = width*scale x height*scale. Use --scale 2 (or 3) for crisp text/figures.
* For PDF: use --paper-width/--paper-height in INCHES. Make the HTML body the
  same physical size (see templates) so 1 print page == the whole poster.
* The HTML body should be exactly the target size with margin:0 so there is
  no extra whitespace. The provided templates already do this.
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile


def find_chrome():
    """Locate a Chrome/Chromium binary across macOS/Linux/Windows."""
    candidates = [
        os.environ.get("CHROME_PATH"),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        shutil.which("google-chrome"),
        shutil.which("google-chrome-stable"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
        shutil.which("chrome"),
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ]
    for c in candidates:
        if c and os.path.exists(c):
            return c
    # last resort: rely on PATH name
    return "google-chrome"


def to_file_url(path):
    return "file://" + os.path.abspath(path)


def render_png(chrome, html, out, width, height, scale, bg):
    args = [
        chrome,
        "--headless=new",
        "--no-sandbox",
        "--disable-gpu",
        "--hide-scrollbars",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-extensions",
        f"--force-device-scale-factor={scale}",
        f"--window-size={width},{height}",
        f"--screenshot={os.path.abspath(out)}",
    ]
    if bg == "transparent":
        args.append("--default-background-color=00000000")
    args.append(to_file_url(html))
    subprocess.run(args, check=False, capture_output=True)


def render_pdf(chrome, html, out, paper_w, paper_h):
    args = [
        chrome,
        "--headless=new",
        "--no-sandbox",
        "--disable-gpu",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-extensions",
        "--no-pdf-header-footer",
        f"--print-to-pdf={os.path.abspath(out)}",
        to_file_url(html),
    ]
    # Chrome reads @page size from CSS; ensure the template sets it. We still
    # pass the URL. Physical size is controlled by the HTML's @page rule.
    subprocess.run(args, check=False, capture_output=True)


def main():
    ap = argparse.ArgumentParser(description="Render HTML to PNG/PDF via headless Chrome")
    ap.add_argument("html", help="input HTML file")
    ap.add_argument("out", help="output file (.png or .pdf)")
    ap.add_argument("--pdf", action="store_true", help="render as PDF (print-ready)")
    ap.add_argument("--width", type=int, default=1200, help="PNG viewport width in CSS px")
    ap.add_argument("--height", type=int, default=675, help="PNG viewport height in CSS px")
    ap.add_argument("--scale", type=int, default=2, help="device scale factor for PNG (2 or 3)")
    ap.add_argument("--paper-width", type=float, default=36.0, help="PDF page width in inches")
    ap.add_argument("--paper-height", type=float, default=48.0, help="PDF page height in inches")
    ap.add_argument("--bg", choices=["white", "transparent"], default="white",
                    help="PNG background (transparent only works if body bg is transparent)")
    args = ap.parse_args()

    if not os.path.exists(args.html):
        sys.exit(f"ERROR: HTML not found: {args.html}")

    chrome = find_chrome()

    if args.pdf or args.out.lower().endswith(".pdf"):
        render_pdf(chrome, args.html, args.out, args.paper_width, args.paper_height)
        kind = "PDF"
    else:
        render_png(chrome, args.html, args.out, args.width, args.height, args.scale, args.bg)
        kind = "PNG"

    if os.path.exists(args.out) and os.path.getsize(args.out) > 0:
        size = os.path.getsize(args.out)
        print(f"OK: wrote {kind} -> {args.out} ({size} bytes)")
        if kind == "PNG":
            print(f"    final pixels: {args.width*args.scale} x {args.height*args.scale}")
    else:
        sys.exit("ERROR: render produced no output. Check Chrome path (set CHROME_PATH) and HTML.")


if __name__ == "__main__":
    main()
