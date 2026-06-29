# conference-poster-maker

一个 **AI agent skill**，把一篇科研论文变成**可直接送印的会议海报**（以及配套的
**缩略图 / teaser / 图形摘要**），适用于各大顶会——NeurIPS、ICML、ICLR、CVPR、
ACL、AAAI、KDD……

> 中文说明 · [English README](./README.md)

它**不是**一键出图的图片生成器，而是一套你的 AI agent 跟随执行的工作流：读论文 →
从 PDF 里裁出**真实图表**（绝不重绘）→ 放进久经打磨的 HTML/CSS 模板 → 渲染成像素
精确的 PNG 和矢量送印 PDF → 校验 → 迭代。

---

## 怎么用（核心）

安装一次，之后**只需用自然语言跟你的 agent 说话**——你不用自己跑任何 Python，都是
agent 在背后执行。

### 1. 安装 —— 把文件夹放进 agent 的 skills 目录

| Agent | 放在哪里 |
|---|---|
| **WorkBuddy / CodeBuddy** | `~/.workbuddy/skills/conference-poster-maker` |
| **Claude Code** | `~/.claude/skills/conference-poster-maker` |
| **Codex / 其他 agent** | 放进项目任意目录，再让 agent 指向它（见下文） |

```bash
git clone https://github.com/Mizar77/conference-poster-maker.git

# WorkBuddy / CodeBuddy
cp -r conference-poster-maker ~/.workbuddy/skills/

# 或 Claude Code
mkdir -p ~/.claude/skills && cp -r conference-poster-maker ~/.claude/skills/
```

> 如果只想在某个仓库内使用、或与团队共享，改放
> `<你的项目>/.workbuddy/skills/` 或 `<你的项目>/.claude/skills/` 即可。

### 2. 提问 —— 把 PDF 丢给它，加一句话

skill 会被你的请求自动触发。直接把论文附上，描述你想要什么：

```
[attention.pdf] 给这个论文生成一个 91cm x 121cm 的海报
```

```
[我的论文.pdf] 把这篇做成 16:9 的会议海报
```

```
[我的论文.pdf] 给 camera-ready 做一张 1:1 的图形摘要
```

agent 会加载 skill、读论文、裁出真实图表、填模板、渲染，然后把 **PNG 预览 + 可送印
PDF** 交还给你。哪里不满意？直接说（"架构图太小了""换成蓝色配色"），它会继续迭代。

### 在 Codex（或其他 agent）里用

Codex 没有专门的 "skills" 目录，但这个 skill 本质就是一个普通文件夹。把它放进你的
仓库，让 agent 去跟随它即可——可以写进 `AGENTS.md`，或直接在对话里说：

```
读取 conference-poster-maker/SKILL.md 并按它把 paper.pdf
做成 91cm x 121cm 的海报。
```

确保 agent 被允许执行 shell 命令、读写文件（它会在背后调用自带的
`scripts/render.py`），并且机器上有 `python3` + `Chrome`（见
[环境依赖](#环境依赖)）。

---

## 它能做什么

| 产物 | 模板 | 常见尺寸 |
|---|---|---|
| 宽幅会议海报（发现→方法→结果） | `poster_landscape_16x9.html` | 16:9，或任意厘米/英寸送印尺寸（如 `91×121 cm`、`36×48 in`） |
| 竖版 #BetterPoster | `poster_portrait.html` | A0 / 36×48 in |
| 流程 teaser | `teaser_16x9.html` | 16:9 |
| 图形摘要 | `graphical_abstract_1x1.html` | 1:1 |

---

## 仓库结构

```
conference-poster-maker/
├── SKILL.md                       # agent 的指令集——整个 skill 的大脑
├── README.md                      # 英文说明
├── README-zh.md                   # 你正在看的这份
├── scripts/
│   ├── render.py                  # HTML → PNG / 送印 PDF，走 headless Chrome（由 agent 调用）
│   └── verify.py                  # 校验像素尺寸 / 宽高比，并生成"眯眼测试"预览
├── assets/
│   ├── palettes.md                # 5 套现成的"3 主色 + 1 强调色"配色
│   └── templates/                 # 海报 / teaser / 图形摘要的 HTML/CSS 模板
└── references/
    ├── specs_and_design.md        # 会议尺寸、布局范式、排版、"3+1"配色规则
    └── from_paper_pdf.md          # 从一篇论文 PDF 做海报的端到端流程
```

正常情况下你不需要手动碰这些文件——agent 读取 `SKILL.md` 后会自动驱动一切。这里列出
来只是方便你了解里面有什么。

---

## 环境依赖

这些命令都由 agent 替你执行，但机器上必须具备：

- **Python 3**（3.9+），装好 **Pillow**（从 PDF 裁图还需 **PyMuPDF**）：
  ```bash
  pip install Pillow pymupdf
  ```
- **一个基于 Chromium 的浏览器**（Google Chrome / Chromium / Edge）用于渲染。
  `render.py` 会在 macOS/Linux/Windows 上自动探测；找不到时设
  `CHROME_PATH=/path/to/chrome`。

就这些——其余一切（模板、脚本、参考文档）都是自包含、用相对路径的，所以同一个文件夹
在 WorkBuddy、Claude Code，乃至纯命令行下都能跑。

---

## 为什么用 HTML/CSS + headless Chrome（而不是 LaTeX / PPT / PIL）

- 对现代排版、渐变、flexbox/grid、Web 字体有完全的控制力。
- 一切皆为**矢量** → 任意尺寸都清晰；同一个引擎**同时**导出高 DPI 的 PNG **和**精确
  物理尺寸的矢量送印 PDF。
- 模板用**容器查询单位（`cqw`）**布局，所以同一个 HTML 文件在任意分辨率下渲染一致——
  改尺寸只需调一个参数或 CSS 的 `@page` 规则，不必重写 CSS。

---

## 许可证

采用 **MIT 许可证**发布——可自由使用、修改和分发，完整条款见
[`LICENSE`](./LICENSE)。
