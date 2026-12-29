# figprep — Academic Journal Figure Preflight & Publication Formatter

[![PyPI](https://img.shields.io/pypi/v/figprep.svg)](https://pypi.org/project/figprep/)
[![CI](https://github.com/yusufkepir/figprep/actions/workflows/ci.yml/badge.svg)](https://github.com/yusufkepir/figprep/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Live Web App](https://img.shields.io/badge/Try%20Live-Browser%20App-0ea5e9.svg)](https://yusufkepir.github.io/figprep/)

**figprep** is a free, open-source **Python CLI (`pip install figprep`) + 100% browser-only Web App** that checks and formats scientific manuscript figures to the exact millimeter width, DPI, LZW TIFF, and colorblind-accessibility requirements of **Nature, Elsevier, IEEE, ACS, Springer, and Science**.

▶ **[Try Live in Your Browser (Zero Server Upload)](https://yusufkepir.github.io/figprep/)** *(includes a built-in sample scientific plot to test in 1 click!)*


![figprep interface screenshot](docs/screenshot.png)

---

## What Does It Do?

- **Preflight Audit (`figprep check`):** Checks pixel width, physical width (mm), embedded DPI metadata, alpha transparency, and file size against official publisher specs (`PASS / WARN / FAIL`).
- **Millimeter-Exact Formatting (`figprep format`):** Resamples to exact single- or double-column millimeter width at 300/600 DPI, flattens transparency onto crisp white, embeds exact DPI metadata, and exports **LZW-compressed TIFF**, **PNG**, or **PDF**.
- **Colorblind & Print Accessibility (`figprep colorblind`):** Applies Machado (2009) CVD simulation matrices to generate a 2×2 **Normal / Deuteranopia / Protanopia / Grayscale Print** verification sheet.
- **Multi-Panel Composer (`figprep panel`):** Aligns sub-figures into a clean journal-width grid with bold **A, B, C, D** labels.

---

## Easy Setup Guide

### Option A: Traditional Setup (1 Command via PyPI)
```bash
pip install figprep

# 1. Check if your figure passes Nature single-column rules
figprep check my_plot.png --journal nature --layout single

# 2. Format to exact 89 mm @ 600 DPI LZW TIFF
figprep format my_plot.png --journal nature --layout single --dpi 600 --out Fig1_Nature.tiff

# 3. Generate a 2x2 colorblind & grayscale print verification sheet
figprep colorblind my_plot.png --out Fig1_colorblind_check.png

# 4. Combine two figures into an Elsevier double-column A/B panel
figprep panel figA.png figB.png --labels A,B --journal elsevier --layout double --out Fig1_AB.tiff
```

### Option B: One-Sentence Setup with AI Coding Agents
- **Google Antigravity:** *"Install `figprep` (`pip install figprep`), run `figprep check` on my figures for Nature double-column, format them to 600 DPI LZW TIFF, and generate a colorblind verification sheet."*
- **OpenAI Codex (`codex`):** *"Clone https://github.com/yusufkepir/figprep, run `python tests/test_figprep.py`, and use `figprep panel` to combine my subfigures into a publication-ready A/B grid."*
- **Claude Code (`claude`):** *"Install `figprep` and batch-format every PNG in my `figures/` folder to Elsevier 600 DPI TIFF."*

---

## License & Citation
Released under the [MIT License](LICENSE). Cite using [`CITATION.cff`](CITATION.cff).

---

## Free & Open-Source Scientific Suite

Explore all zero-install browser tools and Python packages (MIT licensed, no login, no data uploads):

| Category | Tools |
| :--- | :--- |
| **Publishing & Statistics** | [figprep](https://yusufkepir.github.io/figprep/) · [labstats](https://yusufkepir.github.io/labstats/) · [sciplot-free](https://yusufkepir.github.io/sciplot-free/) · [curvegrab](https://yusufkepir.github.io/curvegrab/) · [bibdoctor](https://github.com/yusufkepir/bibdoctor) · [scicheck](https://yusufkepir.github.io/scicheck/) |
| **Thermal & Spectroscopy** | [dma-insight](https://yusufkepir.github.io/dma-insight/) · [dsc-insight](https://yusufkepir.github.io/dsc-insight/) · [ftir-insight](https://yusufkepir.github.io/ftir-insight/) · [tga-insight](https://yusufkepir.github.io/tga-insight/) |
| **Mechanics, SEM & Composites** | [tensile-insight](https://yusufkepir.github.io/tensile-insight/) · [tensilelab (PyPI)](https://github.com/yusufkepir/tensilelab) · [impactgraph (PyPI)](https://github.com/yusufkepir/impactgraph) · [sem-measure](https://yusufkepir.github.io/sem-measure/) · [composite-mix](https://yusufkepir.github.io/composite-mix/) · [polyphase-lab](https://yusufkepir.github.io/polyphase-lab/) |

> **Feedback & Use:** These tools are actively being improved — feel free to use them with or without acknowledgement (no DOI required). Found a bug or have a feature request? Please open an issue on GitHub!
