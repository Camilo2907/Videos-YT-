# Mapas base (Natural Earth, dominio público), proyección equirectangular simple. Dos mapas: «mundo» y «galilea».
import json, math, sys
MAPAS = {
    "mundo":   dict(lon0=-24, lon1=96, lat0=8, lat1=64, k=60, clat=38, sw=1.6),
    "galilea": dict(lon0=32.6, lon1=38.0, lat0=30.9, lat1=33.5, k=1300, clat=32, sw=2.4),
}
def tam(m):
    p = MAPAS[m]; c = math.cos(math.radians(p["clat"]))
    return round((p["lon1"] - p["lon0"]) * p["k"] * c), round((p["lat1"] - p["lat0"]) * p["k"])
def proy(m, lon, lat):
    p = MAPAS[m]; c = math.cos(math.radians(p["clat"]))
    return ((lon - p["lon0"]) * p["k"] * c, (p["lat1"] - lat) * p["k"])
# vistas: (mapa, lon0, lon1, lat0, lat1)
VISTAS = {
    "mundo":      ("mundo", -11, 92, 12, 59),
    "medio":      ("mundo", -10, 48, 22, 57),       # Mediterráneo + Britania
    "mediter":    ("mundo", 8, 48, 22, 42),
    "oriente":    ("mundo", 30, 88, 20, 42),       # Israel → India
    "ladakh":     ("mundo", 70, 82, 28, 38),
    "britania":   ("mundo", -8, 4, 49, 56),
    "israel":     ("galilea", 34.1, 36.5, 31.0, 33.4),
    "galilea":    ("galilea", 34.9, 35.9, 32.4, 33.0),
    "sefo":       ("galilea", 35.1, 35.5, 32.62, 32.84),
}
def transf(v):
    m, lo0, lo1, la0, la1 = VISTAS[v]
    x0, y0 = proy(m, lo0, la1); x1, y1 = proy(m, lo1, la0)
    s = min(1920 / (x1 - x0), 1080 / (y1 - y0))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return round(s, 4), round(960 - cx * s, 1), round(540 - cy * s, 1)

if __name__ == "__main__":
    D, OUTDIR = sys.argv[1], sys.argv[2]
    for m, p in MAPAS.items():
        W, H = tam(m); P = lambda lon, lat: proy(m, lon, lat)
        def inside(cs): return any(p["lon0"] - 2 <= x <= p["lon1"] + 2 and p["lat0"] - 2 <= y <= p["lat1"] + 2 for x, y in cs)
        def path(r, z=True): return "M" + "L".join(f"{a:.1f},{b:.1f}" for a, b in (P(x, y) for x, y in r)) + ("Z" if z else "")
        def polys(f, filt=None):
            out = []
            for ft in json.load(open(f"{D}/{f}"))["features"]:
                if filt and not filt(ft["properties"]): continue
                g = ft["geometry"]; gs = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
                for poly in gs:
                    if inside(poly[0]): out.append("".join(path(r) for r in poly))
            return out
        def lines(f, names=None):
            out = []
            for ft in json.load(open(f"{D}/{f}"))["features"]:
                if names and (ft["properties"].get("name") or "") not in names: continue
                g = ft["geometry"]; gs = [g["coordinates"]] if g["type"] == "LineString" else g["coordinates"]
                for l in gs:
                    if inside(l): out.append(path(l, False))
            return out
        land = polys("ne_50m_land.geojson")
        lakes = polys("ne_10m_lakes.geojson", lambda q: (q.get("name") or "") in ("Sea of Galilee", "Dead Sea"))
        borders = lines("ne_50m_admin_0_boundary_lines_land.geojson") if m == "mundo" else []
        rivers = lines("ne_50m_rivers_lake_centerlines.geojson", {"Jordan", "Nile", "Indus", "Euphrates", "Tigris", "Thames"})
        sw = p["sw"]
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<rect width="{W}" height="{H}" fill="#0b1626"/>
<g fill="#1d3050" stroke="#c9a227" stroke-opacity="0.55" stroke-width="{sw}" stroke-linejoin="round">{"".join(f'<path d="{d}"/>' for d in land)}</g>
<g fill="none" stroke="#c9a227" stroke-opacity="0.3" stroke-width="{sw*0.7:.1f}" stroke-dasharray="{sw*3:.0f} {sw*2.5:.0f}">{"".join(f'<path d="{d}"/>' for d in borders)}</g>
<g fill="none" stroke="#5f86b8" stroke-opacity="0.75" stroke-width="{sw*1.1:.1f}" stroke-linecap="round">{"".join(f'<path d="{d}"/>' for d in rivers)}</g>
<g fill="#0b1626" stroke="#5f86b8" stroke-opacity="0.85" stroke-width="{sw:.1f}">{"".join(f'<path d="{d}"/>' for d in lakes)}</g>
</svg>'''
        open(f"{OUTDIR}/mapa-{m}.svg", "w").write(svg)
        print(m, W, H, len(land), len(lakes), len(rivers), round(len(svg) / 1024), "KB")
