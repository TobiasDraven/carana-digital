# Contributing to Carana Digital

Thank you for considering it. This project exists to give a United Nations training scenario back to
the people who train on it, as open, usable terrain data.

**Read these three first, in this order:**

1. [`NOTICE`](NOTICE) — what we may and may not claim. The canon is not ours.
2. [`docs/FIDELITY.md`](docs/FIDELITY.md) — what is measured and what is invented. This governs
   every contribution.
3. [`docs/CONTEXT.md`](docs/CONTEXT.md) — the build contract: environment, commands, baseline counts.

## The one rule that outranks all others

**Never present invention as measurement.**

If you add a feature the source sheet does not contain, it must be flagged as invented — in the data
(`invented: true`) and in the invention register in `docs/FIDELITY.md`. A contribution that improves
the picture by quietly inventing detail will be rejected, however good it looks. A less pretty map
that is honest is worth more than a beautiful one that lies.

## What would help most

| Contribution | Why it matters |
|---|---|
| **A fresh pair of eyes on the naming** | The place CSV has three duplicated names and about two low-confidence binds. A careful check against the sheet is genuinely valuable. |
| **An authored 1:50,000 sub-map** | The route to honest Arma terrain (M3). Needs a named town that exercises actually use. |
| **The remaining settlement tiers** | Three of four tiers are unextracted. |
| **Airport, harbour and dam extraction** | In the legend, not yet in the data. |
| **A consumer integration** | If you load our tiles in your own tool, tell us — it is the best test of the format. |
| **A PyMuPDF replacement** | See below. This one unblocks the code release. |

## The PyMuPDF problem

`build_vectors.py` and `qa_overlay.py` import **PyMuPDF**, which is **AGPL-3.0** (or a paid Artifex
commercial licence). Our own code is MIT, but the full pipeline inherits an AGPL dependency — so the
repository does not claim "the code is MIT" without qualification. `LICENSE-CODE` states the scope.

**A contribution that replaces PyMuPDF with a permissive library would be the single most valuable
code contribution available.** The hard part is `page.get_drawings()`, which extracts vector stroke
paths with colour and dash attributes — the very thing the stroke classifier depends on. Candidates:
`pdfplumber` (MIT) for text and line objects, `pypdf` (BSD) for structure. See
`docs/LICENSING.md` §4.

The data is already built and carries no PyMuPDF obligation, so it can be published and reused
regardless.

## Development

Environment, commands and the baseline feature counts are in [`docs/CONTEXT.md`](docs/CONTEXT.md).
The short version:

```bash
cd /c/DEV/carana-gis
Scripts/python.exe src/build_vectors.py    # rebuild the GeoPackage
Scripts/python.exe src/qa_overlay.py       # QA render
```

**Do not create a new virtual environment.** One exists and carries the geo stack.

## Before you open a pull request

1. **Every layer count is in the same order of magnitude as the baseline** in `docs/CONTEXT.md` §7.
   A collapse means the clip broke. Recount at read time; do not trust a number in a doc.
2. **`qa_overlay.py` runs clean** and prints all seven layers.
3. **Look at the render.** Not the test output — the picture. No line in the sea, none in a
   neighbour country, lakes covering rivers, rivers stopping at the coast.
4. **Any invention is flagged** and registered in `docs/FIDELITY.md`.
5. **The source sheet is not committed.** `git ls-files | grep -i carana-maps` must return nothing.

## Commit style

Conventional Commits. One intent per commit.

```
feat(outline): build country polygon from coast and dashed borders
fix(rivers): stop cut segments at the lake edge instead of the buffer
docs(fidelity): record the 800 m collar measurement
```

## Licensing of contributions

By contributing you agree that your contribution is licensed under the repository's terms:
**CC BY 4.0** for data and documentation, **MIT** for code. Do not contribute material you do not
have the right to license — in particular, no extracted Arma 3 game files, and no third-party map
data whose licence is incompatible.

## Code of conduct

Be plain and be kind. Disagree about the work, never about the person. This is a training aid for
people who deploy into difficult places; it deserves seriousness and no drama.
