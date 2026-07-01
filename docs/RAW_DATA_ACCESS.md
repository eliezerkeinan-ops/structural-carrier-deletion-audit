# Raw data access

Raw RP images and full wave NetCDF files are public but not bundled.

## Wave LJ raw-to-derived path

- Downloader: `scripts/data/download_ifremer_lj_2018.py`
- Recompute script: `scripts/data/recompute_lj_provenance_from_raw.py`
- Expected local destination when used: `data/external/ifremer_stereo/`

## Rayleigh-Plateau / continuous-inkjet path

- Downloader: `scripts/data/download_mendeley_rp_dataset.py`
- Optional raw-pair preparer: `scripts/data/prepare_rp_fig2_raw_pair.py`
- Expected local destination when used: `data/external/rp_mendeley/`

These paths are optional provenance utilities. The bundled processed-data reproduction does not require them.
