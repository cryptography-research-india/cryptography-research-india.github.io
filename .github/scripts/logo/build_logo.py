"""Builds CRIYPT SVG logos from the current raster logo's India outline.

Outputs (512x512 viewBox, all text converted to outlines, no external refs):
  criypt-seal-dark.svg   full seal on a dark disc (works on any background)
  criypt-seal-light.svg  full seal on a light disc
  criypt-mark-dark.svg   compact mark (no ring text) for small sizes, dark disc
  criypt-mark-light.svg  compact mark, light disc
  favicon.svg            compact mark that follows the browser's colour scheme
"""
import math, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage import measure, morphology
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.environ.get("CRIYPT_LOGO_SRC") or sys.argv[1]
FONTS = os.path.join(HERE, "..", "fonts")
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

C = 256.0  # centre of the 512 viewBox

# ---------------------------------------------------------------- map outline
def trace_india():
    img = np.asarray(Image.open(SRC).convert("RGB")).astype(float)
    H, W, _ = img.shape
    mx, mn = img.max(2), img.min(2)
    sat = (mx - mn) / (mx + 1e-6)
    yy, xx = np.mgrid[0:H, 0:W]
    m = (mx > 130) & (sat > 0.35) & (((xx - W / 2) ** 2 + (yy - H / 2) ** 2) < (0.343 * W) ** 2)
    lab = measure.label(m, connectivity=2)
    big = max(measure.regionprops(lab), key=lambda p: p.area)
    comp = morphology.binary_closing(lab == big.label, morphology.disk(3))
    filled = ndi.binary_fill_holes(comp)
    # pull the edge in by ~half the stroke so the path runs along the line's centre
    filled = morphology.binary_erosion(filled, morphology.disk(3))
    filled = ndi.gaussian_filter(filled.astype(float), 1.6)
    contour = max(measure.find_contours(filled, 0.5), key=len)
    pts = measure.approximate_polygon(contour, tolerance=1.4)[:, ::-1]  # (x, y)
    return pts, (W, H)

def catmull_rom_path(pts, closed=True):
    """Smooth closed polyline -> cubic Bézier path string."""
    n = len(pts)
    if np.allclose(pts[0], pts[-1]):
        pts = pts[:-1]; n -= 1
    d = [f"M{pts[0][0]:.2f},{pts[0][1]:.2f}"]
    for i in range(n):
        p0, p1, p2, p3 = pts[(i - 1) % n], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = p1 + (p2 - p0) / 6.0
        c2 = p2 - (p3 - p1) / 6.0
        d.append(f"C{c1[0]:.2f},{c1[1]:.2f} {c2[0]:.2f},{c2[1]:.2f} {p2[0]:.2f},{p2[1]:.2f}")
    return "".join(d) + "Z"

raw, (W, H) = trace_india()
x0, y0 = raw.min(0); x1, y1 = raw.max(0)

def fit_map(height, cx, cy):
    s = height / (y1 - y0)
    pts = (raw - [(x0 + x1) / 2, (y0 + y1) / 2]) * s + [cx, cy]
    return pts, s

# ---------------------------------------------------------------- text on arcs
class Font:
    def __init__(self, path):
        self.f = TTFont(path)
        self.gs = self.f.getGlyphSet()
        self.cmap = self.f.getBestCmap()
        self.upm = self.f["head"].unitsPerEm
        self.hmtx = self.f["hmtx"]
    def adv(self, ch):
        return self.hmtx[self.cmap[ord(ch)]][0]
    def glyph_path(self, ch, matrix):
        pen = SVGPathPen(self.gs)
        self.gs[self.cmap[ord(ch)]].draw(TransformPen(pen, matrix))
        return pen.getCommands()

SANS = Font(os.path.join(FONTS, "ibm-plex-sans-latin-600-normal.woff"))
MONO = Font(os.path.join(FONTS, "ibm-plex-mono-latin-500-normal.woff"))

def arc_text(font, text, size, radius, centre_deg, tracking, bottom=False):
    """Outline `text` along a circle. Top text reads clockwise with letters'
    tops facing out; bottom text reads left-to-right with tops facing in."""
    s = size / font.upm
    advs = [font.adv(ch) * s for ch in text]
    total = sum(advs) + tracking * (len(text) - 1)
    out, x = [], 0.0
    for ch, a in zip(text, advs):
        mid = x + a / 2
        if not bottom:
            phi = math.radians(centre_deg) + (mid - total / 2) / radius
            rot = phi + math.pi / 2
        else:
            phi = math.radians(centre_deg) - (mid - total / 2) / radius
            rot = phi - math.pi / 2
        px, py = C + radius * math.cos(phi), C + radius * math.sin(phi)
        cr, sr = math.cos(rot), math.sin(rot)
        # Glyph (gx, gy) in font units, y up. Local = (s*gx - a/2, -s*gy), then
        # rotate by `rot` and move to (px, py):
        #   x' = cr*s*gx + sr*s*gy + (px - cr*a/2)
        #   y' = sr*s*gx - cr*s*gy + (py - sr*a/2)
        # fontTools matrix order: (xx, xy, yx, yy, dx, dy).
        if ch != " ":
            out.append(font.glyph_path(ch, (cr * s, sr * s, sr * s, -cr * s,
                                            px - cr * a / 2, py - sr * a / 2)))
        x += a + tracking
    return "".join(out)

# ---------------------------------------------------------------- palette
PAL = {
    "dark": dict(bg="#0b0e13", ink="#eef1f5", sub="#5fe8a3", ring_a="#8b5cf6", ring_b="#22c55e",
                 map_a="#a78bfa", map_m="#38bdf8", map_b="#34d399", fill_op="0.10", trace_op="0.85",
                 deco_op="0.55", dot_a="#a78bfa", dot_b="#34d399"),
    "light": dict(bg="#ffffff", ink="#141821", sub="#0b7a43", ring_a="#6d28d9", ring_b="#15803d",
                  map_a="#6d28d9", map_m="#0e7490", map_b="#0f8a4d", fill_op="0.07", trace_op="0.9",
                  deco_op="0.5", dot_a="#6d28d9", dot_b="#0f8a4d"),
}

def defs(p, uid, map_pts, map_d):
    ytop, ybot = map_pts[:, 1].min(), map_pts[:, 1].max()
    return f"""<defs>
    <linearGradient id="{uid}-ring" x1="60" y1="60" x2="452" y2="452" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{p['ring_a']}"/><stop offset="1" stop-color="{p['ring_b']}"/>
    </linearGradient>
    <linearGradient id="{uid}-map" x1="0" y1="{ytop:.1f}" x2="0" y2="{ybot:.1f}" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{p['map_a']}"/><stop offset="0.55" stop-color="{p['map_m']}"/><stop offset="1" stop-color="{p['map_b']}"/>
    </linearGradient>
    <clipPath id="{uid}-clip"><path d="{map_d}"/></clipPath>
    <filter id="{uid}-glow" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="5"/></filter>
  </defs>"""

def traces(map_pts, uid, p, s_unit):
    """Circuit traces inside the map (clipped to it), echoing the original."""
    xa, ya = map_pts.min(0); xb, yb = map_pts.max(0)
    w, h = xb - xa, yb - ya
    X = lambda f: xa + f * w
    Y = lambda f: ya + f * h
    lines = [  # (start, bend, end) in map-relative fractions; ends get a pad
        [(0.27, 0.27), (0.27, 0.44), (0.33, 0.51), (0.33, 0.70)],
        [(0.34, 0.24), (0.34, 0.38), (0.40, 0.45), (0.40, 0.82)],
        [(0.42, 0.30), (0.42, 0.40), (0.47, 0.46), (0.47, 0.93)],
        [(0.52, 0.33), (0.52, 0.47), (0.56, 0.52), (0.56, 0.76)],
        [(0.60, 0.42), (0.60, 0.50), (0.64, 0.55), (0.64, 0.66)],
        [(0.70, 0.40), (0.56, 0.56), (0.52, 0.60), (0.52, 0.86)],
    ]
    sw = 2.0 * s_unit
    out = [f'<g clip-path="url(#{uid}-clip)" fill="none" stroke="url(#{uid}-map)" stroke-width="{sw:.2f}" stroke-linecap="round" stroke-linejoin="round" opacity="{p["trace_op"]}">']
    pads = []
    for ln in lines:
        pts = [(X(a), Y(b)) for a, b in ln]
        out.append('<polyline points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + '"/>')
        pads += [pts[0], pts[-1]]
    out.append("</g>")
    out.append(f'<g clip-path="url(#{uid}-clip)" fill="url(#{uid}-map)">')
    for x, y in pads:
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{3.2 * s_unit:.2f}"/>')
    out.append("</g>")
    return "\n  ".join(out)

def dna(p, uid):
    """Minimal double helix on the left of the inner disc."""
    xs, ys = [], []
    a_pts, b_pts, rungs = [], [], []
    for i in range(0, 61):
        t = i / 60
        y = 176 + t * 156
        ph = t * 2.6 * math.pi
        xa = 112 + 13 * math.sin(ph)
        xb = 112 - 13 * math.sin(ph)
        a_pts.append((xa, y)); b_pts.append((xb, y))
        if i % 6 == 3:
            rungs.append((xa, y, xb, y))
    pl = lambda pts: " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    r = "".join(f'<line x1="{a:.1f}" y1="{b:.1f}" x2="{c:.1f}" y2="{d:.1f}"/>' for a, b, c, d in rungs)
    return (f'<g fill="none" stroke="{p["ring_a"]}" stroke-width="2" stroke-linecap="round" opacity="{p["deco_op"]}">'
            f'<polyline points="{pl(a_pts)}"/><polyline points="{pl(b_pts)}"/><g stroke-width="1.4">{r}</g></g>')

def leaf(p, uid):
    """Single leaf with a vein on the right of the inner disc."""
    return (f'<g fill="none" stroke="{p["ring_b"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" opacity="{p["deco_op"]}" transform="translate(398 318) rotate(-35) scale(1.15)">'
            f'<path d="M0,40 C-22,18 -20,-22 0,-44 C20,-22 22,18 0,40Z"/>'
            f'<path d="M0,40 L0,-30 M0,8 L-10,-2 M0,-8 L10,-18 M0,22 L9,13"/></g>')

def glow(theme, uid, map_d, width):
    if theme != "dark":
        return ""
    return f'<path d="{map_d}" fill="none" stroke="url(#{uid}-map)" stroke-width="{width * 1.6:.1f}" opacity="0.55" filter="url(#{uid}-glow)"/>'

def seal(theme):
    p = PAL[theme]; uid = f"criypt-{theme}"
    map_pts, s = fit_map(246, C + 6, C + 6)
    map_d = catmull_rom_path(map_pts)
    su = 1.0
    top = arc_text(SANS, "CRYPTOGRAPHY RESEARCHERS OF INDIA", 20.5, 205, -90, 1.9)
    bot = arc_text(MONO, "CONNECT · COLLABORATE · INNOVATE", 16.0, 224, 90, 1.1, bottom=True)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512" role="img" aria-labelledby="{uid}-t">
  <title id="{uid}-t">Cryptography Researchers of India (CRIYPT)</title>
  {defs(p, uid, map_pts, map_d)}
  <circle cx="256" cy="256" r="254" fill="{p['bg']}"/>
  <circle cx="256" cy="256" r="244" fill="none" stroke="url(#{uid}-ring)" stroke-width="3"/>
  <circle cx="256" cy="256" r="180" fill="none" stroke="url(#{uid}-ring)" stroke-width="2" opacity="0.8"/>
  <path fill="{p['ink']}" d="{top}"/>
  <path fill="{p['sub']}" d="{bot}"/>
  <circle cx="{C - 214}" cy="256" r="5.5" fill="{p['dot_a']}"/>
  <circle cx="{C + 214}" cy="256" r="5.5" fill="{p['dot_b']}"/>
  {dna(p, uid)}
  {leaf(p, uid)}
  <path d="{map_d}" fill="url(#{uid}-map)" fill-opacity="{p['fill_op']}"/>
  {traces(map_pts, uid, p, su)}
  {glow(theme, uid, map_d, 3.6)}<path d="{map_d}" fill="none" stroke="url(#{uid}-map)" stroke-width="3.6" stroke-linejoin="round"/>
</svg>
"""

def mark(theme, with_bg=True, uid=None):
    p = PAL[theme]; uid = uid or f"criypt-mark-{theme}"
    map_pts, s = fit_map(330, C + 8, C + 6)
    map_d = catmull_rom_path(map_pts)
    body = f"""{defs(p, uid, map_pts, map_d)}
  {'<circle cx="256" cy="256" r="254" fill="' + p['bg'] + '"/>' if with_bg else ''}
  <circle cx="256" cy="256" r="240" fill="none" stroke="url(#{uid}-ring)" stroke-width="10"/>
  <path d="{map_d}" fill="url(#{uid}-map)" fill-opacity="{float(p['fill_op']) * 1.6:.2f}"/>
  {traces(map_pts, uid, p, 2.3)}
  <path d="{map_d}" fill="none" stroke="url(#{uid}-map)" stroke-width="9" stroke-linejoin="round"/>"""
    return body, uid

def mark_svg(theme):
    body, uid = mark(theme)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512" role="img" aria-labelledby="{uid}-t">
  <title id="{uid}-t">CRIYPT</title>
  {body}
</svg>
"""

def favicon_svg():
    d_body, _ = mark("dark", uid="fd")
    l_body, _ = mark("light", uid="fl")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">
  <style>.l{{display:none}}@media (prefers-color-scheme: light){{.d{{display:none}}.l{{display:inline}}}}</style>
  <g class="d">{d_body}</g>
  <g class="l">{l_body}</g>
</svg>
"""

if __name__ == "__main__":
  files = {
      "criypt-seal-dark.svg": seal("dark"),
      "criypt-seal-light.svg": seal("light"),
      "criypt-mark-dark.svg": mark_svg("dark"),
      "criypt-mark-light.svg": mark_svg("light"),
      "favicon.svg": favicon_svg(),
  }
  for name, svg in files.items():
      with open(os.path.join(OUT, name), "w") as fh:
          fh.write(svg)
      print(f"{name:24s} {len(svg)/1024:6.1f} KB")
  print("map points:", len(raw))
