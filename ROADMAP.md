# ROADMAP

Carana Digital is an open, georeferenced reconstruction of the **Carana** training scenario —
a fictional country created by the United Nations Integrated Training Service for peace-operations
training. The goal is to give the scenario back to the world as usable, open, exercise-grade terrain
data, so that any training institution can plan, teach or simulate on it without rebuilding it.

Three milestones, in order. Each has an exit criterion you can check and a stated risk.

| Milestone | Deliverable | State |
|---|---|---|
| **M1** | A proper topographic map, national scale, published open | **In progress.** One defect open. |
| **M2** | A 3D digital globe showing Fasia and Carana | Not started |
| **M3** | Arma 3 terrain for selected locations | Not started |
| M4 | Consumer integration (INKUNDLA-3D, OVERWATCH) | Not started |

---

# M1 — A proper topographic map

## Goal

Publish a national topographic dataset of Carana that is *cartographically correct*: every line
stops where it should, the country outline is the true country outline, the layers are typed and
attributed, and the fidelity ceiling is stated so no planner mistakes inference for canon.

This is the foundation. Nothing in M2 or M3 is trustworthy if M1 is wrong.

## Where it stands

Built and verified on 2026-12-06:

| Layer | Features | Measure |
|---|---|---|
| Population centres | 11 | capital Galasi + 10 provincial capitals |
| Paved roads | 9 | 1,101 km |
| Unpaved roads and tracks | 232 | 4,093 km |
| Railway | 48 | 999 km |
| Rivers | 74 | 3,087 km |
| Boundaries | 13 | 3,118 km |
| Lakes | 7 | 277 km² |

Plus a 100 m national DEM (crisp and smoothed) and a 10 m tactical sample tile.

## Work remaining

1. **Fix the country outline.** *First task.* The clip polygon is the land polygon buffered 800 m.
   That buffer closes the 1-pixel slits that drawn strokes punch in the class raster, but it also
   creates a collar and sweeps border strokes outside the true border. Measured: **6,735 km² of
   false collar** on a 97,992 km² land mass, and **31 km of boundary line outside the true land**.
   Fix by repairing the mask (`scipy.ndimage.binary_closing`) and building a clean country polygon
   from the coastline and the dashed border strokes. See `docs/CONTEXT.md` §10 for the sequence.
2. **Split the boundary layer** into coastline, international and provincial, with a `level`
   attribute. Today all three share one green stroke and one layer.
3. **Topology clean.** Snap junctions, drop duplicate segments, split features at lakes, and check
   that rivers run downhill against the DEM.
4. **Remaining settlement tiers.** The sheet carries four tiers; we have one. Extract the brown
   circles (100k–1M), white circles (10k–100k) and black dots (<10k), match them to the place CSV,
   and keep one layer with a `class` attribute.
5. **EPSG:4326 export.** Keep the local metre frame as master; publish a WGS84 copy for the web and
   the globe. Confirm against the anchor in the vault's `GEOREFERENCE-FASIA.md`.
6. **The remaining sheets.** Pages 4 and 5 are thematic (hydrology, security); pages 6 and 7 sit at
   a different extent. Calibrate them separately and extract what page 1 lacks — notably airports,
   harbours and dams, which appear in the legend but are not yet separate layers.

## Exit criterion

- `qa_overlay.py` runs clean; the vision check shows no collar, no slivers, and no line in the sea
  or in a neighbour country.
- All four settlement tiers present and name-matched to the place CSV.
- Boundaries split by `level`.
- Data published as GeoPackage + GeoTIFF + GeoJSON under CC BY 4.0, with `NOTICE` and
  `docs/FIDELITY.md` stating provenance and the fidelity ceiling.
- The PyMuPDF question resolved, so the published code's licence is true (see
  `docs/LICENSING.md` §4).

## Risk

**The fidelity ceiling is the real risk, not the code.** The relief raster is 721 × 725 pixels over
the whole sheet: the finest real elevation information is about **525 m per cell**. A national DEM
at 100 m is already interpolation between band edges. Publishing it without that statement invites
a planner to read precision that is not there. `docs/FIDELITY.md` is a deliverable of M1, not a
footnote.

---

# M2 — A 3D digital globe with Fasia and Carana

## Goal

A browsable 3D globe on which the continent **Fasia** and the country **Carana** are visible and
navigable, with Carana carrying the M1 terrain. The globe is the thing a training audience
recognises instantly, and it is the most persuasive form of the "give it back" idea: anyone can
open it in a browser and see the country their exercise is set in.

## What must be authored, and what is invented

This is the honest heart of M2. **The source sheet shows Carana and three neighbours only.** Fasia
as a *continent* does not exist in the source as geometry. So:

| Element | Status |
|---|---|
| Carana coastline and borders | **Measured** from the sheet. |
| Sumora, Katasi, Rimosa (neighbour countries) | **Partly measured** — their shared borders are drawn; their far extents are not. |
| Fasia continent outline | **Invented.** Must be authored, logged, and labelled as invented in the dataset and on the globe. |
| Any terrain outside Carana | **Invented or absent.** |

That is acceptable — the precedent is strong: the DTRA "Atlantis" dataset is an entire fictitious
continent built deliberately as *geo-typical, politically neutral geography for large-area
wargaming*. Inventing a continent outline for a training scenario is a recognised practice, done at
scale before. What is not acceptable is hiding it. The globe must mark invented extents, and the
dataset must carry an `invented: true` attribute on authored geometry.

## Technical approach

| Layer | Choice | Why |
|---|---|---|
| Globe renderer | **CesiumJS** (Apache 2.0) | A true 3D globe with ellipsoid, camera and 3D Tiles. MapLibre GL is excellent but a globe is Cesium's native form. |
| Terrain streaming | **Self-hosted quantized-mesh** 3D Tiles | CesiumJS the *library* is free and open; Cesium **ion** the *service* is commercial. Use the library and host our own tiles. |
| Simpler fallback | MapLibre GL JS + Terrain-RGB tiles | If the audience is web-map-first, MapLibre's `setTerrain` with raster-dem is lighter and needs no quantized-mesh pipeline. Worth a spike. |

**A prototype decision worth making early, not late:** Cesium wants quantized-mesh tiles; MapLibre
wants Terrain-RGB raster tiles. We can generate Terrain-RGB from our DEM with `rio-rgbify` in an
afternoon, and quantized-mesh needs a CTB pipeline. Since the two *consumers* (INKUNDLA-3D,
OVERWATCH) are Leaflet-class web-map stacks, **Terrain-RGB is the more reusable intermediate
product** — it feeds a Leaflet/MapLibre consumer directly and can be wrapped for Cesium later. Build
Terrain-RGB first.

## Work items

1. Author the Fasia continent polygon around Carana, log it as invention, and place it on the
   anchor in `GEOREFERENCE-FASIA.md` (lon 55E, lat 0N, nudge south if clear water is wanted).
2. Author the neighbour countries' far extents, or clip them at a stated radius and mark it.
3. Reproject the M1 layers to EPSG:4326 and publish as GeoJSON / vector tiles.
4. Build **Terrain-RGB tiles** from the DEM at 2–3 zoom levels (`rio-rgbify`, `rio-tiler`).
5. Stand up a CesiumJS globe: ellipsoid, our terrain, our layers, a hillshade, and a legend that
   states the fidelity ceiling on screen.
6. Publish as a static site (GitHub Pages / Cloudflare Pages) — no server required.

## Exit criterion

- A public URL where anyone can load the globe, tilt it, and see Fasia with Carana's terrain
  extruded from the ellipsoid.
- Invented geometry visibly marked, with a legend that says what is measured and what is authored.
- The site is static; no backend, no API key, no Cesium ion dependency.
- Terrain-RGB tiles published as an open dataset in their own right, so a consumer can skip the
  globe entirely.

## Risk

**The globe can make invention look like fact.** A rendered 3D continent reads as authoritative.
Mitigation: a permanent on-screen legend, an `invented` attribute in the data, and a rule in
`docs/FIDELITY.md` that no authored polygon ships without its flag. Test: hand the globe to someone
who has never heard of Carana and ask what is real.

---

# M3 — Arma 3 terrain for selected locations

## Goal

Terrain for Arma 3 at **selected key locations**, not for the whole country. The country cannot be
one Arma tile, and pretending otherwise produces a useless map.

## Why "selected locations" is not a compromise, but arithmetic

Verified 2026-12-06 against the PMC Arma 3 terrain reference (grid/cell table) and the Bohemia
Terrain Builder guidance. Three hard constraints govern every terrain:

1. **The heightmap cell count must be a power of two**: 256, 512, 1024, 2048, 4096, or 8192.
2. **The heightmap must be square.** A non-square extent has to be padded or clipped.
3. **The 8192 grid is unstable.** The reference states plainly: "Do NOT use 8192 grid heightmap" —
   Terrain Builder freezes or crashes.

Terrain size in metres is **grid × cell size**. Carana is **504.6 × 378.4 km** and is not square,
so covering the whole country in one tile is not merely coarse — it breaks constraint 2 and needs
the grid that constraint 3 forbids:

| Grid | Cell size to span 504 km | Verdict |
|---|---|---|
| 2048 | 246 m | Coarse beyond use. |
| 4096 | 123 m | Still very coarse; terrain would be mush. |
| 8192 | 62 m | **Explicitly unstable. Forbidden by the reference.** |

For a **20 km tactical window**, the numbers are comfortable and the grid stays sane:

| Grid | Cell size | Extent |
|---|---|---|
| 2048 | 10 m | 20.48 km |
| 4096 | 5 m | 20.48 km |

So the design is: **a national map that is not Arma terrain, plus several ~20 km Arma terrains** for
the towns and training areas that exercises actually use. This is not a compromise forced on us by
effort; it is what the engine's own constraints permit.

## The honesty problem, stated plainly

Our national DEM is 100 m, and the true information ceiling in the source is about **525 m per
cell**. An Arma terrain at **10 m cells is fifty times finer than the source contains.** It is not
"Carana terrain" — it is a *plausible surface shaped from Carana's elevation bands*. That is
legitimate for training, and it must be labelled. The label goes in the terrain's own description
and in the accompanying readme, not only in our docs.

This is why M3 depends on **sub-map authoring** (M1 item 8 in the vault backlog): a 1:50,000
authored sub-map for a named town is the only honest source of 10 m detail. The chain is:

```
M1 national sheet (525 m true)  ->  authored 1:50,000 sub-map  ->  M3 10 m Arma terrain
```

Skip the middle step and the Arma terrain is decoration pretending to be survey.

## Work items

1. Choose the locations by **exercise use**, not by coverage. Ask the operator which towns and
   areas recur; the vault task file lists this as a standing action.
2. Author a 1:50,000 sub-map for each chosen location: contour lines, hydrography enforced to stop
   terracing, land cover classes for the surface mask.
3. Export: heightmap (ASCII grid), satellite texture and surface mask at matching resolution.
4. Package as a PBO with a readme stating provenance and the invented-detail caveat.

## Exit criterion

- At least **one** Arma 3 terrain that loads in the editor, runs, and shows a recognisable
  reconstruction of a named Carana location.
- Its readme states: derived from a 1:525,000-class source, detail authored for playability, not
  survey.
- The published terrain is **data only** — heightmap, satellite texture, surface mask and config —
  with no Bohemia objects, samples or extracted game files. Every file published is our own work.
- The pipeline that produced it is open and rerunnable.

## Open decision, owed by the operator

How to licence the built terrain. Two defensible readings, set out in `docs/LICENSING.md` §5:

- **Open reading (recommended for the data):** the terrain is our original creation from UN-derived
  geometry, so we license the heightmap and masks CC BY 4.0, and ship data only with no engine
  assets. Rule 6 of Bohemia's content rules supports this.
- **Cautious reading:** Bohemia's "tools ... non-commercial" clause (rule 2) restricts output
  produced with their tool. Under this reading the built terrain carries a separate non-commercial
  statement while the source data and tooling stay fully open.

Both keep the important part — the data and the pipeline — open. The operator rules before M3
starts, after the Tools End User License has been read in full for the current version.

## Risk

**Licensing, and it is not ours to resolve alone.** The reading above is a plain reading of published
terms, not legal advice. Read the *Tools End User License* in full before the milestone starts; do
not rely on a remembered reading or on this document. The engineering safeguard is simple and
absolute: **never publish a file extracted from the game.**

---

# M4 — Consumer integration

## Goal

Make the dataset directly usable by the two known consumers, so it is adopted rather than admired.

Both are web-map stacks:

| Consumer | Stack | What it needs from us |
|---|---|---|
| **INKUNDLA-3D** | Leaflet + proj4leaflet, React | Terrain-RGB tiles, GeoJSON layers, a projection note |
| **OVERWATCH** | Web map, C2 | GeoJSON / vector tiles, a basemap option |

**Neither is blocked by licensing.** CC BY 4.0 explicitly permits use inside a proprietary product;
the obligation on the consumer is credit and change-indication, which belongs in *their* docs.
That is the practical dividend of choosing CC BY over a copyleft data licence.

The real integration gap is **format**, not licence: a GeoPackage is a desktop GIS format, and a web
map wants tiles. M2's Terrain-RGB work and M1's GeoJSON export are therefore also the M4
deliverable. Recorded here so nobody re-solves it twice.

---

# Beyond

- **VBS4 terrain** — distant. The same DEM and vectors feed it if a licence ever appears.
- **Other UN scenarios** — the pipeline is not Carana-specific. Any UN fictional scenario sheet
  could be built with it. That is the longer-term value of publishing the tooling rather than only
  the data.
- **Community contribution** — the point of an open licence is that others improve the canon we
  cannot: add a town, author a sub-map, correct a name. `CONTRIBUTING.md` says how.

---

# Principles that hold across every milestone

1. **The canon is not ours to change.** Place names, duplicates and geography stay as the source
   has them. Refinements are deliverables, not corrections of the source.
2. **Invention is labelled, always.** Every authored feature carries a flag and appears in the
   fidelity statement. An unlabelled invention is the one failure that would make this project
   dishonest.
3. **State the ceiling.** The dataset is faithful at about 0.5–1 km horizontally and 200 m
   vertically. Anything finer is modelled. Say so everywhere the data is used.
4. **Open by default.** Data CC BY 4.0, code MIT. The engine artefact is the only exception, and it
   is named as one.
