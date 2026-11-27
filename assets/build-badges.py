#!/usr/bin/env python3
"""
Builds the Umbriel, Noctalia and Quickshell badges (SVG) with the official logo embedded.

1. Put the logos in assets/logos/:
     umbriel.svg       <- https://assets.noctalia.dev/?file=umbriel.svg
     noctalia-logo.svg <- https://assets.noctalia.dev/?file=noctalia-logo.svg
     quickshell.svg    <- /usr/share/icons/hicolor/scalable/apps/org.quickshell.svg
2. Run from the profile repo root:
     python3 assets/build-badges.py
     python3 assets/build-badges.py --keep-colors   # keep every logo's own colors
3. It writes assets/umbriel.svg, assets/noctalia.svg and assets/quickshell.svg.

Per-badge options (see BADGES below):
  colors: None      -> paint the whole logo dark (default, matches the other badges)
          "keep"    -> keep the logo's own colors
          {old: new} -> swap specific colors (case-insensitive)
  crop:   optional viewBox "x y w h" to zoom into the logo
"""
import base64
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KEEP_ALL = "--keep-colors" in sys.argv
DARK = "#191724"

BADGES = [
     #{"name": "umbriel", "label": "UMBRIEL", "bg": "#eb6f92",
     #"logo": "logo/umbriel.svg", "colors": None, "crop": None},
     #{"name": "noctalia", "label": "NOCTALIA", "bg": "#c4a7e7",
     #"logo": "logo/noctalia-logo.svg", "colors": None, "crop": None},
    # Quickshell's logo is a green square with a white gear: the square becomes the
    # badge background (disappears) and the gear turns dark, like the other badges.
    {"name": "quickshell", "label": "QUICKSHELL", "bg": "#9eb100",
     "logo": "logo/quickshell.svg",
     "colors": {"#359757": "#9eb100", "#fff": DARK, "#ffffff": DARK},
     "crop": "87 87 550 550"},
]


def paint_dark(svg: str) -> str:
    """Paints every fill/stroke dark, keeping fill="none"."""
    svg = re.sub(r'\b(fill|stroke)="(?!none)[^"]*"', r'\1="%s"' % DARK, svg)
    svg = re.sub(r'\b(fill|stroke)\s*:\s*(?!none)[^;"}]+', r"\1:%s" % DARK, svg)
    return svg


def swap_colors(svg: str, mapping: dict) -> str:
    for old, new in mapping.items():
        svg = re.sub(re.escape(old) + r'(?![0-9a-fA-F])', new, svg, flags=re.IGNORECASE)
    return svg


def add_crop(svg: str, viewbox: str) -> str:
    svg = re.sub(r'\sviewBox="[^"]*"', "", svg, count=1)
    return svg.replace("<svg", f'<svg viewBox="{viewbox}"', 1)


def build(cfg: dict) -> bool:
    logo = HERE / cfg["logo"]
    if not logo.exists():
        print(f"missing: {logo}")
        return False

    svg = logo.read_text(encoding="utf-8")
    colors = cfg["colors"]
    if not KEEP_ALL and colors != "keep":
        svg = paint_dark(svg) if colors is None else swap_colors(svg, colors)
    if cfg["crop"]:
        svg = add_crop(svg, cfg["crop"])
    b64 = base64.b64encode(svg.encode("utf-8")).decode("ascii")

    label = cfg["label"]
    text_w = round(len(label) * 10.5)
    width = 34 + text_w + 12

    out = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="28" viewBox="0 0 {width} 28" role="img" aria-label="{label.title()}">
  <title>{label.title()}</title>
  <rect width="{width}" height="28" fill="{cfg['bg']}"/>
  <image x="12" y="7" width="14" height="14" href="data:image/svg+xml;base64,{b64}"/>
  <text x="34" y="18" fill="{DARK}" font-family="Verdana,DejaVu Sans,sans-serif" font-size="10" font-weight="700" textLength="{text_w}" lengthAdjust="spacing">{label}</text>
</svg>
"""
    (HERE / f"{cfg['name']}.svg").write_text(out, encoding="utf-8")
    print(f"ok: assets/{cfg['name']}.svg")
    return True


if __name__ == "__main__":
    results = [build(b) for b in BADGES]
    sys.exit(0 if all(results) else 1)
