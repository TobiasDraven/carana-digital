> HOW TO USE: read this file once end to end, then work the OPEN list. It is a
> snapshot, not a history — verify every figure at read time, never quote it.
> When it has been consumed, delete the body and leave only this block. Cap 5,000 chars.

# SESSION HANDOVER

**Written:** 2026-12-07 by Faris al-Faris, on the operator's instruction.
**State:** M1 in progress, one defect open, tree green.
**HEAD:** `835b69e` plus this commit.

## OPEN — work in this order

1. **Fix the country outline.** The first task and still the first task. Clip polygon is the land
   polygon buffered 800 m, which creates a 6,735 km² false collar and puts 31 km of boundary line
   outside the true land. Sequence is in `docs/CONTEXT.md` §10 — repair the mask with
   `scipy.ndimage.binary_closing`, build a clean country polygon from coastline plus dashed border
   strokes, clip `boundaries` to it. Do not re-widen the buffer.
2. **Split `boundaries`** into coastline / international / provincial with a `level` attribute.
   All three share one green stroke today; the `dashes` attribute is the split key.
3. **Remaining settlement tiers.** The sheet carries four tiers, we have one. Brown circles
   (100k–1M), white circles (10k–100k), black dots (<10k), reconciled against the place CSV.

## Board

Every card goes on the **`carana-digital`** board, each with `board='carana-digital'` named
explicitly. Cards follow `SUBAGENT-PROFILE-KANBAN-WORKFLOW.md`; pick the transport from the
delegating skill first, and paste `SOPHON-DELEGATION-SOP.md` into every Sophon card.

## Not open, do not start

- **Arma 3 / VBS4 terrain.** M3. The consumer path is unproven and the licensing question is owed
  by the operator. Nothing in M3 is trustworthy until M1's outline is right.
- **The 3D globe.** M2. Do not build a renderer before the Terrain-RGB tile path is proven — the
  decision and the reason are in `ROADMAP.md` M2.
- **PyMuPDF replacement.** Blocks the code licence from being cleanly MIT (`docs/LICENSING.md` §4).
  Real, but it is a contribution invitation, not this session's work.

## Verify before you trust anything here

```bash
cd C:\DEV\carana-gis
Scripts\python.exe src\qa_overlay.py                      # must exit 0, print all 7 layers
npx --yes @rigour-labs/cli@7.1.0 check --ci               # must PASS, exit 0
```

Recount the layer table in `docs/CONTEXT.md` §7 against the live GeoPackage. A count read from this
file is a claim, not a measurement — the baseline in §7 is the authority, not this snapshot.
