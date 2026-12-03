"""CRIYPT logo v3 (fixed artwork; nothing here depends on site data).

- DNA helix + leaf replaced by a fixed, stylised network of nodes on the map
  (a community of connected researchers), plus a faint hexagonal lattice
  behind it (lattice cryptography; the site's hex motif).
- Tagline matches the site: "CONNECT. COLLABORATE. INNOVATE."
- Andaman & Nicobar and Lakshadweep added as small marks.
- Horizontal lockup (mark + CRIYPT wordmark).
- Solid-silhouette favicon for 16-32 px.
- Variant with the 0x435249595054 signature, and one-colour versions.
"""
import math, os
import numpy as np
from skimage.measure import points_in_poly
import build_logo as v1
from build_logo import C, Font, FONTS, arc_text, catmull_rom_path, PAL

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out3")
os.makedirs(OUT, exist_ok=True)
SANS = v1.SANS
MONO = v1.MONO
SANS4 = Font(os.path.join(FONTS, "ibm-plex-sans-latin-400-normal.woff"))
MONO6 = Font(os.path.join(FONTS, "ibm-plex-mono-latin-600-normal.woff"))

# Map extents as drawn in the source logo (used only to place the islands).
LON0, LON1, LAT0, LAT1 = 68.1, 97.4, 37.1, 8.07

def geo(map_pts, lat, lon):
    xa, ya = map_pts.min(0); xb, yb = map_pts.max(0)
    return np.array([xa + (lon - LON0) / (LON1 - LON0) * (xb - xa),
                     ya + (lat - LAT0) / (LAT1 - LAT0) * (yb - ya)])

# Fixed network: positions as fractions of the map's bounding box, chosen by
# eye to spread evenly over the mainland. `hub` nodes are drawn larger.
FIXED_NODES = [
    ("n",  0.33, 0.16, False), ("nw", 0.24, 0.40, False), ("w",  0.12, 0.52, False),
    ("c",  0.40, 0.46, True),  ("e",  0.63, 0.47, False), ("ne", 0.84, 0.31, False),
    ("sc", 0.38, 0.66, False), ("s",  0.33, 0.85, True),
]
FIXED_EDGES = [("n", "nw"), ("n", "c"), ("nw", "w"), ("nw", "c"), ("w", "c"), ("c", "e"),
               ("e", "ne"), ("c", "sc"), ("w", "sc"), ("e", "sc"), ("sc", "s")]

def nodes(map_pts, min_count=1):
    xa, ya = map_pts.min(0); xb, yb = map_pts.max(0)
    centre = map_pts.mean(0)
    out = {}
    for key, fx, fy, hub in FIXED_NODES:
        p = np.array([xa + fx * (xb - xa), ya + fy * (yb - ya)])
        for _ in range(60):  # keep every node inside the outline
            if points_in_poly([p], map_pts)[0]:
                break
            p = p + (centre - p) * 0.04
        out[key] = (p, hub)
    return out

def network(map_pts, uid, p, scale=1.0, min_count=1, mono=None):
    ns = nodes(map_pts)
    stroke = mono or f"url(#{uid}-map)"
    out = [f'<g fill="none" stroke="{stroke}" stroke-width="{1.5 * scale:.2f}" stroke-linecap="round" opacity="{0.8 if not mono else 0.9}">']
    for a, b in FIXED_EDGES:
        (x1, y1), (x2, y2) = ns[a][0], ns[b][0]
        out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"/>')
    out.append("</g>")
    out.append(f'<g fill="{mono or "url(#" + uid + "-map)"}">')
    for key, ((x, y), hub) in ns.items():
        r = (5.2 if hub else 3.8) * scale
        halo = f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r + 1.8 * scale:.2f}" fill="{p["bg"] if not mono else "none"}"/>' if not mono else ""
        out.append(f'{halo}<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}"/>')
    out.append("</g>")
    return "\n  ".join(out)

def lattice(uid, colour, opacity, map_d, radius=172, step=17.0):
    """Faint hexagonal lattice of dots inside the inner ring, masked out
    behind the map so the outline stays clean on any background."""
    dots = []
    rows = int(radius * 2 / (step * 0.866)) + 2
    for j in range(-rows, rows + 1):
        y = C + j * step * 0.866
        off = (j % 2) * step / 2
        for i in range(-rows, rows + 1):
            x = C + i * step + off
            if (x - C) ** 2 + (y - C) ** 2 < (radius - 6) ** 2:
                dots.append(f"M{x:.1f},{y:.1f}h0")
    mask = (f'<mask id="{uid}-lat" maskUnits="userSpaceOnUse" x="0" y="0" width="512" height="512">'
            f'<rect width="512" height="512" fill="#fff"/><path d="{map_d}" fill="#000" stroke="#000" stroke-width="14"/></mask>')
    return (f'{mask}<path d="{"".join(dots)}" stroke="{colour}" stroke-width="2.2" stroke-linecap="round" '
            f'opacity="{opacity}" fill="none" mask="url(#{uid}-lat)"/>')

def islands(map_pts, uid, scale=1.0, fill=None):
    fill = fill or f"url(#{uid}-map)"
    pts = []
    # Andaman (north to south) and Nicobar
    for lat in (13.4, 12.6, 11.8, 11.0, 10.6):
        pts.append((lat, 92.85, 1.6))
    for lat in (9.2, 8.1, 7.0):
        pts.append((lat, 93.5, 1.3))
    # Lakshadweep
    for lat, lon in ((11.6, 72.6), (10.6, 72.3), (10.1, 73.6)):
        pts.append((lat, lon, 1.1))
    out = [f'<g fill="{fill}">']
    for lat, lon, r in pts:
        x, y = geo(map_pts, lat, lon)
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * scale:.2f}"/>')
    out.append("</g>")
    return "".join(out)

def line_text(font, text, size, x, y, tracking=0.0, anchor="start"):
    s = size / font.upm
    advs = [font.adv(ch) * s for ch in text]
    total = sum(advs) + tracking * (len(text) - 1)
    if anchor == "middle":
        x -= total / 2
    out = []
    for ch, a in zip(text, advs):
        if ch != " ":
            out.append(font.glyph_path(ch, (s, 0, 0, -s, x, y)))
        x += a + tracking
    return "".join(out), total

def seal(theme, hex_sig=False, mono=None):
    p = dict(PAL[theme]); uid = f"criypt3-{theme}{'-hex' if hex_sig else ''}{'-mono' if mono else ''}"
    map_pts, _ = v1.fit_map(250, C - 2, C - 2)
    map_d = catmull_rom_path(map_pts)
    ink = mono or p["ink"]; sub = mono or p["sub"]
    ring = mono or f"url(#{uid}-ring)"
    mapc = mono or f"url(#{uid}-map)"
    top = arc_text(SANS, "CRYPTOGRAPHY RESEARCHERS OF INDIA", 20.5, 205, -90, 1.9)
    if hex_sig:
        bot = arc_text(MONO, "0x435249595054 · ENCRYPT. PROVE. SECURE.", 14.6, 224, 90, 0.9, bottom=True)
    else:
        bot = arc_text(MONO, "CONNECT. COLLABORATE. INNOVATE.", 16.0, 224, 90, 1.1, bottom=True)
    bg = "" if mono else f'<circle cx="256" cy="256" r="254" fill="{p["bg"]}"/>'
    glow = v1.glow(theme, uid, map_d, 3.6) if not mono else ""
    fill = "" if mono else f'<path d="{map_d}" fill="url(#{uid}-map)" fill-opacity="{p["fill_op"]}"/>'
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512" role="img" aria-labelledby="{uid}-t">
  <title id="{uid}-t">Cryptography Researchers of India (CRIYPT)</title>
  {v1.defs(p, uid, map_pts, map_d)}
  {bg}
  <circle cx="256" cy="256" r="244" fill="none" stroke="{ring}" stroke-width="3"/>
  <circle cx="256" cy="256" r="180" fill="none" stroke="{ring}" stroke-width="2" opacity="0.8"/>
  <path fill="{ink}" d="{top}"/>
  <path fill="{sub}" d="{bot}"/>
  <circle cx="{C - 214}" cy="256" r="5.5" fill="{mono or p['dot_a']}"/>
  <circle cx="{C + 214}" cy="256" r="5.5" fill="{mono or p['dot_b']}"/>
  {lattice(uid, mono or p["ring_a"], 0.22 if mono else (0.30 if theme == "dark" else 0.24), map_d)}
  {fill}
  {glow}<path d="{map_d}" fill="none" stroke="{mapc}" stroke-width="3.6" stroke-linejoin="round"/>
  {islands(map_pts, uid, 1.0, mono)}
  {network(map_pts, uid, p, 1.0, 1, mono)}
</svg>
"""

def mark_body(theme, uid, solid=False, with_bg=True):
    p = PAL[theme]
    map_pts, _ = v1.fit_map(330 if not solid else 350, C - 2, C - 2)
    map_d = catmull_rom_path(map_pts)
    bg = f'<circle cx="256" cy="256" r="254" fill="{p["bg"]}"/>' if with_bg else ""
    if solid:
        return f"""{v1.defs(p, uid, map_pts, map_d)}
  {bg}
  <circle cx="256" cy="256" r="236" fill="none" stroke="url(#{uid}-ring)" stroke-width="22"/>
  <path d="{map_d}" fill="url(#{uid}-map)"/>"""
    return f"""{v1.defs(p, uid, map_pts, map_d)}
  {bg}
  <circle cx="256" cy="256" r="240" fill="none" stroke="url(#{uid}-ring)" stroke-width="10"/>
  <path d="{map_d}" fill="url(#{uid}-map)" fill-opacity="{float(p['fill_op']) * 1.6:.2f}"/>
  {v1.glow(theme, uid, map_d, 9)}<path d="{map_d}" fill="none" stroke="url(#{uid}-map)" stroke-width="9" stroke-linejoin="round"/>
  {islands(map_pts, uid, 2.0)}
  {network(map_pts, uid, p, 2.0)}"""

def mark(theme):
    uid = f"criypt3-mark-{theme}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512" role="img" aria-labelledby="{uid}-t">
  <title id="{uid}-t">CRIYPT</title>
  {mark_body(theme, uid)}
</svg>
"""

def favicon():
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">
  <style>.l{{display:none}}@media (prefers-color-scheme: light){{.d{{display:none}}.l{{display:inline}}}}</style>
  <g class="d">{mark_body("dark", "f2d", solid=True)}</g>
  <g class="l">{mark_body("light", "f2l", solid=True)}</g>
</svg>
"""

def lockup(theme):
    """Horizontal: mark + CRIYPT wordmark + full name + hex."""
    p = PAL[theme]; uid = f"criypt3-lockup-{theme}"
    word, ww = line_text(MONO6, "CRIYPT", 150, 0, 0, tracking=18)
    name, nw = line_text(SANS4, "Cryptography Researchers of India", 46, 0, 0, tracking=0.5)
    hexs, hw = line_text(MONO, "0x435249595054 · ENCRYPT. PROVE. SECURE.", 24, 0, 0, tracking=1.5)
    tx = 560
    width = int(tx + max(ww, nw) + 40)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 512" width="{width}" height="512" role="img" aria-labelledby="{uid}-t">
  <title id="{uid}-t">CRIYPT — Cryptography Researchers of India</title>
  <g>{mark_body(theme, uid, with_bg=(theme == "dark"))}</g>
  <path fill="{p['ink']}" transform="translate({tx} 268)" d="{word}"/>
  <path fill="{p['ink']}" opacity="0.82" transform="translate({tx + 6} 350)" d="{name}"/>
  <path fill="{p['sub']}" transform="translate({tx + 6} 408)" d="{hexs}"/>
</svg>
"""

files = {}
for sig, hx in (("tagline", False), ("hex", True)):
    files[f"seal-{sig}-colour-dark.svg"] = seal("dark", hex_sig=hx)
    files[f"seal-{sig}-colour-light.svg"] = seal("light", hex_sig=hx)
    files[f"seal-{sig}-black.svg"] = seal("light", hex_sig=hx, mono="#111418")
    files[f"seal-{sig}-white.svg"] = seal("dark", hex_sig=hx, mono="#ffffff")
files.update({
    "mark-dark.svg": mark("dark"),
    "mark-light.svg": mark("light"),
    "favicon.svg": favicon(),
    "lockup-light.svg": lockup("light"),
    "lockup-dark.svg": lockup("dark"),
})
for name, svg in files.items():
    with open(os.path.join(OUT, name), "w") as fh:
        fh.write(svg)
    print(f"{name:30s} {len(svg)/1024:6.1f} KB")
