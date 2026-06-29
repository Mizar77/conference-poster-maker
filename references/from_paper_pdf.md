# Recipe: building a poster / thumbnail FROM a paper PDF

This is the end-to-end workflow when the user hands you a paper PDF and wants a
faithful poster + thumbnail (validated on ICML-style ML papers). Golden rule:
**reuse the paper's real figures — never redraw them — and never invent numbers.**

## 1. Read the paper

```bash
PY=python3   # your managed/system python3 (needs PyMuPDF: pip install pymupdf)
$PY - <<'EOF'
import fitz
doc = fitz.open("/path/paper.pdf")
print("pages:", doc.page_count)
for i in range(min(9, doc.page_count)):
    print(f"\n=== PAGE {i+1} ===\n", doc[i].get_text())
EOF
```
Pull out: title, full author list + affiliations, the TL;DR / contribution, the
headline numbers, baseline comparisons, and which figures matter (usually Fig.1
= the "discovery", a method/pipeline figure, and 1–2 results plots).
(`pip install pymupdf` into the managed venv if `fitz` is missing.)

## 2. Crop the real figures (high-DPI, no redraw)

Find each figure's caption box, then crop the region ABOVE it (figures sit above
their caption in two-column ML papers):

```bash
$PY - <<'EOF'
import fitz
doc = fitz.open("/path/paper.pdf")
for i in range(doc.page_count):
    for b in doc[i].get_text("blocks"):
        t = b[4].strip().replace("\n", " ")
        if t.startswith("Figure"):
            print(f"p{i+1} caption bbox x0={b[0]:.0f} y0={b[1]:.0f} x1={b[2]:.0f} y1={b[3]:.0f} :: {t[:60]}")
EOF
```
For a precise box, don't eyeball it — read the figure's real extent from the
**text-block coordinates** above the caption (subplot titles = top edge, axis
labels / legend = bottom/sides), then crop with a **6× matrix (~432 dpi)** for a
crisp result. `clip` is `(x0,y0,x1,y1)` in PDF points; the figure spans from the
titles' top down to the caption's `y0`:

```bash
$PY - <<'EOF'
import fitz
doc = fitz.open("/path/paper.pdf"); page = doc[PAGE_IDX]
cap_top = next(b[1] for b in page.get_text("blocks") if b[4].strip().startswith("Figure 3"))
for b in sorted(page.get_text("blocks"), key=lambda b: b[1]):   # blocks above caption
    if b[1] < cap_top: print(f"y0={b[1]:.0f} y1={b[3]:.0f} :: {b[4][:40]}")
EOF
$PY - <<'EOF'
import fitz
doc = fitz.open("/path/paper.pdf"); mat = fitz.Matrix(6, 6)   # ~432 dpi, crisp
jobs = [("fig1.png", 1, (52, 60, 548, 238))]   # (out, page_idx, clip from text-blocks)
for name, pg, rect in jobs:
    pix = doc[pg].get_pixmap(matrix=mat, clip=fitz.Rect(*rect), alpha=False)
    pix.save("img/"+name); print(name, pix.width, pix.height, "ratio=%.3f"%(pix.width/pix.height))
EOF
```
**Always open each crop with the Read tool to verify the box** — adjust y0/y1 so
no caption text or neighbouring panel/model-name title is clipped (and no big
empty margin at the bottom that distorts the aspect ratio), then re-crop.
A page is 612×792 pt; two-column body text spans ~x=52→548.

## 3. Get the institution logo

University sites usually block hot-linking and logo aggregators 404. The
reliable path: WebFetch the university's "about/brand/logo" page, read the
`<img>` `src` of the official wordmark, and curl that exact URL with a browser
User-Agent. Prefer the horizontal wordmark (e.g. ~340×60) for a one-line header.

Make a white background transparent and upscale for a crisp header:
```bash
$PY - <<'EOF'
from PIL import Image
im = Image.open("logo.jpg").convert("RGBA")
w,h = im.size; im = im.resize((w*4, h*4), Image.LANCZOS)
px = im.load()
for y in range(im.height):
    for x in range(im.width):
        r,g,b,a = px[x,y]
        if r>238 and g>238 and b>238: px[x,y]=(r,g,b,0)
im.save("img/logo.png")
EOF
```

## 4. Design the layout

- Put figures + HTML in one working dir; reference images with **relative**
  paths (`img/fig1.png`) so Chrome resolves them.
- Header = institution logo (left) + venue badge + title + author line with
  `<sup>` affiliation markers, exactly as in the paper.
- Use the institution's brand colors as the "3 + 1" palette (one main color +
  one accent, e.g. a deep brand hue as `--primary` and a warm gold/amber as the
  single accent). Keep the background
  **light** (white + soft tints) unless the user asks otherwise — dark posters
  read poorly in a hall and aren't the ML-conf norm.
- "图文并茂": every column = a short verbal claim + the real figure that proves
  it. Add big metric callouts (e.g. `63.06%`, `−11.1% tokens`) and a tiny
  baseline table with the "Ours" row highlighted in the accent color.
- One-sentence takeaway bar across the footer.

### Landscape (16:9 or physical-size) poster layout — USE THE BUNDLED TEMPLATE
A wide poster is common when an upload spec caps pixels (e.g. ≤5120×2880) or
gives a physical size (e.g. `91 cm (H) × 121 cm (W)`). **Do NOT hand-author it
from scratch** — copy `assets/templates/poster_landscape_16x9.html` and fill its
`{{...}}` placeholders. That template already bakes in every layout fix this
skill learned the hard way: the 3-column Discovery→Method→Results grid, a compact
one-line header + full-width TL;DR strip, `.imgwrap` figures that never overflow,
the equal-height two-figure row (`.ttsrow`), a serif-italic math eq-box, metric
callouts, a highlighted comparison table, mechanism cards, and tight shadows.
`@page` is `1600px 900px` and all units are `cqw`, so it renders identically at
any resolution.

- **For a physical size**, change `@page { size: ... }` AND `html,body` width/
  height to **cm** (e.g. `121cm 91cm`) — see the SKILL "Physical print size"
  gotcha. Don't use px approximations (they cause a blank 2nd PDF page), and
  render the PNG preview at the body's true pixels (`cm*96/2.54`), not the old px.
- **Plan enough content for the canvas.** A taller ratio (4:3 vs 16:9) needs more
  *content blocks*, not bigger gaps — mine the PDF for core math/definitions,
  headline metrics, and a mechanism card so each column fills top-to-bottom.

## 5. Render to the required sizes

```bash
SK="$(dirname "$0")/.."   # path to this skill dir (adjust to where you installed it)
# Poster PNG hitting an exact pixel cap (e.g. 5120×2880): pick width*scale=cap
$PY $SK/scripts/render.py poster.html out/poster.png --width 2560 --height 1440 --scale 2
$PY $SK/scripts/render.py poster.html out/poster.pdf --pdf            # vector
# Physical-size poster (e.g. 121×91 cm, @page+body in cm): PDF size = @page;
# PNG preview viewport MUST be the body's true pixels (cm*96/2.54), else cropped.
$PY $SK/scripts/render.py poster.html out/poster.pdf --pdf
$PY $SK/scripts/render.py poster.html out/preview.png --width 4573 --height 3439 --scale 1
# Thumbnail: ALWAYS render a hi-res MASTER (long edge ≥2560px), never a tiny
# native render — a 320×256 export blurs the moment it's zoomed. Render the small
# design canvas at a high --scale, then LANCZOS-downscale to the exact sizes.
$PY $SK/scripts/render.py thumbnail.html out/thumb@8x.png --width 320 --height 256 --scale 8  # 2560×2048 master
$PY - <<'EOF'
from PIL import Image
m = Image.open("out/thumb@8x.png")
for w,h,name in [(1280,1024,"out/thumb@4x.png"),(320,256,"out/thumb.png")]:
    m.resize((w,h), Image.LANCZOS).save(name)   # LANCZOS = sharper than rendering small
EOF
```
For a physical PDF, verify it is **one page at the exact size** with fitz:
`r=fitz.open("out/poster.pdf")[0].rect; print(r.width/72*2.54, r.height/72*2.54)`
should equal the spec to 0.1 cm.
For a tiny thumbnail, let the paper's most self-explanatory figure (usually
Fig.1) be the hero via `object-fit:contain`, plus a short title, the logo/venue,
and one metric — don't cram the abstract in.

## 6. Verify

```bash
$PY $SK/scripts/verify.py out/poster.png --expect-ratio 16:9
$PY $SK/scripts/verify.py out/thumb.png  --expect-ratio 5:4   # 320:256 = 5:4
```
Open the thumbnail with the Read tool and confirm two things: (a) at the native
upload size the title, venue, headline number and the figure's shape all read;
(b) the **hi-res master** stays crisp when enlarged (this is what the user will
zoom into). The master, not the 320px file, is the primary deliverable.
