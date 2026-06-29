# conference-poster-maker

An **AI agent skill** that turns a research paper into a **print-ready conference
poster** (and matching **thumbnails / teasers / graphical abstracts**) for top
venues — NeurIPS, ICML, ICLR, CVPR, ACL, AAAI, KDD, …

> English · [中文说明](./README-zh.md)

It is **not** a one-shot image generator. It is a workflow your AI agent follows:
read the paper → crop the **real** figures from the PDF (never redrawn) → lay them
out in a battle-tested HTML/CSS template → render a pixel-exact PNG and a vector
print PDF → verify → iterate.

---

## How to use it (the whole point)

Install once, then just **talk to your agent in plain language** — you don't run
any Python yourself, the agent does.

### 1. Install — drop the folder into your agent's skills directory

| Agent | Where to put it |
|---|---|
| **WorkBuddy / CodeBuddy** | `~/.workbuddy/skills/conference-poster-maker` |
| **Claude Code** | `~/.claude/skills/conference-poster-maker` |
| **Codex / other agents** | any folder in your project, then point the agent at it (see below) |

```bash
git clone https://github.com/Mizar77/conference-poster-maker.git

# WorkBuddy / CodeBuddy
cp -r conference-poster-maker ~/.workbuddy/skills/

# or Claude Code
mkdir -p ~/.claude/skills && cp -r conference-poster-maker ~/.claude/skills/
```

> Use `<your-project>/.workbuddy/skills/` or `<your-project>/.claude/skills/`
> instead if you want it scoped to one repo / shared with your team.

### 2. Ask — give it the PDF and one sentence

The skill is triggered automatically by your request. Just attach the paper and
describe what you want:

```
[attention.pdf] 给这个论文生成一个 91cm x 121cm 的海报
```

```
[my_paper.pdf] make a 16:9 conference poster from this paper
```

```
[my_paper.pdf] turn this into a 1:1 graphical abstract for the camera-ready
```

The agent loads the skill, reads the paper, crops the real figures, fills the
template, renders, and hands you back a **PNG preview + a print-ready PDF**. Not
happy with something? Just say what's off ("the architecture figure is too
small", "use a blue palette") and it iterates.

### Using it in Codex (or any other agent)

Codex has no dedicated "skills" folder, but the skill is just a folder of plain
files. Put it in your repo and tell the agent to follow it, e.g. add to
`AGENTS.md` or say in chat:

```
Read conference-poster-maker/SKILL.md and follow it to turn paper.pdf
into a 91cm x 121cm poster.
```

Make sure the agent is allowed to run shell commands and read/write files (it
calls the bundled `scripts/render.py` under the hood), and that `python3`
+ `Chrome` are available (see [Requirements](#requirements)).

---

## What it can make

| Deliverable | Template | Typical size |
|---|---|---|
| Wide conference poster (Discovery→Method→Results) | `poster_landscape_16x9.html` | 16:9, or any cm/inch print size (e.g. `91×121 cm`, `36×48 in`) |
| Portrait #BetterPoster | `poster_portrait.html` | A0 / 36×48 in |
| Pipeline teaser | `teaser_16x9.html` | 16:9 |
| Graphical abstract | `graphical_abstract_1x1.html` | 1:1 |

---

## Repository structure

```
conference-poster-maker/
├── SKILL.md                       # The agent's instruction set — the brain of the skill
├── README.md                      # You are here
├── README-zh.md                   # 中文说明
├── scripts/
│   ├── render.py                  # HTML → PNG / print-PDF via headless Chrome (the agent runs this)
│   └── verify.py                  # Checks pixel size / aspect ratio + a "squint test" preview
├── assets/
│   ├── palettes.md                # 5 ready "3 main + 1 accent" color palettes
│   └── templates/                 # The HTML/CSS poster, teaser, and abstract templates
└── references/
    ├── specs_and_design.md        # Venue sizes, layout patterns, typography, "3+1" color rule
    └── from_paper_pdf.md          # End-to-end recipe for building a poster FROM a paper PDF
```

You normally never touch these files by hand — the agent reads `SKILL.md` and
drives everything. They're documented here only so you can see what's inside.

---

## Requirements

The agent runs these for you, but they must exist on the machine:

- **Python 3** (3.9+) with **Pillow** (and **PyMuPDF** for cropping figures out
  of a PDF):
  ```bash
  pip install Pillow pymupdf
  ```
- **A Chromium-based browser** (Google Chrome / Chromium / Edge) for rendering.
  `render.py` auto-detects it on macOS/Linux/Windows; set `CHROME_PATH=/path/to/chrome`
  if it can't be found.

That's it — everything else (templates, scripts, references) is self-contained
and uses relative paths, so the same folder works in WorkBuddy, Claude Code, or
standalone.

---

## Why HTML/CSS + headless Chrome (not LaTeX / PPT / PIL)

- Full control over modern typography, gradients, flexbox/grid, web fonts.
- Everything is **vector** → crisp at any size; one engine exports **both** a
  high-DPI PNG **and** a vector print PDF at an exact physical size.
- Templates lay out in **container-query units (`cqw`)**, so one HTML file
  renders identically at any resolution — you change the size with a flag or the
  CSS `@page` rule, not by rewriting CSS.

---

## License

Released under the **MIT License** — free to use, modify, and distribute. See
[`LICENSE`](./LICENSE) for the full text.
