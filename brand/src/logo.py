"""Build the pord logo SVGs as outlined paths (no font needed to open them).
Wordmark: Geist SemiBold, tracking -0.06em, hazard dot sitting just above the baseline,
matching the landing page logo (.logo in landing/styles.css)."""
import os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "../../video/node_modules/@fontsource/geist-sans/files/geist-sans-latin-600-normal.woff2")
OUT = os.path.join(HERE, "../logo")
INK, BONE, HZ = "#0A0A0A", "#F5F1EA", "#FF5A1F"

f = TTFont(FONT); gs = f.getGlyphSet(); cmap = f.getBestCmap(); upm = f["head"].unitsPerEm
def glyph_paths(text, track=-0.06):
    x, paths, b = 0, [], [1e9, 1e9, -1e9, -1e9]
    for ch in text:
        g = gs[cmap[ord(ch)]]
        pen = SVGPathPen(gs); g.draw(TransformPen(pen, (1, 0, 0, -1, x, 0)))   # flip y
        bp = BoundsPen(gs); g.draw(TransformPen(bp, (1, 0, 0, -1, x, 0)))
        if bp.bounds:
            b = [min(b[0], bp.bounds[0]), min(b[1], bp.bounds[1]), max(b[2], bp.bounds[2]), max(b[3], bp.bounds[3])]
        paths.append(pen.getCommands()); x += g.width + track * upm
    return " ".join(paths), b

def wordmark(fill, dot, name, pad=0.12):
    d, (x0, y0, x1, y1) = glyph_paths("pord")
    r = 0.135 * upm / 2 * 1.0                       # landing: 7px dot at 26px type
    r = 7 / 26 * upm / 2
    cx = x1 + 2 / 26 * upm + r; cy = -(4 / 26 * upm) - r  # 2px gap, 4px above baseline
    X0, X1 = x0, cx + r; Y0, Y1 = y0, y1
    p = pad * upm
    vb = f"{X0 - p:.0f} {Y0 - p:.0f} {X1 - X0 + 2 * p:.0f} {Y1 - Y0 + 2 * p:.0f}"
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}"><title>pord</title><path fill="{fill}" d="{d}"/><circle fill="{dot}" cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}"/></svg>\n'
    open(os.path.join(OUT, name), "w").write(svg)

def icon(bg, fill, dot, name, rounded=False):
    d, (x0, y0, x1, y1) = glyph_paths("p")
    r = 7 / 26 * upm / 2 * 1.35
    gap = 2 / 26 * upm
    w = (x1 - x0) + gap + 2 * r; h = y1 - y0
    S = max(w, h) / 0.6                                 # mark fills 60% of the square
    ox = -x0 + (S - w) / 2; oy = -y0 + (S - h) / 2 - 0.02 * S
    cx = x1 + gap + r; cy = -(4 / 26 * upm) - r
    rx = f' rx="{S * 0.22:.0f}"' if rounded else ""
    bgr = f'<rect width="{S:.0f}" height="{S:.0f}"{rx} fill="{bg}"/>' if bg else ""
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S:.0f} {S:.0f}"><title>pord</title>{bgr}'
           f'<g transform="translate({ox:.1f} {oy:.1f})"><path fill="{fill}" d="{d}"/><circle fill="{dot}" cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}"/></g></svg>\n')
    open(os.path.join(OUT, name), "w").write(svg)

def dot(name):
    open(os.path.join(OUT, name), "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><title>pord dot</title><circle cx="50" cy="50" r="50" fill="{HZ}"/></svg>\n')

os.makedirs(OUT, exist_ok=True)
wordmark(INK, HZ, "pord-wordmark-ink.svg")          # for light backgrounds
wordmark(BONE, HZ, "pord-wordmark-bone.svg")        # for dark backgrounds
wordmark(INK, INK, "pord-wordmark-black.svg")       # one colour, for print/stamps
wordmark(BONE, BONE, "pord-wordmark-white.svg")     # one colour, reversed
wordmark(INK, BONE, "pord-wordmark-on-hazard.svg")  # on orange: ink letters, bone dot
icon(INK, BONE, HZ, "pord-icon-dark.svg")
icon(BONE, INK, HZ, "pord-icon-light.svg")
icon(HZ, INK, BONE, "pord-icon-hazard.svg")
icon(INK, BONE, HZ, "pord-app-icon.svg", rounded=True)
icon(None, INK, HZ, "pord-mark-ink.svg")
icon(None, BONE, HZ, "pord-mark-bone.svg")
icon(None, INK, BONE, "pord-mark-on-hazard.svg")
dot("pord-dot.svg")
print("svgs written to", OUT)
