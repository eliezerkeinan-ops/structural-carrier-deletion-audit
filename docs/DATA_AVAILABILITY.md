# Data availability and redistribution status

This repository bundles processed carrier/audit tables and final figure assets used by the manuscript draft v0.3z.

## Bundled

- `data/processed/` - processed carrier-diagnostic arrays and audit tables.
- `data/lightweight/` - small summary CSVs for quick review.
- `figures/` - final manuscript and supplement figures.
- `manuscript/` - compiled PDFs and LaTeX source.

## Not bundled

Large public raw datasets are not redistributed. Optional scripts under `scripts/data/` document retrieval or raw-to-derived recomputation paths.

- Rayleigh-Plateau/continuous-inkjet public Mendeley Data archive: DOI `10.17632/9r8w23sy2v.1`.
- Sea-surface stereo data IFREMER/Sextant archive: DOI `10.12770/af599f42-2770-4d6d-8209-13f40e2c292f`.

If download scripts are run, they create local folders under `data/external/`. That directory is ignored by Git and intentionally absent from the release archive.


## Archived package

Zenodo DOI: `10.5281/zenodo.21124291`.
GitHub repository: `https://github.com/eliezerkeinan-ops/structural-carrier-deletion-audit`.
