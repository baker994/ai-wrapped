#!/usr/bin/env python3
"""
AI Wrapped — Editorial Story & Carousel HTML Generator
Builds:
  1. Interactive Spotify-Wrapped-style HTML story viewer (index.html)
  2. Individual viewport-locked slide HTMLs (slides/slide-01-*.html .. slide-07-*.html)
  3. Clean Markdown stats digest (summary.md)

Zero external Python dependencies. Supports EN & RTL Arabic, 9:16 story & 4:5 carousel,
and auto-branded themes for Antigravity, Claude Code, Codex, Cursor, and Combined.
"""

import argparse
import html
import json
import math
import os
import sys
from datetime import datetime
from typing import Any, Dict, List

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from themes import (
    barcode_svg,
    brand_mark_svg,
    embedded_cover_logo_svg,
    get_theme,
    horizontal_waves_svg,
    topographic_svg,
)


def fmt_tokens(n: float) -> str:
    n = float(n or 0)
    if n >= 1e9:
        return f"{n / 1e9:.2f}B"
    if n >= 1e6:
        v = n / 1e6
        return f"{v:.1f}M"
    if n >= 1e3:
        return f"{n / 1e3:.1f}K"
    return f"{int(n):,}"


def fmt_int(n: float) -> str:
    return f"{int(round(n or 0)):,}"


def fmt_hour_en(h: int) -> str:
    h = int(h) % 24
    if h == 0:
        return "12:00 AM"
    if h < 12:
        return f"{h}:00 AM"
    if h == 12:
        return "12:00 PM"
    return f"{h - 12}:00 PM"


def fmt_hour_short(h: int) -> str:
    h = int(h) % 24
    if h == 0:
        return "12a"
    if h < 12:
        return f"{h}a"
    if h == 12:
        return "12p"
    return f"{h - 12}p"


def fmt_date_range(start_s: str, end_s: str, lang: str) -> str:
    months_en = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    months_ar = ["", "يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]
    try:
        ds = datetime.strptime(start_s[:10], "%Y-%m-%d")
        de = datetime.strptime(end_s[:10], "%Y-%m-%d")
        if lang == "ar":
            return f"{ds.day} {months_ar[ds.month]} - {de.day} {months_ar[de.month]} {de.year}"
        if ds.year == de.year:
            return f"{months_en[ds.month]} {ds.day:02d} - {months_en[de.month]} {de.day:02d}, {de.year}"
        return f"{months_en[ds.month]} {ds.day}, {ds.year} - {months_en[de.month]} {de.day}, {de.year}"
    except Exception:
        return f"{start_s} - {end_s}"


def fmt_single_date(date_s: str, lang: str) -> str:
    months_en = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    months_ar = ["", "يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]
    try:
        d = datetime.strptime(date_s[:10], "%Y-%m-%d")
        return f"{d.day} {months_ar[d.month]}" if lang == "ar" else f"{months_en[d.month]} {d.day}"
    except Exception:
        return date_s


DOW_AR = {
    "Mon": "إث", "Tue": "ثل", "Wed": "أر", "Thu": "خم",
    "Fri": "جم", "Sat": "سب", "Sun": "أح",
}
DOW_FULL_AR = {
    "Mon": "الإثنين", "Tue": "الثلاثاء", "Wed": "الأربعاء", "Thu": "الخميس",
    "Fri": "الجمعة", "Sat": "السبت", "Sun": "الأحد",
}
DOW_FULL_EN = {
    "Mon": "Monday", "Tue": "Tuesday", "Wed": "Wednesday", "Thu": "Thursday",
    "Fri": "Friday", "Sat": "Saturday", "Sun": "Sunday",
}

TASK_LABELS = {
    "web_app_builds": {
        "en": ("Web & Side-Project Builds", "Building apps, tools, sites & deployments"),
        "ar": ("بناء المواقع والمشاريع الجانبية", "تطوير أدوات وتطبيقات وصفحات ويب"),
    },
    "media_visuals": {
        "en": ("Short-Form Video & Visuals", "Animated reels, graphics, audio & media"),
        "ar": ("إنتاج الفيديو والمرئيات", "فيديوهات قصيرة، تصاميم وصوتيات"),
    },
    "writing_publishing": {
        "en": ("Editing & Publishing", "Proofreading, editing & content polish"),
        "ar": ("التدقيق والتحرير", "المراجعة اللغوية، التحرير وتجهيز النشر"),
    },
    "data_ops": {
        "en": ("Data, Sheets & Operations", "Spreadsheets, reports & routine workflows"),
        "ar": ("البيانات والجداول والعمليات", "تقارير، جداول متابعة وأتمتة مهام"),
    },
    "research_general": {
        "en": ("Research & Background Runs", "Web exploration, browsing & helper threads"),
        "ar": ("البحث والمهام الخلفية", "استكشاف الويب وتشغيل الوكلاء المساندين"),
    },
}

ARCHETYPES = {
    "night_shift_director": {
        "en": ("The Night-Shift Director", "Starts after sunset, writes tight briefs, and delegates the heavy lifting to background agents."),
        "ar": ("المخرج الليلي", "يبدأ بعد انتهاء الدوام، يكتب توجيهات قصيرة، ويترك الوكلاء ينفذون التفاصيل."),
    },
    "midnight_builder": {
        "en": ("The Midnight Builder", "Quiet hours are shipping hours. Most ideas turn into real files long after 9 PM."),
        "ar": ("بنّاء آخر الليل", "أكثر أفكاره تتحول إلى ملفات حقيقية بعد التاسعة مساءً حين يهدأ اليوم."),
    },
    "early_architect": {
        "en": ("The Early Architect", "Maps out the plan before the inbox wakes up and clears heavy sessions before noon."),
        "ar": ("معماري الصباح", "يرتّب الخطة وينجز الجلسات الثقيلة قبل أن يمتلئ البريد."),
    },
    "fleet_commander": {
        "en": ("The Fleet Commander", "Rarely works with one thread at a time. Multiplies every prompt through parallel subagents."),
        "ar": ("قائد الفريق الخفي", "نادراً ما يكتفي بمحادثة واحدة؛ يضاعف كل طلب عبر وكلاء متوازين."),
    },
    "weekend_maker": {
        "en": ("The Weekend Maker", "Turns Friday and Saturday into a personal studio for experiments and shipping."),
        "ar": ("صانع نهاية الأسبوع", "يحوّل عطلة نهاية الأسبوع إلى ورشة تجارب وبناء مستمر."),
    },
    "daily_operator": {
        "en": ("The Daily Operator", "Steady cadence, short feedback loops, turning AI into quiet daily muscle memory."),
        "ar": ("المشغّل اليومي", "إيقاع ثابت وجولات سريعة تجعل الأداة جزءاً عادياً من روتين اليوم."),
    },
}


def smooth_area_path(points: List[tuple], baseline_y: float) -> tuple:
    """Monotone-ish Catmull-Rom cubic Bezier SVG path for circadian curve."""
    if not points:
        return "", ""
    line_parts = [f"M {points[0][0]:.1f},{points[0][1]:.1f}"]
    n = len(points)
    for i in range(n - 1):
        p0 = points[max(0, i - 1)]
        p1 = points[i]
        p2 = points[i + 1]
        p3 = points[min(n - 1, i + 2)]
        c1x = p1[0] + (p2[0] - p0[0]) / 6.0
        c1y = min(baseline_y, max(12.0, p1[1] + (p2[1] - p0[1]) / 6.0))
        c2x = p2[0] - (p3[0] - p1[0]) / 6.0
        c2y = min(baseline_y, max(12.0, p2[1] - (p3[1] - p1[1]) / 6.0))
        line_parts.append(f"C {c1x:.1f},{c1y:.1f} {c2x:.1f},{c2y:.1f} {p2[0]:.1f},{p2[1]:.1f}")
    line_d = " ".join(line_parts)
    area_d = f"{line_d} L {points[-1][0]:.1f},{baseline_y:.1f} L {points[0][0]:.1f},{baseline_y:.1f} Z"
    return line_d, area_d


def circadian_svg(prompts_by_hour: Dict[str, int], theme: Dict[str, Any], is_carousel: bool = False) -> str:
    w = 904
    h = 330 if is_carousel else 440
    pad_l, pad_r, pad_t, pad_b = 18, 18, 52, 46
    plot_w = w - pad_l - pad_r
    plot_h = h - pad_t - pad_b
    base_y = pad_t + plot_h

    vals = [int(prompts_by_hour.get(f"{hr:02d}", 0)) for hr in range(24)]
    max_v = max(vals) if any(vals) else 1
    peak_hr = max(range(24), key=lambda i: vals[i])

    # Rotate display slightly? No, standard 00..23 reads intuitively!
    pts = []
    for hr in range(24):
        x = pad_l + (plot_w * hr) / 23.0
        y = base_y - (vals[hr] / max_v) * (plot_h - 14)
        pts.append((x, y))

    line_d, area_d = smooth_area_path(pts, base_y)

    # Subtle horizontal elevation grid lines
    grids = []
    for frac in (0.25, 0.5, 0.75, 1.0):
        gy = base_y - frac * (plot_h - 14)
        grids.append(
            f'<line x1="{pad_l}" y1="{gy:.1f}" x2="{w - pad_r}" y2="{gy:.1f}" '
            f'stroke="rgba(255,255,255,0.08)" stroke-width="1" stroke-dasharray="4 8"/>'
        )

    # Topographic echo curves below peak
    echoes = []
    for scale, op in ((0.72, 0.24), (0.45, 0.16)):
        epts = [(pad_l + (plot_w * hr) / 23.0, base_y - (vals[hr] / max_v) * (plot_h - 14) * scale) for hr in range(24)]
        el, _ = smooth_area_path(epts, base_y)
        echoes.append(f'<path d="{el}" fill="none" stroke="{theme["s3_curve_2"]}" stroke-width="1.2" opacity="{op}"/>')

    # Quiet zero-window highlight (longest contiguous zero streak >= 3h)
    z_best = (0, -1)
    cur_s = None
    for hr in range(24):
        if vals[hr] == 0:
            if cur_s is None:
                cur_s = hr
        else:
            if cur_s is not None and (hr - 1 - cur_s) > (z_best[1] - z_best[0]):
                z_best = (cur_s, hr - 1)
            cur_s = None
    if cur_s is not None and (23 - cur_s) > (z_best[1] - z_best[0]):
        z_best = (cur_s, 23)
    quiet_svg = ""
    if z_best[1] - z_best[0] >= 3:
        qx1 = pad_l + (plot_w * z_best[0]) / 23.0
        qx2 = pad_l + (plot_w * z_best[1]) / 23.0
        qmid = (qx1 + qx2) / 2.0
        quiet_svg = (
            f'<line x1="{qx1:.1f}" y1="{base_y - 10:.1f}" x2="{qx2:.1f}" y2="{base_y - 10:.1f}" '
            f'stroke="rgba(255,255,255,0.28)" stroke-width="2" stroke-linecap="round"/>'
            f'<text x="{qmid:.1f}" y="{base_y - 22:.1f}" text-anchor="middle" '
            f'fill="rgba(255,255,255,0.48)" font-size="17" font-weight="500">'
            f'{fmt_hour_short(z_best[0])} - {fmt_hour_short(z_best[1])} · 0</text>'
        )

    # X axis ticks
    ticks = []
    for hr in (0, 3, 6, 9, 12, 15, 18, 21, 23):
        tx = pad_l + (plot_w * hr) / 23.0
        is_pk = hr == peak_hr
        col = theme["s3_peak"] if is_pk else "rgba(255,255,255,0.46)"
        fw = "700" if is_pk else "500"
        ticks.append(
            f'<text x="{tx:.1f}" y="{h - 10}" text-anchor="middle" fill="{col}" '
            f'font-size="18" font-weight="{fw}">{fmt_hour_short(hr)}</text>'
        )

    px, py = pts[peak_hr]
    anchor = "end" if peak_hr >= 20 else ("start" if peak_hr <= 3 else "middle")
    lx = px - 10 if peak_hr >= 20 else (px + 10 if peak_hr <= 3 else px)

    return f"""<svg viewBox="0 0 {w} {h}" width="100%" style="display:block;overflow:visible;" dir="ltr" aria-label="24-hour prompt activity">
  <defs>
    <linearGradient id="circArea" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{theme['s3_curve_1']}" stop-opacity="0.58"/>
      <stop offset="65%" stop-color="{theme['s3_curve_2']}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{theme['s3_curve_1']}" stop-opacity="0.0"/>
    </linearGradient>
    <linearGradient id="circStroke" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{theme['s3_curve_2']}" stop-opacity="0.7"/>
      <stop offset="70%" stop-color="{theme['s3_curve_1']}"/>
      <stop offset="100%" stop-color="{theme['s3_peak']}"/>
    </linearGradient>
  </defs>
  {''.join(grids)}
  <line x1="{pad_l}" y1="{base_y:.1f}" x2="{w - pad_r}" y2="{base_y:.1f}" stroke="rgba(255,255,255,0.18)" stroke-width="1.5"/>
  <path d="{area_d}" fill="url(#circArea)"/>
  {''.join(echoes)}
  <path d="{line_d}" fill="none" stroke="url(#circStroke)" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round"/>
  {quiet_svg}
  <line x1="{px:.1f}" y1="{py:.1f}" x2="{px:.1f}" y2="{base_y:.1f}" stroke="{theme['s3_peak']}" stroke-width="1.5" stroke-dasharray="4 5" opacity="0.7"/>
  <circle cx="{px:.1f}" cy="{py:.1f}" r="18" fill="{theme['s3_peak']}" opacity="0.20"/>
  <circle cx="{px:.1f}" cy="{py:.1f}" r="7.5" fill="{theme['s3_peak']}"/>
  <text x="{lx:.1f}" y="{max(24.0, py - 22):.1f}" text-anchor="{anchor}" fill="{theme['s3_peak']}" font-size="21" font-weight="700">{vals[peak_hr]} · {fmt_hour_short(peak_hr)}</text>
  {''.join(ticks)}
</svg>"""


def orbital_constellation_svg(main_n: int, sub_n: int, theme: Dict[str, Any], is_carousel: bool = False) -> str:
    """Minimalist editorial dot constellation: inner core chats radiating into outer subagents."""
    w = 904
    h = 200 if is_carousel else 300
    cx, cy = w / 2.0, h / 2.0
    dots = []

    # Subtle orbital rings
    for r_y, op in ((0.44, 0.14), (0.31, 0.11), (0.18, 0.14)):
        dots.append(
            f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{w * r_y:.1f}" ry="{h * r_y * 0.96:.1f}" '
            f'fill="none" stroke="rgba(255,255,255,{op})" stroke-width="1"/>'
        )

    # Outer subagent dots (capped visually at 160 for elegance)
    show_sub = min(max(sub_n, 0), 160)
    golden = math.pi * (3.0 - math.sqrt(5.0))
    for i in range(show_sub):
        t = (i + 0.5) / max(1, show_sub)
        ang = i * golden * 2.1
        rx = w * (0.22 + 0.24 * math.sqrt(t))
        ry = h * (0.21 + 0.23 * math.sqrt(t))
        x = cx + rx * math.cos(ang)
        y = cy + ry * math.sin(ang)
        r = 3.0 if i % 5 == 0 else 2.1
        op = 0.85 if i % 4 == 0 else 0.45
        dots.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{theme["s4_sub"]}" opacity="{op}"/>')

    # Inner interactive chat dots (capped at 78)
    show_main = min(max(main_n, 1), 78)
    for i in range(show_main):
        t = (i + 0.5) / max(1, show_main)
        ang = i * golden
        rx = w * 0.14 * math.sqrt(t)
        ry = h * 0.14 * math.sqrt(t)
        x = cx + rx * math.cos(ang)
        y = cy + ry * math.sin(ang)
        dots.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.4" fill="{theme["s4_main"]}" opacity="0.92"/>')

    return f'<svg viewBox="0 0 {w} {h}" width="100%" style="display:block;" aria-hidden="true">{"".join(dots)}</svg>'


def zigzag_svg(fill: str, flip: bool = False) -> str:
    """Crisp serrated thermal paper receipt edge."""
    w = 840
    h = 18
    teeth = 30
    step = w / teeth
    pts = []
    if not flip:
        pts.append(f"0,{h}")
        for i in range(teeth):
            pts.append(f"{i * step + step / 2:.1f},0")
            pts.append(f"{(i + 1) * step:.1f},{h}")
        pts.append(f"0,{h}")
    else:
        pts.append("0,0")
        for i in range(teeth):
            pts.append(f"{i * step + step / 2:.1f},{h}")
            pts.append(f"{(i + 1) * step:.1f},0")
        pts.append("0,0")
    return (
        f'<svg viewBox="0 0 {w} {h}" width="100%" height="{h}" preserveAspectRatio="none" '
        f'style="display:block;" aria-hidden="true">'
        f'<polygon points="{" ".join(pts)}" fill="{fill}"/></svg>'
    )


def progress_bar_html(active_idx: int, total: int, light: bool = False) -> str:
    segs = []
    for i in range(total):
        cls = "seg done" if i < active_idx else ("seg active" if i == active_idx else "seg")
        segs.append(f'<span class="{cls}"></span>')
    mode = "light" if light else "dark"
    return f'<div class="story-progress {mode}">{"".join(segs)}</div>'


def header_brand_slug(theme: Dict[str, Any]) -> str:
    tid = (theme.get("id") or "antigravity").lower()
    return "ai-wrapped" if tid == "combined" else f"{tid}-wrapped"


def slide_header_html(active_idx: int, total: int, theme: Dict[str, Any], light: bool = False, mark_color: str = "") -> str:
    mc = mark_color or ("#0B0E16" if light else "#F7F8FC")
    name = html.escape(header_brand_slug(theme))
    return f"""
  <header class="s-head {'light' if light else 'dark'}">
    {progress_bar_html(active_idx, total, light)}
    <div class="s-head-row">
      <div class="brand-lockup" dir="ltr">
        {brand_mark_svg(theme['id'], mc, 36)}
        <span class="brand-name">{name}</span>
      </div>
      <div class="slide-num" dir="ltr">{active_idx + 1} / {total}</div>
    </div>
  </header>"""


def build_slides_html(
    data: Dict[str, Any],
    theme: Dict[str, Any],
    lang: str,
    fmt: str,
    year: int,
    handle: str,
    scale_tagline: str = "",
    year_fav: str = "",
    year_fav_note: str = "",
    recent_label: str = "",
    cover_prefix: str = "My",
) -> List[Dict[str, str]]:
    is_ar = lang == "ar"
    is_car = fmt == "carousel"
    w, h = (1080, 1350) if is_car else (1080, 1920)
    tot = data["totals"]
    act = data["activity"]
    ps = data["prompt_style"]
    actions = data["actions"]
    meta = data["meta"]
    tasks = data.get("tasks") or []
    outliers = data.get("outliers") or {}

    date_label = fmt_date_range(meta["date_start"], meta["date_end"], lang)
    active_days = act["active_days"]
    cal_days = max(active_days, meta.get("calendar_days") or active_days)
    streak_days = (act.get("longest_streak") or {}).get("days", 0)
    total_tok = tot["total_tokens"]
    cache_tok = tot["cache_read_tokens"]
    fresh_tok = tot["fresh_input_tokens"]
    out_tok = tot["output_tokens"]
    non_cached = tot["non_cached_tokens"]
    cache_pct = tot["cache_hit_rate_pct"]
    fresh_share = round(100.0 * fresh_tok / max(1, total_tok), 1)
    cache_share = round(100.0 * cache_tok / max(1, total_tok), 1)
    out_share = max(0.8, round(100.0 * out_tok / max(1, total_tok), 1))
    # Visual bar widths (min readable slice for output)
    bar_out_w = max(2.2, out_share)
    bar_fresh_w = max(4.0, fresh_share)
    bar_cache_w = max(10.0, 100.0 - bar_fresh_w - bar_out_w)

    user_words = max(1, tot.get("user_words_typed") or 1)
    out_words = tot.get("estimated_output_words") or int(out_tok * 0.75)
    leverage = int(round(out_words / user_words))

    hrs = act["prompts_by_hour"]
    tot_p_hr = max(1, sum(int(v) for v in hrs.values()))
    eve_p = sum(int(hrs.get(f"{hr:02d}", 0)) for hr in (18, 19, 20, 21, 22, 23, 0, 1))
    eve_pct = round(100.0 * eve_p / tot_p_hr, 1)
    after_10_p = sum(int(hrs.get(f"{hr:02d}", 0)) for hr in (22, 23, 0, 1))
    after_10_pct = round(100.0 * after_10_p / tot_p_hr, 1)

    dow = act["prompts_by_dow"]
    tot_dow = max(1, sum(int(v) for v in dow.values()))
    fri_sun_pct = round(100.0 * (dow.get("Fri", 0) + dow.get("Sat", 0) + dow.get("Sun", 0)) / tot_dow, 1)
    peak_hr = int(act["peak_hour"])
    peak_dow = act["peak_dow"]
    busiest_date = fmt_single_date(act.get("busiest_date", ""), lang)
    busiest_date_p = act.get("busiest_date_prompts", 0)

    n_analyzed = max(1, ps.get("analyzed_prompts") or 1)
    langs = ps.get("languages") or {}
    en_pct = round(100.0 * langs.get("english", 0) / n_analyzed, 1)
    ar_pct = round(100.0 * langs.get("arabic", 0) / n_analyzed, 1)
    mix_pct = round(max(0.0, 100.0 - en_pct - ar_pct), 1)
    polite_pct = ps.get("polite_pct", 0.0)
    corr_pct = ps.get("correction_pct", 0.0)
    corr_ratio = round(corr_pct / max(0.1, polite_pct), 1) if polite_pct > 0 else 0.0

    files_touched = actions.get("files_edited", 0) + actions.get("files_written", 0)
    term_cmds = actions.get("terminal_commands", 0)
    sub_types = dict(actions.get("subagent_types") or [])
    img_subs = sub_types.get("image-generator", 0)
    br_subs = sub_types.get("browser", 0)
    max_single = outliers.get("max_single_prompt_run") or {}
    max_sp_turns = max_single.get("turns", 0)

    arch_key = data.get("archetype", "night_shift_director")
    arch_title, arch_desc = ARCHETYPES.get(arch_key, ARCHETYPES["daily_operator"])["ar" if is_ar else "en"]

    models_info = data.get("models") or {}
    has_models = bool(models_info.get("labeled_turns") or year_fav)
    footer_handle = html.escape(handle.strip()) if (handle and handle.strip()) else ""
    total_slides = 8 if has_models else 7
    dna_idx = 6 if has_models else 5
    rec_idx = 7 if has_models else 6

    # --- SLIDE 01: COVER POSTER (Seamless embedded brand emblem, no box, no tool name, no dates/window) ---
    s1_title_sub = "ملخص استخدامي" if is_ar else "WRAPPED"
    s1_prefix = ""
    if not is_ar and cover_prefix and cover_prefix.strip():
        s1_prefix = f'<div class="s1-prefix">{html.escape(cover_prefix.strip())}</div>'
    elif is_ar and cover_prefix and cover_prefix.strip() and cover_prefix.strip().lower() not in ("my", "your"):
        s1_prefix = f'<div class="s1-prefix">{html.escape(cover_prefix.strip())}</div>'
    s1_line = (
        "نظرة قريبة على عادات العمل اليومي مع الوكلاء"
        if is_ar else
        "A private map of prompts, late nights, and autonomous runs."
    )
    s1_html = f"""
<section class="slide s1" style="background:{theme['s1_bg']};color:{theme['s1_fg']};">
  <div class="aurora" style="background:{theme['s1_aurora']};"></div>
  {topographic_svg(w, h, theme['s1_contour'], theme['s1_contour_hi'], 0.50, 0.34, 17, 1.2)}
  <div class="grain"></div>
  <header class="s-head dark">
    {progress_bar_html(0, total_slides, light=False)}
    <div class="s-head-row cover-only">
      <div class="slide-num" dir="ltr">1 / {total_slides}</div>
    </div>
  </header>
  <div class="s1-emblem-stage">
    {embedded_cover_logo_svg(theme['id'])}
  </div>
  <div class="s1-hero">
    {s1_prefix}
    <div class="s1-year" dir="ltr">{year}</div>
    <h1 class="s1-wrapped {'ar-title' if is_ar else ''}">{s1_title_sub}</h1>
    <p class="s1-lead" style="color:{theme['s1_muted']};">{s1_line}</p>
  </div>
</section>"""

    # --- SLIDE 02: SCALE / HEADLINE TOKENS (Light Gallery Chalk Flip) ---
    if scale_tagline:
        s2_intro = html.escape(scale_tagline)
    elif cal_days <= 45:
        s2_intro = (
            f"خلال {cal_days} يوماً من العمل اليومي"
            if is_ar else
            f"Across {cal_days} days of sessions"
        )
    else:
        s2_intro = (
            f"خلال {active_days} يوم نشاط في {year}"
            if is_ar else
            f"Across {active_days} active days in {year}"
        )
    tok_disp = fmt_tokens(total_tok)
    mega_cls = "s2-mega compact" if len(tok_disp) >= 6 else "s2-mega"
    s2_unit = "إجمالي التوكنز المعالَجة" if is_ar else "total tokens processed"
    s2_note = (
        f"بدون الذاكرة المخبّأة (cache): <strong dir='ltr'>{fmt_tokens(non_cached)}</strong> توكن فقط"
        if is_ar else
        f"Excluding cached reads: <strong dir='ltr'>{fmt_tokens(non_cached)}</strong> non-cached tokens"
    )
    s2_html = f"""
<section class="slide s2" style="background:{theme['s2_bg']};color:{theme['s2_fg']};">
  {topographic_svg(w, h, theme['s2_contour'], '', 0.16, 0.78, 13, 2.4)}
  <div class="grain light"></div>
  {slide_header_html(1, total_slides, theme, light=True, mark_color=theme['s2_fg'])}
  <div class="s2-body">
    <p class="s-pre" style="color:{theme['s2_muted']};">{s2_intro}</p>
    <div class="{mega_cls}" dir="ltr">{tok_disp}</div>
    <h2 class="s2-unit">{s2_unit}</h2>

    <div class="cache-block" style="border-top:1px solid {theme['s2_rule']};">
      <div class="cache-head">
        <span>{'تفصيل التوكنز بشفافية' if is_ar else 'Honest token split'}</span>
        <span style="color:{theme['s2_bar_cache']};font-weight:700;">{f'<bdi dir="ltr">{cache_pct}%</bdi> من الـ Cache' if is_ar else f'{cache_pct}% cache hit'}</span>
      </div>
      <div class="cache-bar" dir="ltr">
        <span style="width:{bar_cache_w:.2f}%;background:{theme['s2_bar_cache']};"></span>
        <span style="width:{bar_fresh_w:.2f}%;background:{theme['s2_bar_fresh']};"></span>
        <span style="width:{bar_out_w:.2f}%;background:{theme['s2_bar_out']};"></span>
      </div>
      <div class="cache-legend">
        <div class="cl-item">
          <span class="dot" style="background:{theme['s2_bar_cache']};"></span>
          <span class="cl-txt" style="color:{theme['s2_muted']};">{'قراءة من الـ Cache' if is_ar else 'Cache reads'}</span>
          <strong dir="ltr">{fmt_tokens(cache_tok)}</strong>
        </div>
        <div class="cl-item">
          <span class="dot" style="background:{theme['s2_bar_fresh']};"></span>
          <span class="cl-txt" style="color:{theme['s2_muted']};">{'مدخلات جديدة' if is_ar else 'Fresh input'}</span>
          <strong dir="ltr">{fmt_tokens(fresh_tok)}</strong>
        </div>
        <div class="cl-item">
          <span class="dot" style="background:{theme['s2_bar_out']};"></span>
          <span class="cl-txt" style="color:{theme['s2_muted']};">{'مخرجات النموذج' if is_ar else 'Output generated'}</span>
          <strong dir="ltr">{fmt_tokens(out_tok)}</strong>
        </div>
      </div>
      <p class="cache-note" style="color:{theme['s2_muted']};">{s2_note}</p>
    </div>
  </div>
  <footer class="s-trio" style="border-top:1px solid {theme['s2_rule']};">
    <div class="trio-cell">
      <div class="trio-num" dir="ltr">{fmt_int(tot['prompts'])}</div>
      <div class="trio-lbl" style="color:{theme['s2_muted']};">{'طلب كتبته' if is_ar else 'Prompts typed'}</div>
    </div>
    <div class="trio-cell mid" style="border-color:{theme['s2_rule']};">
      <div class="trio-num" dir="ltr">{fmt_int(tot['tool_calls'])}</div>
      <div class="trio-lbl" style="color:{theme['s2_muted']};">{'استدعاء أداة' if is_ar else 'Tool calls'}</div>
    </div>
    <div class="trio-cell">
      <div class="trio-num" dir="ltr">{leverage}×</div>
      <div class="trio-lbl" style="color:{theme['s2_muted']};">{'مضاعفة الكلمات' if is_ar else 'Word leverage'}</div>
    </div>
  </footer>
</section>"""

    # --- SLIDE 03: THE NIGHT SHIFT (24h Circadian Topography) ---
    dow_order = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    max_dow = max([int(dow.get(d, 0)) for d in dow_order] or [1])
    dow_bars = []
    for d in dow_order:
        v = int(dow.get(d, 0))
        pct_h = max(10, int(round(100.0 * v / max(1, max_dow))))
        is_hi = d in ("Fri", "Sat") if (dow.get("Fri", 0) + dow.get("Sat", 0)) > (dow.get("Tue", 0) + dow.get("Wed", 0)) else (d == peak_dow)
        lbl = DOW_AR[d] if is_ar else d
        bar_col = theme["s3_peak"] if d == peak_dow else (theme["s3_curve_1"] if is_hi else "rgba(255,255,255,0.22)")
        dow_bars.append(
            f'<div class="dow-col">'
            f'<div class="dow-val" style="color:{theme["s3_fg"] if is_hi else theme["s3_muted"]};">{v}</div>'
            f'<div class="dow-track"><span style="height:{pct_h}%;background:{bar_col};"></span></div>'
            f'<div class="dow-lbl" style="color:{theme["s3_fg"] if is_hi else theme["s3_muted"]};">{lbl}</div>'
            f'</div>'
        )
    s3_kicker = "ساعة الذروة" if is_ar else "Peak building hour"
    s3_sub = (
        f"<strong>{eve_pct}%</strong> من طلباتي كانت بين 6 مساءً و2 فجراً، و<strong>{after_10_pct}%</strong> بعد العاشرة ليلاً."
        if is_ar else
        f"<strong>{eve_pct}%</strong> of prompts fired between 6&nbsp;PM and 2&nbsp;AM &middot; <strong>{after_10_pct}%</strong> after 10&nbsp;PM."
    )
    s3_html = f"""
<section class="slide s3" style="background:{theme['s3_bg']};color:{theme['s3_fg']};">
  <div class="aurora" style="background:{theme['s3_aurora']};"></div>
  <div class="grain"></div>
  {slide_header_html(2, total_slides, theme, light=False, mark_color=theme['s3_fg'])}
  <div class="s3-body">
    <p class="s-pre" style="color:{theme['s3_muted']};">{s3_kicker}</p>
    <div class="s3-hour" dir="ltr">{fmt_hour_en(peak_hr)}</div>
    <p class="s3-sub" style="color:{theme['s3_muted']};">{s3_sub}</p>

    <div class="circ-wrap">
      {circadian_svg(hrs, theme, is_car)}
    </div>

    <div class="dow-wrap" dir="ltr">
      {''.join(dow_bars)}
    </div>
  </div>
  <footer class="s-trio dark-rule">
    <div class="trio-cell">
      <div class="trio-num sm" dir="ltr">{fri_sun_pct}%</div>
      <div class="trio-lbl" style="color:{theme['s3_muted']};">{'الجمعة - الأحد' if is_ar else 'Fri to Sun'}</div>
    </div>
    <div class="trio-cell mid dark-b">
      <div class="trio-num sm">{f'<bdi dir="ltr">{streak_days}</bdi> يوم' if is_ar else f'{streak_days} days'}</div>
      <div class="trio-lbl" style="color:{theme['s3_muted']};">{'أطول سلسلة يومية' if is_ar else 'Longest streak'}</div>
    </div>
    <div class="trio-cell">
      <div class="trio-num sm">{busiest_date}</div>
      <div class="trio-lbl" style="color:{theme['s3_muted']};">{f'أكثر يوم ({busiest_date_p} طلب)' if is_ar else f'Peak day ({busiest_date_p})'}</div>
    </div>
  </footer>
</section>"""

    # --- SLIDE 04: HIDDEN WORKFORCE (Subagents & Non-Coder Terminal) ---
    ratio_sub = round(tot["subagent_sessions"] / max(1, tot["interactive_sessions"]), 1)
    s4_heading = "فريق كامل يعمل في الخلفية" if is_ar else "A hidden team behind every chat"
    s4_desc = (
        f"كل محادثة أفتحها أطلقت بالمتوسط <strong dir='ltr'>{ratio_sub}</strong> وكلاء فرعيين ينفذون المهام بالتوازي."
        if is_ar else
        f"Every interactive chat spun up an average of <strong>{ratio_sub}</strong> background subagents."
    )
    split_rows = [
        ("خطوات الوكيل" if is_ar else "Agent turns", tot["subagent_turn_share_pct"], fmt_int(tot["subagent_turns"]), fmt_int(tot["agent_turns"])),
        ("استدعاء الأدوات" if is_ar else "Tool calls", tot["subagent_tool_share_pct"], fmt_int(tot["subagent_tool_calls"]), fmt_int(tot["tool_calls"])),
        ("التوكنز" if is_ar else "Total tokens", tot["subagent_token_share_pct"], fmt_tokens(tot["subagent_tokens"]), fmt_tokens(total_tok)),
    ]
    split_html = []
    for lbl, spct, sval, stot in split_rows:
        mpct = max(0.0, 100.0 - spct)
        split_html.append(f"""
      <div class="split-row">
        <div class="split-top">
          <span>{lbl}</span>
          <span class="split-meta" style="color:{theme['s4_muted']};">{f'<strong style="color:{theme["s4_sub"]};"><bdi dir="ltr">{spct}%</bdi></strong> وكلاء فرعيون <bdi dir="ltr">({sval})</bdi>' if is_ar else f'<strong style="color:{theme["s4_sub"]};">{spct}%</strong> subagents ({sval})'}</span>
        </div>
        <div class="split-bar" dir="ltr">
          <span style="width:{mpct:.1f}%;background:{theme['s4_main']};"></span>
          <span style="width:{spct:.1f}%;background:{theme['s4_sub']};"></span>
        </div>
      </div>""")

    sub_note_val = f"{img_subs} / {br_subs}" if (img_subs or br_subs) else f"{fmt_int(actions.get('browser_actions', 0))}"
    sub_note_lbl = (
        "وكيل صور / متصفح" if (is_ar and (img_subs or br_subs)) else
        ("Image / browser agents" if (img_subs or br_subs) else ("تصفح ويب" if is_ar else "Browser actions"))
    )
    s4_html = f"""
<section class="slide s4" style="background:{theme['s4_bg']};color:{theme['s4_fg']};">
  <div class="grain"></div>
  {slide_header_html(3, total_slides, theme, light=False, mark_color=theme['s4_fg'])}
  <div class="s4-body">
    <h2 class="s-h2">{s4_heading}</h2>
    <p class="s4-desc" style="color:{theme['s4_muted']};">{s4_desc}</p>

    <div class="ratio-pair" dir="ltr">
      <div class="rp-box">
        <div class="rp-num" style="color:{theme['s4_main']};">{fmt_int(tot['interactive_sessions'])}</div>
        <div class="rp-lbl" style="color:{theme['s4_muted']};">{'محادثة فتحتها' if is_ar else 'Chats opened'}</div>
      </div>
      <div class="rp-arrow" style="color:{theme['s4_muted']};">&rarr;</div>
      <div class="rp-box">
        <div class="rp-num" style="color:{theme['s4_sub']};">{fmt_int(tot['subagent_sessions'])}</div>
        <div class="rp-lbl" style="color:{theme['s4_muted']};">{'وكيل في الخلفية' if is_ar else 'Subagents spawned'}</div>
      </div>
    </div>

    <div class="const-wrap">
      {orbital_constellation_svg(tot['interactive_sessions'], tot['subagent_sessions'], theme, is_car)}
    </div>

    <div class="splits-wrap">
      {''.join(split_html)}
    </div>
  </div>
  <footer class="s4-grid" style="border-top:1px solid {theme['s4_rule']};">
    <div class="g-cell">
      <div class="g-num" dir="ltr">{fmt_int(term_cmds)}</div>
      <div class="g-lbl" style="color:{theme['s4_muted']};">{'أمر في الـ Terminal' if is_ar else 'Terminal commands'}</div>
    </div>
    <div class="g-cell">
      <div class="g-num" dir="ltr">{fmt_int(files_touched)}</div>
      <div class="g-lbl" style="color:{theme['s4_muted']};">{'ملف عُدّل أو أُنشئ' if is_ar else 'Files edited or written'}</div>
    </div>
    <div class="g-cell">
      <div class="g-num" dir="ltr">{sub_note_val}</div>
      <div class="g-lbl" style="color:{theme['s4_muted']};">{sub_note_lbl}</div>
    </div>
    <div class="g-cell">
      <div class="g-num" dir="ltr">1 &rarr; {fmt_int(max_sp_turns)}</div>
      <div class="g-lbl" style="color:{theme['s4_muted']};">{'أطول تنفيذ من طلب واحد' if is_ar else 'Max turns from 1 prompt'}</div>
    </div>
  </footer>
</section>"""

    # --- SLIDE 05: ANONYMIZED TASKS MAP (Color-Block Drama) ---
    s5_heading = "أين ذهب هذا الشغل؟" if is_ar else "What the work went into"
    s5_sub = (
        "توزيع المهام حسب النوع، بدون أسماء المشاريع"
        if is_ar else
        "Grouped by task type. Project names kept private."
    )
    max_tpct = max([t["token_pct"] for t in tasks] or [100])
    task_rows_html = []
    for idx, titem in enumerate(tasks[:4]):
        key = titem["key"]
        if key in TASK_LABELS:
            tname, tdesc = TASK_LABELS[key]["ar" if is_ar else "en"]
        else:
            tname, tdesc = html.escape(key), ""
        bar_w = max(6.0, (titem["token_pct"] / max(1.0, max_tpct)) * 100.0)
        p_txt = f"{fmt_int(titem['prompts'])} {'طلب' if is_ar else 'prompts'}"
        tok_txt = f"{fmt_tokens(titem['tokens'])}"
        task_rows_html.append(f"""
      <div class="task-row">
        <div class="task-top">
          <div class="task-info">
            <div class="task-name">{tname}</div>
            <div class="task-desc" style="color:{theme['s5_muted']};">{tdesc}</div>
          </div>
          <div class="task-pct" dir="ltr">{titem['token_pct']}%</div>
        </div>
        <div class="task-bar-bg" style="background:{theme['s5_bar_bg']};">
          <span class="task-bar-fill" style="width:{bar_w:.1f}%;background:{theme['s5_bar_fill']};opacity:{1.0 - idx * 0.14:.2f};"></span>
        </div>
        <div class="task-meta" style="color:{theme['s5_muted']};">
          <span>{f'<bdi dir="ltr">{tok_txt}</bdi> توكن' if is_ar else f'{tok_txt} tokens'}</span>
          <span>{p_txt}</span>
        </div>
      </div>""")

    # Dynamic contrast note (writing vs media if both exist!)
    by_k = {t["key"]: t for t in tasks}
    if "writing_publishing" in by_k and "media_visuals" in by_k and by_k["writing_publishing"]["tokens"] > 0:
        wr = by_k["writing_publishing"]
        md = by_k["media_visuals"]
        mult = max(1, int(round(md["tokens"] / wr["tokens"])))
        s5_callout = (
            f"التحرير والتدقيق أخذا {wr['prompts']} طلبات (قريبة من {md['prompts']} للفيديو)، لكن باستهلاك توكنز أقل بـ {mult} مرات."
            if is_ar else
            f"Editing took almost the same prompts as video ({wr['prompts']} vs {md['prompts']}), using {mult}× fewer tokens."
        )
    else:
        s5_callout = (
            f"إجمالي {fmt_int(actions.get('files_read', 0))} قراءة ملف و{fmt_int(actions.get('web_searches', 0))} بحث على الويب خلال الفترة."
            if is_ar else
            f"{fmt_int(actions.get('files_read', 0))} file reads and {fmt_int(actions.get('web_searches', 0))} live web searches across all tasks."
        )

    s5_html = f"""
<section class="slide s5" style="background:{theme['s5_bg']};color:{theme['s5_fg']};">
  <div class="aurora" style="background:{theme['s5_aurora']};"></div>
  {horizontal_waves_svg(w, h, theme['s5_contour'], 14, 0.7)}
  <div class="grain"></div>
  {slide_header_html(4, total_slides, theme, light=False, mark_color=theme['s5_fg'])}
  <div class="s5-body">
    <h2 class="s-h2">{s5_heading}</h2>
    <p class="s5-sub" style="color:{theme['s5_muted']};">{s5_sub}</p>
    <div class="tasks-list">
      {''.join(task_rows_html)}
    </div>
  </div>
  <footer class="s5-foot">
    <p class="s5-callout">{s5_callout}</p>
  </footer>
</section>"""

    # --- SLIDE 06 (OPTIONAL): FAVORITE MODELS ---
    s_models_html = ""
    top_mod_receipt = ""
    rec_mod_receipt = ""
    if has_models:
        m_over = models_info.get("top_overall") or {}
        m_rec = models_info.get("top_recent") or {}
        m_main = models_info.get("top_main_chat") or {}
        m_sub = models_info.get("top_subagent") or {}
        m_list = models_info.get("breakdown") or []
        labeled_since = fmt_single_date(models_info.get("labeled_since", ""), lang) if models_info.get("labeled_since") else ""
        unlabeled_n = int(models_info.get("unlabeled_turns") or 0)
        labeled_n = int(models_info.get("labeled_turns") or 0)

        over_name = year_fav.strip() if year_fav.strip() else (m_over.get("name") or "Model")
        over_pct_str = "" if year_fav.strip() else f"{m_over.get('turn_pct', 0)}%"
        is_full_year_slot = bool(year_fav.strip()) or cal_days > 45
        over_lbl = (
            (f"الأكثر تفضيلاً في {year}" if is_ar else f"{year} Ride-or-Die")
            if is_full_year_slot else
            ("الأكثر تشغيلاً (العمود الفقري)" if is_ar else "Most Used Overall")
        )
        if year_fav_note.strip():
            over_sub = html.escape(year_fav_note.strip())
        elif year_fav.strip():
            over_sub = f"اختياري الشخصي لعام {year}" if is_ar else f"Personal pick across {year}"
        else:
            over_sub = (
                f"<bdi dir='ltr'>{fmt_tokens(m_over.get('tokens', 0))}</bdi> توكن · يشغّل <bdi dir='ltr'>{m_sub.get('pct', 0)}%</bdi> من الوكلاء الفرعيين"
                if (is_ar and m_sub.get("name") == over_name) else
                (
                    f"{fmt_tokens(m_over.get('tokens', 0))} tokens · powers {m_sub.get('pct', 0)}% of subagents"
                    if (not is_ar and m_sub.get("name") == over_name) else
                    (f"<bdi dir='ltr'>{fmt_tokens(m_over.get('tokens', 0))}</bdi> توكن إجمالاً" if is_ar else f"{fmt_tokens(m_over.get('tokens', 0))} total tokens")
                )
            )

        rec_name = m_rec.get("name") or m_main.get("name") or over_name
        same_model = rec_name.lower() == over_name.lower()
        if recent_label.strip():
            rec_lbl = html.escape(recent_label.strip())
        elif same_model:
            rec_lbl = "وفاء تام حتى ديسمبر" if is_ar else "Still Loyal · Nov - Dec"
        else:
            rec_lbl = "هوس آخر السنة · نوفمبر - ديسمبر" if is_ar else "Late-Year Situationship · Nov - Dec"

        rec_pct_str = f"{m_rec.get('token_pct', 0)}%" if m_rec.get("token_pct") else f"{m_main.get('pct', 0)}%"
        if m_main.get("name") == rec_name and m_main.get("pct"):
            rec_sub = (
                f"<bdi dir='ltr'>#1</bdi> في محادثاتي المباشرة (<bdi dir='ltr'>{m_main['pct']}%</bdi>) وفي توكنز ديسمبر (<bdi dir='ltr'>{fmt_tokens(m_rec.get('tokens', 0))}</bdi>)"
                if is_ar else
                f"#1 in your main chats ({m_main['pct']}%) & top December tokens ({fmt_tokens(m_rec.get('tokens', 0))})"
            )
        else:
            rec_sub = (
                f"<bdi dir='ltr'>{fmt_tokens(m_rec.get('tokens', 0))}</bdi> توكن في الفترة الأخيرة"
                if is_ar else
                f"{fmt_tokens(m_rec.get('tokens', 0))} tokens in recent window"
            )

        top_mod_receipt = over_name
        rec_mod_receipt = rec_name

        max_mp = max([float(mi.get("turn_pct", 0)) for mi in m_list[:4]] or [100.0])
        m_rows = []
        for idx, mi in enumerate(m_list[:4]):
            bw = max(4.0, (float(mi.get("turn_pct", 0)) / max(1.0, max_mp)) * 100.0)
            bar_col = theme["accent"] if idx == 0 else (theme["accent_warm"] if idx == 1 else "rgba(255,255,255,0.42)")
            m_meta = (
                f"<bdi dir='ltr'>{fmt_int(mi.get('turns', 0))}</bdi> خطوة · <bdi dir='ltr'>{fmt_tokens(mi.get('tokens', 0))}</bdi>"
                if is_ar else
                f"{fmt_int(mi.get('turns', 0))} turns · {fmt_tokens(mi.get('tokens', 0))}"
            )
            m_rows.append(f"""
      <div class="mod-row">
        <div class="mod-top">
          <span class="mod-name" dir="ltr">{html.escape(mi['name'])}</span>
          <span class="mod-stat">{m_meta} &nbsp;<strong dir="ltr">{mi['turn_pct']}%</strong></span>
        </div>
        <div class="mod-track" dir="ltr">
          <span style="width:{bw:.1f}%;background:{bar_col};"></span>
        </div>
      </div>""")

        sm_heading = "النماذج المفضلة" if is_ar else "Your model lineup"
        sm_sub = (
            f"من أصل <bdi dir='ltr'>{fmt_int(labeled_n)}</bdi> خطوة مسجّلة بالاسم منذ {labeled_since}"
            if (is_ar and unlabeled_n > 0 and labeled_since) else
            (
                f"Across {fmt_int(labeled_n)} labeled turns (model logs started {labeled_since})"
                if (not is_ar and unlabeled_n > 0 and labeled_since) else
                (f"حسب <bdi dir='ltr'>{fmt_int(labeled_n)}</bdi> خطوة مسجّلة" if is_ar else f"Across {fmt_int(labeled_n)} labeled turns")
            )
        )
        foot_left_val = html.escape(m_main.get("name") or over_name)
        foot_right_val = html.escape(m_sub.get("name") or over_name)
        foot_left_lbl = (
            f"اختياري في المحادثات (<bdi dir='ltr'>{m_main.get('pct', 0)}%</bdi>)"
            if is_ar else
            f"Your main-chat pick ({m_main.get('pct', 0)}%)"
        )
        foot_right_lbl = (
            f"وقود الوكلاء الفرعيين (<bdi dir='ltr'>{m_sub.get('pct', 0)}%</bdi>)"
            if is_ar else
            f"Subagent workhorse ({m_sub.get('pct', 0)}%)"
        )
        s_models_html = f"""
<section class="slide sm" style="background:{theme['s1_bg']};color:{theme['s1_fg']};">
  <div class="aurora" style="background:radial-gradient(ellipse 80% 48% at 82% 28%, {theme['accent_warm']}2E, transparent 62%), radial-gradient(ellipse 80% 50% at 18% 72%, {theme['accent']}30, transparent 62%);"></div>
  {topographic_svg(w, h, theme['s1_contour'], '', 0.22, 0.25, 11, 4.2)}
  <div class="grain"></div>
  {slide_header_html(5, total_slides, theme, light=False, mark_color=theme['s1_fg'])}
  <div class="sm-body">
    <h2 class="s-h2">{sm_heading}</h2>
    <p class="sm-sub" style="color:{theme['s1_muted']};">{sm_sub}</p>

    <div class="mod-plaques">
      <div class="plaque base">
        <div class="pq-top">
          <span class="pq-lbl" style="color:{theme['s1_muted']};">{over_lbl}</span>
          {f'<span class="pq-pct" dir="ltr" style="color:{theme["accent"]};">{over_pct_str}</span>' if over_pct_str else ''}
        </div>
        <div class="pq-name" dir="ltr">{html.escape(over_name)}</div>
        <div class="pq-sub" style="color:{theme['s1_muted']};">{over_sub}</div>
      </div>

      <div class="plaque crush" style="border-color:{theme['accent_warm']}66;background:linear-gradient(145deg, {theme['accent_warm']}18 0%, rgba(255,255,255,0.03) 100%);">
        <div class="pq-top">
          <span class="pq-lbl" style="color:{theme['accent_warm']};">{rec_lbl}</span>
          <span class="pq-pct" dir="ltr" style="color:{theme['accent_warm']};">{rec_pct_str}</span>
        </div>
        <div class="pq-name" dir="ltr">{html.escape(rec_name)}</div>
        <div class="pq-sub" style="color:{theme['s1_muted']};">{rec_sub}</div>
      </div>
    </div>

    <div class="mod-list">
      {''.join(m_rows)}
    </div>
  </div>
  <footer class="s-foot dark-rule">
    <div class="s-foot-col">
      <span class="foot-label" style="color:{theme['s1_muted']};">{foot_left_lbl}</span>
      <span class="foot-val" dir="ltr">{foot_left_val}</span>
    </div>
    <div class="s-foot-col end">
      <span class="foot-label" style="color:{theme['s1_muted']};">{foot_right_lbl}</span>
      <span class="foot-val" dir="ltr">{foot_right_val}</span>
    </div>
  </footer>
</section>"""

    # --- SLIDE 06/07: PROMPT DNA (Collectible Trading Card) ---
    s6_heading = "كيف أتحدث مع الوكيل؟" if is_ar else "Your prompt DNA"
    lang_note = (
        "حتى عندما يكون المحتوى النهائي بالعربية"
        if (is_ar and en_pct > 65) else
        ("Even when creating Arabic content" if (en_pct > 65 and ar_pct > 5) else ("توزيع لغة الطلبات" if is_ar else "Language distribution across prompts"))
    )
    dd_val = f"{fmt_int(ps.get('double_dot_total', 0))}×"
    dd_sub = (
        f"علامة «..» ظهرت في {ps.get('double_dot_pct', 0)}% من طلباتي"
        if is_ar else
        f"\"..\" appeared in {ps.get('double_dot_pct', 0)}% of prompts"
    )
    s6_html = f"""
<section class="slide s6" style="background:{theme['s6_bg']};color:{theme['s6_fg']};">
  <div class="grain light"></div>
  {slide_header_html(dna_idx, total_slides, theme, light=True, mark_color=theme['s6_fg'])}
  <div class="s6-body">
    <h2 class="s-h2 center">{s6_heading}</h2>

    <div class="dna-card" style="background:{theme['s6_card_bg']};border:1px solid {theme['s6_card_border']};color:{theme['s6_card_fg']};">
      {topographic_svg(860, 1100, 'rgba(255,255,255,0.065)', '', 0.85, 0.16, 10, 3.1)}
      <div class="dna-inner">
        <div class="dna-top">
          <div class="dna-brand">
            {brand_mark_svg(theme['id'], theme['accent'], 34)}
            <span dir="ltr">PROMPT DNA · {year}</span>
          </div>
          <span class="dna-code" dir="ltr">#{fmt_int(tot['prompts'])}</span>
        </div>

        <div class="dna-arch">
          <div class="dna-arch-title">{arch_title}</div>
          <p class="dna-arch-desc" style="color:{theme['s6_card_muted']};">{arch_desc}</p>
        </div>

        <div class="dna-lang">
          <div class="dna-lang-head">
            <span>{'لغة المحادثة' if is_ar else 'Prompt language'}</span>
            <span dir="ltr" style="color:{theme['accent']};font-weight:700;">{en_pct}% EN · {ar_pct}% AR</span>
          </div>
          <div class="dna-lang-bar" dir="ltr">
            <span style="width:{en_pct:.1f}%;background:{theme['accent']};"></span>
            <span style="width:{max(2.0, ar_pct):.1f}%;background:{theme['accent_warm']};"></span>
            <span style="width:{mix_pct:.1f}%;background:rgba(255,255,255,0.28);"></span>
          </div>
          <div class="dna-lang-note" style="color:{theme['s6_card_muted']};">{lang_note}</div>
        </div>

        <div class="dna-rows">
          <div class="dna-row">
            <div>
              <div class="dr-lbl">{'الوسيط لطول الطلب' if is_ar else 'Median prompt length'}</div>
              <div class="dr-sub" style="color:{theme['s6_card_muted']};">{f'المتوسط {ps["avg_words"]} كلمة · الأطول {ps["max_words"]}' if is_ar else f'Avg {ps["avg_words"]} words · Max {ps["max_words"]}'}</div>
            </div>
            <div class="dr-val">{f'<bdi dir="ltr">{int(round(ps["median_words"]))}</bdi> <small>كلمة</small>' if is_ar else f'{int(round(ps["median_words"]))} <small>words</small>'}</div>
          </div>

          <div class="dna-row">
            <div>
              <div class="dr-lbl">{'العادة الكتابية الأبرز' if is_ar else 'Signature punctuation'}</div>
              <div class="dr-sub" style="color:{theme['s6_card_muted']};">{dd_sub}</div>
            </div>
            <div class="dr-val" dir="ltr">{dd_val}</div>
          </div>

          <div class="dna-row last">
            <div>
              <div class="dr-lbl">{'التوجيه مقابل الشكر' if is_ar else 'Steering vs. thanking'}</div>
              <div class="dr-sub" style="color:{theme['s6_card_muted']};">{f'{corr_pct}% تعديل مقابل {polite_pct}% شكر' if is_ar else f'{corr_pct}% corrections vs {polite_pct}% thanks'}</div>
            </div>
            <div class="dr-val" dir="ltr">{corr_ratio}×</div>
          </div>
        </div>
      </div>
    </div>
  </div>
  <footer class="s6-foot" style="color:{theme['s6_muted']};">
    <span dir="ltr">{footer_handle or html.escape(header_brand_slug(theme))}</span>
    <span>{f'<bdi dir="ltr">{fmt_int(tot["user_words_typed"])}</bdi> كلمة مكتوبة' if is_ar else f'{fmt_int(tot["user_words_typed"])} words typed'}</span>
  </footer>
</section>"""

    # --- SLIDE 07: THE THERMAL RECEIPT (Keepsake Finale) ---
    top_day_str = (
        f"{DOW_FULL_AR.get(peak_dow, peak_dow)} ({dow.get(peak_dow, 0)})"
        if is_ar else
        f"{DOW_FULL_EN.get(peak_dow, peak_dow).upper()} ({dow.get(peak_dow, 0)})"
    )
    receipt_sections = [
        [
            ("الفترة" if is_ar else "PERIOD", date_label, not is_ar),
            ("أيام النشاط" if is_ar else "ACTIVE DAYS", f"{active_days} / {cal_days}", True),
            ("أطول سلسلة" if is_ar else "LONGEST STREAK", f"{streak_days} {'يوم' if is_ar else 'DAYS'}", not is_ar),
        ],
        [
            ("المحادثات" if is_ar else "CHATS OPENED", fmt_int(tot["interactive_sessions"]), True),
            ("الوكلاء الفرعيون" if is_ar else "SUBAGENTS SPAWNED", fmt_int(tot["subagent_sessions"]), True),
            ("الطلبات المكتوبة" if is_ar else "PROMPTS TYPED", fmt_int(tot["prompts"]), True),
            ("خطوات الوكيل" if is_ar else "AGENT TURNS", fmt_int(tot["agent_turns"]), True),
            ("استدعاء الأدوات" if is_ar else "TOOL CALLS", fmt_int(tot["tool_calls"]), True),
            ("أوامر الـ Terminal" if is_ar else "TERMINAL COMMANDS", fmt_int(term_cmds), True),
            ("ملفات عُدّلت أو أُنشئت" if is_ar else "FILES TOUCHED", fmt_int(files_touched), True),
        ],
        [
            ("مدخلات جديدة" if is_ar else "FRESH INPUT", fmt_tokens(fresh_tok), True),
            ("قراءة من الـ Cache" if is_ar else "CACHE READS", f"{fmt_tokens(cache_tok)} ({cache_pct}%)", True),
            ("المخرجات" if is_ar else "OUTPUT TOKENS", fmt_tokens(out_tok), True),
            ("الكلمات المولّدة" if is_ar else "EST. OUTPUT WORDS", f"~{fmt_tokens(out_words)}", True),
        ],
    ]
    rec_rows = []
    for sec in receipt_sections:
        for k, v, is_ltr_mono in sec:
            v_cls = "r-v mono" if is_ltr_mono else "r-v ar-val"
            v_dir = ' dir="ltr"' if is_ltr_mono else ""
            rec_rows.append(
                f'<div class="r-line">'
                f'<span class="r-k">{k}</span>'
                f'<span class="r-dots"></span>'
                f'<span class="{v_cls}"{v_dir}>{v}</span>'
                f'</div>'
            )
        rec_rows.append('<div class="r-dash"></div>')

    rec_tail = [
        ("ساعة الذروة" if is_ar else "PEAK HOUR", fmt_hour_en(peak_hr), True),
        ("أكثر يوم نشاطاً" if is_ar else "TOP DAY", top_day_str, not is_ar),
        ("لغة الطلبات" if is_ar else "LANGUAGE", f"{en_pct}% EN / {ar_pct}% AR", True),
    ]
    if has_models and top_mod_receipt:
        rec_tail.append(("النموذج الأول" if is_ar else "TOP MODEL", top_mod_receipt, True))
        if rec_mod_receipt and rec_mod_receipt.lower() != top_mod_receipt.lower():
            rec_tail.append(("هوس آخر السنة" if is_ar else "NOV-DEC CRUSH", rec_mod_receipt, True))
    rec_tail.append(("النمط" if is_ar else "ARCHETYPE", arch_title, not is_ar))
    tail_rows = []
    for k, v, is_ltr_mono in rec_tail:
        v_cls = "r-v mono" if is_ltr_mono else "r-v ar-val"
        v_dir = ' dir="ltr"' if is_ltr_mono else ""
        tail_rows.append(
            f'<div class="r-line">'
            f'<span class="r-k">{k}</span>'
            f'<span class="r-dots"></span>'
            f'<span class="{v_cls}"{v_dir}>{v}</span>'
            f'</div>'
        )
    tail_html = "".join(tail_rows)

    s7_html = f"""
<section class="slide s7" style="background:{theme['s7_bg']};color:{theme['s1_fg']};">
  <div class="aurora" style="background:{theme['s7_aurora']};"></div>
  <div class="grain"></div>
  {slide_header_html(rec_idx, total_slides, theme, light=False, mark_color=theme['s1_fg'])}
  <div class="s7-body">
    <div class="receipt-wrap">
      {zigzag_svg(theme['s7_paper'], flip=False)}
      <div class="receipt-paper" style="background:{theme['s7_paper']};color:{theme['s7_ink']};">
        <div class="r-head">
          <div class="r-brand">
            {brand_mark_svg(theme['id'], theme['s7_ink'], 34)}
            <span dir="ltr">{html.escape(header_brand_slug(theme).upper())}</span>
          </div>
          <div class="r-sub" style="color:{theme['s7_ink_muted']};" dir="ltr">EDITION {year} · LOCAL AUDIT</div>
        </div>
        <div class="r-double"></div>
        {''.join(rec_rows)}
        <div class="r-total">
          <span>{'إجمالي التوكنز' if is_ar else 'TOTAL TOKENS'}</span>
          <span dir="ltr" style="color:{theme['s7_stamp']};">{fmt_tokens(total_tok)}</span>
        </div>
        <div class="r-double"></div>
        {tail_html}
        <div class="r-dash"></div>
        <div class="r-bar">
          {barcode_svg(f"{theme['id']}{total_tok}{year}", theme['s7_ink'], 500, 46 if is_car else 58)}
          <div class="r-foot-txt" style="color:{theme['s7_ink_muted']};">
            {'تحليل محلي بالكامل · لم تُرفع أي بيانات' if is_ar else '100% LOCAL SCAN · ZERO DATA UPLOADED'}
          </div>
          {f'<div class="r-handle" style="color:{theme["s7_stamp"]};" dir="ltr">{footer_handle}</div>' if footer_handle else ''}
        </div>
      </div>
      {zigzag_svg(theme['s7_paper'], flip=True)}
    </div>
  </div>
</section>"""

    out_slides = [
        {"slug": "slide-01-cover", "html": s1_html},
        {"slug": "slide-02-scale", "html": s2_html},
        {"slug": "slide-03-night-shift", "html": s3_html},
        {"slug": "slide-04-subagents", "html": s4_html},
        {"slug": "slide-05-tasks", "html": s5_html},
    ]
    if has_models:
        out_slides.append({"slug": "slide-06-models", "html": s_models_html})
        out_slides.append({"slug": "slide-07-prompt-dna", "html": s6_html})
        out_slides.append({"slug": "slide-08-receipt", "html": s7_html})
    else:
        out_slides.append({"slug": "slide-06-prompt-dna", "html": s6_html})
        out_slides.append({"slug": "slide-07-receipt", "html": s7_html})
    return out_slides


def build_shared_css(theme: Dict[str, Any], lang: str, fmt: str) -> str:
    is_ar = lang == "ar"
    is_car = fmt == "carousel"
    w, h = (1080, 1350) if is_car else (1080, 1920)
    f_disp = theme["font_display_ar"] if is_ar else theme["font_display_en"]
    f_body = theme["font_body_ar"] if is_ar else theme["font_body_en"]
    f_mono = theme["font_mono"]
    # Always use the crisp Latin display face for monumental digits (e.g. 2026, 982M, 9:00 PM)
    f_num = theme["font_display_en"]

    return f"""
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  :root {{
    --w: {w}px;
    --h: {h}px;
    --f-disp: {f_disp};
    --f-body: {f_body};
    --f-num: {f_num};
    --f-mono: {f_mono};
    --accent: {theme['accent']};
  }}
  .slide {{
    width: var(--w);
    height: var(--h);
    position: relative;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: {'52px 76px 56px' if is_car else '72px 88px 80px'};
    font-family: var(--f-body);
    font-variant-numeric: tabular-nums;
    -webkit-font-smoothing: antialiased;
    text-rendering: geometricPrecision;
  }}
  .aurora {{
    position: absolute; inset: 0; pointer-events: none; z-index: 0;
  }}
  .topo-bg {{
    position: absolute; inset: 0; width: 100%; height: 100%;
    pointer-events: none; z-index: 0;
  }}
  .grain {{
    position: absolute; inset: 0; pointer-events: none; z-index: 1;
    opacity: 0.05;
    background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 240 240' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.88' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
    background-size: 240px 240px;
  }}
  .grain.light {{ opacity: 0.032; }}
  .slide > header, .slide > div:not(.aurora):not(.grain), .slide > footer {{
    position: relative; z-index: 2;
  }}

  /* Top story bar */
  .s-head {{ display: flex; flex-direction: column; gap: 26px; }}
  .story-progress {{
    display: flex; gap: 10px; width: 100%;
  }}
  .story-progress .seg {{
    flex: 1; height: 4px; border-radius: 99px;
    background: rgba(255,255,255,0.20);
  }}
  .story-progress .seg.done,
  .story-progress .seg.active {{ background: rgba(255,255,255,0.92); }}
  .story-progress.light .seg {{ background: rgba(12,15,24,0.14); }}
  .story-progress.light .seg.done,
  .story-progress.light .seg.active {{ background: rgba(12,15,24,0.86); }}
  .s-head-row {{
    display: flex; align-items: center; justify-content: space-between;
  }}
  .brand-lockup {{
    display: flex; align-items: center; gap: 14px;
  }}
  .brand-name {{
    font-family: var(--f-num);
    font-size: 27px; font-weight: 600; letter-spacing: -0.02em;
  }}
  .slide-num {{
    font-family: var(--f-num);
    font-size: 22px; font-weight: 500; opacity: 0.62;
  }}

  /* Shared typography */
  .s-pre {{
    font-size: {'27px' if is_car else '31px'};
    font-weight: 500;
    margin-bottom: {'14px' if is_car else '20px'};
  }}
  .s-h2 {{
    font-family: var(--f-disp);
    font-size: {'58px' if is_car else '70px'};
    font-weight: 700;
    line-height: {1.22 if is_ar else 1.04};
    letter-spacing: {'0' if is_ar else '-0.035em'};
    text-wrap: balance;
  }}
  .s-h2.center {{ text-align: center; }}
  .dark-rule {{ border-top: 1px solid rgba(255,255,255,0.14); }}
  .dark-b {{ border-color: rgba(255,255,255,0.14) !important; }}

  /* Slide 01: Cover (Seamless embedded sculptural emblem + bold anchored title) */
  .s-head-row.cover-only {{ justify-content: flex-end; }}
  .s1-emblem-stage {{
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: {'8px 0 0' if is_car else '36px 0 12px'};
  }}
  .cover-emblem {{
    width: {'430px' if is_car else '620px'};
    height: {'430px' if is_car else '620px'};
    display: block;
    filter: drop-shadow(0 36px 90px rgba(0, 0, 0, 0.48));
  }}
  .cover-emblem.cursor {{
    width: {'370px' if is_car else '520px'};
    height: {'410px' if is_car else '580px'};
  }}
  .s1-hero {{
    padding: {'0 0 18px' if is_car else '0 0 42px'};
  }}
  .s1-prefix {{
    font-family: var(--f-disp);
    font-size: {'46px' if is_car else '58px'};
    font-weight: 600;
    line-height: 1.05;
    letter-spacing: -0.025em;
    color: rgba(247, 248, 252, 0.80);
    margin-bottom: {'8px' if is_car else '12px'};
  }}
  .s1-year {{
    font-family: var(--f-num);
    font-size: {'245px' if is_car else '308px'};
    font-weight: 700;
    line-height: 0.88;
    letter-spacing: -0.06em;
    background: linear-gradient(180deg, #FFFFFF 12%, rgba(226,234,252,0.78) 68%, rgba(168,192,248,0.52) 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    text-align: {'right' if is_ar else 'left'};
  }}
  .s1-wrapped {{
    font-family: var(--f-disp);
    font-size: {'86px' if is_car else '108px'};
    font-weight: 700;
    line-height: 1.05;
    letter-spacing: -0.03em;
    margin-top: {'12px' if is_car else '18px'};
  }}
  .s1-wrapped.ar-title {{
    font-size: {'78px' if is_car else '96px'};
    letter-spacing: 0;
    line-height: 1.2;
  }}
  .s1-lead {{
    font-size: {'29px' if is_car else '34px'};
    font-weight: 400;
    line-height: 1.5;
    max-width: 780px;
    margin-top: {'24px' if is_car else '34px'};
  }}
  .s-foot {{
    padding-top: {'28px' if is_car else '36px'};
    display: flex; justify-content: space-between; align-items: flex-end; gap: 32px;
  }}
  .s-foot-col {{ display: flex; flex-direction: column; gap: 8px; }}
  .s-foot-col.end {{ align-items: flex-end; text-align: {'left' if is_ar else 'right'}; }}
  .foot-label {{ font-size: 21px; font-weight: 500; }}
  .foot-val {{ font-size: 25px; font-weight: 600; }}

  /* Slide 02: Scale */
  .s2-body {{ margin: auto 0; }}
  .s2-mega {{
    font-family: var(--f-num);
    font-size: {'212px' if is_car else '262px'};
    font-weight: 700;
    line-height: 0.92;
    letter-spacing: -0.055em;
    text-align: {'right' if is_ar else 'left'};
  }}
  .s2-mega.compact {{
    font-size: {'176px' if is_car else '214px'};
  }}
  .s2-unit {{
    font-family: var(--f-disp);
    font-size: {'42px' if is_car else '52px'};
    font-weight: 600;
    margin-top: {'14px' if is_car else '22px'};
    letter-spacing: {'0' if is_ar else '-0.02em'};
  }}
  .cache-block {{
    margin-top: {'46px' if is_car else '84px'};
    padding-top: {'30px' if is_car else '42px'};
  }}
  .cache-head {{
    display: flex; justify-content: space-between; align-items: baseline;
    font-size: {'24px' if is_car else '27px'}; font-weight: 600;
    margin-bottom: 20px;
  }}
  .cache-bar {{
    height: {'26px' if is_car else '34px'};
    border-radius: 6px;
    overflow: hidden;
    display: flex; gap: 3px;
  }}
  .cache-bar span {{ display: block; height: 100%; border-radius: 3px; }}
  .cache-legend {{
    display: flex; justify-content: space-between; gap: 20px;
    margin-top: {'24px' if is_car else '32px'};
  }}
  .cl-item {{
    display: flex; flex-direction: column; gap: 6px;
    font-size: {'22px' if is_car else '24px'};
  }}
  .cl-item .dot {{
    width: 14px; height: 14px; border-radius: 3px; display: inline-block; margin-bottom: 2px;
  }}
  .cl-item strong {{
    font-family: var(--f-num);
    font-size: {'30px' if is_car else '34px'}; font-weight: 700;
    text-align: {'right' if is_ar else 'left'};
  }}
  .cache-note {{
    margin-top: {'22px' if is_car else '32px'};
    font-size: {'22px' if is_car else '25px'};
  }}
  .s-trio {{
    padding-top: {'28px' if is_car else '38px'};
    display: grid; grid-template-columns: repeat(3, 1fr);
  }}
  .trio-cell {{
    display: flex; flex-direction: column; gap: 8px;
    padding: 0 18px;
  }}
  .trio-cell:first-child {{ padding-inline-start: 0; }}
  .trio-cell:last-child {{ padding-inline-end: 0; }}
  .trio-cell.mid {{
    border-inline-start: 1px solid;
    border-inline-end: 1px solid;
  }}
  .trio-num {{
    font-family: var(--f-num);
    font-size: {'46px' if is_car else '56px'};
    font-weight: 700; letter-spacing: -0.03em; line-height: 1.05;
    text-align: {'right' if is_ar else 'left'};
  }}
  .trio-num.sm {{ font-size: {'36px' if is_car else '44px'}; }}
  .trio-lbl {{ font-size: {'20px' if is_car else '23px'}; font-weight: 500; }}

  /* Slide 03: Night Shift */
  .s3-body {{ margin: auto 0; }}
  .s3-hour {{
    font-family: var(--f-num);
    font-size: {'132px' if is_car else '168px'};
    font-weight: 700; line-height: 0.96; letter-spacing: -0.045em;
    text-align: {'right' if is_ar else 'left'};
  }}
  .s3-sub {{
    font-size: {'24px' if is_car else ('28px' if is_ar else '26px')};
    line-height: 1.5; margin-top: {'14px' if is_car else '22px'};
    max-width: 904px;
    text-wrap: balance;
  }}
  .s3-sub strong {{ color: #FFFFFF; font-weight: 700; }}
  .circ-wrap {{ margin-top: {'34px' if is_car else '62px'}; }}
  .dow-wrap {{
    margin-top: {'28px' if is_car else '54px'};
    display: grid; grid-template-columns: repeat(7, 1fr); gap: 18px;
    align-items: end;
  }}
  .dow-col {{ display: flex; flex-direction: column; align-items: center; gap: 10px; }}
  .dow-val {{ font-family: var(--f-num); font-size: 20px; font-weight: 600; }}
  .dow-track {{
    width: 100%; height: {'88px' if is_car else '124px'};
    background: rgba(255,255,255,0.06); border-radius: 6px;
    display: flex; align-items: flex-end; overflow: hidden;
  }}
  .dow-track span {{ display: block; width: 100%; border-radius: 6px 6px 2px 2px; }}
  .dow-lbl {{ font-size: 21px; font-weight: 600; }}

  /* Slide 04: Subagents */
  .s4-body {{ margin: auto 0; }}
  .s4-desc {{
    font-size: {'25px' if is_car else '29px'}; line-height: 1.5;
    margin-top: {'12px' if is_car else '18px'};
    text-wrap: balance;
  }}
  .s4-desc strong {{ color: #FFFFFF; font-weight: 700; }}
  .ratio-pair {{
    margin-top: {'30px' if is_car else '52px'};
    display: flex; align-items: center; justify-content: center; gap: 52px;
  }}
  .rp-box {{ text-align: center; }}
  .rp-num {{
    font-family: var(--f-num);
    font-size: {'110px' if is_car else '142px'};
    font-weight: 700; line-height: 0.95; letter-spacing: -0.05em;
  }}
  .rp-lbl {{ font-size: {'22px' if is_car else '25px'}; font-weight: 500; margin-top: 8px; }}
  .rp-arrow {{ font-size: 62px; font-weight: 400; margin-bottom: 34px; opacity: 0.6; }}
  .const-wrap {{ margin: {'14px 0 18px' if is_car else '24px 0 36px'}; }}
  .splits-wrap {{ display: flex; flex-direction: column; gap: {'20px' if is_car else '28px'}; }}
  .split-top {{
    display: flex; justify-content: space-between; align-items: baseline;
    font-size: {'23px' if is_car else '26px'}; font-weight: 600; margin-bottom: 10px;
  }}
  .split-meta {{ font-size: {'20px' if is_car else '23px'}; font-weight: 500; }}
  .split-bar {{
    height: {'14px' if is_car else '18px'}; border-radius: 4px;
    overflow: hidden; display: flex; gap: 3px;
  }}
  .split-bar span {{ display: block; height: 100%; border-radius: 3px; }}
  .s4-grid {{
    padding-top: {'26px' if is_car else '36px'};
    display: grid; grid-template-columns: repeat(2, 1fr);
    gap: {'20px 36px' if is_car else '30px 44px'};
  }}
  .g-num {{
    font-family: var(--f-num);
    font-size: {'42px' if is_car else '52px'};
    font-weight: 700; letter-spacing: -0.03em; line-height: 1.05;
    text-align: {'right' if is_ar else 'left'};
  }}
  .g-lbl {{ font-size: {'20px' if is_car else '23px'}; font-weight: 500; margin-top: 4px; }}

  /* Slide 05: Tasks */
  .s5-body {{ margin: auto 0; }}
  .s5-sub {{
    font-size: {'25px' if is_car else '30px'};
    margin-top: {'10px' if is_car else '16px'};
  }}
  .tasks-list {{
    margin-top: {'36px' if is_car else '68px'};
    display: flex; flex-direction: column;
    gap: {'30px' if is_car else '48px'};
  }}
  .task-row {{
    padding-top: {'24px' if is_car else '36px'};
    border-top: 1px solid rgba(255,255,255,0.18);
  }}
  .task-top {{
    display: flex; justify-content: space-between; align-items: flex-start; gap: 24px;
  }}
  .task-name {{
    font-size: {'31px' if is_car else '37px'}; font-weight: 700; line-height: 1.25;
  }}
  .task-desc {{ font-size: {'21px' if is_car else '24px'}; margin-top: 4px; }}
  .task-pct {{
    font-family: var(--f-num);
    font-size: {'46px' if is_car else '58px'}; font-weight: 700;
    letter-spacing: -0.035em; line-height: 1.0; white-space: nowrap;
  }}
  .task-bar-bg {{
    height: {'12px' if is_car else '15px'};
    border-radius: 99px; overflow: hidden;
    margin-top: {'14px' if is_car else '20px'};
  }}
  .task-bar-fill {{ display: block; height: 100%; border-radius: 99px; }}
  .task-meta {{
    display: flex; justify-content: space-between;
    font-size: {'20px' if is_car else '23px'}; font-weight: 500;
    margin-top: 10px;
  }}
  .s5-foot {{
    border-top: 1px solid rgba(255,255,255,0.22);
    padding-top: {'24px' if is_car else '36px'};
  }}
  .s5-callout {{
    font-size: {'25px' if is_car else '30px'};
    font-weight: 500; line-height: 1.5;
  }}

  /* Slide 06: Favorite Models */
  .sm-body {{ margin: auto 0; }}
  .sm-sub {{
    font-size: {'23px' if is_car else '27px'};
    margin-top: {'10px' if is_car else '14px'};
  }}
  .mod-plaques {{
    margin-top: {'26px' if is_car else '48px'};
    display: flex; flex-direction: column;
    gap: {'18px' if is_car else '26px'};
  }}
  .plaque {{
    border-radius: 24px;
    padding: {'26px 34px' if is_car else '40px 44px'};
    border: 1px solid rgba(255,255,255,0.13);
    background: rgba(255,255,255,0.035);
  }}
  .pq-top {{
    display: flex; justify-content: space-between; align-items: baseline; gap: 16px;
  }}
  .pq-lbl {{
    font-size: {'20px' if is_car else '22px'};
    font-weight: 700;
    letter-spacing: {'0' if is_ar else '0.02em'};
  }}
  .pq-pct {{
    font-family: var(--f-num);
    font-size: {'30px' if is_car else '36px'};
    font-weight: 700;
  }}
  .pq-name {{
    font-family: var(--f-num);
    font-size: {'54px' if is_car else '66px'};
    font-weight: 700;
    line-height: 1.06;
    letter-spacing: -0.035em;
    margin-top: {'8px' if is_car else '14px'};
    text-align: {'right' if is_ar else 'left'};
  }}
  .pq-sub {{
    font-size: {'20px' if is_car else '24px'};
    line-height: 1.45;
    margin-top: {'8px' if is_car else '12px'};
  }}
  .mod-list {{
    margin-top: {'26px' if is_car else '52px'};
    display: flex; flex-direction: column;
    gap: {'16px' if is_car else '26px'};
  }}
  .mod-top {{
    display: flex; justify-content: space-between; align-items: baseline; gap: 14px;
    margin-bottom: 8px;
  }}
  .mod-name {{
    font-family: var(--f-num);
    font-size: {'21px' if is_car else '25px'};
    font-weight: 600;
  }}
  .mod-stat {{
    font-size: {'18px' if is_car else '21px'};
    color: rgba(244,246,252,0.68);
    white-space: nowrap;
  }}
  .mod-stat strong {{ color: #FFFFFF; font-family: var(--f-num); font-weight: 700; }}
  .mod-track {{
    height: {'10px' if is_car else '13px'};
    border-radius: 99px;
    background: rgba(255,255,255,0.10);
    overflow: hidden;
  }}
  .mod-track span {{ display: block; height: 100%; border-radius: 99px; }}

  /* Slide 07: Prompt DNA collectible card */
  .s6-body {{
    margin: auto 0;
    display: flex; flex-direction: column; align-items: center;
    gap: {'28px' if is_car else '48px'};
  }}
  .dna-card {{
    width: 100%;
    border-radius: 36px;
    position: relative; overflow: hidden;
    padding: {'44px 52px' if is_car else '62px 64px'};
    box-shadow:
      0 38px 80px rgba(10, 14, 28, 0.24),
      0 8px 24px rgba(10, 14, 28, 0.12),
      inset 0 1px 0 rgba(255,255,255,0.22);
  }}
  .dna-inner {{ position: relative; z-index: 2; }}
  .dna-top {{
    display: flex; justify-content: space-between; align-items: center;
    padding-bottom: {'24px' if is_car else '34px'};
    border-bottom: 1px solid rgba(255,255,255,0.12);
  }}
  .dna-brand {{
    display: flex; align-items: center; gap: 14px;
    font-family: var(--f-mono); font-size: 20px; font-weight: 600;
    letter-spacing: 0.08em; opacity: 0.86;
  }}
  .dna-code {{
    font-family: var(--f-mono); font-size: 20px; opacity: 0.56;
  }}
  .dna-arch {{ padding: {'32px 0' if is_car else '50px 0'}; }}
  .dna-arch-title {{
    font-family: var(--f-disp);
    font-size: {'58px' if is_car else '72px'};
    font-weight: 700; line-height: {1.22 if is_ar else 1.04};
    letter-spacing: {'0' if is_ar else '-0.03em'};
  }}
  .dna-arch-desc {{
    font-size: {'24px' if is_car else '28px'};
    line-height: 1.55; margin-top: {'14px' if is_car else '20px'};
  }}
  .dna-lang {{
    padding: {'24px 0 30px' if is_car else '34px 0 42px'};
    border-top: 1px solid rgba(255,255,255,0.12);
    border-bottom: 1px solid rgba(255,255,255,0.12);
  }}
  .dna-lang-head {{
    display: flex; justify-content: space-between; align-items: baseline;
    font-size: {'23px' if is_car else '26px'}; font-weight: 600; margin-bottom: 14px;
  }}
  .dna-lang-bar {{
    height: 18px; border-radius: 4px; overflow: hidden;
    display: flex; gap: 3px;
  }}
  .dna-lang-bar span {{ display: block; height: 100%; border-radius: 2px; }}
  .dna-lang-note {{ font-size: {'20px' if is_car else '23px'}; margin-top: 12px; }}
  .dna-rows {{ display: flex; flex-direction: column; }}
  .dna-row {{
    display: flex; justify-content: space-between; align-items: center; gap: 24px;
    padding: {'24px 0' if is_car else '34px 0'};
    border-bottom: 1px solid rgba(255,255,255,0.10);
  }}
  .dna-row.last {{ border-bottom: none; padding-bottom: 0; }}
  .dr-lbl {{ font-size: {'25px' if is_car else '29px'}; font-weight: 600; }}
  .dr-sub {{ font-size: {'19px' if is_car else '22px'}; margin-top: 4px; }}
  .dr-val {{
    font-family: var(--f-num);
    font-size: {'46px' if is_car else '58px'}; font-weight: 700;
    letter-spacing: -0.03em; white-space: nowrap;
  }}
  .dr-val small {{ font-family: var(--f-body); font-size: 22px; font-weight: 500; opacity: 0.72; }}
  .s6-foot {{
    display: flex; justify-content: space-between; align-items: center;
    font-size: 23px; font-weight: 500;
  }}

  /* Slide 07: Archival Thermal Paper Receipt */
  .s7-body {{
    margin: auto 0;
    display: flex; align-items: center; justify-content: center;
  }}
  .receipt-wrap {{
    width: 840px;
    filter: drop-shadow(0 38px 72px rgba(0, 0, 0, 0.62));
  }}
  .receipt-paper {{
    padding: {'20px 50px 22px' if is_car else '42px 60px 42px'};
  }}
  .r-head {{ text-align: center; padding-bottom: {'10px' if is_car else '20px'}; }}
  .r-brand {{
    display: inline-flex; align-items: center; gap: 14px;
    font-family: var(--f-num); font-size: {'30px' if is_car else '36px'};
    font-weight: 700; letter-spacing: 0.04em;
  }}
  .r-sub {{
    font-family: var(--f-mono); font-size: {'16px' if is_car else '19px'};
    letter-spacing: 0.14em; margin-top: 8px;
  }}
  .r-double {{
    border-top: 2px solid currentColor;
    border-bottom: 2px solid currentColor;
    height: 6px;
    margin: {'10px 0' if is_car else '18px 0'};
    opacity: 0.82;
  }}
  .r-dash {{
    border-top: 2px dashed rgba(18,21,28,0.22);
    margin: {'10px 0' if is_car else '16px 0'};
  }}
  .r-line {{
    display: flex; align-items: baseline; gap: 12px;
    padding: {'2.5px 0' if is_car else '5.5px 0'};
    font-size: {'18px' if is_car else '22px'};
    line-height: 1.32;
  }}
  .r-k {{ font-weight: 600; white-space: nowrap; }}
  .r-dots {{
    flex: 1; border-bottom: 2px dotted rgba(18,21,28,0.24);
    transform: translateY(-5px); min-width: 18px;
  }}
  .r-v {{
    font-weight: 700; white-space: nowrap;
    font-size: {'18px' if is_car else '22px'};
  }}
  .r-v.mono {{ font-family: var(--f-mono); }}
  .r-v.ar-val {{ font-family: var(--f-body); letter-spacing: 0; }}
  .r-total {{
    display: flex; justify-content: space-between; align-items: baseline;
    padding: {'6px 0' if is_car else '12px 0'};
    font-size: {'30px' if is_car else '38px'}; font-weight: 800;
  }}
  .r-total span[dir='ltr'] {{
    font-family: var(--f-num); font-size: {'40px' if is_car else '52px'};
    letter-spacing: -0.03em;
  }}
  .r-bar {{
    padding-top: {'10px' if is_car else '18px'};
    display: flex; flex-direction: column; align-items: center; gap: 10px;
  }}
  .r-foot-txt {{
    font-family: {'var(--f-body)' if is_ar else 'var(--f-mono)'};
    font-size: {'16px' if is_car else '19px'};
    letter-spacing: {'0' if is_ar else '0.09em'};
    text-align: center;
  }}
  .r-handle {{
    font-family: var(--f-mono);
    font-size: {'17px' if is_car else '20px'};
    font-weight: 700; letter-spacing: 0.04em;
  }}
"""


def render_standalone_slide(slide_html: str, css: str, theme: Dict[str, Any], lang: str, fmt: str, title: str) -> str:
    w, h = (1080, 1350) if fmt == "carousel" else (1080, 1920)
    dir_attr = "rtl" if lang == "ar" else "ltr"
    return f"""<!doctype html>
<html lang="{lang}" dir="{dir_attr}">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width={w}, initial-scale=1"/>
  <title>{html.escape(title)}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com"/>
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>
  <link href="{theme['fonts_link']}" rel="stylesheet"/>
  <style>
    html, body {{ width: {w}px; height: {h}px; margin: 0; padding: 0; overflow: hidden; background: #000; }}
    {css}
  </style>
</head>
<body>
{slide_html}
</body>
</html>"""


def render_interactive_player(slides: List[Dict[str, str]], css: str, theme: Dict[str, Any], lang: str, fmt: str, year: int) -> str:
    w, h = (1080, 1350) if fmt == "carousel" else (1080, 1920)
    dir_attr = "rtl" if lang == "ar" else "ltr"
    is_ar = lang == "ar"
    wrapped_slides = "\n".join(
        f'<div class="deck-item {"is-active" if i == 0 else ""}" data-idx="{i}">{s["html"]}</div>'
        for i, s in enumerate(slides)
    )
    return f"""<!doctype html>
<html lang="{lang}" dir="{dir_attr}">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>{html.escape(theme['name'])} Wrapped {year}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com"/>
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>
  <link href="{theme['fonts_link']}" rel="stylesheet"/>
  <style>
    {css}
    html, body {{
      margin: 0; padding: 0; width: 100%; height: 100dvh;
      background: #05060A; color: #F4F6FA;
      overflow: hidden;
      font-family: var(--f-body);
      display: flex; flex-direction: column; align-items: center; justify-content: center;
    }}
    .player-shell {{
      position: relative;
      display: flex; align-items: center; justify-content: center;
      width: 100%; height: 100%;
    }}
    .stage-frame {{
      position: relative;
      width: {w}px; height: {h}px;
      transform-origin: center center;
      border-radius: 40px;
      overflow: hidden;
      box-shadow: 0 40px 110px rgba(0,0,0,0.78), 0 0 0 1px rgba(255,255,255,0.14);
      user-select: none;
    }}
    .deck-item {{
      position: absolute; inset: 0;
      opacity: 0; pointer-events: none;
      transform: scale(0.985);
      transition: opacity 220ms cubic-bezier(0.22, 1, 0.36, 1),
                  transform 240ms cubic-bezier(0.22, 1, 0.36, 1);
    }}
    .deck-item.is-active {{
      opacity: 1; pointer-events: auto; transform: scale(1);
    }}
    @media (prefers-reduced-motion: reduce) {{
      .deck-item {{ transition: none; transform: none; }}
    }}
    .tap-zone {{
      position: absolute; top: 0; bottom: 0; width: 32%; z-index: 20; cursor: pointer;
    }}
    .tap-prev {{ left: 0; }}
    .tap-next {{ right: 0; }}
    .controls {{
      position: fixed; bottom: 18px; left: 50%; transform: translateX(-50%);
      display: flex; align-items: center; gap: 14px; z-index: 30;
      background: rgba(16,18,26,0.82); backdrop-filter: blur(12px);
      border: 1px solid rgba(255,255,255,0.12);
      border-radius: 999px; padding: 8px 18px;
      font-size: 13px; color: rgba(244,246,250,0.82);
    }}
    .controls button {{
      background: transparent; border: none; color: #FFFFFF;
      font-size: 15px; font-weight: 600; cursor: pointer;
      padding: 4px 10px; border-radius: 999px;
      transition: background-color 160ms ease;
    }}
    .controls button:hover {{ background: rgba(255,255,255,0.12); }}
    .controls .hint {{ opacity: 0.56; font-family: var(--f-mono); font-size: 12px; }}
  </style>
</head>
<body>
  <div class="player-shell">
    <div class="stage-frame" id="stage">
      {wrapped_slides}
      <div class="tap-zone tap-prev" id="tapPrev" title="{'التالي' if is_ar else 'Previous'}"></div>
      <div class="tap-zone tap-next" id="tapNext" title="{'السابق' if is_ar else 'Next'}"></div>
    </div>
  </div>
  <nav class="controls" dir="ltr" aria-label="Story navigation">
    <button id="btnPrev" aria-label="Previous slide">&larr;</button>
    <span class="hint" id="counter">1 / {len(slides)}</span>
    <button id="btnNext" aria-label="Next slide">&rarr;</button>
  </nav>
  <script>
    (function() {{
      const W = {w}, H = {h};
      const isRtl = {'true' if is_ar else 'false'};
      const items = Array.from(document.querySelectorAll('.deck-item'));
      const stage = document.getElementById('stage');
      const counter = document.getElementById('counter');
      let idx = 0;

      function fit() {{
        const padX = 36, padY = 82;
        const s = Math.min((window.innerWidth - padX) / W, (window.innerHeight - padY) / H, 0.55);
        stage.style.transform = 'scale(' + Math.max(0.18, s) + ')';
      }}
      function show(next) {{
        idx = (next + items.length) % items.length;
        items.forEach((el, i) => el.classList.toggle('is-active', i === idx));
        counter.textContent = (idx + 1) + ' / ' + items.length;
      }}
      document.getElementById('btnPrev').addEventListener('click', () => show(idx - 1));
      document.getElementById('btnNext').addEventListener('click', () => show(idx + 1));
      document.getElementById('tapPrev').addEventListener('click', () => show(isRtl ? idx + 1 : idx - 1));
      document.getElementById('tapNext').addEventListener('click', () => show(isRtl ? idx - 1 : idx + 1));
      window.addEventListener('keydown', (e) => {{
        if (e.key === 'ArrowRight' || e.key === ' ') show(isRtl ? idx - 1 : idx + 1);
        else if (e.key === 'ArrowLeft') show(isRtl ? idx + 1 : idx - 1);
        else if (e.key >= '1' && e.key <= String(items.length)) show(Number(e.key) - 1);
      }});
      let touchX = null;
      stage.addEventListener('touchstart', (e) => {{ touchX = e.touches[0].clientX; }}, {{ passive: true }});
      stage.addEventListener('touchend', (e) => {{
        if (touchX === null) return;
        const dx = e.changedTouches[0].clientX - touchX;
        touchX = null;
        if (Math.abs(dx) > 40) show(dx < 0 ? (isRtl ? idx - 1 : idx + 1) : (isRtl ? idx + 1 : idx - 1));
      }});
      window.addEventListener('resize', fit);
      fit();
    }})();
  </script>
</body>
</html>"""


def render_summary_md(data: Dict[str, Any], theme: Dict[str, Any], year: int) -> str:
    m = data["meta"]
    t = data["totals"]
    a = data["activity"]
    ps = data["prompt_style"]
    ac = data["actions"]
    return f"""# {theme['name']} Wrapped {year}

- **Window:** {m['date_start']} to {m['date_end']} ({a['active_days']} active days of {m['calendar_days']})
- **Longest streak:** {a['longest_streak']['days']} consecutive days
- **Interactive chats:** {t['interactive_sessions']:,}
- **Background subagents:** {t['subagent_sessions']:,} ({t['subagent_token_share_pct']}% of tokens, {t['subagent_turn_share_pct']}% of turns)
- **Prompts typed:** {t['prompts']:,} ({t['user_words_typed']:,} words)
- **Agent turns:** {t['agent_turns']:,}
- **Tool calls:** {t['tool_calls']:,}
- **Terminal commands:** {ac['terminal_commands']:,}
- **Files edited / created:** {ac['files_edited']:,} / {ac['files_written']:,}
- **Total tokens processed:** {fmt_tokens(t['total_tokens'])} ({t['total_tokens']:,})
  - Cache reads: {fmt_tokens(t['cache_read_tokens'])} ({t['cache_hit_rate_pct']}% cache hit rate)
  - Fresh input: {fmt_tokens(t['fresh_input_tokens'])}
  - Output: {fmt_tokens(t['output_tokens'])} (~{fmt_tokens(t['estimated_output_words'])} words)
- **Peak hour:** {fmt_hour_en(a['peak_hour'])} ({a['peak_hour_prompts']} prompts)
- **Peak day of week:** {a['peak_dow']}
- **Busiest date:** {a['busiest_date']} ({a['busiest_date_prompts']} prompts)
- **Median prompt:** {ps['median_words']} words (avg {ps['avg_words']}, max {ps['max_words']})
- **Archetype:** {data.get('archetype', 'daily_operator')}
"""


def main() -> None:
    p = argparse.ArgumentParser(description="Generate branded AI Wrapped HTML stories & summary")
    p.add_argument("--input", required=True, help="Path to wrapped_data.json from scan_harnesses.py")
    p.add_argument("--theme", default="auto", choices=["auto", "antigravity", "claude", "codex", "cursor", "combined"])
    p.add_argument("--lang", default="en", choices=["en", "ar"])
    p.add_argument("--format", default="story", choices=["story", "carousel"])
    p.add_argument("--year", type=int, default=2026)
    p.add_argument("--handle", default="", help="Optional subtle footer handle (omitted by default)")
    p.add_argument("--tagline", default="", help="Optional custom lead-in line on Slide 2")
    p.add_argument("--year-fav", default="", help="Optional manual 2026 favorite model override (when logs cover < 1 year)")
    p.add_argument("--year-fav-note", default="", help="Optional subtitle under manual --year-fav model")
    p.add_argument("--recent-label", default="", help="Optional custom label for the Nov-Dec favorite model card")
    p.add_argument("--cover-prefix", default="My", help="Optional cover word above the year (default: 'My'; pass '' to hide)")
    p.add_argument("--out", default="./wrapped-output", help="Output directory")
    args = p.parse_args()

    with open(args.input, encoding="utf-8") as fh:
        data = json.load(fh)

    theme_id = data["meta"].get("primary_harness", "antigravity") if args.theme == "auto" else args.theme
    theme = get_theme(theme_id)
    css = build_shared_css(theme, args.lang, args.format)
    slides = build_slides_html(
        data, theme, args.lang, args.format, args.year, args.handle,
        scale_tagline=args.tagline,
        year_fav=args.year_fav,
        year_fav_note=args.year_fav_note,
        recent_label=args.recent_label,
        cover_prefix=args.cover_prefix,
    )

    slides_dir = os.path.join(args.out, "slides")
    os.makedirs(slides_dir, exist_ok=True)

    for s in slides:
        spath = os.path.join(slides_dir, f"{s['slug']}.html")
        with open(spath, "w", encoding="utf-8") as fh:
            fh.write(render_standalone_slide(s["html"], css, theme, args.lang, args.format, f"{theme['name']} Wrapped {args.year} - {s['slug']}"))

    index_path = os.path.join(args.out, "index.html")
    with open(index_path, "w", encoding="utf-8") as fh:
        fh.write(render_interactive_player(slides, css, theme, args.lang, args.format, args.year))

    md_path = os.path.join(args.out, "summary.md")
    with open(md_path, "w", encoding="utf-8") as fh:
        fh.write(render_summary_md(data, theme, args.year))

    print(f"Generated {len(slides)} slides ({args.format}, {args.lang}, theme={theme['id']}) -> {args.out}")
    print(f"  Interactive deck: {index_path}")


if __name__ == "__main__":
    main()
