# carana-gis

GIS build for **Carana**, the 2025 United Nations fiction on the continent Fasia. The job is to
digitise the 2025 Topography sheet into vector layers plus a DEM, good enough to plan from
infantry section to national level.

**Read `AGENTS.md` first.** It is the binding contract: repo map, environment, commands,
georeference numbers, pitfalls, baseline counts and the delivery contract.

## Quick start

```bash
cd /c/DEV/carana-gis
Scripts/python.exe src/build_vectors.py      # rebuild GeoPackage from the PDF
Scripts/python.exe src/qa_overlay.py         # QA render into the vault extract folder
```

`extract_pop.py` runs first on a clean machine, before the first `build_vectors.py`.

## What it produces

- `out/carana_layers.gpkg` — seven layers: population centres, paved and unpaved roads, railway,
  rivers, boundaries, lake polygons.
- `out/*.tif` — a 100 m national DEM (crisp and smoothed) and a 10 m tactical sample tile.
- QA overlays in the vault at `ASTRALIS/PROJECTS/SANDF/CARANA-DIGITAL/extract/`.

Binaries stay in `out/`, outside the vault. The vault syncs through Syncthing and must not carry
large binaries.

## Docs

Plan, architecture, map dossier, data manifest and georeference notes live in the vault:
`C:\OBSIDIAN-VAULT\ASTRALIS\PROJECTS\SANDF\CARANA-DIGITAL\`.

## Status (2026-12-06)

Functional and parked. One known defect is the first task: the country outline carries a collar
and slivers from an 800 m clip buffer. See `AGENTS.md` §10.
