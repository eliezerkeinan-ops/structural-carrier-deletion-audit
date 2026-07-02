# Smoke-test report

Public-clean repository build for manuscript draft v0.3z.

Commands run after assembly:

```bash
python -m compileall -q scripts reproduce_all.py tests
python scripts/data/download_ifremer_lj_2018.py --no-download
python scripts/data/download_mendeley_rp_dataset.py --no-download
python reproduce_all.py
python -m pytest -q
```

Headline checks include KS AUCs, KS Lyapunov quantities, the 14-sample KS window duration (~2.67 simulation units), AA/LJ wave continuous AUCs, and RP enrichment/excess metrics.


## v0.3z technical synchronization pass

- Repository manuscript PDF and LaTeX synchronized with manuscript draft v0.3z.
- Supplementary RP sensitivity wording clarified: Table S1 baseline is computed on the 60-frame sensitivity subset, while the full 681-frame headline metrics remain in the main text.
- `refs.bib` synchronized with the manual bibliography by adding `Maitrejean2023`.
- Figure 5 wrapper refactored to read KS AUC values from `data/processed/ks_audit_across_seed_summary.csv` rather than hardcoded literals.


## v0.3z DOI synchronization pass

- Repository manuscript PDF and LaTeX synchronized with submitted manuscript draft v0.3z.
- Abstract now includes morphology descriptors as structural carriers.
- Main text and Supplement include Zenodo DOI `10.5281/zenodo.21124291`.
- `CITATION.cff`, README, and documentation now include the GitHub repository URL and Zenodo DOI.
