"""Extract Carana's red-tier population centres (capital star + red circles) to GPKG.

Requires extract/carana_places_p1.csv (253 place names from the PDF text layer).
Writes/replaces layer pop_major in the existing GeoPackage. Run build_vectors.py after,
because that script rebuilds the GPKG and preserves pop_major if present.
"""
import pymupdf, pandas as pd, geopandas as gpd
from shapely.geometry import Point
from pyproj import CRS
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

PDF = r"C:\Users\malan\Downloads\Carana-Maps2.pdf"
CSV = r"C:\OBSIDIAN-VAULT\ASTRALIS\PROJECTS\SANDF\CARANA-DIGITAL\extract\carana_places_p1.csv"
OUT = r"C:\DEV\carana-gis\out"
GPKG = OUT + r"\carana_layers.gpkg"
QA = r"C:\OBSIDIAN-VAULT\ASTRALIS\PROJECTS\SANDF\CARANA-DIGITAL\extract"
PT2M = 700.83
PAGE_H = 540.0
crs = CRS.from_proj4("+proj=tmerc +lat_0=0 +lon_0=55 +k=1 +x_0=0 +y_0=0 +datum=WGS84 +units=m +no_defs")

places = pd.read_csv(CSV)
doc = pymupdf.open(PDF)
p = doc[0]

reds = []
for d in p.get_drawings():
    f = d.get("fill"); r = d["rect"]
    if not f:
        continue
    R, G, B = f
    if R > 0.7 and G < 0.35 and B < 0.35:
        cx, cy = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
        if cx < 205 and cy > 395:      # legend swatches
            continue
        reds.append(dict(area=r.width * r.height, w=r.width, h=r.height, cx=cx, cy=cy))
circles = [x for x in reds if 6 <= x["area"] <= 30 and 2 <= x["w"] <= 6 and 2 <= x["h"] <= 6]
stars = [x for x in reds if x["area"] > 60]

def nearest(cx, cy):
    d2 = (places["marker_x"] - cx) ** 2 + (places["marker_y"] - cy) ** 2
    i = d2.idxmin()
    return places.loc[i, "name"], float(d2.loc[i] ** 0.5)

recs = []
for c in stars:
    nm, dd = nearest(c["cx"], c["cy"])
    recs.append(dict(name=nm, pop=">1,000,000", symbol="capital_star",
                     x_pt=c["cx"], y_pt=c["cy"], sym_m=round(c["w"] * PT2M)))
for c in circles:
    nm, dd = nearest(c["cx"], c["cy"])
    recs.append(dict(name=nm, pop="100,000-1,000,000", symbol="circle",
                     x_pt=c["cx"], y_pt=c["cy"], sym_m=round(c["w"] * PT2M), name_dist=round(dd, 1)))
for r in recs:
    r["x_m"] = round(r["x_pt"] * PT2M, 1)
    r["y_m"] = round((PAGE_H - r["y_pt"]) * PT2M, 1)
recs.sort(key=lambda r: r["x_pt"])
for r in recs:
    print("  %-10s %-13s (%.1f,%.1f)" % (r["name"], r["symbol"], r["x_pt"], r["y_pt"]))

gdf = gpd.GeoDataFrame(recs, geometry=[Point(r["x_m"], r["y_m"]) for r in recs], crs=crs)
gdf.to_file(GPKG, layer="pop_major", driver="GPKG", engine="pyogrio")
print("wrote pop_major rows", len(gdf))

s = 2.0
rp = p.get_pixmap(matrix=pymupdf.Matrix(s, s), alpha=False)
import numpy as np
img = np.frombuffer(rp.samples, np.uint8).reshape(rp.height, rp.width, rp.n)[:, :, :3]
fig, ax = plt.subplots(figsize=(img.shape[1] / 140, img.shape[0] / 140), dpi=140)
ax.imshow(img)
for r in recs:
    ax.plot(r["x_pt"] * s, r["y_pt"] * s, marker="*", ms=11, mfc="none", mec="magenta", mew=1.4)
    ax.text(r["x_pt"] * s + 6, r["y_pt"] * s - 6, r["name"], color="magenta", fontsize=8)
ax.axis("off")
plt.tight_layout(pad=0)
plt.savefig(QA + r"\QA_pop_major.png", bbox_inches="tight")
plt.close()
doc.close()
print("QA written")
