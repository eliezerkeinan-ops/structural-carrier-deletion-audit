#!/usr/bin/env python3
"""
Locate the selected Rayleigh--Plateau raw frame pair in the downloaded Mendeley
archive and copy it to the canonical local path used by the Figure 2 wrapper.

The expected pair is:
    Water1_5V_238NOP-14.png
    Water1_5V_238NOP.background.png

If the Mendeley download is a zip archive, this script can either search inside
it directly or extract it to a local external-data directory.
"""
from __future__ import annotations

import argparse
import shutil
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SOURCE = REPO_ROOT / 'data' / 'external' / 'rp_mendeley'
DEFAULT_OUTDIR = REPO_ROOT / 'data' / 'external' / 'rp_fig2_raw_pair'
FRAME_NAME = 'Water1_5V_238NOP-14.png'
BG_NAME = 'Water1_5V_238NOP.background.png'


def find_in_tree(root: Path, name: str) -> Path | None:
    matches = list(root.rglob(name))
    return matches[0] if matches else None


def extract_from_zip(zip_path: Path, names: list[str], outdir: Path) -> dict[str, Path]:
    outdir.mkdir(parents=True, exist_ok=True)
    found: dict[str, Path] = {}
    with zipfile.ZipFile(zip_path) as z:
        members = z.namelist()
        for target_name in names:
            hits = [m for m in members if Path(m).name == target_name]
            if not hits:
                continue
            member = hits[0]
            out_path = outdir / target_name
            with z.open(member) as src, out_path.open('wb') as dst:
                shutil.copyfileobj(src, dst)
            found[target_name] = out_path
    return found


def main() -> None:
    p = argparse.ArgumentParser(description='Prepare the selected RP raw frame pair used for Figure 2.')
    p.add_argument('--source', type=Path, default=DEFAULT_SOURCE, help='Downloaded Mendeley data directory, extracted tree, or zip file.')
    p.add_argument('--outdir', type=Path, default=DEFAULT_OUTDIR, help='Canonical output directory for the selected raw pair.')
    args = p.parse_args()

    source = args.source
    outdir = args.outdir
    outdir.mkdir(parents=True, exist_ok=True)

    names = [FRAME_NAME, BG_NAME]
    found: dict[str, Path] = {}

    if source.is_file() and zipfile.is_zipfile(source):
        found.update(extract_from_zip(source, names, outdir))
    elif source.is_dir():
        # Search already extracted files.
        for name in names:
            hit = find_in_tree(source, name)
            if hit is not None:
                dst = outdir / name
                shutil.copy2(hit, dst)
                found[name] = dst
        # Search zip archives inside the source directory if still missing.
        missing = [name for name in names if name not in found]
        if missing:
            for zpath in source.rglob('*.zip'):
                found.update(extract_from_zip(zpath, missing, outdir))
                missing = [name for name in names if name not in found]
                if not missing:
                    break
    else:
        raise FileNotFoundError(source)

    missing = [name for name in names if name not in found]
    if missing:
        raise FileNotFoundError(
            'Could not locate required Figure 2 raw files: ' + ', '.join(missing) + '\n'
            f'Searched source: {source}\n'
            'Download/extract the Mendeley dataset first, or pass --source to the zip/extracted directory.'
        )

    print('Prepared RP Figure 2 raw pair:')
    for name in names:
        print(f'  {found[name]}')


if __name__ == '__main__':
    main()
