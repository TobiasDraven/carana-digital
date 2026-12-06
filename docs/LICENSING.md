# LICENSING — what we may publish, and what blocks us

Written 2026-12-06. Every claim below was checked against a live source on that date; the URL is
given so a later hand can re-check it. Where a claim is unverified it says so.

The short version:

- **The dataset can be open.** The United Nations permits derived products from its maps and asks
  only that its name and map reference number be removed. We comply. See `NOTICE` §2.
- **Two obstacles block a blanket "everything is open source".** One is Arma 3's engine licence.
  The other is that both intended consumers are proprietary. Neither is fatal; both need a
  deliberate answer, set out in §5 and §6.

## 1. The licence choice

We use a **split licence**, because code and data are different things and one licence serves
neither well:

| What | Licence | File | Why |
|---|---|---|---|
| Data, documentation, cartographic materials | **CC BY 4.0** | `LICENSE` | The standard for open data and documentation. Permits commercial reuse; requires credit. |
| Code | **MIT** | `LICENSE-CODE` | Short, universally understood, compatible with every dependency we use. |

Precedent: this is the pairing recommended by research data-management guidance and used by
comparable open geospatial projects. The closest prior art, **Olarven** — an original world built
for open GIS and cartography — ships its datasets and cartographic materials under CC BY 4.0.
See §7.

Why CC BY and not CC0: CC0 would let a downstream user strip our attribution and pass the dataset
off as their own work. The United Nations asks only for a credit line, and it is reasonable to ask
the same of our users. CC BY also keeps the "based on United Nations map" chain intact, which
matters if the source provenance is ever questioned.

Why MIT and not GPL: nothing we depend on is copyleft (all permissive — see §4), so MIT loses
nothing. A copyleft licence would additionally block a proprietary consumer from linking the
tooling, and we do not want to close that door before the operator has ruled on it.

## 2. What the United Nations asks

Quoted in full in `NOTICE` §2. The operative sentences:

> If you wish to use any United Nations map as a basis for derived products or for creating your own
> map, you may do so. However, you will be solely responsible for the content of any modified map.
> We require you to remove the United Nations name and the map reference number. Should you wish to
> credit the source you may include the phrase "based on United Nations map."

Three obligations follow, and all three are cheap:

1. **Remove the name and the reference number.** Checked on 2026-12-06: the sheet we hold has
   neither. It is a PowerPoint-derived rebuild with no `Map No.` string and no United Nations
   imprint in the text layer. Nothing to remove, nothing reproduced.
2. **Take responsibility for the content.** This is the expensive one, and it is a documentation
   duty, not a legal one. `docs/FIDELITY.md` must state what is measured and what is invented, and
   must be true. A dataset that implies survey accuracy it does not have is the real risk here.
3. **Credit if we choose.** We do, in the form the UN itself suggests.

**A standing check, not a one-time one.** If a later edition of the source carries an imprint and
a reference number, both must be stripped from every derived artefact. Put this in the release
checklist (`.github/RELEASE-CHECKLIST.md`).

## 3. The source is canon we do not own

The Carana scenario belongs to the **United Nations Integrated Training Service**. We hold no
rights in it. Two consequences:

- We can license our *derived dataset*; we cannot license Carana itself, and we must not imply we
  do. `NOTICE` §4 says so in plain words.
- We must not present the work as an official United Nations product, or as endorsed by it. The
  line "based on United Nations map" is permitted; "United Nations Carana Digital" is not.

This is a recognised pattern, not an unusual one. The Carana scenario has circulated in
peace-operations training since at least 2009, in packages published for the African Standby Force
and for UNPOL staff-officer training. Derived training material around it is normal. What we must
not do is claim the canon.

## 4. Dependencies

Verified on 2026-12-06 by reading installed package metadata from the project venv
(`importlib.metadata`), not from memory. All permissive and MIT-compatible except PyMuPDF:

| Dependency | Installed | Licence (as declared by the package) |
|---|---|---|
| rasterio | 1.4.4 | BSD |
| GDAL (bundled in the rasterio wheel) | — | MIT/X11 |
| shapely | 2.2.0 | BSD-3-Clause |
| geopandas | 1.2.1 | BSD-3-Clause |
| pyogrio | 0.13.0 | MIT |
| pyproj / PROJ | 3.7.2 | MIT |
| numpy | 2.4.6 | BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 |
| scipy | 1.17.1 | BSD-3-Clause |
| pandas | 3.1.2 | BSD-3-Clause |
| matplotlib | 3.11.2 | PSF-based (matplotlib licence) |
| **PyMuPDF** | **2.2** | **Dual: GNU AGPL-3.0 OR Artifex Commercial Licence** |

**Note on the version numbers.** A licence table is a snapshot and snapshots rot. `docs/CONTEXT.md`
§3 pins the geo stack it was built against; the installed versions above were read at release-check
time. Re-read them, do not quote this table.

### PyMuPDF — the one blocker, and three ways out

It is licensed **AGPL-3.0 *or* a paid Artifex commercial licence**. We use it only to *read* the
source PDF: `page.get_drawings()` in `build_vectors.py`, and the page render in `qa_overlay.py`.
AGPL is copyleft, and its network clause can reach a hosted service, so a repository claiming MIT
while importing AGPL code is a licence that lies.

Three options, in order of preference:

1. **Buy the Artifex commercial licence.** It removes the problem entirely and is the only option
   that costs money. If the operator values the `get_drawings()` API enough, this is clean and
   honest. Cost is a commercial decision, not a technical one.
2. **Replace it with a permissive library.** `pdfplumber` (MIT, on pdfminer.six, MIT) covers text
   and line/rect objects; `pypdf` (BSD) covers structure. The hard part is drawing-path extraction
   with per-path colour and dash attributes — which is exactly what `get_drawings()` gives us and
   what the stroke classification depends on. This is a real migration with real risk to the
   classifier, not a drop-in swap. **It is the highest-value code contribution available.**
3. **Publish the data, hold the code.** The rasters and vectors are already built and carry no
   PyMuPDF obligation. Ship `data/` under CC BY 4.0 now; publish `src/` only once option 1 or 2 is
   settled. This is the honest fallback, and it costs the project nothing it cannot recover.

Do not do the fourth thing: publish `src/` as MIT while it imports AGPL. That is the one option that
is not a judgement call, it is simply false.

Decision owed by the operator before the first public code release. See
`.github/RELEASE-CHECKLIST.md`.

## 5. Obstacle one — Arma 3

**This is the main structural limit on the "fully open source" ambition, and it deserves a plain
statement. It is also narrower than it first looks.**

Verified 2026-12-06 against `bohemia.net/en/community/game-content-usage-rules`. The key lines:

> 2. Our games and tools are licensed for non-commercial use only.
> 4. Do not redistribute our games or any files extracted from it, do not reverse engineer it...
> 6. You may develop your own game content, tools, plug-ins and other utilities or services for both
>    noncommercial and commercial use **as long as it is your original creation, without using the
>    content, tool or any other intellectual property of Bohemia Interactive.**

Rule 6 is the important one, and it cuts both ways:

- **What we are building is our original creation.** The Carana geometry comes from a United Nations
  training sheet, not from Bohemia. We use Terrain Builder as a *tool* to import our own heightmap.
  On a plain reading of rule 6, the *content* we author is ours to license as we wish.
- **But Terrain Builder is licensed for non-commercial use only (rule 2).** That restricts **our**
  use of the tool, not the licence we place on our own output. Using the tool does not make the
  output Bohemia's property.
- **What we must not do is redistribute anything extracted from the game** (rule 4) — no Arma
  assets, no unpacked game data, no borrowed textures or objects in the terrain package.

So the position is more defensible than "the terrain cannot be open":

| Artefact | Licence | Why |
|---|---|---|
| **Source data and the export tooling** | CC BY 4.0 + MIT, fully open | Ours, unambiguously. |
| **The authored heightmap, satellite texture and surface mask** | **CC BY 4.0** — ours | Our original creation from UN-derived geometry and our own DEM. |
| **Any Arma engine assets, objects or samples** | **Not included** | Rule 4. A consumer places objects themselves in the editor. |

The safe engineering consequence: **ship the terrain as data (heightmap, mask, config) and never as
a pre-populated package containing Bohemia objects.** That keeps every file we publish our own work.

**Nobody should promise this without a fuller reading.** Rule 2's "tools ... non-commercial" may be
read more widely by Bohemia than the table above assumes, particularly for a defence-context
release. Two safeguards: read the *Tools End User License* in full before M3 starts
(`bohemia.net/en/licenses/bohemia-interactives-tools-end-user-license`), and if the reading is
unclear, publish the source data and tooling openly (no risk at all) while holding the built terrain
to a separate, clearly-stated licence. The operator owns that call; it is recorded as an open
decision in `docs/ROADMAP.md` §M3.

## 6. Obstacle two — the consumers are proprietary

The two named consumers, **INKUNDLA-3D** and **OVERWATCH**, are both currently licensed
**proprietary** (`INKUNDLA-3D/LICENSE`: "PROPRIETARY SOFTWARE LICENSE ... All Rights Reserved";
OVERWATCH has no licence file at all, which means all rights reserved by default).

This does **not** block anything, and here is why. CC BY 4.0 grants the right to use the data in a
proprietary product — that is the whole point of a permissive data licence, and it is the reason to
prefer CC BY over a copyleft data licence like ODbL. A proprietary consumer may load our
GeoPackage and raster tiles, and must do exactly two things: credit the source, and indicate
changes. That obligation belongs in the *consumer's* documentation, not ours.

What it does mean is that "we give something back to the UN" should be understood precisely: what
we give back is the **open dataset and pipeline**, which anyone — including a proprietary
downstream — can adopt. It is not a claim that the downstream products are open. Do not let the
README imply otherwise.

**A real integration question, recorded for the roadmap:** both consumers are web map stacks
(Leaflet-class, per INKUNDLA's `LEAFLETPLUGINS`). That means the useful interface for them is not
a GeoPackage — a desktop GIS format — but **web tiles**: Terrain-RGB raster tiles for elevation,
and vector tiles (MVT) or GeoJSON for the layers. That is a distinct work item and it is what
M2 of the roadmap builds. See `docs/ROADMAP.md` §M2.

## 7. Prior art, and what we take from it

Searched 2026-12-06. Three relevant bodies of work:

| Project | What it is | What we take |
|---|---|---|
| **Olarven** (Geospatial Grimoire) | Original fantasy world built for open GIS and cartography, datasets under CC BY 4.0 | The licence choice, and the discipline of publishing a world *as data* rather than as pictures. |
| **Atlantis 4.0** (SAIC for DTRA Synthetic Exercise Environments Program) | A fictitious continent built to be **geo-typical, politically neutral geography for large-area war-gaming** | The conceptual precedent: fictional terrain as a first-class, distributable, exercise-grade product. This is exactly our use case, and it has been done before at scale. |
| **AtlantGIS** (Codeberg) | Fictional island GIS dataset for teaching archaeology | A model for packaging a fictional dataset for teaching with a documented derivation chain. |

**No existing open, georeferenced Carana dataset was found.** This is genuinely unoccupied ground:
the UN scenario is widely used but nobody has published a typed, georeferenced, tiled version of
it under an open licence. That is the contribution.

## 8. Release checklist

Before any public release, confirm in order:

1. No source sheet, and no United Nations imprint or map reference number, is in the published
   tree (`git ls-files | grep -i carana-maps` returns nothing).
2. `NOTICE` and `docs/FIDELITY.md` are current and true.
3. The PyMuPDF question (§4) is resolved: either replaced, or the code is not published.
4. The Arma 3 terms (§5) have been read for the current version, not a remembered one.
5. Every dependency licence in §4 re-checked against the installed version, not the table here — a
   table in a doc is a snapshot and snapshots rot.
6. A `CITATION.cff` exists and carries the "based on United Nations map" phrase.
