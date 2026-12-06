# Carana Digital

**An open, georeferenced reconstruction of Carana — the fictional country the United Nations uses to
train peacekeepers.**

Carana sits on the fictional continent of Fasia. The United Nations Integrated Training Service
created it for scenario-based training of military staff officers in peace operations, and it has
been used in that training for years. What has never existed is a *usable digital half*: typed
vector layers, a real coordinate frame, and a digital elevation model that a planner or a simulator
can actually load.

This repository builds that, and gives it away.

> **Status: early, and honest about it.** The national map is built and verified, with one open
> defect in the country outline. The globe and the Arma 3 terrain are planned, not started. Read
> [`ROADMAP.md`](ROADMAP.md).

---

## What it is, in one paragraph

A national topographic dataset of Carana: population centres, roads, railway, rivers, boundaries and
lakes as typed vector layers; a 100 m digital elevation model; and — as the roadmap develops — web
tiles and a 3D globe. Horizontal accuracy is about 0.5–1 km and elevation is banded at 200 m,
because the source is a 1:2,000,000 training map. **The finest elevation information the source
actually contains is about 525 m per cell.** Anything finer is modelled, and the Fasia continent
outline is authored and flagged as invention. It is an exercise aid, not survey data.

That paragraph is the whole contract. If you read nothing else, read
[`docs/FIDELITY.md`](docs/FIDELITY.md).

---

## Why give it back

The Carana scenario is public training material, created by the United Nations for the international
community. Every institution that wants to run an exercise on it currently has to rebuild the digital
half from the pictures before it can plan anything. That is duplicated work, done privately, badly or
not at all.

Publishing the dataset openly means a training institution anywhere — a member-state defence force, a
police-contributing country, a university, a simulation hobbyist — starts from a correct base
instead of a blank one. The pipeline is published too, so the same treatment can be given to any
other UN fictional scenario sheet.

It is also, simply, a useful thing to hand to the people who train peacekeepers.

---

## What is here

| Path | What it is |
|---|---|
| `src/` | The build pipeline: `build_vectors.py`, `extract_pop.py`, `qa_overlay.py` |
| `out/` | Built rasters and the GeoPackage (not committed — regenerate it) |
| `docs/CONTEXT.md` | The build contract: environment, commands, georeference, baseline |
| `docs/FIDELITY.md` | **What is measured, inferred and invented.** Read this one. |
| `docs/LICENSING.md` | What we may publish, and the two obstacles. |
| `ROADMAP.md` | The three milestones |
| `NOTICE` | Provenance, and what we do not claim |
| `CONTRIBUTING.md` | How to help, and the one rule that outranks the rest |

## The data, at a glance

| Layer | Features | Measure |
|---|---|---|
| Population centres | 11 | capital + 10 provincial capitals |
| Paved roads | 9 | 1,101 km |
| Unpaved roads and tracks | 232 | 4,093 km |
| Railway | 48 | 999 km |
| Rivers | 74 | 3,087 km |
| Boundaries | 13 | 3,118 km |
| Lakes | 7 | 277 km² |

Plus a 100 m national DEM (stepped and smoothed) and a 10 m tactical sample tile.

**Format:** GeoPackage (EPSG local Transverse Mercator, metres) and GeoTIFF.
**Licence:** data and docs CC BY 4.0; our code MIT. See [`LICENSE`](LICENSE) and
[`LICENSE-CODE`](LICENSE-CODE).

> **One honest caveat.** The pipeline currently needs **PyMuPDF** to read the source PDF, and
> PyMuPDF is AGPL-3.0 (or a paid commercial licence). Our own code is MIT; the full pipeline
> inherits an AGPL dependency. The data is unaffected — it is already built. Replacing PyMuPDF is
> the most valuable open contribution; see [`docs/LICENSING.md`](docs/LICENSING.md) §4.

## Quick start

```bash
# A Python 3.11 environment with the geo stack
uv venv --python 3.11 .
uv pip install --python Scripts/python.exe rasterio shapely geopandas pyproj pyogrio scipy pymupdf pandas matplotlib

# Build, then look at it
Scripts/python.exe src/build_vectors.py
Scripts/python.exe src/qa_overlay.py
```

Windows paths assume a venv at the repository root; adjust for your platform. Full detail in
[`docs/CONTEXT.md`](docs/CONTEXT.md).

---

## Roadmap

| Milestone | Deliverable | State |
|---|---|---|
| **M1** | A proper topographic map, national scale, published open | In progress |
| **M2** | A 3D digital globe with Fasia and Carana | Not started |
| **M3** | Arma 3 terrain for selected locations | Not started |
| M4 | Integration with INKUNDLA-3D and OVERWATCH | Not started |

Full detail, exit criteria and risks in [`ROADMAP.md`](ROADMAP.md).

**M3 has an open licensing question.** Arma 3's engine tools are licensed for non-commercial use, and
its content rules constrain redistribution. We publish the heightmaps and masks as our own data and
never ship files extracted from the game. The operator's ruling is pending; see
[`docs/LICENSING.md`](docs/LICENSING.md) §5.

---

## Provenance and what we do not claim

Carana, its geography and its place names are the work of the **United Nations Integrated Training
Service**. This project claims no rights in that canon. It claims only its own derived work.

**This is not an official United Nations product.** It is not endorsed by, affiliated with, or
authorised by the United Nations. The United Nations permits derived products from its maps and asks
that its name and map reference number be removed; we comply, and we credit the source in the form
the UN itself suggests.

The full account, with quotations and the compliance table, is in [`NOTICE`](NOTICE).

## Citation

```bibtex
@dataset{draven2026carana,
  title  = {Carana Digital: a georeferenced reconstruction of the Carana training scenario},
  author = {Draven, Tobias and {Carana Digital contributors}},
  year   = {2026},
  note   = {Licensed CC BY 4.0. Based on United Nations map.},
  url    = {https://github.com/TobiasDraven/carana-digital}
}
```

See [`CITATION.cff`](CITATION.cff).

## Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md). The most valuable contribution available right now is
replacing PyMuPDF (AGPL) with a permissive library, because it unblocks publishing the code as MIT.
The second most valuable is a careful check of the three duplicated place names against the sheet.
