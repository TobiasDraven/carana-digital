"""Standalone QA overlay: draw the current GeoPackage layers on the rendered map sheet.

Usage: C:\\DEV\\carana-gis\\Scripts\\python.exe C:\\DEV\\carana-gis\\src\\qa_overlay.py
Writes QA_vectors.png into the vault extract folder.
"""
import pymupdf, numpy as np, geopandas as gpd, pyogrio
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

PDF = r"C:\Users\malan\Downloads\Carana-Maps2.pdf"
GPKG = r"C:\DEV\carana-gis\out\carana_layers.gpkg"
QA = r"C:\OBSIDIAN-VAULT\ASTRALIS\PROJECTS\SANDF\CARANA-DIGITAL\extract\QA_vectors.png"
PT2M = 700.83
PAGE_H = 540.0

print("layers:", pyogrio.list_layers(GPKG).tolist())
for n in pyogrio.list_layers(GPKG)[:, 0]:
    g = gpd.read_file(GPKG, layer=n, engine="pyogrio")
    print("  %-14s %4d" % (n, len(g)))

doc = pymupdf.open(PDF)
p = doc[0]

s = 2.0
rp = p.get_pixmap(matrix=pymupdf.Matrix(s, s), alpha=False)
img = np.frombuffer(rp.samples, np.uint8).reshape(rp.height, rp.width, rp.n)[:, :, :3]
fig, ax = plt.subplots(figsize=(img.shape[1] / 140, img.shape[0] / 140), dpi=140)
ax.imshow(img)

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

try:
    lakes = gpd.read_file(GPKG, layer="water_polys", engine="pyogrio")
    for geom in lakes.geometry:
        draw(geom, "#7fd4ff", 0, fill=True)
except Exception as exc:
    # A QA render that silently drops a layer reports a clean map that is not
    # the map under test. Say it out loud and keep going.
    print("WARN: water_polys not drawn:", exc)
styles = {"rivers": ("#0060c0", 1.0), "roads_unpaved": ("#f39c12", 0.8),
          "railway": ("#111111", 0.9), "roads_paved": ("#e00000", 1.1),
          "boundaries": ("#00a000", 0.9)}
for layer, (col, lw) in styles.items():
    try:
        g = gpd.read_file(GPKG, layer=layer, engine="pyogrio")
    except Exception as exc:
        print("WARN: %s not drawn: %s" % (layer, exc))
        continue
    for geom in g.geometry:
        draw(geom, col, lw)

ax.axis("off")
plt.tight_layout(pad=0)
plt.savefig(QA, bbox_inches="tight")
plt.close()
doc.close()
print("QA written:", QA)
