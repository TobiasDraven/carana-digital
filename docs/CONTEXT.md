# CONTEXT — carana-gis operational contract

Binding contract for any agent that touches this tree. Read this before the first command.
Written 2026-12-06 by Faris al-Faris on taking ownership of the build from Apex.

**This file is editable. Amend it in the same commit as the change that made it stale.** A stale
contract steers every child wrong at once. `AGENTS.md` is a pointer to this file and is not edited
after creation, because editing it raises a Hermes approval the operator may not be present for.

Authority split: the vault handover and plan are authoritative for **design intent**
(`ASTRALIS\PROJECTS\SANDF\CARANA-DIGITAL\`). This file is authoritative for **how to work here**.

---

## 1. What this project is

Digitise the 2025 United Nations fiction **Carana** (continent Fasia) from one PDF map sheet
into a normalised GIS product: vector layers plus a DEM, good enough to plan from infantry
section to national level.

- Source canon: `C:\Users\malan\Downloads\Carana-Maps2.pdf` — 7 pages at 720 x 540 pt.
- Page 1 is the Topography sheet and is the only page digitised. Pages 2 and 3 repeat the
  settlement base at identical coordinates. Pages 4 and 5 are river/line sheets. Pages 6 and 7
  sit at a different extent and are not yet calibrated.
- Arma 3 terrain and VBS4 are later stretch goals. Neither is current work.

**Canon rule, non-negotiable: do not alter the map.** Duplicate place names on the sheet stay.
Anything finer than the sheet is invention and must be written into the task file or the manifest.

## 2. Repo map

```
C:\DEV\carana-gis\
├── AGENTS.md                 pointer to this file (do not edit)
├── docs\CONTEXT.md           this contract
├── docs\HANDOVER.md          session handover; a snapshot, consumed then cleared
├── docs\FIDELITY.md          measured vs inferred vs invented
├── docs\LICENSING.md         the licence split and its two obstacles
├── docs\QUALITY.md           the Rigour gate: command, scope, traps
├── README.md                 short entry point; the public front door
├── ROADMAP.md                M1 map, M2 globe, M3 Arma terrain, M4 consumers
├── CHANGELOG.md              release notes
├── CONTRIBUTING.md           how an outside contributor works here
├── CITATION.cff              citation metadata for the dataset
├── LICENSE                   data and docs, CC BY 4.0
├── LICENSE-CODE              code grant, scoped for the AGPL dependency
├── NOTICE                    UN provenance and the compliance table
├── rigour.yml                the quality gate config; protected, do not hand-edit
├── .claude\settings.json     Rigour hook wiring, version-pinned
├── .mcp.json                 MCP server wiring for this repo
├── .github\
│   ├── workflows\fidelity.yml    CI: refuses the source sheet and Arma files
│   ├── workflows\quality.yml     CI: runs the Rigour gate on every push
│   ├── RELEASE-CHECKLIST.md      run before any release
│   ├── ISSUE_TEMPLATE\fidelity-issue.md
│   └── PULL_REQUEST_TEMPLATE.md
├── src\
│   ├── extract_pop.py        PDF red-tier population centres -> pop_major (run FIRST on a clean machine)
│   ├── build_vectors.py      the pipeline: land polygon, lakes, stroke classify, clip, GeoPackage, QA
│   └── qa_overlay.py         standalone QA render of every layer onto the sheet
├── out\                      binaries — rasters + GeoPackage (~37 MB), NEVER in the vault
│   ├── carana_flat_p1.tif                    flattened page 1, 1440x1080, 350.4 m/px, BOTTOM-UP
│   ├── carana_bands_full.tif                 class raster 0-4 (100..900 m) + 255, full page
│   ├── carana_dem_full_100m.tif              national DEM, open steps, 5046x3785 at 100 m
│   ├── carana_dem_full_100m_smooth.tif       modelled, Gaussian sigma 6
│   ├── carana_layers.gpkg                    seven vector layers
│   └── tile_10m_sample.tif                   20 km tactical tile at 10 m
├── Lib\ Scripts\ share\ pyvenv.cfg           the venv — Scripts is BINARY dir, not source
└── .lock .gitignore CACHEDIR.TAG             uv venv artefacts
```

Everything else — plan, architecture, dossier, manifest, QA images — lives in the vault at
`C:\OBSIDIAN-VAULT\ASTRALIS\PROJECTS\SANDF\CARANA-DIGITAL\`. The vault must not carry binaries:
it syncs through Syncthing.

## 3. Environment

The venv exists. **Do not create another one.**

```
C:\DEV\carana-gis\Scripts\python.exe      Python 3.11.16 (uv venv)
```

Installed: rasterio 1.4.4, shapely 2.2.0, geopandas 1.2.1, pyproj 3.7.2, pyogrio 0.13.0,
scipy, pymupdf, pandas, matplotlib.

- **Use the `pyogrio` engine for every GeoPackage read and write. Never fiona.** pyogrio
  carries GDAL 3.12.4 and fiona carries GDAL 3.9.1; mixing them warns on version mismatch.
- **No QGIS, no system GDAL, no OSGeo4W.** GDAL ships inside the wheels.
- Host is a 16 GB machine. Keep grid sizes sensible; the reasoning is in
  `ARCHITECTURE-RESOLUTION.md` §"Why not a national 10-20 m DEM".

If the venv is ever lost:

```
uv venv --python 3.11 C:\DEV\carana-gis
uv pip install --python C:\DEV\carana-gis\Scripts\python.exe ^
  rasterio shapely geopandas pyproj pyogrio scipy pymupdf pandas matplotlib
```

## 4. Commands

Run from `C:\DEV\carana-gis`:

```
Scripts\python.exe src\extract_pop.py       # clean machine only: pop_major must exist first
Scripts\python.exe src\build_vectors.py     # rebuild the GeoPackage; preserves pop_major
Scripts\python.exe src\qa_overlay.py        # QA render -> vault extract\QA_vectors.png
```

`build_vectors.py` deletes and rewrites `carana_layers.gpkg`. It re-reads `pop_major` from the
existing GeoPackage before deletion, so `pop_major` survives — but on a clean machine
`extract_pop.py` must run first or that layer is absent.

## 5. Georeference — the numbers

| item | value |
|---|---|
| scale | 700.83 m per PDF point (drawn 100 km bar = 142.69 pt) |
| sheet extent | 720 x 540 pt = 504.6 x 378.4 km, ~1:2,000,000 |
| CRS | local Transverse Mercator, lon_0 55E, lat_0 0N, WGS84, metres |
| mapping | `x_m = x_pt * 700.83`, `y_m = (540 - y_pt) * 700.83` |
| elevation bands | 0-200, 200-400, 400-600, 600-800, 800-1000 m; classes 0-4; midpoints 100-900 m |
| sea | drawn cyan (0, 204, 255) |
| lowland | #ffffcc — **land, not sea** |
| lake fill | light cyan (204, 255, 255) — **not** the sea colour |

Fidelity ceiling, stated plainly: about ±0.5 to 1 km horizontal, 200 m vertical banding, no
gradient inside a band. Anything under about 1 km is invention.

## 6. Pitfalls — traps already paid for

- **A tight clip against the class raster destroys drawn lines.** Every drawn stroke punches a
  1-pixel nodata slit into the class raster, so a tight clip slices rivers out entirely. Repair
  the mask (`scipy.ndimage.binary_closing`) before clipping. Do not solve this with a wide buffer:
  the old 800 m buffer added 6,735 km2 of collar and swept border strokes into neighbours.
- **`carana_flat_p1.tif` is stored bottom-up.** Georeference it with `Affine(350.415, 0, 0, 0,
  350.415, 0)` — `e=+px, f=0`. The band raster's top-down transform mirrors the lakes out of the
  country and they vanish.
- **Cyan is both sea and rivers; lake fill is a lighter cyan.** Never use one colour filter for
  both, or the sea becomes a lake or the lakes disappear.
- **Boundaries, coastline and province lines all share green.** Split by dash pattern
  (`dashes` attribute) before attributing. Solid = coastline; dashed = international or province.
- **#ffffcc is 0-200 m lowland, not sea.** An early build flood-filled it from the page edge and
  drowned the lowland.
- **`hermes\cache\scratch` is pruned after about a day.** Durable code belongs in `src`.
- **`Scripts\` is the venv binary directory.** Source goes in `src`, never in `Scripts`.
- **A subagent or lane summary is a self-report.** Verify counts against the GeoPackage.

## 7. Baseline — compare every rebuild against this

| layer | features | measure |
|---|---|---|
| pop_major | 11 | 1 capital star (Galasi) + 10 red circles |
| roads_paved | 9 | 1,101 km |
| roads_unpaved | 232 | 4,093 km |
| railway | 48 | 999 km |
| rivers | 74 | 3,087 km |
| boundaries | 13 | 3,118 km (7 border + 6 coastline) |
| water_polys | 7 | 277 km2 |

Land mass 97,992 km2 in 3 parts. A collapse in any count means the clip broke again — stop and
diagnose before committing. Recount at read time; a green against a stale baseline is a fabricated
green.

## 8. Delivery contract

Before you call any change done:

1. `qa_overlay.py` runs clean (exit 0) and prints all seven layers with counts.
2. Vision check `extract\QA_vectors.png` and `QA_vectors4.png`: no line in the sea, no line in a
   neighbour country, lakes cover rivers, rivers stop at the coast, no outline slivers.
3. Feature counts are in the same order of magnitude as §7, per layer.
4. `pop_major` still has 11 rows with names.
5. The GeoPackage opens in geopandas with no warning.

## 9. Standing orders

- **Prior art first.** Before hand-rolling any GIS method, find the code that already has the
  shape and read it. GDAL/rasterio/scipy idioms are well solved.
- **Root cause, not patch.** Fix at the shared function all callers route through.
- **One stroke, one intent.** Do not refactor while fixing a defect. Verify, then next.
- **Mark any deliberate shortcut** with `# faris: <ceiling>. <upgrade path>.`
- **Never delete without archive.** Binaries stay out of the vault on purpose.
- **Report into the task file** `COMMON\TASKS\CARANA DIGITAL.md`: Current Context, Action Items,
  one Activity Log entry, defects in Agent Corner. Keep to the checker ceilings
  (`COMMON\AGENTS\SCRIPTS\CHECKS\check-task.py`, 20 words per entry).
- **Delegation preference (operator, in the CODE-DEV canvas):** prefer `sophon` first, then
  `decanus` for critical work.
- **BOARD: `carana-digital` (operator ruling, 2026-12-07).** Every card for this project goes on
  the `carana-digital` board until the operator lifts the rule — not `FARIS`, not MAIN. Pass
  `board='carana-digital'` to every `kanban_*` call. The board is already the active board
  (`hermes kanban boards switch carana-digital`), but a tool call must still name it or it resolves
  to the default and the card lands on the wrong board.
- **Cards follow `SUBAGENT-PROFILE-KANBAN-WORKFLOW.md`.** One writer per file; each body carries
  its own decisions; paste `SOPHON-DELEGATION-SOP.md` into every Sophon card; a cheap profile gets a
  bounded mechanical card under about 25 minutes. No worker commits — Faris commits.
- **Version control:** this repo is a git repo. Commit with a Conventional Commit message. Faris
  commits self-identify: `git -c user.name="Faris al-Faris" -c user.email=faris@openclaw.ai
  commit`. Do not touch `openclaw.ai` DNS or identity.
- **THIS REPO IS PUBLIC (operator, 2026-12-06).** The private-repo rule of the same date is LIFTED.
  Carana Digital is an open-source project; the repository is published and pushed. The goal is to
  give the dataset and pipeline back to the UN training community.
- **The source sheet must never be committed.** It is not ours to redistribute. CI enforces this
  (`.github/workflows/fidelity.yml`); `git ls-files | grep -i carana-maps` must return nothing.
- **No file extracted from Arma 3 or any Bohemia Interactive product is ever committed.** Absolute
  rule. See `docs/LICENSING.md` §5.
- **Invention must be flagged.** Any authored geometry carries `invented: true` in the data and a row
  in `docs/FIDELITY.md` §6. CI checks the register.
- **Licensing split:** data and docs CC BY 4.0 (`LICENSE`), code MIT (`LICENSE-CODE`). `src/`
  currently imports PyMuPDF (AGPL), which blocks publishing the code as MIT until resolved — see
  `docs/LICENSING.md` §4. Do not describe the code licence as settled.
- **Before any release,** run `.github/RELEASE-CHECKLIST.md`. It is not decoration.
- **Quality gate: Rigour.** `npx --yes @rigour-labs/cli@7.1.0 check --ci` must print PASS with
  exit 0 before any commit that touches `src/`. Exit 3 is an internal error, never a pass.
  Full setup, scope, and the traps: `docs/QUALITY.md`.
- **One file, one responsibility.** The gate's `max_file_lines` is 350 — tighter than the 400
  ceiling the operator set, so no threshold was touched. Split along a contract boundary, never at
  an arbitrary line. Do not add a path holding source to `ignore:` to clear a finding.

## 10. Current defect — first task

The country outline. The clip polygon is the class-raster land polygon buffered 800 m. That
buffer closed the stroke slits but also created a collar and swept up border strokes near the
edge, so the QA outline reads as slivers of country outside the true border, and 31 km of
boundary line sits outside the true land polygon.

Fix, in order:
1. Replace the 800 m buffer with a **repaired mask**: `scipy.ndimage.binary_closing` on the land
   mask (3x3 or 5x5), label components, keep those above about 1 km2, polygonise, buffer 0-50 m.
2. Build a clean **country polygon**: green boundary strokes, separate coastline (solid) from
   borders (dashed) using `dashes`, close dashed gaps with a small buffer, polygonise the outer
   ring, intersect with the land mask. Use it for the QA outline AND the clip of every layer.
3. Clip `boundaries` to the country polygon so no segment crosses into a neighbour. Keep
   coastline as its own subtype.
4. Re-run QA and confirm visually: no collar, no slivers, every line stops at border or coast.

If one clean ring cannot be recovered from the dashes, the closed land mask alone is acceptable —
provided the outline is drawn from the polygon boundary, not a buffer, and boundaries are clipped
to the same polygon.

## 11. Backlog after the outline fix

1. Split `boundaries` into coastline / international / provincial with a `level` attribute.
2. Topology clean: snap junctions, drop duplicate segments, split features at lakes, check rivers
   run downhill against the DEM. Use shapely `linemerge` and `unary_union`; no heavy framework.
3. EPSG:4326 export for the digital globe; keep the local metre file as master.
4. Tiler: bbox + target resolution -> tile. 10-20 m for 20-50 km windows, coarse for national.
5. Remaining settlement tiers: brown circles (100k-1M), white circles (10k-100k), black dots
   (<10k). Reconcile with the 11 already in `pop_major`.
6. DEM rebuild script (lost when scratch was pruned; outputs are good — rebuild only if needed).
7. Pages 4-7: calibrate separately, they sit at a different extent.
8. Sub-maps for towns and sections in frequent exercise use. 1:50,000 baseline.
9. Arma 3 terrain export, later. Slices only — the country cannot be one tile.

## 12. Where the rest lives

| item | path |
|---|---|
| Build handover (design intent, authoritative) | `C:\OBSIDIAN-VAULT\ASTRALIS\PROJECTS\SANDF\CARANA-DIGITAL\HANDOVER-FARIS.md` |
| Plan and schema | `...\PLAN-MAP-DIGITISATION.md` |
| Architecture, tiling, resolution ceiling | `...\ARCHITECTURE-RESOLUTION.md` |
| Globe anchor | `...\GEOREFERENCE-FASIA.md` |
| Map dossier (Decanus, 12 sections) | `...\CARANA-2025-MAP-DOSSIER.md` |
| Build manifest and QA images | `...\extract\DATA-MANIFEST.md` |
| State of play, decisions, activity log | `C:\OBSIDIAN-VAULT\COMMON\TASKS\CARANA DIGITAL.md` |
| Project skill | Hermes skill `carana-gis` |
| Delegation rule and canvas | `COMMON\OBSIDIAN\CANVAS\CODE-DEV CANVAS.canvas` (CARANA group) |
