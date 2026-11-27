#!/usr/bin/env python3
"""
Builds the Umbriel, Noctalia and Quickshell badges (SVG) with the official logo embedded.

1. Download the logos into assets/logos/:
     umbriel.svg       <- https://assets.noctalia.dev/?file=umbriel.svg
     noctalia-logo.svg <- https://assets.noctalia.dev/?file=noctalia-logo.svg
     quickshell.svg    <- /usr/share/icons/hicolor/scalable/apps/org.quickshell.svg
                          (installed with the quickshell package; copy and rename it)
2. Run from the profile repo root:
     python3 assets/build-badges.py                 # logo recolored dark (#191724)
     python3 assets/build-badges.py --keep-colors   # keep the logo's own colors
3. It writes assets/umbriel.svg, assets/noctalia.svg and assets/quickshell.svg.
"""
import base64
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KEEP_COLORS = "--keep-colors" in sys.argv
DARK = "#191724"

# (output name, label, background color, logo file)
BADGES = [
    ("umbriel", "UMBRIEL", "#eb6f92", "logo/umbriel.svg"),
    ("noctalia", "NOCTALIA", "#c4a7e7", "logo/noctalia-logo.svg"),
    ("quickshell", "QUICKSHELL", "#9eb100", "logo/quickshell.svg"),
]


def recolor(svg: str) -> str:
    """Paints every fill/stroke dark, keeping fill="none"."""
    svg = re.sub(r'\b(fill|stroke)="(?!none)[^"]*"', r'\1="%s"' % DARK, svg)
    svg = re.sub(r'\b(fill|stroke)\s*:\s*(?!none)[^;"}]+', r"\1:%s" % DARK, svg)
    return svg


def build(name: str, label: str, bg: str, logo_file: str) -> bool:
    logo = HERE / logo_file
    if not logo.exists():
        print(f"missing: {logo}")
        return False

    svg = logo.read_text(encoding="utf-8")
    if not KEEP_COLORS:
        svg = recolor(svg)
    b64 = base64.b64encode(svg.encode("utf-8")).decode("ascii")

    text_w = round(len(label) * 10.5)
    width = 34 + text_w + 12

    out = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="28" viewBox="0 0 {width} 28" role="img" aria-label="{label.title()}">
  <title>{label.title()}</title>
  <rect width="{width}" height="28" fill="{bg}"/>
  <image x="12" y="7" width="14" height="14" href="data:image/svg+xml;base64,{b64}"/>
  <text x="34" y="18" fill="{DARK}" font-family="Verdana,DejaVu Sans,sans-serif" font-size="10" font-weight="700" textLength="{text_w}" lengthAdjust="spacing">{label}</text>
</svg>
"""
    (HERE / f"{name}.svg").write_text(out, encoding="utf-8")
    print(f"ok: assets/{name}.svg")
    return True


if __name__ == "__main__":
    results = [build(*b) for b in BADGES]
    sys.exit(0 if all(results) else 1)
