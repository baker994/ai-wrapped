# AI Wrapped

![AI Wrapped Multi-Harness Brand Themes](./examples/themes-showcase.png)

A **100% local, privacy-first** Agent Skill and zero-dependency Python generator that turns your AI coding harness history into **Spotify Wrapped & YouTube Recap style interactive stories and high-res PNG cards** — automatically styled in your harness's own brand language.

Zero `pip install`. Zero API calls. Your transcripts never leave your machine.

---

## Supported Harnesses & Brand Themes

| Harness | Auto-Detected Theme | Visual Direction |
| :--- | :--- | :--- |
| **Google Antigravity** | `antigravity` | Deep obsidian, gallery chalk, sapphire cobalt, soft-focus spectral gradients & topographic contours |
| **Claude Code** | `claude` | Warm archival parchment, espresso ink, terracotta (`#D97757`), editorial serif typography |
| **OpenAI Codex CLI** | `codex` | Stark architectural monochrome, Swiss grid lines, OpenAI emerald (`#10A37F`) accents |
| **Cursor** | `cursor` | Carbon dark surfaces, brushed silver, soft prismatic ice-indigo chrome contours |
| **Multi-Harness** | `combined` | Midnight titanium unified recap when scanning multiple harnesses together |

![Brand-Matched Cover Logos](./examples/covers-showcase.png)

---

## What It Generates

1. **Interactive HTML Story Deck (`index.html`)** — Tap, click, swipe, or use arrow keys (`1–7`) with live progress bars.
2. **8 High-Res Exportable Slides** (`1080×1920` vertical 9:16 stories **or** `1080×1350` 4:5 LinkedIn carousels):
   - **01 · Cover Poster** — Prominent harness logo lockup, topographic contours & soft-focus chrome lighting
   - **02 · The Headline Scale** — Total tokens with an honest cache-read vs. fresh input vs. output split
   - **03 · Circadian Rhythm** — 24-hour prompt elevation chart, peak hour, weekend split & longest streak
   - **04 · Hidden Workforce** — Main chats vs. background subagents, terminal commands & files edited
   - **05 · What You Actually Built** — Anonymized task breakdown (no private repo names leaked)
   - **06 · Favorite Models** — Your overall 2026 top model (*Ride-or-Die*) vs. your Nov–Dec *Late-Year Situationship* (automatically flips to *Still Loyal* if unchanged), plus main-chat vs. subagent split
   - **07 · Prompt DNA Card** — Collectible trading card with language split, median prompt length, signature habits & archetype
   - **08 · The Summary Receipt** — Tactile thermal-paper keepsake receipt with every stat in one shareable image
3. **Hero Montage Banner (`1920×1080` PNG)** — Clean side-by-side showcase for blog headers, Substack, or social posts.
4. **Markdown Digest (`summary.md`)** — Clean text copy of all metrics.
5. **Full Bilingual Support** — English (`--lang en`) and native RTL Arabic (`--lang ar`).

---

## Quick Start (10 Seconds)

### Option A: Use as an Agent Skill
Copy this folder into your harness's skills directory (for example `~/.gemini/config/skills/ai-wrapped` for Antigravity or `~/.claude/skills/ai-wrapped` for Claude Code), then ask your agent:

> "Run `/ai-wrapped` on my sessions since November and export the story cards."

### Option B: Run Directly from Terminal (Python 3.9+, stdlib only)

```bash
git clone https://github.com/baker994/ai-wrapped.git
cd ai-wrapped

# 1. Scan your local harness logs (100% read-only, project names anonymized by default)
python3 scripts/scan_harnesses.py --harness auto --since 2026-01-01 --out ./output/wrapped_data.json

# 2. Generate the interactive HTML story deck + slide files
python3 scripts/generate_wrapped.py --input ./output/wrapped_data.json --lang en --format story --out ./output

# 3. Export crisp 2x PNG images (uses locally installed Chrome / Chromium / Edge / Brave)
python3 scripts/export_pngs.py --slides-dir ./output/slides --out ./output/png --format story --montage ./output/hero-montage.png

# Open the interactive story in your browser
open ./output/index.html
```

---

## Useful Flags

### `scan_harnesses.py`
- `--harness auto|antigravity|claude|codex|cursor|all` — Which harness(es) to scan (default: `auto`).
- `--since YYYY-MM-DD` / `--until YYYY-MM-DD` — Date range filter (e.g. `--since 2026-11-01`).
- `--tz-offset <float>` — Shift timestamps to your local timezone (e.g. `0` GMT, `3` Riyadh, `4` Dubai, `-5` EST).
- `--show-projects` — Disable default anonymization if you want raw folder names instead of generic task categories.
- `--demo antigravity|claude|codex|cursor` — Generate sample data to preview any brand theme immediately.

### `generate_wrapped.py`
- `--theme auto|antigravity|claude|codex|cursor|combined` — Override the auto-selected harness brand theme.
- `--lang en|ar` — Output language (`ar` enables full RTL layout & Arabic typography).
- `--format story|carousel` — `story` (`1080×1920`, 9:16) or `carousel` (`1080×1350`, 4:5).
- `--handle "yourhandle"` — Optional subtle footer watermark *(omitted by default — no branding forced on your cards)*.
- `--tagline "..."` — Optional custom lead-in line on Slide 2.
- `--year-fav "Model Name"` — Optional manual 2026 favorite model override if your local logs cover less than a full year.
- `--recent-label "..."` — Optional custom title for the Nov–Dec favorite model card (default: `Late-Year Situationship · Nov - Dec`).
- `--cover-prefix "My"` — Cover label above the year (default: `My`; pass `Your` or `""` to hide).
- `--year 2026` — Override display year.

### `export_pngs.py`
- `--scale 1|2` — Device scale factor (default: `1` at `1080×1920` = exact `1080×1920` px; use `2` for ultra-crisp `2160×3840`).
- `--montage <path.png>` — Also render a `1920×1080` horizontal showcase banner of the key slides.

---

## Privacy Guarantee

- Reads local session logs strictly in **read-only** mode.
- Makes **zero** outbound network requests during scanning or stat generation. *(Optional Google Fonts `<link>` tags are included in HTML for webfont rendering and fall back cleanly to system fonts offline.)*
- Exports **aggregate numbers only** — never writes raw prompt content, code snippets, or secret keys to `wrapped_data.json` or HTML cards.
- **Anonymizes workspace folder names by default** into generic task buckets (`Web & App Builds`, `Media & Visuals`, `Editing & Publishing`, `Data & Operations`, `Research & General`).

---

## License

MIT — free to use, remix, and share.
