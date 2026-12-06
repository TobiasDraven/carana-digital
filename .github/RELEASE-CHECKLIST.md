# Release checklist

Run before tagging any public release. Every item is checkable; none is optional.

## Provenance and licence

- [ ] The source sheet is not in the tree: `git ls-files | grep -i carana-maps` returns nothing.
- [ ] No United Nations map reference number appears in any distributed artefact.
      Re-read the source PDF text layer — do not trust a previous check.
- [ ] `NOTICE` is current: source, compliance table, what we claim, what we do not.
- [ ] `docs/FIDELITY.md` is current and true, and the invention register matches the data.
- [ ] Every invented geometry in `data/` carries `invented: true`.
- [ ] `CITATION.cff` parses and carries the phrase "based on United Nations map".
- [ ] `LICENSE` and `LICENSE-CODE` are present and referenced from `README.md`.

## The AGPL question

- [ ] Either PyMuPDF has been replaced with a permissive library, **or** `src/` is excluded from the
      release and the README says why. A repository claiming MIT while importing AGPL code is a
      licence that lies. See `docs/LICENSING.md` §4.

## Data integrity

- [ ] `qa_overlay.py` runs clean; rc=0; all seven layers print.
- [ ] Feature counts match `docs/CONTEXT.md` §7, recounted from the GeoPackage — not from the doc.
- [ ] Vision check on the render: no line in the sea, none in a neighbour, lakes cover rivers,
      rivers stop at the coast, no outline collar.
- [ ] The GeoPackage opens in geopandas with no warning.
- [ ] Rasters open in rasterio and carry the correct CRS and transform.

## Arma 3 (M3 only)

- [ ] The Tools End User License has been read **for the current version**, not remembered.
- [ ] No file extracted from Arma 3 or any Bohemia Interactive product is in the tree.
- [ ] The terrain ships as data only — heightmap, mask, config — with no object placement.
- [ ] The operator's licensing ruling is recorded in `ROADMAP.md` §M3.

## Documentation

- [ ] `README.md` milestone table matches reality. A roadmap that says "done" when it is not is the
      first lie a reader catches.
- [ ] Any claim of accuracy in any document matches `docs/FIDELITY.md` §2.
- [ ] Commit messages are Conventional Commits and one-intent.
