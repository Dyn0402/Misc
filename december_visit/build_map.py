"""Build the two inline SVG maps for the December visit page.

Reads Natural Earth GeoJSON and OSRM route JSON from the dl/ directory given as
argv[1] and writes overview.svg and paris.svg fragments into argv[2].
"""
import json, math, sys, os

DL, OUT = sys.argv[1], sys.argv[2]
COS = math.cos(math.radians(49))


def make_proj(lon0, lon1, lat0, lat1, width):
    k = width / ((lon1 - lon0) * COS)
    height = (lat1 - lat0) * k
    def p(lon, lat):
        return ((lon - lon0) * COS * k, (lat1 - lat) * k)
    return p, width, height


def dp(pts, tol):
    if len(pts) < 3:
        return pts
    (x1, y1), (x2, y2) = pts[0], pts[-1]
    dx, dy = x2 - x1, y2 - y1
    n = math.hypot(dx, dy) or 1e-9
    imax, dmax = 0, 0
    for i in range(1, len(pts) - 1):
        x, y = pts[i]
        d = abs(dy * x - dx * y + x2 * y1 - y2 * x1) / n
        if d > dmax:
            imax, dmax = i, d
    if dmax > tol:
        return dp(pts[: imax + 1], tol)[:-1] + dp(pts[imax:], tol)
    return [pts[0], pts[-1]]


def path(pts, close=False):
    s = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    return s + ("Z" if close else "")


def ring_in(ring, bb):
    lons = [c[0] for c in ring]; lats = [c[1] for c in ring]
    return not (max(lons) < bb[0] or min(lons) > bb[1] or max(lats) < bb[2] or min(lats) > bb[3])


def polys(geom):
    if geom["type"] == "Polygon":
        return [geom["coordinates"]]
    if geom["type"] == "MultiPolygon":
        return geom["coordinates"]
    return []


def lines(geom):
    if geom["type"] == "LineString":
        return [geom["coordinates"]]
    if geom["type"] == "MultiLineString":
        return geom["coordinates"]
    return []


def osrm(name):
    d = json.load(open(os.path.join(DL, f"route_{name}.json")))
    return d["routes"][0]["geometry"]["coordinates"]


# ---------------- Overview map ----------------
BB = (-0.4, 8.6, 45.75, 52.75)
P, W, H = make_proj(BB[0], BB[1], BB[2], BB[3], 640)
EXP = (BB[0] - 1, BB[1] + 1, BB[2] - 1, BB[3] + 1)


def proj_line(coords, tol=0.5):
    pts = [P(c[0], c[1]) for c in coords]
    if len(pts) > 3 and pts[0] == pts[-1]:
        m = len(pts) // 2  # closed ring: simplify each half so DP has a real baseline
        return dp(pts[: m + 1], tol)[:-1] + dp(pts[m:], tol)
    return dp(pts, tol)


land = []
borders = []
countries = json.load(open(os.path.join(DL, "countries.geojson")))
for f in countries["features"]:
    for poly in polys(f["geometry"]):
        if not ring_in(poly[0], EXP):
            continue
        rings = [proj_line(r, 0.6) for r in poly]
        land.append(" ".join(path(r, True) for r in rings if len(r) > 2))

rivers = []
for f in json.load(open(os.path.join(DL, "rivers.geojson")))["features"]:
    nm = f["properties"].get("name")
    if nm not in ("Loire", "Main", "Marne", "Rhine", "Rhône", "Seine", "Yonne"):
        continue
    for ln in lines(f["geometry"]):
        if ring_in(ln, EXP):
            rivers.append(path(proj_line(ln, 0.6)))

lakes = []
for f in json.load(open(os.path.join(DL, "lakes.geojson")))["features"]:
    if f["properties"].get("name") == "Lake Geneva":
        for poly in polys(f["geometry"]):
            lakes.append(path(proj_line(poly[0], 0.4), True))

routes = {
    "car-loire": proj_line(osrm("loire1") + osrm("loire2"), 0.4),
    "car-chartres": proj_line(osrm("chartres"), 0.4),
    "car-cdg": proj_line(osrm("cdg"), 0.4),
}
# Trains: approximate lines through the main stations on the way.
eurostar = [(2.3553, 48.8809), (2.75, 49.45), (3.05, 50.35), (3.6, 50.6), (4.3363, 50.8357),
            (4.75, 50.83), (5.5669, 50.6244), (6.0911, 50.7677), (6.5, 50.85), (6.9583, 50.9430),
            (6.7942, 51.2199), (6.7756, 51.4297), (7.0142, 51.4513), (7.4590, 51.5178)]
lyria = [(2.3733, 48.8443), (2.95, 48.45), (3.6, 47.95), (4.15, 47.35), (4.4676, 46.7653),
         (4.7769, 46.2829), (5.2163, 46.1993), (5.8256, 46.1103), (6.1425, 46.2101)]
routes["train-bp"] = [P(*c) for c in eurostar]
to_ams = [(7.4590, 51.5178), (7.0142, 51.4513), (6.7756, 51.4297), (6.8510, 51.4750), (6.2500, 51.8300),
          (5.8990, 51.9850), (5.1100, 52.0890), (4.9003, 52.3791)]
ams_back = [(4.9003, 52.3791), (4.7610, 52.3090), (4.4690, 51.9250), (4.4210, 51.2170), (4.3363, 50.8357),
            (3.6, 50.6), (3.05, 50.35), (2.75, 49.45), (2.3553, 48.8809)]
routes["train-bp2"] = [P(*c) for c in to_ams]
routes["train-bp3"] = [P(x + 0.06, y - 0.03) for x, y in ams_back]
routes["train-us"] = [P(*c) for c in lyria]
# Flight comes in from the west edge.
fl0 = P(BB[0], 49.55); fl1 = P(2.5698, 49.0040)
flight = f"M{fl0[0]:.1f},{fl0[1]:.1f} Q{(fl0[0]+fl1[0])/2:.1f},{fl0[1]-40:.1f} {fl1[0]:.1f},{fl1[1]:.1f}"

pins = [
    # key, lon, lat, label, dx, dy, anchor, size
    ("palaiseau", 2.2453, 48.7145, "Palaiseau", -9, 14, "end", "home"),
    ("paris", 2.3488, 48.8534, "Paris", 10, 8, "start", "big"),
    ("cdg", 2.5698, 49.0040, "CDG", 9, -4, "start", "pin"),
    ("chartres", 1.4876, 48.4477, "Chartres", -9, 4, "end", "pin"),
    ("chambord", 1.5170, 47.6161, "Chambord", 9, 4, "start", "pin"),
    ("amboise", 0.9860, 47.4136, "Amboise", -9, 0, "end", "pin"),
    ("chenonceau", 1.0703, 47.3249, "Chenonceau", 9, 12, "start", "pin"),
    ("dortmund", 7.4590, 51.5178, "Dortmund", 9, 4, "start", "pin"),
    ("amsterdam", 4.9003, 52.3791, "Amsterdam", -9, -6, "end", "pin"),
    ("geneva", 6.1425, 46.2101, "Geneva", -9, -8, "end", "pin"),
]

labels = [("FRANCE", 3.4, 47.75), ("GERMANY", 8.1, 50.25), ("BELGIUM", 4.6, 50.35),
          ("NETHERLANDS", 6.3, 52.55), ("SWITZERLAND", 7.5, 46.55), ("LUX.", 6.13, 49.75),
          ("UNITED KINGDOM", 0.6, 51.75)]


def svg_overview():
    o = [f'<svg viewBox="0 0 {W:.0f} {H:.0f}" class="map-svg" role="group" aria-label="Map of every place on the visit">']
    o.append(f'<rect width="{W:.0f}" height="{H:.0f}" class="m-sea"/>')
    o.append('<path class="m-land" d="' + " ".join(land) + '"/>')
    for d in lakes:
        o.append(f'<path class="m-lake" d="{d}"/>')
    for d in rivers:
        o.append(f'<path class="m-river" d="{d}"/>')
    for t, lon, lat in labels:
        x, y = P(lon, lat)
        o.append(f'<text class="m-country" x="{x:.0f}" y="{y:.0f}">{t}</text>')
    o.append(f'<path class="r r-flight" d="{flight}"/>')
    tx, ty = P(BB[0] + 0.1, 49.85)
    o.append(f'<text class="m-note" x="{tx:.0f}" y="{ty:.0f}">DL98 from Cincinnati</text>')
    for k, pts in routes.items():
        o.append(f'<path class="r r-{k}" d="{path(pts)}"/>')
    for key, lon, lat, lab, dx, dy, anc, kind in pins:
        x, y = P(lon, lat)
        o.append(pin(key, x, y, lab, dx, dy, anc, kind))
    o.append("</svg>")
    return "\n".join(o)


def pin(key, x, y, lab, dx, dy, anc, kind):
    r = {"big": 6, "home": 6, "pin": 5, "maybe": 5, "small": 4}[kind]
    return (f'<g class="pin pin-{kind}" data-k="{key}" tabindex="0" role="button" aria-label="{lab}">'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="14" class="hit"/>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" class="dot"/>'
            f'<text x="{x+dx:.1f}" y="{y+dy:.1f}" text-anchor="{anc}">{lab}</text></g>')


# ---------------- Central Paris map ----------------
PB = (2.262, 2.408, 48.826, 48.889)
Q, QW, QH = make_proj(PB[0], PB[1], PB[2], PB[3], 640)
seine = [(2.2650, 48.8335), (2.2714, 48.8384), (2.2758, 48.8467), (2.2794, 48.8501), (2.2875, 48.8557),
         (2.2928, 48.8601), (2.3015, 48.8628), (2.3136, 48.8638), (2.3196, 48.8638), (2.3289, 48.8603),
         (2.3375, 48.8583), (2.3413, 48.8573), (2.3488, 48.8559), (2.3575, 48.8524), (2.3593, 48.8499),
         (2.3665, 48.8437), (2.3757, 48.8389), (2.3895, 48.8306), (2.4000, 48.8265), (2.4100, 48.8240)]
cruise = seine[5:15]
metro14 = [(2.3786, 48.8386), (2.3733, 48.8443), (2.3470, 48.8610)]
rerb_s = [(2.3470, 48.8610), (2.3400, 48.8461), (2.3320, 48.8340), (2.3290, 48.8240)]
rerb_n = [(2.3470, 48.8610), (2.3553, 48.8809), (2.3640, 48.8900)]
ppins = [
    ("eiffel", 2.2935, 48.8597, "Bateaux Parisiens", -10, 20, "middle", "pin"),
    ("alma", 2.3007, 48.8638, "Bateaux-Mouches", 0, -12, "middle", "pin"),
    ("accor", 2.3786, 48.8386, "Accor Arena", 10, 14, "start", "pin"),
    ("gdl", 2.3733, 48.8443, "Gare de Lyon", 10, -6, "start", "pin"),
    ("gdn", 2.3553, 48.8809, "Gare du Nord", 10, 4, "start", "pin"),
    ("chatelet", 2.3470, 48.8610, "Châtelet", -9, -8, "end", "small"),
]


def svg_paris():
    o = [f'<svg viewBox="0 0 {QW:.0f} {QH:.0f}" class="map-svg" role="group" aria-label="Map of central Paris">']
    o.append(f'<rect width="{QW:.0f}" height="{QH:.0f}" class="m-land"/>')
    o.append(f'<path class="m-seine" d="{path([Q(*c) for c in seine])}"/>')
    o.append(f'<path class="r r-cruise" d="{path([Q(*c) for c in cruise])}"/>')
    o.append(f'<path class="r r-metro" d="{path([Q(*c) for c in metro14])}"/>')
    o.append(f'<path class="r r-rer" d="{path([Q(*c) for c in rerb_s])}"/>')
    o.append(f'<path class="r r-rer" d="{path([Q(*c) for c in rerb_n])}"/>')
    x, y = Q(2.3300, 48.8275)
    o.append(f'<text class="m-note" x="{x+6:.0f}" y="{y:.0f}">RER B to Palaiseau ↓</text>')
    x, y = Q(2.3640, 48.8880)
    o.append(f'<text class="m-note" x="{x+6:.0f}" y="{y:.0f}">RER B to CDG ↑</text>')
    x, y = Q(2.2700, 48.8420)
    o.append(f'<text class="m-river-label" x="{x+14:.0f}" y="{y+4:.0f}">Seine</text>')
    x, y = Q(2.3196, 48.8638)
    o.append(f'<text class="m-note" x="{x:.0f}" y="{y+22:.0f}" text-anchor="middle">Cruise loop</text>')
    x, y = Q(2.362, 48.8545)
    o.append(f'<text class="m-note" x="{x:.0f}" y="{y+22:.0f}">Metro 14</text>')
    for key, lon, lat, lab, dx, dy, anc, kind in ppins:
        x, y = Q(lon, lat)
        o.append(pin(key, x, y, lab, dx, dy, anc, kind))
    o.append("</svg>")
    return "\n".join(o)


open(os.path.join(OUT, "overview.svg"), "w").write(svg_overview())
open(os.path.join(OUT, "paris.svg"), "w").write(svg_paris())
print("overview", round(W), round(H), len(svg_overview()) // 1024, "KB")
print("paris", round(QW), round(QH), len(svg_paris()) // 1024, "KB")
