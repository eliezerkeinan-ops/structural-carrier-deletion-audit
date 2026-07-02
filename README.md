# Structural-carrier deletion audit

Reproducibility archive for the manuscript draft **Mechanism-Aligned Structural Carrier Compression in Instability Dynamics** (v0.3z).

Archived on Zenodo: DOI `10.5281/zenodo.21124291`.

This repository is a reviewer-facing computational capsule, not a full laboratory workspace. It contains the manuscript PDFs and LaTeX source, final figure assets, processed carrier/audit tables, and scripts needed to regenerate the processed-data figures and headline metrics. Large external raw datasets are not redistributed.

## Scientific question

Given a mechanism-proposed structural carrier, does useful information survive severe controlled deletion better than matched controls?

The manuscript calls this a **mechanism-guided deletion audit**. Physical reasoning proposes the carrier; controlled deletion, matched controls, and prospective scoring test what survives. The archive does not claim automatic carrier discovery.

The three cases have different roles:

- **Rayleigh-Plateau:** morphology-level carrier-definition audit.
- **Kuramoto-Sivashinsky:** controlled dynamical deletion audit.
- **Ocean waves:** field-data event-memory audit under nonstationarity.

## Repository layout

```text
.
├── manuscript/              # compiled PDFs and LaTeX source
├── figures/                 # final manuscript and supplement figures
├── data/
│   ├── processed/           # processed carrier/audit tables and arrays
│   └── lightweight/         # small summary tables for quick inspection
├── scripts/
│   ├── figures/             # figure wrappers used by reproduce_all.py
│   ├── data/                # optional external-data retrieval/recompute helpers
│   └── helpers/             # deterministic helper scripts used by wrappers
├── docs/                    # audit design, data availability, provenance, smoke test
├── tests/                   # lightweight presence tests
├── reproduce_all.py         # one-command reviewer entry point
├── requirements.txt
├── environment.yml
├── CITATION.cff
└── LICENSE
```

No `data/external/` directory is bundled. If optional raw-data download scripts are run, they create local external-data folders that are ignored by Git.

## One-command reproduction from bundled processed data

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
python reproduce_all.py
```

`reproduce_all.py` regenerates processed-data figures and checks headline values, including KS AUCs, KS Lyapunov quantities, the 14-sample KS window duration, AA/LJ wave AUCs, and RP enrichment/excess metrics. It does **not** download large external raw datasets.

Figure-only rebuild:

```bash
python scripts/figures/make_all_figures.py
```

Lightweight test:

```bash
python -m pytest -q
```

## Quick inspection files

- `manuscript/pdf/main.pdf`
- `manuscript/pdf/supplement.pdf`
- `data/lightweight/wave_fixed_protocol_audit.csv`
- `data/lightweight/wave_descriptive_stats.csv`
- `data/lightweight/rp_carrier_audit_metrics.csv`
- `data/lightweight/ks_audit_across_seed_summary.csv`
- `data/lightweight/ks_lyapunov_summary.csv`
- `docs/FIGURE_TABLE_PROVENANCE.md`

## External raw data

Large raw data are not bundled.

Wave-field records derive from Guimaraes et al. and the IFREMER/Sextant repository:

- IFREMER/Sextant DOI: `10.12770/af599f42-2770-4d6d-8209-13f40e2c292f`
- LJ direct NetCDF downloader: `scripts/data/download_ifremer_lj_2018.py`

Rayleigh-Plateau/continuous-inkjet raw images derive from the public Mendeley Data archive:

- Mendeley DOI: `10.17632/9r8w23sy2v.1`
- Downloader: `scripts/data/download_mendeley_rp_dataset.py`
- Optional raw-pair preparer for Figure 2 provenance: `scripts/data/prepare_rp_fig2_raw_pair.py`

## Citation and DOI

Repository and archive:

- GitHub: `https://github.com/eliezerkeinan-ops/structural-carrier-deletion-audit`
- Zenodo DOI: `10.5281/zenodo.21124291`

For citation metadata, see `CITATION.cff`.
