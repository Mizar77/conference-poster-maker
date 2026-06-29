# conference-poster-maker

An **AI agent skill** that turns a research paper into a **print-ready conference
poster** and a set of **paper thumbnails / teasers / graphical abstracts** for
top venues (NeurIPS, ICML, ICLR, CVPR, ACL, AAAI, KDD, …).

It is **not** a one-shot image generator. It is a structured workflow that an
LLM agent follows: pick the deliverable + exact size → start from a battle-tested
HTML/CSS template → fill in the paper's real content (cropping **real figures**
straight from the PDF, never redrawing them) → render to a pixel-exact PNG or a
vector print PDF via **headless Chrome** → verify size/readability → iterate.

The design philosophy and all the layout fixes it has learned the hard way live
in [`SKILL.md`](./SKILL.md) — that file is the agent's actual instruction set.

---

## Why HTML/CSS + headless Chrome (not LaTeX / PPT / PIL)

- Full control over modern typography, gradients, flexbox/grid, and web fonts.
- Everything is **vector** → crisp at any size; one engine exports **both** a
  high-DPI PNG (thumbnails) **and** a vector print PDF at an exact physical size
  (posters, e.g. `91 cm × 121 cm` or `36 × 48 in`).
- Chrome is already on most machines and needs no extra rendering packages.
- Templates lay out in **container-query units (`cqw`)**, so one HTML file
  renders identically at any output resolution — you change the size with render
  flags or the CSS `@page` rule, not by rewriting CSS.

---

## Repository structure

```
conference-poster-maker/
├── SKILL.md                       # The agent's instruction set (read this first)
├── README.md                      # You are here
├── scripts/
│   ├── render.py                  # HTML → PNG (pixel-exact) or PDF (physical size) via headless Chrome
│   └── verify.py                  # Checks pixel size / aspect ratio + a "squint test" feed preview
├── assets/
│   ├── palettes.md                # 5 ready "3 main + 1 accent" color palettes
│   └── templates/
│       ├── poster_landscape_16x9.html   # Wide 3-column Discovery→Method→Results poster (default for a paper PDF)
│       ├── poster_portrait.html         # #BetterPoster portrait print poster (A0 / 36×48 in)
│       ├── teaser_16x9.html             # input→method→result pipeline teaser
│       └── graphical_abstract_1x1.html  # vertical 3-step + takeaway (square)
└── references/
    ├── specs_and_design.md        # Venue sizes, layout patterns, typography, "3+1" color rule
    └── from_paper_pdf.md          # End-to-end recipe for building a poster FROM a paper PDF
```

---

## Requirements

- **Python 3** (3.9+).
- **Google Chrome / Chromium / Microsoft Edge** (any Chromium-based browser).
  `render.py` auto-detects it across macOS/Linux/Windows; override with the
  `CHROME_PATH` environment variable if needed.
- Python packages:
  - **Pillow** — required by `verify.py` (and for LANCZOS downscaling).
  - **PyMuPDF** (`fitz`) — required only when extracting figures/text from a paper PDF.

```bash
pip install Pillow pymupdf
```

---

## Quick start (use the scripts directly, no agent needed)

You can drive the two scripts by hand — the agent is just an orchestrator on top
of them.

```bash
# 1) Copy a template into your working dir (never edit the originals)
cp assets/templates/teaser_16x9.html mywork/teaser.html

# 2) Edit mywork/teaser.html — replace every {{...}} placeholder with your
#    real title / authors / method / numbers / takeaway, and point <img> tags
#    at your real figures.

# 3) Render a crisp PNG (final pixels = width*scale × height*scale)
python scripts/render.py mywork/teaser.html mywork/teaser.png --width 1200 --height 675 --scale 2

# 4) Verify ratio + generate a "squint" feed preview
python scripts/verify.py mywork/teaser.png --expect-ratio 16:9
```

Rendering a wide poster (PNG preview + vector print PDF):

```bash
python scripts/render.py mywork/poster.html mywork/poster.png --width 2560 --height 1440 --scale 2
python scripts/render.py mywork/poster.html mywork/poster.pdf --pdf
```

For a **physical-size** poster (e.g. 121 cm × 91 cm), set both
`@page { size: 121cm 91cm }` **and** `html,body { width:121cm; height:91cm }` in
the template, then:

```bash
python scripts/render.py mywork/poster.html mywork/poster.pdf --pdf          # size comes from CSS @page
python scripts/render.py mywork/poster.html mywork/preview.png --width 4573 --height 3439 --scale 1   # cm*96/2.54
```

> **Note on PDF size:** the physical page size of a PDF is read from the HTML's
> CSS `@page` rule, **not** from `render.py`'s `--paper-width/--paper-height`
> flags. Author the size in the template's `@page` (and `html,body`) and just
> pass `--pdf`.

---

## `render.py` CLI reference

```
python scripts/render.py <input.html> <output.(png|pdf)> [flags]

  --pdf                 render as a print-ready PDF (auto if output ends in .pdf)
  --width   <int>       PNG viewport width in CSS px   (default 1200)
  --height  <int>       PNG viewport height in CSS px  (default 675)
  --scale   <int>       device scale factor for PNG, 2 or 3 (default 2)
  --bg      white|transparent   PNG background (transparent needs a transparent body)
```

`verify.py`:

```
python scripts/verify.py <image.png> [--expect-ratio 16:9] [--squint-width 200]
```

---

## How to run it as an agent skill

This skill follows the **Agent Skills** convention: a folder containing a
`SKILL.md` whose YAML front-matter has a `name` and a `description`, plus bundled
`scripts/`, `assets/`, and `references/`. The agent reads `SKILL.md`, then uses
the scripts and templates to do the work.

### A) WorkBuddy / CodeBuddy (what it was built for)

Drop the folder into your skills directory and it's auto-discovered:

```bash
# user-level (all projects)
cp -r conference-poster-maker ~/.workbuddy/skills/

# or project-level (shared with a repo)
cp -r conference-poster-maker <your-project>/.workbuddy/skills/
```

Then just ask in chat, e.g. *"用 conference-poster-maker 把这篇论文 PDF 做成
ICML 横版海报"*, and the agent loads the skill and runs the workflow.

### B) Adapting it to **Claude Code**

Claude Code uses the **same Agent-Skill format** (a `SKILL.md` with `name` +
`description` front-matter, plus bundled files), so the skill is portable. To
install it:

1. **Place the folder in a skills directory Claude Code scans:**
   ```bash
   # personal skills (all projects)
   mkdir -p ~/.claude/skills
   cp -r conference-poster-maker ~/.claude/skills/

   # or project skills (committed with a repo, shared with your team)
   mkdir -p <your-project>/.claude/skills
   cp -r conference-poster-maker <your-project>/.claude/skills/
   ```
   (Alternatively, package it as a plugin and install via the plugin
   marketplace — but a plain folder in `.claude/skills/` is enough.)

2. **The front-matter already matches.** Claude Code only requires `name` and
   `description` in the YAML front-matter — both are present. The extra
   `agent_created: true` key is harmless and can stay or be removed.

3. **Check the Python interpreter.** The commands in `SKILL.md` use a generic
   `python3`. Make sure the `python3` on your `PATH` has Pillow + PyMuPDF
   installed (`pip install Pillow pymupdf`). There are **no** hard-coded user
   paths in the skill — `render.py` finds Chrome automatically and the scripts
   are referenced relative to the skill folder.

4. **Make sure Chrome is reachable.** If Claude Code runs in a sandbox without a
   browser on the default paths, install Chrome/Chromium and either put it on
   `PATH` or export `CHROME_PATH=/path/to/chrome` before rendering.

5. **Tool permissions.** The workflow needs the agent to run shell commands
   (to call `render.py`/`verify.py`) and read/write files. Allow Claude Code's
   Bash/Read/Write tools for the working directory.

Once installed, the trigger is the same — describe the task in natural language
(*"make a 16:9 teaser / a 1:1 graphical abstract / an A0 poster from this
paper"*) and Claude Code will pick up the skill from its `description`.

### Portability notes (any agent runtime)

The skill makes **no** assumptions about a specific host beyond:

- a `python3` with **Pillow** (+ **PyMuPDF** for PDF figure extraction), and
- a **Chromium-based browser** (auto-detected; `CHROME_PATH` to override).

Everything else — templates, scripts, references — is self-contained and uses
relative paths, so it works in WorkBuddy, Claude Code, or even standalone from
the command line.

---

## License

No license file is included yet. If you want others to reuse it freely, add a
permissive license such as **MIT** at the repo root (`LICENSE`).
