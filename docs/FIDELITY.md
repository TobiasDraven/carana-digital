# FIDELITY — what is measured, what is inferred, what is invented

This is the most important document in the repository. Everything else can be rebuilt; a reader who
does not understand this page can mistake a training aid for survey data, and that is the one
failure that would make the project dishonest.

Read it before using the dataset for anything.

---

## 1. The three categories

Every feature in this dataset falls into exactly one category. Nothing is left unclassified.

| Category | Meaning | Example |
|---|---|---|
| **Measured** | Traced from the source sheet and georeferenced. Position is as good as the sheet. | A river centreline, a road, a coastline stroke, a lake outline. |
| **Inferred** | Derived from the measured source by a stated rule. Not an independent measurement. | A DEM cell value interpolated between two band edges. |
| **Invented** | Not in the source. Authored by us to make the product usable. | The Fasia continent outline. Any feature finer than the sheet. |

---

## 2. The positional ceiling

The whole sheet is **720 × 540 pt** at **700.83 m per point**. That is about 504.6 × 378.4 km at an
effective **1:2,000,000**. Three consequences, all measured:

| Property | Ceiling | Basis |
|---|---|---|
| Horizontal position | **about ±0.5 to 1 km** | A 1:2M sheet at printing and digitising tolerance. |
| Elevation | **200 m bands**, no gradient inside a band | Five discrete band colours in the source raster. |
| Finest real elevation cell | **about 525 m** | The relief raster is 721 × 725 px over the full sheet. |

**The third row is the one people get wrong.** Our national DEM is published at **100 m cells**. That
is five times finer than the source contains. Every value below 525 m is interpolation between band
edges, not measurement. The 100 m grid exists because it is convenient to load, not because the data
supports it.

A **10 m tactical tile** is also published. It is **fifty times finer than the source**. It is a
blocky upsample of the 100 m DEM and must never be read as 10 m survey. It exists to give a
renderer something to displace, and that is all.

---

## 3. Elevation — how the DEM is built, and what that costs

The source gives five flat colour bands:

| Band | Colour | Class | DEM value |
|---|---|---|---|
| 0–200 m | #ffffcc | 0 | 100 m |
| 200–400 m | #d1ba95 | 1 | 300 m |
| 400–600 m | #c7ab7d | 2 | 500 m |
| 600–800 m | #be9e6a | 3 | 700 m |
| 800–1000 m | #b59055 | 4 | 900 m |

Each band is **one value at its midpoint**. The result is a stepped surface: a cliff at every band
boundary, and a flat plateau inside every band. That is faithful to the source — the source genuinely
contains no more information.

Two products are therefore published:

- **`carana_dem_full_100m.tif`** — the faithful stepped surface. Use this when fidelity matters.
- **`carana_dem_full_100m_smooth.tif`** — Gaussian sigma 6. **Modelled.** It looks like terrain and
  is not terrain. Use it for rendering and for hillshade, never for a slope or line-of-sight answer
  a decision depends on.

**Which one a consumer loaded is not visible in the picture.** A training audience shown the smooth
DEM will believe the hill is real. The legend must say which product is on screen.

---

## 4. Horizontally: measured features

These are traced from the sheet and clipped to the country. Their position is as good as §2 allows
and no better.

| Layer | Features | Measure | Status |
|---|---|---|---|
| Population centres (`pop_major`) | 11 | capital + 10 provincial | Measured. Name-matched to the place CSV at ≤0.1 pt. |
| Paved roads | 9 | 1,101 km | Measured. Classification from stroke colour and width. |
| Unpaved roads and tracks | 232 | 4,093 km | Measured. |
| Railway | 48 | 999 km | Measured. Black dashed stroke. |
| Rivers | 74 | 3,087 km | Measured. Cut at lake edges. |
| Boundaries | 13 | 3,118 km | Measured. Coastline (solid) and border (dashed) share green — split by dash pattern. |
| Lakes | 7 | 277 km² | Measured. Light cyan fill, distinct from the sea's cyan. |

**Known limitation at the time of writing:** the country outline is the land polygon buffered 800 m,
which adds about **6,735 km²** of false collar and carries about **31 km** of border line outside the
true border. This is the first open defect and it is expected to be fixed in M1. Until it is, treat
the outline and anything within 800 m of it as **inferred, not measured**.

---

## 5. What the sheet does not contain, and what we do about it

The legend lists features that are not yet extracted, or that are not extractable without authoring:

| Feature | In the legend? | In the data? | Plan |
|---|---|---|---|
| Airports | Yes | **No** | Extract in M1 from the point symbols on the sheet. |
| Harbours | Yes | **No** | Extract in M1. |
| Dams | Yes (named: Kilu, Salobo) | Partly — as lake polygons | Split dam structures from lake fill in M1. |
| Settlement tiers (4 classes) | Yes | **Only 1 of 4** | Extract the other three in M1. |
| Contours | Yes | **No** | Regenerate from the DEM, and mark as **inferred**. |
| Land cover | No | No | **Invented** if added. |
| Fasia continent outline | No | **No** | **Invented** for M2. Must carry an `invented` flag. |
| Neighbour far extents | No | No | **Invented** for M2. Shared borders are measured; the rest is not. |

---

## 6. The invention register

Every invented feature must appear here, with who authored it and on what authority. An empty
register means nothing invented has shipped yet — which is the current, honest state.

| Feature | Authored | Date | Authority | Flag in data |
|---|---|---|---|---|
| *(none yet)* | — | — | — | — |

**Rule: no invented geometry ships without a row in this table and an `invented: true` attribute in
the data.** An invention without a flag is the failure this document exists to prevent.

---

## 7. Names and the canon

- Place names are as the sheet has them, **including duplicates**. Lora appears twice; both stay.
  Correcting the source is not our job.
- The place CSV (`carana_places_p1.csv`) records 253 of 254 markers bound, with about 2 low-confidence
  rows and three repeated names flagged for review. Those flags are **not yet resolved**, and they
  are inherited by the dataset. Treat any name near a dense cluster as provisional.
- Nothing in the dataset renames, merges or relocates a canonical place.

---

## 8. How to state all this in one breath

For a README, a slide, or a briefing:

> Carana Digital is a georeferenced reconstruction of the United Nations Carana training scenario.
> Horizontal accuracy is about 0.5–1 km and elevation is banded at 200 m, because the source is a
> 1:2,000,000 training map. The 100 m and 10 m rasters are convenience grids: the finest elevation
> information the source actually contains is about 525 m per cell. Anything finer than the sheet —
> including the Fasia continent outline — is authored and flagged as invention. It is an exercise
> aid, not survey data.

---

## 9. A test anyone can run

Hand the dataset to somebody who has never heard of Carana, and ask them two questions:

1. How accurate is this, in metres?
2. Which parts of this are real?

If they answer "about a metre" or "all of it", this document failed and the presentation needs
fixing — not the data. The data is what it is; the risk is how it reads.
