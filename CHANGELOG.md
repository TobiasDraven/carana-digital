# Changelog

All notable changes to this project. Format follows [Keep a Changelog](https://keepachangelog.com/);
versioning follows [Semantic Versioning](https://semver.org/).

Data and documentation are licensed CC BY 4.0; code is MIT. See `NOTICE` for provenance.

## [Unreleased]

### Added

- Open-source scaffolding: dual licence (`LICENSE` CC BY 4.0, `LICENSE-CODE` MIT), `NOTICE` with
  United Nations provenance and the compliance table, `CONTRIBUTING.md`, `CITATION.cff`,
  release checklist and a fidelity CI workflow.
- `ROADMAP.md` with three milestones and stated exit criteria:
  - M1 — a proper topographic map, published open (in progress)
  - M2 — a 3D digital globe with Fasia and Carana
  - M3 — Arma 3 terrain for selected locations
  - M4 — consumer integration (INKUNDLA-3D, OVERWATCH)
- `docs/FIDELITY.md`: what is measured, inferred and invented, and the 525 m elevation ceiling.
- `docs/LICENSING.md`: what may be published, and the three obstacles (PyMuPDF AGPL, Arma 3 terms,
  proprietary consumers).

### Changed

- `docs/CONTEXT.md` is the editable build contract; `AGENTS.md` is now a thin pointer to it, so it
  need not be edited after creation.

## [0.1.0] — 2026-12-06

First state under version control. The build predates this repository; it is recorded here as it
stood when ownership was taken.

### Added

- National 100 m DEM (stepped, and a Gaussian-smoothed modelled variant) and a 10 m tactical sample
  tile.
- GeoPackage with seven layers: `pop_major` (11), `roads_paved` (9), `roads_unpaved` (232),
  `railway` (48), `rivers` (74), `boundaries` (13), `water_polys` (7).
- Build pipeline in `src/`: `build_vectors.py`, `extract_pop.py`, `qa_overlay.py`.
- Repository contract and project skill.

### Known issues

- **The country outline is wrong.** The clip polygon is the land polygon buffered 800 m, which adds
  about 6,735 km² of false collar and carries about 31 km of boundary line outside the true border.
  First task of M1. See `docs/CONTEXT.md` §10.
- Three of four settlement tiers are unextracted; airports, harbours and dams are in the legend but
  not yet in the data.
- `src/` imports PyMuPDF (AGPL), which blocks publishing the code as MIT. See `docs/LICENSING.md` §4.
