"""Carana vector build (current working state, 2026-12-03).

Pipeline: land polygon from the class raster -> clip PDF vector strokes -> cut rivers
at lakes -> write GeoPackage layers -> QA overlay PNG.

Environment: C:\\DEV\\carana-gis\\Scripts\\python.exe (Python 3.11 + rasterio,
geopandas, shapely, pyogrio, scipy, matplotlib).

Known open defect (see HANDOVER-FARIS.md): the clip polygon is the class-raster land
polygon buffered 800 m, so the QA outline carries border strokes that cross into
Sumora/Katasi/Rimosa and reads as slivers. TODO(outline): build a clean country
polygon (coast + border centreline, or morphologically closed land mask) and use it
for both clip_poly and the boundaries layer; then reduce/remove the 800 m buffer.
"""
import pymupdf, numpy as np, rasterio, geopandas as gpd, os
from scipy import ndimage
from rasterio.features import shapes
from rasterio.transform import Affine
from shapely.geometry import shape, LineString
from shapely.ops import unary_union
from pyproj import CRS
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

PDF = r"C:\Users\malan\Downloads\Carana-Maps2.pdf"
BANDS = r"C:\DEV\carana-gis\out\carana_bands_full.tif"
FLAT = r"C:\DEV\carana-gis\out\carana_flat_p1.tif"
OUT = r"C:\DEV\carana-gis\out"
GPKG = OUT + r"\carana_layers.gpkg"
QA = r"C:\OBSIDIAN-VAULT\ASTRALIS\PROJECTS\SANDF\CARANA-DIGITAL\extract"
PT2M = 700.83          # metres per PDF point (100 km bar = 142.69 pt)
PAGE_H = 540.0
CRS_LOCAL = CRS.from_proj4(
    "+proj=tmerc +lat_0=0 +lon_0=55 +k=1 +x_0=0 +y_0=0 +datum=WGS84 +units=m +no_defs")

pop = gpd.read_file(GPKG, layer="pop_major", engine="pyogrio") if os.path.exists(GPKG) else None

# ---- land polygon (keep only components > 0.1% of the page) ----
with rasterio.open(BANDS) as s:
    arr = s.read(1); trf = s.transform
mask = (arr >= 0) & (arr <= 4)
lab, n = ndimage.label(mask)
sz = ndimage.sum(mask, lab, range(1, n + 1))
keep = [i + 1 for i, ss in enumerate(sz) if ss > 0.001 * mask.size]
m3 = np.isin(lab, keep)
land = unary_union([shape(g) for g, v in shapes(m3.astype("uint8"), mask=m3, transform=trf)]).buffer(0)
clip_poly = land.buffer(800)   # TODO(outline): replace with clean country polygon
print("land km2 %.0f parts %d" % (land.area / 1e6, len(getattr(land, "geoms", [land]))))

# ---- lakes from the flat raster (light cyan 204,255,255); flat is stored bottom-up ----
with rasterio.open(FLAT) as s:
    img = s.read([1, 2, 3]).transpose(1, 2, 0)
r_, g_, b_ = img[:, :, 0].astype(int), img[:, :, 1].astype(int), img[:, :, 2].astype(int)
lm = (abs(r_ - 204) < 12) & (abs(g_ - 255) < 8) & (abs(b_ - 255) < 8)
lab2, n2 = ndimage.label(lm)
sz2 = ndimage.sum(lm, lab2, range(1, n2 + 1))
keep2 = [i + 1 for i, ss in enumerate(sz2) if ss > 200]
m4 = np.isin(lab2, keep2)
tr_lake = Affine(350.415, 0, 0, 0, 350.415, 0)   # bottom-up: e=+px, f=0
lakes = unary_union([shape(g) for g, v in shapes(m4.astype("uint8"), mask=m4, transform=tr_lake)]).buffer(0).simplify(60)
lakes = lakes.intersection(land.buffer(200))
print("lakes parts %d area km2 %.0f" % (len(getattr(lakes, "geoms", [lakes])), lakes.area / 1e6))

# ---- vector paths from the PDF ----
doc = pymupdf.open(PDF); p = doc[0]

def PX(q):
    return (q.x if hasattr(q, "x") else q[0], q.y if hasattr(q, "y") else q[1])

def bez(p0, p1, p2, p3, n=8):
    o = []
    for i in range(1, n + 1):
        t = i / n; m = 1 - t
        o.append((m**3*p0[0] + 3*m*m*t*p1[0] + 3*m*t*t*p2[0] + t**3*p3[0],
                  m**3*p0[1] + 3*m*m*t*p1[1] + 3*m*t*t*p2[1] + t**3*p3[1]))
    return o

def pts_of(d):
    out = []
    for it in d["items"]:
        k = it[0]
        if k == "l":
            out += [PX(it[1]), PX(it[2])]
        elif k == "c":
            a1, b1, c1, e1 = PX(it[1]), PX(it[2]), PX(it[3]), PX(it[4])
            out.append(a1); out += bez(a1, b1, c1, e1)
        elif k == "re":
            rr = it[1]
            out += [(rr.x0, rr.y0), (rr.x1, rr.y0), (rr.x1, rr.y1), (rr.x0, rr.y1), (rr.x0, rr.y0)]
        elif k == "qu":
            q = it[1]
            out += [(q.ul.x, q.ul.y), (q.ur.x, q.ur.y), (q.lr.x, q.lr.y), (q.ll.x, q.ll.y), (q.ul.x, q.ul.y)]
    return out

def to_m(pts):
    return [(x * PT2M, (PAGE_H - y) * PT2M) for x, y in pts]

def klass(d):
    c = d.get("color")
    if not c:
        return None
    r, g, b = c
    if r > 0.80 and g < 0.28 and b < 0.28: return "roads_paved"
    if r > 0.85 and 0.45 < g < 0.75 and b < 0.30: return "roads_unpaved"
    if b > 0.70 and g > 0.60 and r < 0.25: return "rivers"
    if g > 0.65 and r < 0.45 and b < 0.45: return "boundaries"
    if r < 0.18 and g < 0.18 and b < 0.18: return "railway"
    return None

lines = {}
for d in p.get_drawings():
    rc = d["rect"]
    if rc.x0 < 205 and rc.y0 > 395:      # legend/scale corner
        continue
    if d.get("fill"):
        continue
    k = klass(d)
    if not k:
        continue
    pts = pts_of(d)
    if len(pts) < 2:
        continue
    ln = LineString(to_m(pts))
    if ln.length < 50:
        continue
    sub = ("coastline" if d.get("dashes") in (None, "[] 0") else "border") if k == "boundaries" else k
    lines.setdefault(k, []).append((ln, sub))

def explode(g):
    if g.is_empty: return []
    if g.geom_type == "LineString": return [g]
    if g.geom_type in ("MultiLineString", "GeometryCollection"):
        return [x for x in g.geoms if x.geom_type == "LineString"]
    return []

layers_d = {}
for k, rows in lines.items():
    feats = []
    for ln, sub in rows:
        g = ln.intersection(clip_poly)
        if k == "rivers":
            g = g.difference(lakes.buffer(10))
        for seg in explode(g):
            if seg.length >= 50:
                feats.append((seg, sub, round(seg.length)))
    layers_d[k] = feats

# ---- write GeoPackage (rebuild; keep pop_major) ----
order = ["roads_paved", "roads_unpaved", "railway", "rivers", "boundaries"]
if os.path.exists(GPKG):
    os.remove(GPKG)
if pop is not None:
    pop.to_file(GPKG, layer="pop_major", driver="GPKG", engine="pyogrio")
for k in order:
    feats = layers_d.get(k, [])
    if not feats:
        continue
    gdf = gpd.GeoDataFrame({"subtype": [f[1] for f in feats], "len_m": [f[2] for f in feats]},
                           geometry=[f[0] for f in feats], crs=CRS_LOCAL)
    gdf.to_file(GPKG, layer=k, driver="GPKG", engine="pyogrio")
    print("%-14s %4d km %.0f" % (k, len(feats), sum(f[2] for f in feats) / 1000))
if not lakes.is_empty:
    gpd.GeoDataFrame({"kind": ["water"] * len(getattr(lakes, "geoms", [lakes]))},
                     geometry=list(getattr(lakes, "geoms", [lakes])), crs=CRS_LOCAL
                     ).to_file(GPKG, layer="water_polys", driver="GPKG", engine="pyogrio")
    print("water_polys km2 %.0f" % (lakes.area / 1e6))

# ---- QA overlay ----
s = 2.0
rp = p.get_pixmap(matrix=pymupdf.Matrix(s, s), alpha=False)
img2 = np.frombuffer(rp.samples, np.uint8).reshape(rp.height, rp.width, rp.n)[:, :, :3]
fig, ax = plt.subplots(figsize=(img2.shape[1] / 140, img2.shape[0] / 140), dpi=140)
ax.imshow(img2)

def draw(geom, col, lw, fill=False, alpha=0.95):
    for gg in getattr(geom, "geoms", [geom]):
        if gg.geom_type == "Polygon":
            xs = [x / PT2M * s for x, y in gg.exterior.coords]
            ys = [(PAGE_H - y / PT2M) * s for x, y in gg.exterior.coords]
            ax.fill(xs, ys, color=col, alpha=alpha, lw=0) if fill else ax.plot(xs, ys, color=col, lw=lw)
        elif gg.geom_type == "LineString":
            xs = [x / PT2M * s for x, y in gg.coords]
            ys = [(PAGE_H - y / PT2M) * s for x, y in gg.coords]
            ax.plot(xs, ys, color=col, lw=lw, alpha=alpha)

draw(lakes, "#7fd4ff", 0, fill=True)
for k, col, lw in [("rivers", "#0060c0", 1.0), ("roads_unpaved", "#f39c12", 0.8),
                   ("railway", "#111111", 0.9), ("roads_paved", "#e00000", 1.1),
                   ("boundaries", "#00a000", 0.9)]:
    try:
        g = gpd.read_file(GPKG, layer=k, engine="pyogrio")
    except Exception:
        continue
    for geom in g.geometry:
        draw(geom, col, lw)
draw(clip_poly, "#000000", 0.5)
ax.axis("off")
plt.tight_layout(pad=0)
plt.savefig(QA + r"\QA_vectors4.png", bbox_inches="tight")
plt.close()
doc.close()
print("QA written")
