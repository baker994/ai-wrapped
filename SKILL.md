---
name: ai-wrapped
description: >-
  Scans your local AI coding/agent harness logs (Antigravity, Claude Code, OpenAI Codex CLI,
  and Cursor) 100% locally and generates Spotify Wrapped / YouTube Recap style interactive story
  decks and high-resolution PNG cards auto-styled to your harness's own brand language.
  Use when the user asks for an AI Wrapped, yearly/monthly AI usage recap, token stats,
  prompt habit analysis, or shareable story cards from their local agent sessions.
---

# AI Wrapped (Multi-Harness Local Recap Generator)

Generates a private, editorial **Wrapped** recap from your local AI harness logs:
- **100% local & privacy-first:** Pure Python standard library (`python3`, no `pip install`). Nothing is uploaded or sent to any API.
- **Multi-harness out of the box:** Auto-detects **Antigravity**, **Claude Code**, **OpenAI Codex CLI**, and **Cursor** (or combines them).
- **Auto-branded visual themes:** Automatically matches the visual design language of the harness being scanned:
  - `antigravity` — Deep obsidian, gallery chalk, sapphire cobalt, soft-focus spectral gradients & topographic contours.
  - `claude` — Warm archival parchment, espresso ink, Anthropic terracotta (`#D97757`), editorial serif typography.
  - `codex` — Stark architectural monochrome, Swiss grid precision, OpenAI emerald (`#10A37F`) accents.
  - `cursor` — Carbon dark studio surfaces, brushed silver, soft ice-indigo chrome contours.
  - `combined` — Midnight titanium editorial deck with multi-harness comparison.
- **Formats & Languages:** English (`en`) and RTL Arabic (`ar`); `9:16` vertical story cards (`1080x1920`) and `4:5` carousel cards (`1080x1350`), plus an interactive HTML story player and shareable PNGs.

---

## Workflow

1. **Confirm preferences with the user (quick defaults if unspecified):**
   - **Harness:** `auto` (detect all installed; if one dominates, use its brand theme; or pass `--harness antigravity|claude|codex|cursor|all`).
   - **Date range:** Default full current year (e.g. `2026-01-01`), or a custom start date (`--since 2026-11-01`).
   - **Language:** `en` (default) or `ar` (full RTL Arabic).
   - **Format:** `story` (`1080x1920`, default) or `carousel` (`1080x1350`).
   - **Privacy:** Project/folder names are **anonymized into generic task categories by default** (`--anonymize`). Only include folder names if the user explicitly passes `--show-projects`.
   - **Timezone offset:** Pass `--tz-offset <hours>` (e.g. `0` for London GMT, `3` for Riyadh, `4` for Dubai, `-5` for New York) so peak hours reflect local time.
   - **Optional footer handle:** Pass `--handle "yourhandle"` only if the user explicitly asks for a watermark (omitted by default so slides stay clean).
   - **Optional model overrides:** If the user's logs cover less than a full year, they can pass `--year-fav "Model Name"` (and `--recent-label "..."` to customize the Nov–Dec `Late-Year Situationship` card title).

2. **Scan local logs (read-only):**
   ```bash
   python3 scripts/scan_harnesses.py \
     --harness auto \
     --since 2026-01-01 \
     --tz-offset 0 \
     --out ./wrapped-output/wrapped_data.json
   ```
   > **Note on sandboxes:** Because harness logs live in home directories (`~/.gemini/antigravity/brain`, `~/.claude/projects`, `~/.codex/sessions`, Cursor's `Application Support` / `~/.cursor`), the user may need to approve read access to those folders. Never print raw private prompt text in public reports.

3. **Generate interactive story HTML + standalone slides + Markdown summary:**
   ```bash
   python3 scripts/generate_wrapped.py \
     --input ./wrapped-output/wrapped_data.json \
     --lang en \
     --format story \
     --out ./wrapped-output
   ```
   Pass `--theme antigravity|claude|codex|cursor|combined` to override auto-detected branding.

4. **Export high-resolution PNG cards (optional, requires Chrome/Chromium/Edge/Brave):**
   ```bash
   python3 scripts/export_pngs.py \
     --slides-dir ./wrapped-output/slides \
     --out ./wrapped-output/png \
     --format story \
     --montage ./wrapped-output/wrapped-hero-montage.png
   ```

5. **Preview demo themes without scanning logs:**
   ```bash
   python3 scripts/scan_harnesses.py --demo claude --out /tmp/demo_claude.json
   python3 scripts/generate_wrapped.py --input /tmp/demo_claude.json --theme claude --out /tmp/claude-wrapped
   ```

---

## Data Sources Scanned (Read-Only)

| Harness | Local Path(s) Checked | Extracted Metrics |
| :--- | :--- | :--- |
| **Antigravity** | `~/.gemini/antigravity/brain/*/.system_generated/logs/transcript.jsonl` | Sessions, subagents, prompts, agent turns, tool calls, fresh/cached/output tokens, timestamps, skills, MCPs, prompt style |
| **Claude Code** | `~/.claude/projects/*/*.jsonl` | Sessions, subagents (`agent-*.jsonl` / sidechains), prompts, assistant turns, tool calls, input/cache_read/cache_create/output tokens, timestamps, prompt style |
| **OpenAI Codex CLI** | `~/.codex/sessions/**/*.jsonl` | Sessions, user messages, token count events, function/tool calls, timestamps, prompt style |
| **Cursor** | `~/Library/Application Support/Cursor/User/workspaceStorage/*/state.vscdb`, `~/.config/Cursor/...`, `~/.cursor/projects/*/*.jsonl` | Composers/chats, timestamps, prompts, tool/bubble counts (token counts when logged by version) |

## Privacy & Safety Rules
- Never expose raw prompts, API keys, email addresses, client names, or private repository paths in generated cards or Markdown summaries.
- Clearly distinguish **cached input tokens** (`cache_read_tokens`) from **fresh input** and **output tokens** so totals are honest and transparent.
- Always present exact date range covered when less than a full year.
