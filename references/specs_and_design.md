# Conference Specs & Design Reference

Detailed specs and design rules for top-venue posters, thumbnails, and teasers.
Load this when you need exact sizes or design decisions. SKILL.md has the
quick workflow; this file is the lookup table.

---

## 1. Poster physical sizes (large-format print)

Posters are ONE giant page, read from a distance. Always confirm the **current
year's** instructions page, but these are the established norms:

| Venue / context | Orientation | Recommended size | Notes |
|---|---|---|---|
| **NeurIPS** main conf. | Portrait | **36 W × 48 H in** (90 × 122 cm) | Board is 8 ft W × 4 ft H (landscape); poster must fit. |
| **NeurIPS** workshop | Portrait | **24 W × 36 H in** | Lightweight paper, taped to wall. |
| **ICML** | Portrait | commonly **36 × 48 in** or A0 | Check year's page; A0 also accepted. |
| **ICLR** | Portrait | commonly **36 × 48 in** or A0 portrait | Check year's page. |
| **CVPR / ICCV / ECCV** | Portrait | A0 portrait (~33.1 × 46.8 in) | Confirm per-year; A0 is the safe default. |
| **ACL / EMNLP / NAACL** | Portrait | A0 portrait or 36 × 48 in | Confirm per-year. |
| **AAAI / IJCAI / KDD / SIGIR / WWW** | Portrait | A0 portrait | Confirm per-year. |
| **Landscape board** (some symposia/labs) | Landscape | e.g. **121 W × 91 cm H** (~4:3) | Given in cm; author canvas in `cm`, not px (see SKILL gotcha). |

ISO A-series (for reference, portrait W × H):
- **A0** = 841 × 1189 mm = **33.1 × 46.8 in**
- **A1** = 594 × 841 mm = 23.4 × 33.1 in

**Printing rule:** export PDF at the *physical* size (inches/cm). Vector text +
300 DPI for any raster figures. Headless-Chrome PDF preserves vector text and
gradients perfectly — far better than rasterizing a huge PNG.

---

## 2. Virtual poster + paper thumbnail (on-site/online)

Most venues (NeurIPS, ICML, ICLR via the virtual site) ask for, in ADDITION to
the printed poster:
- a **virtual poster** (often the same PDF/PNG of the full poster), and
- a **paper thumbnail** — a small preview image shown in the proceedings /
  schedule list. There is no single fixed pixel spec across venues, so design
  to common, safe ratios and high resolution (it gets downscaled).

### Recommended thumbnail / teaser canvas sizes (pixels)

| Use | Ratio | Render @ (CSS px) | Final @2x | When |
|---|---|---|---|---|
| **Paper teaser / "figure 1"** (top of paper) | **16:9** | 1200 × 675 | 2400 × 1350 | Default teaser; slides, social, OpenReview preview. |
| Wide teaser | 2:1 | 1200 × 600 | 2400 × 1200 | Banner-style. |
| **Graphical abstract / TOC** | **1:1** | 1080 × 1080 | 2160 × 2160 | Square; journals, social cards. |
| Graphical abstract (tall) | **3:4** | 1080 × 1440 | 2160 × 2880 | Cell/Elsevier-style TOC. |
| Slide / talk thumbnail | 16:9 | 1280 × 720 | 2560 × 1440 | Talk preview. |
| Vertical poster preview | 3:4 (mini A0) | 900 × 1200 | 1800 × 2400 | Shrunk poster as a card. |

**Always run the squint test** (`verify.py`): if the title/takeaway is
unreadable or the focal point disappears at 200 px wide, the design is too busy.

---

## 3. Poster layout patterns

### A. Classic multi-column (information-dense, STEM default)
3–5 columns. Reading flow top-left → down → next column. Sections:
Title banner → Intro/Motivation → Method → Results → Conclusion → References.
Good when reviewers expect methodological detail.

### B. #BetterPoster (modern, recommended for high impact)
- **One huge central takeaway sentence** (the main finding in plain language).
- Method on the left sidebar, key figure / results on the right.
- Minimal text, big QR code linking to the paper.
- Designed for 3-second scanning from across the room.

```
┌─────────────────────────────────────────────┐
│  TITLE · Authors · Affiliations · logos       │
├───────────┬───────────────────┬───────────────┤
│  Methods  │                   │   Results     │
│  (sidebar)│   MAIN FINDING    │   key figure  │
│           │  (large central   │               │
│   QR →    │     sentence)     │   QR → paper  │
└───────────┴───────────────────┴───────────────┘
```

### C. Teaser / graphical abstract (single panel)
A *visual sentence*: left = input/problem, middle = method (arrow flow),
right = result/output. One metaphor only. ≤ a few labels. This is what goes at
the top of the paper and as the thumbnail.

---

## 4. Typography (large-format poster)

From UCLA / Springfield / IEEE poster guidelines:

| Element | Size (pt) | Note |
|---|---|---|
| Title | 72–120 | Readable from 15+ ft. |
| Authors | 48–60 | |
| Section headers | 36–48 | Stand out from body. |
| Body | 24–32 | Readable from 4–6 ft. Keep total poster < ~800 words. |
| Captions | 18–24 | |
| References | 16–20 | Smallest acceptable. |

- **One font family**, or pair ONE sans-serif (headers) with ONE serif (body).
  Safe sans: Inter, Helvetica/Arial, Open Sans. Safe serif: Georgia, Times.
- For thumbnails the absolute pt doesn't matter — what matters is it survives
  the squint test, so prefer big, bold, few words.

---

## 5. Color (the "3+1" rule)

- **3 main colors + 1 accent.** Never more than ~5 total.
- Main colors: low-saturation academic blue / slate / teal / green.
- Accent: one punchy orange-red / violet for the single most important number
  or the takeaway. High *luminance* contrast (not just hue) — the eye parses
  brightness faster than color, so the focal point pops instantly.
- Background: white or very light neutral. Avoid photos/busy patterns behind text.
- Accessibility: don't rely on red-vs-green alone (colorblind-safe).
- Field-tuned palette (from ChinaVis teaser study):
  - Applied / results-heavy work → warmer high-contrast (red/blue) + scene layout.
  - Theoretical / systems work → cool blue-green + structured flow/algorithm diagram.

Ready-to-use palettes are in `assets/palettes.md`.

---

## 6. Common mistakes (auto-avoid)

1. **Too much text** — a poster is a visual summary, not the paper. < 800 words.
2. **Low-res figures** — 300 DPI min for raster; prefer vector (SVG/CSS) so it
   scales. (HTML/CSS gradients & shapes are vector — a big advantage.)
3. **Inconsistent style** — lock fonts/colors/line-weights before designing.
4. **No reading flow** — number sections or use arrows.
5. **Thumbnail fails small** — always squint-test.
6. **Wrong aspect ratio decided late** — pick the canvas size FIRST; retro-fitting
   content into a new ratio is a rewrite, not a tweak.
7. **Empty canvas "fixed" by enlarging gaps** — if a poster reads empty (often
   after a taller aspect ratio), bigger spacing/fonts is a band-aid. Add more
   faithful content blocks (math, definitions, metrics, mechanism cards). When
   the same micro-tweak has been tried ~2× and the complaint persists, it's
   **structural** — redesign the content architecture instead of tweaking CSS.
