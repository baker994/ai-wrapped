"""
Brand-aligned editorial themes and parametric topographic SVG artwork
for AI Wrapped (Antigravity, Claude Code, OpenAI Codex, Cursor, Combined).

Inspired by:
- 2026 Spotify Wrapped: tactile organic topography, soft-focus chrome depth,
  bold monumental typography, deliberate light/dark slide contrast flips.
- 2026 YouTube Recap: collectible trading cards, thermal receipt keepsakes.
- Each AI harness's authentic brand palette & typography.
"""

import math
from typing import Dict, Any

THEMES: Dict[str, Dict[str, Any]] = {
    "antigravity": {
        "id": "antigravity",
        "name": "Antigravity",
        "name_ar": "Antigravity",
        "maker": "Google",
        "fonts_link": (
            "https://fonts.googleapis.com/css2?"
            "family=Space+Grotesk:wght@400;500;600;700&"
            "family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&display=swap"
        ),
        "font_display_en": "'Space Grotesk', 'SF Pro Display', 'Avenir Next', -apple-system, sans-serif",
        "font_body_en": "'Space Grotesk', 'SF Pro Text', -apple-system, sans-serif",
        "font_display_ar": "'IBM Plex Sans Arabic', 'SF Arabic', 'Geeza Pro', -apple-system, sans-serif",
        "font_body_ar": "'IBM Plex Sans Arabic', 'SF Arabic', 'Geeza Pro', -apple-system, sans-serif",
        "font_mono": "'SF Mono', 'JetBrains Mono', ui-monospace, Menlo, monospace",
        "accent": "#4F8EF7",
        "accent_2": "#7C6BFF",
        "accent_3": "#56D3E8",
        "accent_warm": "#F3BE68",
        "accent_soft": "rgba(79, 142, 247, 0.16)",
        # Per-slide distinct surfaces (zero monotony across the 7 stories)
        "s1_bg": "#0A0C12",
        "s1_aurora": (
            "radial-gradient(ellipse 95% 60% at 20% 18%, rgba(79,142,247,0.42), transparent 62%),"
            "radial-gradient(ellipse 80% 55% at 86% 32%, rgba(124,107,255,0.34), transparent 60%),"
            "radial-gradient(ellipse 90% 45% at 50% 92%, rgba(86,211,232,0.22), transparent 58%),"
            "radial-gradient(ellipse 55% 32% at 78% 82%, rgba(243,190,104,0.18), transparent 62%)"
        ),
        "s1_fg": "#F7F8FC",
        "s1_muted": "#9CA6BE",
        "s1_contour": "rgba(182, 206, 255, 0.14)",
        "s1_contour_hi": "rgba(126, 178, 255, 0.28)",
        # Slide 2: Stark Gallery Chalk contrast flip
        "s2_bg": "#F3F5F9",
        "s2_fg": "#0B0E16",
        "s2_muted": "#515A6E",
        "s2_rule": "rgba(11, 14, 22, 0.12)",
        "s2_contour": "rgba(59, 108, 214, 0.085)",
        "s2_bar_cache": "#2F6FED",
        "s2_bar_fresh": "#0B0E16",
        "s2_bar_out": "#E6A23C",
        # Slide 3: Deep Midnight Circadian
        "s3_bg": "#060913",
        "s3_aurora": (
            "radial-gradient(ellipse 70% 55% at 88% 58%, rgba(79,142,247,0.36), transparent 65%),"
            "radial-gradient(ellipse 65% 40% at 75% 70%, rgba(243,190,104,0.16), transparent 60%)"
        ),
        "s3_fg": "#F6F8FC",
        "s3_muted": "#8F9BB5",
        "s3_curve_1": "#4F8EF7",
        "s3_curve_2": "#67E8F9",
        "s3_peak": "#F3BE68",
        # Slide 4: Brushed Dark Titanium
        "s4_bg": "#11141D",
        "s4_surface": "rgba(255,255,255,0.035)",
        "s4_fg": "#F4F6FA",
        "s4_muted": "#98A2B8",
        "s4_rule": "rgba(255,255,255,0.10)",
        "s4_main": "#4F8EF7",
        "s4_sub": "#8B7CFF",
        # Slide 5: Sculptural Sapphire Color-Block
        "s5_bg": "#0E224A",
        "s5_aurora": (
            "radial-gradient(ellipse 90% 65% at 15% 10%, rgba(79,142,247,0.45), transparent 62%),"
            "radial-gradient(ellipse 80% 55% at 90% 90%, rgba(86,211,232,0.22), transparent 60%)"
        ),
        "s5_fg": "#FFFFFF",
        "s5_muted": "#B8CCE8",
        "s5_bar_bg": "rgba(255,255,255,0.14)",
        "s5_bar_fill": "#FFFFFF",
        "s5_contour": "rgba(255,255,255,0.10)",
        # Slide 6: Silver Studio + Collectible Hardware Card
        "s6_bg": "#E9ECF2",
        "s6_fg": "#0C0F17",
        "s6_muted": "#535C70",
        "s6_card_bg": "linear-gradient(155deg, #151925 0%, #0A0C12 62%, #141E36 100%)",
        "s6_card_border": "rgba(180,205,255,0.24)",
        "s6_card_fg": "#F7F8FC",
        "s6_card_muted": "#9CA8C2",
        # Slide 7: Obsidian + Thermal Receipt Paper
        "s7_bg": "#080A10",
        "s7_aurora": (
            "radial-gradient(ellipse 80% 45% at 50% 8%, rgba(79,142,247,0.28), transparent 65%),"
            "radial-gradient(ellipse 75% 40% at 50% 95%, rgba(124,107,255,0.20), transparent 62%)"
        ),
        "s7_paper": "#F9F8F4",
        "s7_ink": "#12151C",
        "s7_ink_muted": "#5B6270",
        "s7_stamp": "#2F6FED",
    },
    "claude": {
        "id": "claude",
        "name": "Claude Code",
        "name_ar": "Claude Code",
        "maker": "Anthropic",
        "fonts_link": (
            "https://fonts.googleapis.com/css2?"
            "family=Newsreader:opsz,wght@6..72,400;6..72,500;6..72,600&"
            "family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&display=swap"
        ),
        "font_display_en": "'Newsreader', 'Georgia', 'Times New Roman', serif",
        "font_body_en": "'SF Pro Text', 'Avenir Next', -apple-system, sans-serif",
        "font_display_ar": "'IBM Plex Sans Arabic', 'SF Arabic', 'Geeza Pro', serif",
        "font_body_ar": "'IBM Plex Sans Arabic', 'SF Arabic', 'Geeza Pro', sans-serif",
        "font_mono": "'SF Mono', ui-monospace, Menlo, monospace",
        "accent": "#D97757",
        "accent_2": "#B85C3E",
        "accent_3": "#E7B08A",
        "accent_warm": "#D97757",
        "accent_soft": "rgba(217, 119, 87, 0.14)",
        "s1_bg": "#1A1714",
        "s1_aurora": (
            "radial-gradient(ellipse 90% 58% at 22% 20%, rgba(217,119,87,0.34), transparent 62%),"
            "radial-gradient(ellipse 75% 50% at 84% 78%, rgba(231,176,138,0.20), transparent 60%)"
        ),
        "s1_fg": "#FAF7F2",
        "s1_muted": "#BDB4A8",
        "s1_contour": "rgba(244, 224, 206, 0.12)",
        "s1_contour_hi": "rgba(217, 119, 87, 0.30)",
        "s2_bg": "#F5F1E8",
        "s2_fg": "#1C1917",
        "s2_muted": "#665E55",
        "s2_rule": "rgba(28, 25, 23, 0.13)",
        "s2_contour": "rgba(217, 119, 87, 0.11)",
        "s2_bar_cache": "#D97757",
        "s2_bar_fresh": "#1C1917",
        "s2_bar_out": "#9E8B76",
        "s3_bg": "#141210",
        "s3_aurora": (
            "radial-gradient(ellipse 75% 55% at 85% 58%, rgba(217,119,87,0.32), transparent 64%),"
            "radial-gradient(ellipse 60% 40% at 25% 80%, rgba(164,124,90,0.14), transparent 60%)"
        ),
        "s3_fg": "#FAF7F2",
        "s3_muted": "#B0A69A",
        "s3_curve_1": "#D97757",
        "s3_curve_2": "#F0B999",
        "s3_peak": "#FAF0E4",
        "s4_bg": "#211D19",
        "s4_surface": "rgba(255,248,240,0.035)",
        "s4_fg": "#FAF7F2",
        "s4_muted": "#B5ABA0",
        "s4_rule": "rgba(255,244,230,0.11)",
        "s4_main": "#D97757",
        "s4_sub": "#E7C4A8",
        "s5_bg": "#B8593A",
        "s5_aurora": (
            "radial-gradient(ellipse 90% 60% at 15% 12%, rgba(242,163,128,0.40), transparent 60%),"
            "radial-gradient(ellipse 80% 55% at 88% 88%, rgba(74,29,15,0.42), transparent 62%)"
        ),
        "s5_fg": "#FFFDF9",
        "s5_muted": "#F8DDD2",
        "s5_bar_bg": "rgba(255,253,249,0.18)",
        "s5_bar_fill": "#FFFDF9",
        "s5_contour": "rgba(255,250,244,0.11)",
        "s6_bg": "#ECE6DA",
        "s6_fg": "#1C1917",
        "s6_muted": "#625A51",
        "s6_card_bg": "linear-gradient(155deg, #25201B 0%, #161310 68%, #2E1F18 100%)",
        "s6_card_border": "rgba(235,180,150,0.26)",
        "s6_card_fg": "#FAF7F2",
        "s6_card_muted": "#BFB4A8",
        "s7_bg": "#15120F",
        "s7_aurora": (
            "radial-gradient(ellipse 80% 45% at 50% 8%, rgba(217,119,87,0.24), transparent 65%)"
        ),
        "s7_paper": "#FBF8F1",
        "s7_ink": "#1C1917",
        "s7_ink_muted": "#6B6258",
        "s7_stamp": "#C66141",
    },
    "codex": {
        "id": "codex",
        "name": "Codex",
        "name_ar": "Codex",
        "maker": "OpenAI",
        "fonts_link": (
            "https://fonts.googleapis.com/css2?"
            "family=Inter:wght@400;500;600;700;800&"
            "family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&display=swap"
        ),
        "font_display_en": "'Inter', 'SF Pro Display', 'Helvetica Neue', sans-serif",
        "font_body_en": "'Inter', 'SF Pro Text', 'Helvetica Neue', sans-serif",
        "font_display_ar": "'IBM Plex Sans Arabic', 'SF Arabic', 'Geeza Pro', sans-serif",
        "font_body_ar": "'IBM Plex Sans Arabic', 'SF Arabic', 'Geeza Pro', sans-serif",
        "font_mono": "'SF Mono', ui-monospace, Menlo, monospace",
        "accent": "#10A37F",
        "accent_2": "#34D399",
        "accent_3": "#A7F3D0",
        "accent_warm": "#E4E4E7",
        "accent_soft": "rgba(16, 163, 127, 0.14)",
        "s1_bg": "#08080A",
        "s1_aurora": (
            "radial-gradient(ellipse 85% 52% at 24% 20%, rgba(16,163,127,0.28), transparent 60%),"
            "radial-gradient(ellipse 75% 48% at 84% 82%, rgba(255,255,255,0.09), transparent 58%)"
        ),
        "s1_fg": "#FAFAFA",
        "s1_muted": "#A1A1AA",
        "s1_contour": "rgba(255, 255, 255, 0.09)",
        "s1_contour_hi": "rgba(16, 163, 127, 0.28)",
        "s2_bg": "#FAFAFA",
        "s2_fg": "#09090B",
        "s2_muted": "#52525B",
        "s2_rule": "rgba(9, 9, 11, 0.12)",
        "s2_contour": "rgba(16, 163, 127, 0.09)",
        "s2_bar_cache": "#09090B",
        "s2_bar_fresh": "#10A37F",
        "s2_bar_out": "#71717A",
        "s3_bg": "#060808",
        "s3_aurora": (
            "radial-gradient(ellipse 75% 55% at 86% 60%, rgba(16,163,127,0.32), transparent 64%)"
        ),
        "s3_fg": "#FAFAFA",
        "s3_muted": "#A1A1AA",
        "s3_curve_1": "#10A37F",
        "s3_curve_2": "#6EE7B7",
        "s3_peak": "#FFFFFF",
        "s4_bg": "#111114",
        "s4_surface": "rgba(255,255,255,0.03)",
        "s4_fg": "#FAFAFA",
        "s4_muted": "#A1A1AA",
        "s4_rule": "rgba(255,255,255,0.10)",
        "s4_main": "#FAFAFA",
        "s4_sub": "#10A37F",
        "s5_bg": "#0B3B30",
        "s5_aurora": (
            "radial-gradient(ellipse 90% 60% at 15% 10%, rgba(16,163,127,0.48), transparent 60%),"
            "radial-gradient(ellipse 70% 50% at 90% 90%, rgba(5,25,20,0.6), transparent 62%)"
        ),
        "s5_fg": "#FFFFFF",
        "s5_muted": "#BBE5D9",
        "s5_bar_bg": "rgba(255,255,255,0.15)",
        "s5_bar_fill": "#FFFFFF",
        "s5_contour": "rgba(255,255,255,0.09)",
        "s6_bg": "#F0F0F2",
        "s6_fg": "#09090B",
        "s6_muted": "#52525B",
        "s6_card_bg": "linear-gradient(155deg, #18181B 0%, #09090B 66%, #0D221D 100%)",
        "s6_card_border": "rgba(255,255,255,0.18)",
        "s6_card_fg": "#FAFAFA",
        "s6_card_muted": "#A1A1AA",
        "s7_bg": "#070709",
        "s7_aurora": (
            "radial-gradient(ellipse 80% 45% at 50% 8%, rgba(16,163,127,0.22), transparent 65%)"
        ),
        "s7_paper": "#FFFFFF",
        "s7_ink": "#09090B",
        "s7_ink_muted": "#52525B",
        "s7_stamp": "#0D8A6A",
    },
    "cursor": {
        "id": "cursor",
        "name": "Cursor",
        "name_ar": "Cursor",
        "maker": "Anysphere",
        "fonts_link": (
            "https://fonts.googleapis.com/css2?"
            "family=Inter:wght@400;500;600;700;800&"
            "family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&display=swap"
        ),
        "font_display_en": "'Inter', 'SF Pro Display', 'Avenir Next', sans-serif",
        "font_body_en": "'Inter', 'SF Pro Text', -apple-system, sans-serif",
        "font_display_ar": "'IBM Plex Sans Arabic', 'SF Arabic', 'Geeza Pro', sans-serif",
        "font_body_ar": "'IBM Plex Sans Arabic', 'SF Arabic', 'Geeza Pro', sans-serif",
        "font_mono": "'SF Mono', ui-monospace, Menlo, monospace",
        "accent": "#9BA8FF",
        "accent_2": "#D4D4D8",
        "accent_3": "#C4B5FD",
        "accent_warm": "#F4F4F5",
        "accent_soft": "rgba(155, 168, 255, 0.14)",
        "s1_bg": "#0A0B0E",
        "s1_aurora": (
            "radial-gradient(ellipse 85% 55% at 75% 22%, rgba(155,168,255,0.28), transparent 60%),"
            "radial-gradient(ellipse 80% 50% at 22% 80%, rgba(212,212,216,0.14), transparent 60%)"
        ),
        "s1_fg": "#F4F4F6",
        "s1_muted": "#9CA3AF",
        "s1_contour": "rgba(220, 224, 240, 0.10)",
        "s1_contour_hi": "rgba(155, 168, 255, 0.28)",
        "s2_bg": "#F2F3F7",
        "s2_fg": "#0C0D12",
        "s2_muted": "#525563",
        "s2_rule": "rgba(12, 13, 18, 0.12)",
        "s2_contour": "rgba(75, 85, 160, 0.08)",
        "s2_bar_cache": "#4B56C4",
        "s2_bar_fresh": "#0C0D12",
        "s2_bar_out": "#94A3B8",
        "s3_bg": "#08090D",
        "s3_aurora": (
            "radial-gradient(ellipse 75% 55% at 86% 60%, rgba(139,149,245,0.32), transparent 64%)"
        ),
        "s3_fg": "#F4F4F6",
        "s3_muted": "#9CA3AF",
        "s3_curve_1": "#8C9BFF",
        "s3_curve_2": "#E4E4E7",
        "s3_peak": "#FFFFFF",
        "s4_bg": "#121318",
        "s4_surface": "rgba(255,255,255,0.035)",
        "s4_fg": "#F4F4F6",
        "s4_muted": "#9CA3AF",
        "s4_rule": "rgba(255,255,255,0.10)",
        "s4_main": "#E4E4E7",
        "s4_sub": "#8C9BFF",
        "s5_bg": "#1C2038",
        "s5_aurora": (
            "radial-gradient(ellipse 90% 60% at 15% 12%, rgba(140,155,255,0.38), transparent 60%),"
            "radial-gradient(ellipse 70% 55% at 90% 90%, rgba(20,22,38,0.6), transparent 62%)"
        ),
        "s5_fg": "#F9FAFB",
        "s5_muted": "#C7CBE2",
        "s5_bar_bg": "rgba(255,255,255,0.15)",
        "s5_bar_fill": "#F4F5FA",
        "s5_contour": "rgba(255,255,255,0.09)",
        "s6_bg": "#EAEBF0",
        "s6_fg": "#0C0D12",
        "s6_muted": "#525563",
        "s6_card_bg": "linear-gradient(155deg, #1B1D26 0%, #0C0D12 64%, #1A1E34 100%)",
        "s6_card_border": "rgba(200,208,245,0.22)",
        "s6_card_fg": "#F4F4F6",
        "s6_card_muted": "#A1A6B8",
        "s7_bg": "#08090C",
        "s7_aurora": (
            "radial-gradient(ellipse 80% 45% at 50% 8%, rgba(140,155,255,0.22), transparent 65%)"
        ),
        "s7_paper": "#F8F8FA",
        "s7_ink": "#0C0D12",
        "s7_ink_muted": "#525563",
        "s7_stamp": "#4B56C4",
    },
}

THEMES["combined"] = dict(
    THEMES["antigravity"],
    id="combined",
    name="AI Stack",
    name_ar="AI Stack",
    maker="Multi-Harness",
)


def get_theme(theme_id: str) -> Dict[str, Any]:
    return THEMES.get((theme_id or "antigravity").lower(), THEMES["antigravity"])


# Official Cursor 2025/2026 geometric cube-arrow path (viewBox 0 0 466.73 532.09)
_CURSOR_PATH = (
    "M457.43 125.94 244.42 2.96a22.13 22.13 0 0 0-22.12 0L9.3 125.94"
    "C3.55 129.26 0 135.4 0 142.05v247.99c0 6.65 3.55 12.79 9.3 16.11"
    "l213.01 122.98a22.13 22.13 0 0 0 22.12 0l213.01-122.98"
    "c5.75-3.32 9.3-9.46 9.3-16.11V142.05c0-6.65-3.55-12.79-9.3-16.11z"
    "m-13.38 26.05L238.42 508.15c-1.39 2.4-5.06 1.42-5.06-1.36V273.58"
    "c0-4.66-2.49-8.97-6.53-11.31L24.87 145.67c-2.4-1.39-1.42-5.06 1.36-5.06"
    "h411.26c5.84 0 9.49 6.33 6.57 11.39h-.01Z"
)

# Official Google Antigravity sculpted arch contour (matched to macOS app icon, viewBox 0 0 256 256)
_ANTIGRAVITY_PATH = (
    "M128 55 "
    "C151 55 164 81 174 114 "
    "C184 148 192 169 203 183 "
    "C209 190 206 198 199 198 "
    "C187 198 175 181 164 160 "
    "C154 141 144 131 128 131 "
    "C112 131 102 141 92 160 "
    "C81 181 69 198 57 198 "
    "C50 198 47 190 53 183 "
    "C64 169 72 148 82 114 "
    "C92 81 105 55 128 55 Z"
)

# Anthropic Claude 2026 asymmetric 11-ray organic hand-cut sunburst (matched to macOS app icon, 0..256)
_CLAUDE_RAYS = [
    # (angle_deg, outer_len, base_half_w, tip_half_w)
    (-114, 83, 5.2, 11.2),  # upper-left thick tall
    (-82, 77, 4.4, 8.8),    # top slightly right
    (-50, 82, 6.2, 12.6),   # upper-right widest
    (-12, 78, 4.6, 8.0),    # right upper
    (15, 76, 5.0, 9.8),     # right lower
    (48, 72, 4.0, 6.8),     # bottom-right
    (73, 75, 4.6, 8.4),     # lower-right
    (102, 77, 4.2, 7.6),    # bottom
    (128, 76, 3.8, 6.8),    # lower-left
    (150, 79, 4.6, 9.2),    # bottom-left wide
    (183, 81, 3.8, 6.4),    # left slender
    (-144, 79, 5.2, 10.6),  # upper-mid-left
]


def _claude_sunburst_polys(fill: str, cx: float = 128.0, cy: float = 128.0, scale: float = 1.0) -> str:
    parts = [f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{24 * scale:.1f}" fill="{fill}"/>']
    for deg, r_out, bw, tw in _CLAUDE_RAYS:
        a = math.radians(deg)
        nx, ny = -math.sin(a), math.cos(a)
        dx, dy = math.cos(a), math.sin(a)
        r_in = 14.0 * scale
        ro = r_out * scale
        ro_cap = (r_out + 4.8) * scale
        bws = bw * scale
        tws = tw * scale
        p1 = (cx + dx * r_in + nx * bws, cy + dy * r_in + ny * bws)
        p2 = (cx + dx * ro + nx * tws, cy + dy * ro + ny * tws)
        p3 = (cx + dx * ro_cap + nx * (tws * 0.42), cy + dy * ro_cap + ny * (tws * 0.42))
        p4 = (cx + dx * ro_cap - nx * (tws * 0.42), cy + dy * ro_cap - ny * (tws * 0.42))
        p5 = (cx + dx * ro - nx * tws, cy + dy * ro - ny * tws)
        p6 = (cx + dx * r_in - nx * bws, cy + dy * r_in - ny * bws)
        pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in (p1, p2, p3, p4, p5, p6))
        parts.append(f'<polygon points="{pts}" fill="{fill}"/>')
    return "".join(parts)


def _openai_blossom_paths(stroke: str, stroke_w: float = 15.0) -> str:
    """Precise 6-petal interlocking OpenAI knot centered at (128,128) in 256x256."""
    # Exact geometric knot built from 6 rotated rounded arcs tangentially wrapping central hexagon
    petals = []
    for i in range(6):
        rot = i * 60
        petals.append(
            f'<path d="M 103 142 L 103 74 A 36 36 0 0 1 169 56 L 195 71" '
            f'fill="none" stroke="{stroke}" stroke-width="{stroke_w:.1f}" '
            f'stroke-linecap="round" stroke-linejoin="round" '
            f'transform="rotate({rot} 128 128)"/>'
        )
    return "".join(petals)


def brand_mark_svg(theme_id: str, color: str = "currentColor", size: int = 38) -> str:
    """Small monochrome header/receipt brand mark using the authentic official silhouette."""
    tid = (theme_id or "antigravity").lower()
    if tid == "claude":
        return f'<svg width="{size}" height="{size}" viewBox="0 0 256 256" fill="none">{_claude_sunburst_polys(color)}</svg>'
    if tid == "codex":
        return f'<svg width="{size}" height="{size}" viewBox="0 0 256 256" fill="none">{_openai_blossom_paths(color, 18.0)}</svg>'
    if tid == "cursor":
        return f'<svg width="{size}" height="{size}" viewBox="0 0 466.73 532.09" fill="none"><path d="{_CURSOR_PATH}" fill="{color}"/></svg>'
    if tid == "combined":
        return (
            f'<svg width="{size}" height="{size}" viewBox="0 0 48 48" fill="none">'
            f'<circle cx="17" cy="17" r="6" fill="{color}"/><circle cx="31" cy="17" r="6" fill="{color}" opacity="0.7"/>'
            f'<circle cx="17" cy="31" r="6" fill="{color}" opacity="0.7"/><circle cx="31" cy="31" r="6" fill="{color}" opacity="0.45"/>'
            f'</svg>'
        )
    return f'<svg width="{size}" height="{size}" viewBox="0 0 256 256" fill="none"><path d="{_ANTIGRAVITY_PATH}" fill="{color}"/></svg>'


def embedded_cover_logo_svg(theme_id: str) -> str:
    """
    Sculptural, borderless, tile-free official brand mark embedded directly into the
    Slide 01 cover canvas (no separate squircle box, no redundant text label).
    """
    tid = (theme_id or "antigravity").lower()
    if tid == "claude":
        # Lush warm terracotta-to-cream luminous organic sunburst integrated into the espresso field
        return (
            '<svg class="cover-emblem claude" viewBox="0 0 256 256" fill="none" aria-label="Claude">'
            '<defs>'
            '<radialGradient id="clAmb" cx="50%" cy="50%" r="50%">'
            '<stop offset="0%" stop-color="#D97757" stop-opacity="0.48"/>'
            '<stop offset="55%" stop-color="#D97757" stop-opacity="0.14"/>'
            '<stop offset="100%" stop-color="#D97757" stop-opacity="0"/>'
            '</radialGradient>'
            '<radialGradient id="clBurst" cx="128" cy="128" r="96" gradientUnits="userSpaceOnUse">'
            '<stop offset="0%" stop-color="#FFF5EE"/>'
            '<stop offset="48%" stop-color="#F19B76"/>'
            '<stop offset="100%" stop-color="#D97757"/>'
            '</radialGradient>'
            '</defs>'
            '<circle cx="128" cy="128" r="126" fill="url(#clAmb)"/>'
            f'<g opacity="0.95">{_claude_sunburst_polys("url(#clBurst)", 128, 128, 0.96)}</g>'
            '</svg>'
        )
    if tid == "codex":
        # OpenAI blossom knot glowing cleanly in brushed silver + OpenAI emerald directly on obsidian
        return (
            '<svg class="cover-emblem codex" viewBox="0 0 256 256" fill="none" aria-label="Codex">'
            '<defs>'
            '<radialGradient id="cxAmb" cx="50%" cy="50%" r="50%">'
            '<stop offset="0%" stop-color="#10A37F" stop-opacity="0.42"/>'
            '<stop offset="58%" stop-color="#10A37F" stop-opacity="0.10"/>'
            '<stop offset="100%" stop-color="#10A37F" stop-opacity="0"/>'
            '</radialGradient>'
            '<linearGradient id="cxKnot" x1="36" y1="32" x2="220" y2="224" gradientUnits="userSpaceOnUse">'
            '<stop offset="0%" stop-color="#FFFFFF"/>'
            '<stop offset="58%" stop-color="#D5F6EC"/>'
            '<stop offset="100%" stop-color="#10A37F"/>'
            '</linearGradient>'
            '</defs>'
            '<circle cx="128" cy="128" r="124" fill="url(#cxAmb)"/>'
            f'<g opacity="0.94">{_openai_blossom_paths("url(#cxKnot)", 15.5)}</g>'
            '</svg>'
        )
    if tid == "cursor":
        # Official Cursor geometric cube-arrow path with studio brushed silver & ice-indigo sheen
        return (
            '<svg class="cover-emblem cursor" viewBox="-40 -40 546.73 612.09" fill="none" aria-label="Cursor">'
            '<defs>'
            '<radialGradient id="cuAmb" cx="50%" cy="50%" r="50%">'
            '<stop offset="0%" stop-color="#8C9BFF" stop-opacity="0.38"/>'
            '<stop offset="60%" stop-color="#8C9BFF" stop-opacity="0.08"/>'
            '<stop offset="100%" stop-color="#8C9BFF" stop-opacity="0"/>'
            '</radialGradient>'
            '<linearGradient id="cuMetal" x1="30" y1="20" x2="430" y2="510" gradientUnits="userSpaceOnUse">'
            '<stop offset="0%" stop-color="#FFFFFF"/>'
            '<stop offset="48%" stop-color="#D6DCFA"/>'
            '<stop offset="100%" stop-color="#7B8BFF"/>'
            '</linearGradient>'
            '</defs>'
            '<circle cx="233" cy="266" r="270" fill="url(#cuAmb)"/>'
            f'<path d="{_CURSOR_PATH}" fill="url(#cuMetal)" opacity="0.94"/>'
            '</svg>'
        )
    if tid == "combined":
        return (
            '<svg class="cover-emblem combined" viewBox="0 0 256 256" fill="none" aria-label="AI Stack">'
            '<circle cx="96" cy="96" r="34" fill="#4F8EF7" opacity="0.9"/>'
            '<circle cx="160" cy="96" r="34" fill="#D97757" opacity="0.9"/>'
            '<circle cx="96" cy="160" r="34" fill="#10A37F" opacity="0.9"/>'
            '<circle cx="160" cy="160" r="34" fill="#9BA8FF" opacity="0.9"/>'
            '</svg>'
        )
    # Google Antigravity — exact multi-radial mesh gradient matching official macOS Antigravity app icon:
    # bottom legs vivid blue (#2F80FF), left shoulder green (#41B853), top crown yellow (#F8C123), right crown red-orange (#F0532F)
    return (
        '<svg class="cover-emblem antigravity" viewBox="0 0 256 256" fill="none" aria-label="Antigravity">'
        '<defs>'
        '<clipPath id="agClip">'
        f'<path d="{_ANTIGRAVITY_PATH}"/>'
        '</clipPath>'
        '<radialGradient id="agGlow" cx="50%" cy="48%" r="50%">'
        '<stop offset="0%" stop-color="#4285F4" stop-opacity="0.40"/>'
        '<stop offset="48%" stop-color="#EA4335" stop-opacity="0.14"/>'
        '<stop offset="100%" stop-color="#4285F4" stop-opacity="0"/>'
        '</radialGradient>'
        '<radialGradient id="agRed" cx="62%" cy="29%" r="34%">'
        '<stop offset="0%" stop-color="#F24B2D" stop-opacity="1"/>'
        '<stop offset="62%" stop-color="#EF5A36" stop-opacity="0.78"/>'
        '<stop offset="100%" stop-color="#EF5A36" stop-opacity="0"/>'
        '</radialGradient>'
        '<radialGradient id="agYellow" cx="47%" cy="24%" r="28%">'
        '<stop offset="0%" stop-color="#FBBC05" stop-opacity="1"/>'
        '<stop offset="60%" stop-color="#E7C21E" stop-opacity="0.82"/>'
        '<stop offset="100%" stop-color="#FBBC05" stop-opacity="0"/>'
        '</radialGradient>'
        '<radialGradient id="agGreen" cx="35%" cy="44%" r="30%">'
        '<stop offset="0%" stop-color="#34A853" stop-opacity="1"/>'
        '<stop offset="58%" stop-color="#34A853" stop-opacity="0.72"/>'
        '<stop offset="100%" stop-color="#34A853" stop-opacity="0"/>'
        '</radialGradient>'
        '<radialGradient id="agBlueCore" cx="50%" cy="74%" r="44%">'
        '<stop offset="0%" stop-color="#2E82FF" stop-opacity="1"/>'
        '<stop offset="68%" stop-color="#2876F9" stop-opacity="0.55"/>'
        '<stop offset="100%" stop-color="#2876F9" stop-opacity="0"/>'
        '</radialGradient>'
        '<linearGradient id="agBase" x1="50" y1="200" x2="206" y2="55" gradientUnits="userSpaceOnUse">'
        '<stop offset="0%" stop-color="#4EA3FF"/>'
        '<stop offset="48%" stop-color="#2E80FF"/>'
        '<stop offset="100%" stop-color="#587BF4"/>'
        '</linearGradient>'
        '<filter id="agBlur" x="-20%" y="-20%" width="140%" height="140%">'
        '<feGaussianBlur stdDeviation="11"/>'
        '</filter>'
        '</defs>'
        '<circle cx="128" cy="124" r="118" fill="url(#agGlow)"/>'
        f'<path d="{_ANTIGRAVITY_PATH}" fill="url(#agBase)" opacity="0.28" filter="url(#agBlur)"/>'
        '<g clip-path="url(#agClip)">'
        '<rect x="0" y="0" width="256" height="256" fill="url(#agBase)"/>'
        '<rect x="0" y="0" width="256" height="256" fill="url(#agGreen)"/>'
        '<rect x="0" y="0" width="256" height="256" fill="url(#agYellow)"/>'
        '<rect x="0" y="0" width="256" height="256" fill="url(#agRed)"/>'
        '<rect x="0" y="0" width="256" height="256" fill="url(#agBlueCore)"/>'
        '</g>'
        '</svg>'
    )


def topographic_svg(
    width: int,
    height: int,
    stroke: str,
    stroke_hi: str = "",
    cx_ratio: float = 0.72,
    cy_ratio: float = 0.36,
    rings: int = 16,
    seed: float = 1.0,
) -> str:
    """
    Generates smooth parametric organic contour rings inspired by Spotify Wrapped 2026's
    topographic map visual language. Pure SVG, deterministic, razor-sharp at any resolution.
    """
    cx = width * cx_ratio
    cy = height * cy_ratio
    paths = []
    steps = 96
    max_r = max(width, height) * 0.92
    for ring_i in range(1, rings + 1):
        base_r = (ring_i / rings) * max_r + 35
        pts = []
        for s in range(steps):
            theta = (2 * math.pi * s) / steps
            wobble = (
                0.11 * math.sin(2 * theta + seed + ring_i * 0.14)
                + 0.065 * math.cos(3 * theta - seed * 1.7 + ring_i * 0.19)
                + 0.032 * math.sin(5 * theta + seed * 0.6 - ring_i * 0.08)
            )
            rx = base_r * (1.0 + wobble)
            ry = base_r * (0.86 + wobble * 1.15)
            x = cx + rx * math.cos(theta)
            y = cy + ry * math.sin(theta)
            pts.append(f"{x:.1f},{y:.1f}")
        d = "M " + " L ".join(pts) + " Z"
        is_hi = bool(stroke_hi) and (ring_i % 4 == 0)
        col = stroke_hi if is_hi else stroke
        sw = "1.7" if is_hi else "1.1"
        paths.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}"/>')
    return (
        f'<svg class="topo-bg" viewBox="0 0 {width} {height}" '
        f'preserveAspectRatio="xMidYMid slice" aria-hidden="true">'
        f'{"".join(paths)}</svg>'
    )


def horizontal_waves_svg(
    width: int,
    height: int,
    stroke: str,
    lines: int = 14,
    seed: float = 0.8,
) -> str:
    """Gentle cartographic latitude contours for wide color-block slides."""
    paths = []
    cols = 48
    for i in range(lines):
        y0 = height * (0.08 + 0.84 * (i / max(1, lines - 1)))
        pts = []
        for c in range(cols + 1):
            x = (width * c) / cols
            nx = c / cols
            dy = (
                42 * math.sin(nx * math.pi * 2.1 + seed + i * 0.35)
                + 20 * math.cos(nx * math.pi * 3.7 - i * 0.25)
            )
            pts.append(f"{x:.1f},{y0 + dy:.1f}")
        d = "M " + " L ".join(pts)
        op = 0.55 if i % 3 == 0 else 0.30
        paths.append(
            f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="1.25" opacity="{op:.2f}"/>'
        )
    return (
        f'<svg class="topo-bg" viewBox="0 0 {width} {height}" '
        f'preserveAspectRatio="xMidYMid slice" aria-hidden="true">'
        f'{"".join(paths)}</svg>'
    )


def barcode_svg(code_seed: str = "AIWRAPPED2026", color: str = "#12151C", width: int = 440, height: int = 64) -> str:
    """Crisp typographic barcode graphic for the keepsake receipt card."""
    bars = []
    x = 0.0
    vals = [ord(ch) for ch in code_seed] * 8
    idx = 0
    while x < width - 6:
        v = vals[idx % len(vals)]
        bw = 2.0 + (v % 4) * 1.4
        gap = 2.2 + ((v >> 2) % 3) * 1.6
        if x + bw <= width:
            bars.append(f'<rect x="{x:.1f}" y="0" width="{bw:.1f}" height="{height}" fill="{color}"/>')
        x += bw + gap
        idx += 1
    return f'<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}" aria-hidden="true">{"".join(bars)}</svg>'
