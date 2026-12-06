#!/usr/bin/env python3
"""
AI Wrapped — Headless Chrome PNG Exporter + Hero Montage Builder
Exports standalone slide HTML files to crisp PNGs with zero third-party packages.
"""

import argparse
import glob
import os
import platform
import shutil
import subprocess
import tempfile
from typing import Optional


def find_browser() -> Optional[str]:
    candidates = []
    sys_name = platform.system()
    if sys_name == "Darwin":
        candidates += [
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "/Applications/Chromium.app/Contents/MacOS/Chromium",
            "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
            "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
            "/Applications/Arc.app/Contents/MacOS/Arc",
        ]
    elif sys_name == "Windows":
        for root in (os.environ.get("PROGRAMFILES", ""), os.environ.get("PROGRAMFILES(X86)", ""), os.environ.get("LOCALAPPDATA", "")):
            if root:
                candidates += [
                    os.path.join(root, "Google", "Chrome", "Application", "chrome.exe"),
                    os.path.join(root, "Microsoft", "Edge", "Application", "msedge.exe"),
                    os.path.join(root, "BraveSoftware", "Brave-Browser", "Application", "brave.exe"),
                ]
    for name in ("google-chrome", "chromium", "chromium-browser", "brave-browser", "microsoft-edge"):
        w = shutil.which(name)
        if w:
            candidates.append(w)
    for c in candidates:
        if c and os.path.exists(c):
            return c
    return None


def screenshot_html(browser: str, html_path: str, out_png: str, width: int, height: int, scale: int, wait_ms: int = 800) -> None:
    abs_html = os.path.abspath(html_path)
    abs_out = os.path.abspath(out_png)
    os.makedirs(os.path.dirname(abs_out), exist_ok=True)
    url = "file://" + abs_html
    with tempfile.TemporaryDirectory(prefix="ai_wrapped_chrome_") as tmpdir:
        cmd = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--hide-scrollbars",
            "--disable-dev-shm-usage",
            f"--user-data-dir={tmpdir}",
            f"--window-size={width},{height}",
            f"--force-device-scale-factor={scale}",
            f"--virtual-time-budget={wait_ms}",
            f"--screenshot={abs_out}",
            url,
        ]
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=60)
        if res.returncode != 0 or not os.path.exists(abs_out):
            raise RuntimeError(f"Chrome screenshot failed for {html_path}: {res.stderr[-400:]}")


def build_montage_html(png_paths: list, out_html: str, bg: str = "#090B11", accent: str = "#4F8EF7", title: str = "AI WRAPPED 2026", subtitle: str = "") -> None:
    """Create a sleek 1920x1080 4-card gallery showcase banner for Substack covers / READMEs."""
    # Pick 4 signature slides (cover, scale, models/night-shift, receipt)
    if len(png_paths) >= 8:
        picks = [png_paths[0], png_paths[1], png_paths[5], png_paths[7]]
    elif len(png_paths) >= 7:
        picks = [png_paths[0], png_paths[1], png_paths[2], png_paths[6]]
    else:
        picks = png_paths[:4]

    cards_html = []
    offsets = [-24, 18, -14, 24]
    rotations = [-1.6, 0.7, -0.6, 1.5]
    for i, p in enumerate(picks):
        abs_p = "file://" + os.path.abspath(p)
        cards_html.append(
            f'<div class="m-card" style="transform: translateY({offsets[i]}px) rotate({rotations[i]}deg);">'
            f'<img src="{abs_p}" alt="Slide {i+1}"/>'
            f'</div>'
        )

    html = f"""<!doctype html>
<html>
<head>
<meta charset="utf-8"/>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1920px; height: 1080px; overflow: hidden;
    background: {bg};
    font-family: 'Space Grotesk', 'SF Pro Display', 'IBM Plex Sans Arabic', -apple-system, sans-serif;
    display: flex; align-items: center; justify-content: center;
    position: relative;
  }}
  .glow {{
    position: absolute; inset: 0;
    background:
      radial-gradient(ellipse 65% 55% at 22% 28%, {accent}40, transparent 62%),
      radial-gradient(ellipse 55% 50% at 78% 72%, rgba(124,107,255,0.24), transparent 62%),
      radial-gradient(ellipse 50% 35% at 50% 100%, rgba(86,211,232,0.16), transparent 60%);
  }}
  .grid-lines {{
    position: absolute; inset: 0;
    background-image:
      linear-gradient(to right, rgba(255,255,255,0.03) 1px, transparent 1px),
      linear-gradient(to bottom, rgba(255,255,255,0.03) 1px, transparent 1px);
    background-size: 96px 96px;
  }}
  .stage {{
    position: relative; z-index: 2;
    display: flex; align-items: center; justify-content: center;
    gap: 44px; padding: 0 90px;
  }}
  .m-card {{
    width: 392px;
    border-radius: 30px;
    overflow: hidden;
    box-shadow:
      0 42px 90px rgba(0, 0, 0, 0.68),
      0 0 0 1px rgba(255, 255, 255, 0.14);
    background: #0d1018;
  }}
  .m-card img {{
    display: block; width: 100%; height: auto;
  }}
  .caption {{
    position: absolute; bottom: 42px; left: 0; right: 0;
    display: flex; align-items: center; justify-content: space-between;
    padding: 0 84px; z-index: 3;
    color: rgba(244,246,252,0.72);
    font-family: 'SF Pro Display', 'Avenir Next', -apple-system, sans-serif;
    font-size: 21px; font-weight: 500; letter-spacing: 0.06em;
    line-height: 1.4;
  }}
  .caption strong {{ color: #F7F8FC; font-weight: 700; }}
</style>
</head>
<body>
  <div class="glow"></div>
  <div class="grid-lines"></div>
  <div class="stage">{''.join(cards_html)}</div>
  <div class="caption">
    <span><strong>{title}</strong></span>
    <span>{subtitle}</span>
  </div>
</body>
</html>"""
    with open(out_html, "w", encoding="utf-8") as fh:
        fh.write(html)


def main() -> None:
    p = argparse.ArgumentParser(description="Export AI Wrapped HTML slides to PNGs")
    p.add_argument("--slides-dir", required=True, help="Directory containing slide-*.html files")
    p.add_argument("--out", required=True, help="Output directory for PNGs")
    p.add_argument("--format", default="story", choices=["story", "carousel"])
    p.add_argument("--scale", type=int, default=1, help="Device scale factor (1 = 1080x1920, 2 = 2160x3840)")
    p.add_argument("--wait-ms", type=int, default=1200, help="Virtual time budget for font loading")
    p.add_argument("--montage", default="", help="Optional path to render a 1920x1080 4-card hero PNG")
    p.add_argument("--montage-title", default="AI WRAPPED 2026")
    p.add_argument("--montage-subtitle", default="100% LOCAL · ZERO DATA UPLOADED")
    p.add_argument("--montage-bg", default="#090B11")
    p.add_argument("--montage-accent", default="#4F8EF7")
    args = p.parse_args()

    browser = find_browser()
    if not browser:
        raise SystemExit("No Chrome/Chromium/Edge/Brave binary found. Open index.html in any browser directly.")

    width, height = (1080, 1920) if args.format == "story" else (1080, 1350)
    slides = sorted(glob.glob(os.path.join(args.slides_dir, "slide-*.html")))
    if not slides:
        raise SystemExit(f"No slide-*.html files found in {args.slides_dir}")

    os.makedirs(args.out, exist_ok=True)
    exported = []
    for sp in slides:
        stem = os.path.splitext(os.path.basename(sp))[0]
        out_png = os.path.join(args.out, f"{stem}.png")
        screenshot_html(browser, sp, out_png, width, height, args.scale, args.wait_ms)
        exported.append(out_png)
        print(f"  rendered -> {out_png}")

    if args.montage:
        with tempfile.TemporaryDirectory(prefix="ai_wrapped_montage_") as td:
            m_html = os.path.join(td, "montage.html")
            build_montage_html(
                exported,
                m_html,
                bg=args.montage_bg,
                accent=args.montage_accent,
                title=args.montage_title,
                subtitle=args.montage_subtitle,
            )
            screenshot_html(browser, m_html, args.montage, 1920, 1080, 1, 600)
            print(f"  montage  -> {args.montage}")


if __name__ == "__main__":
    main()
