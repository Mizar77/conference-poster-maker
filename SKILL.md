---
name: conference-poster-maker
description: "Creates print-ready academic conference posters and paper thumbnails/teasers/graphical-abstracts for top venues (NeurIPS, ICML, ICLR, CVPR, ACL, AAAI, KDD, etc.). Use this skill whenever the user wants to design, generate, or make a research poster (portrait print poster OR a wide pixel/physical-size poster), a paper teaser image, a 'figure 1' overview, a graphical abstract, a TOC image, or a conference thumbnail at a specific size/aspect ratio. Renders HTML/CSS designs to pixel-exact PNGs or large-format print PDFs via headless Chrome, and supports any size/ratio (16:9, 4:3, 1:1, 3:4, A0, 36x48in, 91x121cm, etc.)."
agent_created: true
---

# Conference Poster Maker

## Overview

Designs and renders two related families of deliverable for academic papers:

1. **Posters** — one giant page printed for the poster session. Two shapes:
   - **Portrait** print poster (A0 / 36×48 in) — the classic #BetterPoster.
   - **Wide / physical-size** poster — a 3-column landscape board specified
     either by a pixel cap (e.g. ≤5120×2880) or a physical size (e.g.
     `91 cm (H) × 121 cm (W)`). This is the usual ask when building from a paper PDF.
2. **Thumbnails / teasers / graphical abstracts** — small preview images (16:9,
   1:1, 3:4, …) used as the paper's "figure 1", proceedings/OpenReview preview,
   slide hero, or social card.

The chosen tool is **HTML/CSS designed by hand, rendered by headless Chrome**
(`scripts/render.py`). This beats LaTeX (tikzposter/beamerposter), PowerPoint,
and pure-PIL drawing because: full control over modern typography, gradients,
flexbox/grid; web fonts; everything is *vector* (crisp at any size); one engine
exports BOTH a high-DPI PNG (thumbnails) AND a vector print PDF at an exact
physical size (posters). Chrome is already installed and needs no extra packages.

All templates lay out in **container-query units (`cqw`, relative to width)**, so
one HTML file renders identically at any output resolution — you change the
output size with render flags or the `@page` rule, not by rewriting CSS.

## Workflow

1. **Pick the deliverable + exact size.** Ask the venue and what they need
   (poster vs teaser/thumbnail), and critically **whether the poster size is a
   pixel cap or a physical size (cm/in)** — that decision changes how you author
   and render (see the "Physical print size" gotcha). Defaults if unknown:
   - Poster from a paper PDF → wide **16:9** landscape (template below).
   - Printed portrait poster → **36×48 in** (NeurIPS) or **A0** (CVPR/ECCV).
   - Teaser/thumbnail → **16:9 @ 1200×675**. Graphical abstract → **1:1 @ 1080×1080**.
   Look up the venue's exact spec in `references/specs_and_design.md`, and remind
   the user to confirm the *current year's* official instructions (sizes change).
   **Lock the aspect ratio now** — retro-fitting content into a different ratio
   later is a rewrite, not a tweak.

2. **Copy the closest template** from `assets/templates/` into the working dir
   (never edit the originals):
   - **`poster_landscape_16x9.html`** — wide 3-column **Discovery→Method→Results**
     poster. Bakes in every layout fix this skill learned the hard way
     (non-overflowing figures, equal-height figure rows, compact header, tight
     shadows, metric callouts, comparison table, mechanism cards, math eq-box).
     **Default for a poster built FROM a paper PDF**; also the base for a
     physical-size board (just change `@page`/`body` to cm — see gotcha).
   - `poster_portrait.html` — full #BetterPoster portrait poster (A0 / 36×48 in).
   - `teaser_16x9.html` — input→method→result pipeline teaser (16:9).
   - `graphical_abstract_1x1.html` — vertical 3-step + takeaway (square).

3. **Fill in content.** Replace every `{{...}}` placeholder with the user's real
   title, authors, method, numbers, takeaway. Rules that matter (full detail in
   `references/specs_and_design.md`):
   - **One main takeaway**, plain language, made the visual focus.
   - **Few words, big.** Poster < ~800 words. Teaser = a visual sentence.
   - **"3 + 1" color**: 3 main colors + 1 accent on exactly ONE focal element.
     Swap palettes from `assets/palettes.md` by editing `:root`.
   - **Wording must match the paper** — pull labels/takeaways verbatim from the
     PDF (axis labels, key phrases), don't paraphrase.
   - Replace figure placeholders with the paper's **real** figures (crop from the
     PDF, never redraw — see `references/from_paper_pdf.md`).

4. **Render** with `scripts/render.py` (drives headless Chrome automatically):
   ```bash
   PY=python3   # use your managed/system python3 (must have Pillow + PyMuPDF)

   # Thumbnail / teaser → sharp PNG at exact pixels (2x for crisp text)
   $PY scripts/render.py teaser_16x9.html teaser.png --width 1200 --height 675 --scale 2

   # Square graphical abstract
   $PY scripts/render.py graphical_abstract_1x1.html abstract.png --width 1080 --height 1080 --scale 2

   # Wide 16:9 poster (pixel-capped) → PNG hitting the cap + a vector PDF
   $PY scripts/render.py poster_landscape_16x9.html poster.png --width 2560 --height 1440 --scale 2
   $PY scripts/render.py poster_landscape_16x9.html poster.pdf --pdf

   # Physical-size poster (e.g. 121×91 cm): set @page+body to cm in the template,
   # then PDF (size comes from @page) + a PNG preview at the body's TRUE pixels.
   $PY scripts/render.py poster.html poster.pdf --pdf                       # 121×91 cm vector
   $PY scripts/render.py poster.html preview.png --width 4573 --height 3439 --scale 1  # 121cm*96/2.54

   # Portrait print poster → vector PDF at the physical size in the @page rule
   $PY scripts/render.py poster_portrait.html poster.pdf --pdf
   ```
   Final PNG pixels = `width*scale × height*scale`. If Chrome isn't found, set
   `CHROME_PATH` (on this machine: `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome`).

5. **Verify** (always, especially thumbnails and physical sizes):
   ```bash
   $PY scripts/verify.py teaser.png --expect-ratio 16:9
   ```
   Confirms the aspect ratio and writes a `*.squint.png` 200px "feed view" — the
   title/takeaway must stay readable and the focal point must still pop. For a
   physical PDF, also check with fitz that it is **one page at the exact size**
   (`r.width/72*2.54` == spec to 0.1 cm). Then iterate using the decision rule below.

6. **Present** the rendered PNG/PDF to the user with the present_files tool.

## Iteration strategy: tweak vs. redesign (the most important rule)

Most rework in this skill came from *tweaking a structural problem*. Before
making another small CSS edit, classify the complaint:

- **Local defect → small tweak.** One element is wrong but the architecture is
  sound: a figure overflows / touches its border, two figures don't align,
  shadows look uneven, one card's text should change. Fix it in place.
- **Structural deficiency → redesign.** The *layout itself* can't satisfy the
  ask: the canvas reads empty after an aspect-ratio change, there simply aren't
  enough content blocks, the information architecture is wrong. No amount of
  spacing/font tweaking fixes this — you must change what's on the poster.

> **Decision criterion: if the same class of micro-tweak has been tried ~2×
> and the complaint persists, it is almost certainly structural. Stop tweaking,
> go back to the content architecture, and add/rebuild blocks.**

Concretely, the kind of fix that works: when a 4:3 board read "empty" after the
aspect-ratio change, enlarging spacing twice (a band-aid) didn't help — the real
fix was mining the paper for extra faithful content blocks (a core math/equation
card, labeled region/stage chips, headline metrics, a mechanism card).
When something reads empty, **prefer adding faithful content over stretching
whitespace.**

## Sizing cheat-sheet (details in references/specs_and_design.md)

| Deliverable | Default | render flags |
|---|---|---|
| Paper teaser / fig.1 | 16:9, 1200×675 | `--width 1200 --height 675 --scale 2` |
| Graphical abstract / TOC | 1:1, 1080×1080 | `--width 1080 --height 1080 --scale 2` |
| Tall TOC (Cell-style) | 3:4, 1080×1440 | `--width 1080 --height 1440 --scale 2` |
| **Landscape poster (pixel-capped)** | **16:9, ≤5120×2880** | **`--width 2560 --height 1440 --scale 2` (+`--pdf`)** |
| **Landscape poster (physical cm)** | **e.g. 121×91 cm** | **`--pdf`; PNG `--width 4573 --height 3439 --scale 1`** |
| Poster (NeurIPS) | 36×48 in PDF | `--pdf` (set `@page` in template) |
| Poster (CVPR/ECCV) | A0 portrait PDF | edit `@page` to `841mm 1189mm`, `--pdf` |
| Poster preview card | 3:4, 900×1200 | `--width 900 --height 1200 --scale 2` |
| Thumbnail hi-res master | small canvas | `--scale 8` → ≥2560px, then LANCZOS down |

To change a poster's print size, edit the `@page { size: ... }` rule (and, for a
physical size, the `html,body` width/height) at the top of the template — in/mm
for portrait, **cm** for a metric board. `cqw` units make the layout scale
identically at any output size.

## Layout & rendering gotchas (learned the hard way)

### Figures: overflow, alignment, padding, shadows
- **A figure must NOT overflow its card.** Don't use `img{ width:100%; height:auto }`
  inside a fixed-height flex card — the image grows to its natural height and
  overflows onto whatever is below. Instead wrap it: a flex column box (`.figbox`)
  holding a flex-centered `.imgwrap` whose `img` has
  `max-width:100%; max-height:100%; width:auto; height:auto`. It then scales DOWN
  to fit in BOTH dimensions and never overflows.
- **Two side-by-side figures at the SAME visual height** (e.g. a wide-flat plot
  next to a near-square one): put both in flex columns and set the column
  flex-grow ratio ≈ the ratio of the two images' aspect ratios
  `(w/h)_A : (w/h)_B`. The wider image gets the proportionally wider column, so
  both end up the same height. Always measure first:
  `sips -g pixelWidth -g pixelHeight fig*.png`.
- **Tops/bottoms still don't line up** even with the right widths: add
  `align-items:flex-start` to the row AND make the captions the **same number of
  lines** (shorten the longer one) so top image edges and bottom caption edges align.
- **A figure's CONTENT touches its own border** ("glued to the frame"): it's
  missing *inner padding*. Add `padding:~0.45cqw` to the `img`/`.fig`. Don't
  confuse this with a margin-to-header problem (that one needs `margin-top`).
- **Wide-flat figure in a tall slot** leaves big top/bottom gaps — lay wide
  figures out in a horizontal row, or fill the slack with faithful structured
  text (mechanism note / takeaway bar). **Never stretch the image.**
- **Uneven gray shade across a multi-column grid**: a soft `box-shadow` blur
  bleeds sideways into narrow gutters where two cards' shadows stack and read
  darker (a bg radial-gradient tints it further). Use a **tight** shadow (small
  blur radius, e.g. `0 0.18cqw 0.45cqw`) so it doesn't overflow into gutters.

### Physical print size (cm/in) & the "too-empty canvas" trap
Real posters are specified in **physical units** (e.g. `91 cm (H) × 121 cm (W)`),
not pixels. Three hard-won rules:
- **Author the canvas in `cm`, not `px`.** Set both `@page { size: 121cm 91cm }`
  AND `html,body { width:121cm; height:91cm }`. Using cm (not a px approximation)
  avoids rounding errors that spill the PDF onto a 2nd blank page. The print
  deliverable is the **PDF** — its physical size comes purely from CSS `@page`
  (render.py's `--paper` flag is ignored), so just `--pdf` and verify with fitz
  (`r.width/72*2.54` == spec to 0.1 cm, `page_count == 1`).
- **PNG preview viewport MUST match the body's true pixel size.** When body is in
  cm, its pixel width at 96 dpi is `cm * 96 / 2.54` (121 cm → 4573 px, 91 cm →
  3439 px). Render the old `--width 1600` and Chrome captures only the top-left
  1600 px — **the right side is silently cropped**. Always render
  `--width 4573 --height 3439 --scale 1` for a cm-sized body.
- **Changing the aspect ratio (e.g. 16:9 → 4:3) makes the layout look empty.**
  Because every size is in `cqw` (relative to *width*), a taller canvas adds
  vertical space but the cqw text/gaps keep the same physical size — content
  clusters at the top with a dead band below. Per the decision rule above, this
  is **structural**: enlarging spacing one notch is a band-aid. The real fix is
  to **add faithful content blocks** mined from the source PDF (core math in a
  serif-italic eq box, key definitions/lemmas, 2-3 headline metric numbers, a
  "why it works" mechanism card, region chips with an arrow), then widen the
  figures' grid columns so they fill their slots.

### Cropping a figure straight from the paper PDF (do it right the first time)
Eyeballed crop boxes cut off tops (subplot titles / peak markers) and leave big
empty bottom margins → distorted aspect ratio. Define the clip box from the
page's **text-block coordinates**, not by guessing:

```python
import fitz
doc = fitz.open(PDF); page = doc[PAGE_NO]
# 1) find the caption block to locate the figure's page + bottom edge
for b in page.get_text("blocks"):
    if "Figure 3" in b[4]: cap_top = b[1]   # caption y0 = figure's bottom
# 2) list every text block above the caption, sorted by y, to read the figure's
#    real extent: subplot titles (top), axis ticks, axis name, legend.
for b in sorted(page.get_text("blocks"), key=lambda b: b[1]):
    if b[1] < cap_top: print(b[1], b[3], b[4][:40])
# 3) clip = (left_x, top_of_titles, right_x, just_below_legend); render hi-DPI
clip = fitz.Rect(75, 325, 521, 459)
pix = page.get_pixmap(matrix=fitz.Matrix(6, 6), clip=clip, alpha=False)  # ~432dpi
```
Keep the output filename identical to the old one so the HTML needs no edit.

### Resolution: why a thumbnail blurs when enlarged (and the fix)
The cause is almost never the *source* figure — it's that the **delivered PNG has
too few pixels**. A thumbnail designed on a 320×256 canvas exports at 320×256;
even "@4x" is only 1280×1024, so any full-screen zoom upscales and blurs.

Because the templates use `cqw`, the layout is resolution-independent — **don't
touch the HTML**, just render at a higher `--scale`:
```bash
# 320×256 design canvas → 2560×2048 crisp master
$PY scripts/render.py thumbnail.html thumb@8x.png --width 320 --height 256 --scale 8
```
Then downscale the master to the smaller deliverables with Pillow **LANCZOS**
(sharper than rendering small directly):
```python
from PIL import Image
m = Image.open("thumb@8x.png")
for w,h,name in [(1280,1024,"thumb@4x.png"),(320,256,"thumb.png")]:
    m.resize((w,h), Image.LANCZOS).save(name)
```
Rule: always deliver a high-`--scale` master (≥2560px on the long edge) for any
small-canvas asset, plus LANCZOS downscales for the exact required sizes.

## Do-it-in-one-pass checklist (front-load to avoid the rework)

The first run needed ~8 revision rounds (figure overflow, logo specs, wording
mismatches, equal-height, frame padding, shadow bleed, a mis-cropped figure,
blurry thumbnail) plus several more for the physical-size switch. Front-loading
these avoids almost all of it:

0. **Start from the template, don't hand-code.** Copy
   `assets/templates/poster_landscape_16x9.html` — it already encodes every
   figure/shadow fix below. You only fill content + swap brand colors.
1. **Sizes & ratio up front.** Is the poster spec a **pixel cap** or a **physical
   size (cm/in)**? If physical, author body in `cm` and render the PNG preview at
   the true pixel size (`cm*96/2.54`). **Lock the aspect ratio before designing**
   — a different ratio later forces a content rewrite. Confirm the thumbnail
   needs a hi-res master (`--scale 8` → ≥2560px, never just 320px).
2. **Measure every figure first.** `sips -g pixelWidth -g pixelHeight fig*.png`
   → note each `w/h`. Plan column widths so side-by-side figures end equal-height
   (column ratio ≈ ratio of their `w/h`); crop from the PDF via text-block
   coordinates so nothing is clipped.
3. **Plan enough content blocks for the canvas.** Especially for a tall/physical
   board, list the blocks per column up front (claim + figure + math/metric/
   mechanism) so it won't read empty. Adding content is the fix, not whitespace.
4. **Figures never overflow:** `.imgwrap` + `max-w/max-h:100%` (never
   `width:100%;height:auto` in a fixed-height card) + inner padding off the border.
5. **Wording matches the paper** (verbatim labels/takeaways) — saves a correction pass.
6. **Confirm logos & header up front:** which institutions, single vs multiple,
   wordmark vs badge-only, white-bg→transparent. Header stays one line
   (`white-space:nowrap` title + inline affils); TL;DR goes in a full-width strip
   below, not a tall header sidebar.
7. **Uniform card shadows:** tight blur radius so shadows don't bleed into gutters.
8. **Verify + squint + (for physical PDFs) fitz size/page check**, then present.

## Resources

- `scripts/render.py` — HTML → PNG (pixel-exact, high-DPI) or PDF (physical
  size) via headless Chrome. Auto-detects the browser; override with `CHROME_PATH`.
- `scripts/verify.py` — checks pixel size / aspect ratio and generates a
  small-size "squint test" preview. Needs Pillow.
- `references/specs_and_design.md` — venue poster sizes, thumbnail/teaser size
  table, layout patterns (#BetterPoster, multi-column, teaser), typography pt
  scale, "3+1" color rule, common mistakes. Load when picking sizes or styling.
- `references/from_paper_pdf.md` — **end-to-end recipe when given a paper PDF**:
  extract text/figures with PyMuPDF (crop real figures, never redraw), fetch the
  institution logo, design a light brand-colored layout, render to exact pixel
  caps / small thumbnail sizes, verify. Load whenever the source is a PDF.
- `assets/templates/` — four editable HTML templates:
  **`poster_landscape_16x9.html`** (wide 3-column poster — default for a
  paper-PDF poster), `poster_portrait.html` (portrait print poster),
  `teaser_16x9.html`, `graphical_abstract_1x1.html`.
- `assets/palettes.md` — 5 ready "3 main + 1 accent" color palettes; paste into
  a template's `:root`.

## Notes

- Prefer **vector content** (CSS shapes, inline SVG) over raster so it stays
  crisp; if embedding raster figures, use ≥300 DPI source images.
- Use a managed/system `python3` for the scripts. Pillow (for `verify.py`) and
  PyMuPDF (`fitz`, for PDF extraction) install into the managed venv if missing:
  `<venv>/bin/pip install Pillow pymupdf`.
- Emoji glyphs render fine in Chrome and are handy quick icons in teasers; for a
  more formal look, replace them with inline SVG icons.
