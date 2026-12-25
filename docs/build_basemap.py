"""Draw the base map from public-domain lines, so the site needs no map tiles and no API key.

Sources: US Census Bureau boundaries, packaged by us-atlas 3.0.1, and Natural Earth.
Run: python build_basemap.py [folder with files already downloaded]
Writes data/base.json (always loaded) and data/detail.json (loaded when zoomed in).
"""
import collections
import json
import math
import pathlib
import sys
import tempfile
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
NE = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"
FILES = {
    "counties.json": "https://cdn.jsdelivr.net/npm/us-atlas@3.0.1/counties-10m.json",
    **{f + ".json": NE + f + ".geojson" for f in ("ne_50m_admin_0_countries_lakes", "ne_10m_lakes", "ne_10m_populated_places_simple", "ne_10m_roads", "ne_10m_rivers_lake_centerlines")},
}
CODES = ("Alabama:AL Alaska:AK Arizona:AZ Arkansas:AR California:CA Colorado:CO Connecticut:CT Delaware:DE District_of_Columbia:DC Florida:FL Georgia:GA Hawaii:HI Idaho:ID Illinois:IL Indiana:IN Iowa:IA Kansas:KS "
         "Kentucky:KY Louisiana:LA Maine:ME Maryland:MD Massachusetts:MA Michigan:MI Minnesota:MN Mississippi:MS Missouri:MO Montana:MT Nebraska:NE Nevada:NV New_Hampshire:NH New_Jersey:NJ New_Mexico:NM New_York:NY "
         "North_Carolina:NC North_Dakota:ND Ohio:OH Oklahoma:OK Oregon:OR Pennsylvania:PA Rhode_Island:RI South_Carolina:SC South_Dakota:SD Tennessee:TN Texas:TX Utah:UT Vermont:VT Virginia:VA Washington:WA "
         "West_Virginia:WV Wisconsin:WI Wyoming:WY")
CODES = dict(x.replace("_", " ").split(":") for x in CODES.split())


def load(cache, name):
    path = cache / name
    if not path.exists():
        print("downloading", FILES[name])
        urllib.request.urlretrieve(FILES[name], path)
    return json.loads(path.read_text(encoding="utf-8"))


def thin(pts, tol):
    """Douglas-Peucker. Drops points that move the line by less than tol degrees."""
    if len(pts) < 3:
        return pts
    keep, stack = {0, len(pts) - 1}, [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        (x1, y1), (x2, y2) = pts[a], pts[b]
        dx, dy = x2 - x1, y2 - y1
        d2 = dx * dx + dy * dy
        best, at = tol * tol, None
        for i in range(a + 1, b):
            px, py = pts[i][0] - x1, pts[i][1] - y1
            t = max(0, min(1, (px * dx + py * dy) / d2)) if d2 else 0
            e = (px - t * dx) ** 2 + (py - t * dy) ** 2
            if e > best:
                best, at = e, i
        if at:
            keep.add(at)
            stack += [(a, at), (at, b)]
    return [pts[i] for i in sorted(keep)]


def flat(pts, digits=3):
    """One list per line: lat, lon, lat, lon."""
    return [round(v, digits) for x, y in pts for v in (y, x)]


def width(r):
    return max(p[0] for p in r) - min(p[0] for p in r)


def middle(ring):
    """Where a label fits best: far from every edge, and near the center when many spots are equal. Up and down counts for less, because words are wide."""
    k = math.cos(math.radians(sum(y for x, y in ring) / len(ring))) / 1.5
    pts = [(x * k, y) for x, y in ring]
    edges = list(zip(pts, pts[1:] + pts[:1]))

    def room(px, py):
        inside, best = False, 1e9
        for (x1, y1), (x2, y2) in edges:
            if (y1 > py) != (y2 > py) and px < (x2 - x1) * (py - y1) / (y2 - y1) + x1:
                inside = not inside
            dx, dy = x2 - x1, y2 - y1
            t = max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy or 1)))
            best = min(best, math.hypot(px - x1 - t * dx, py - y1 - t * dy))
        return best if inside else -best

    x0, x1, y0, y1 = min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)
    cx, cy, sx, sy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    mx, my = cx, cy
    for _ in range(4):  # a coarse grid, then finer ones around the best point
        _, cx, cy = max((room(cx + i * sx / 10, cy + j * sy / 10) - 0.12 * math.hypot(cx + i * sx / 10 - mx, cy + j * sy / 10 - my), cx + i * sx / 10, cy + j * sy / 10) for i in range(-10, 11) for j in range(-10, 11))
        sx, sy = sx / 5, sy / 5
    return [round(cy, 3), round(cx / k, 3)]


def lines(geom):
    t, c = geom["type"], geom["coordinates"]
    return [c] if t == "LineString" else c if t in ("MultiLineString", "Polygon") else [r for p in c for r in p]


def touches(pts, box):
    w, s, e, n = box
    return any(w < x < e and s < y < n for x, y in pts)


def main():
    cache = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(tempfile.mkdtemp())
    topo = load(cache, "counties.json")
    (kx, ky), (ox, oy) = topo["transform"]["scale"], topo["transform"]["translate"]
    arcs = []
    for arc in topo["arcs"]:
        x = y = 0
        out = []
        for dx, dy in arc:
            x, y = x + dx, y + dy
            out.append((x * kx + ox, y * ky + oy))
        arcs.append(out)
    small = [thin(a, 0.006) for a in arcs]

    def ring(ids):
        out = []
        for i in ids:
            a = small[i] if i >= 0 else small[~i][::-1]
            out += a if not out else a[1:]
        return out

    def outer(geom):
        """Rings as lists of arc numbers. Tiny islands add bytes and cannot be seen at these scales."""
        every = [r for poly in ([geom["arcs"]] if geom["type"] == "Polygon" else geom["arcs"]) for r in poly]
        every.sort(key=lambda r: -width(ring(r)))
        return every[:1] + [r for r in every[1:] if width(ring(r)) > 0.04]

    # Neighbors share a border, so each arc is stored once and shapes point at it. ~n means arc n backwards, as in TopoJSON.
    order = {}

    def shape(geom):
        return [[order.setdefault(i, len(order)) if i >= 0 else ~order.setdefault(~i, len(order)) for i in r] for r in outer(geom)]

    def named(geom):
        big = max((ring(r) for r in outer(geom)), key=lambda r: abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1]))))
        return {"name": geom["properties"]["name"], "at": middle(big), "rings": shape(geom)}

    def used(name):
        n = collections.Counter()
        for g in topo["objects"][name]["geometries"]:
            if g["type"] is None:
                continue
            for poly in ([g["arcs"]] if g["type"] == "Polygon" else g["arcs"]):
                for r in poly:
                    n.update(i if i >= 0 else ~i for i in r)
        return n

    states, counties = used("states"), used("counties")
    shapes, islands = {}, []
    for g in topo["objects"]["states"]["geometries"]:
        if g["properties"]["name"] in CODES:
            shapes[CODES[g["properties"]["name"]]] = named(g)
        else:  # Puerto Rico and the other territories
            islands += shape(g)
    assert len(shapes) == 51, len(shapes)
    nc = {g["properties"]["name"].replace(" ", "-"): named(g) for g in topo["objects"]["counties"]["geometries"] if g["id"].startswith("37")}
    assert len(nc) == 100, len(nc)
    abroad = []
    for f in load(cache, "ne_50m_admin_0_countries_lakes.json")["features"]:
        if f["properties"]["ADM0_A3"] in ("CAN", "MEX", "CUB", "BHS"):
            abroad += [thin(r, 0.03) for r in lines(f["geometry"]) if touches(r, (-170, 14, -50, 72))]
    places = []
    for f in load(cache, "ne_10m_populated_places_simple.json")["features"]:
        p = f["properties"]
        if p["adm0_a3"] == "USA":
            places.append([p["name"], round(p["latitude"], 3), round(p["longitude"], 3), p["scalerank"], p["pop_max"]])
    places.sort(key=lambda p: (p[3], -p[4]))
    base = {
        "abroad": [flat(r, 2) for r in abroad if len(r) > 3],
        "states": dict(sorted(shapes.items())), "nc": dict(sorted(nc.items())), "islands": islands,
        "borders": [order.setdefault(i, len(order)) for i, n in states.items() if n > 1],
        "places": [p[:4] for p in places],
    }
    base["arcs"] = [flat(small[i]) for i in order]
    usa = (-125, 24, -66, 49.5)
    detail = {
        "counties": [flat(small[i]) for i, n in counties.items() if n > 1 and i not in states],
        "lakes": [flat(thin(r, 0.006)) for f in load(cache, "ne_10m_lakes.json")["features"] if f["geometry"] and (f["properties"].get("scalerank") or 0) > 1 for r in lines(f["geometry"]) if touches(r, usa)],
        "rivers": [flat(thin(r, 0.008)) for f in load(cache, "ne_10m_rivers_lake_centerlines.json")["features"] if f["geometry"] and f["properties"].get("featurecla") == "River" for r in lines(f["geometry"]) if touches(r, usa)],
        "roads": [flat(thin(r, 0.006)) for f in load(cache, "ne_10m_roads.json")["features"] if f["geometry"] and f["properties"]["sov_a3"] == "USA" and f["properties"]["type"] == "Major Highway" for r in lines(f["geometry"]) if touches(r, usa)],
    }
    for name, obj in (("base.json", base), ("detail.json", detail)):
        path = HERE / "data" / name
        path.write_text(json.dumps(obj, separators=(",", ":"), ensure_ascii=False), encoding="utf-8", newline="\n")
        print(name, path.stat().st_size // 1024, "KB", {k: len(v) for k, v in obj.items()})


if __name__ == "__main__":
    main()
