#!/usr/bin/env python3
"""
Download the public IFREMER/Sextant LJ 2018 stereo sea-surface NetCDF file
used for the LJ steepness-provenance audit.

The file is not redistributed in this repository because it is a large
external public data product. This script retrieves it from the original
IFREMER data host.

Source data DOI:
    10.12770/af599f42-2770-4d6d-8209-13f40e2c292f

Direct public file URL:
    https://data-dataref.ifremer.fr/stereo/LJ_2018/2018-01-03_09-39-38_10Hz/nc/Surfaces_20180103_093938_Grid1.nc
"""
from __future__ import annotations
import argparse, hashlib, sys, time, urllib.request
from pathlib import Path

DOI = "10.12770/af599f42-2770-4d6d-8209-13f40e2c292f"
LJ_2018_URL = (
    "https://data-dataref.ifremer.fr/stereo/LJ_2018/"
    "2018-01-03_09-39-38_10Hz/nc/"
    "Surfaces_20180103_093938_Grid1.nc"
)
DEFAULT_OUTDIR = Path("data/external/ifremer_stereo/LJ_2018/2018-01-03_09-39-38_10Hz/nc")
DEFAULT_FILENAME = "Surfaces_20180103_093938_Grid1.nc"

def sha256_file(path: Path, block_size: int = 1024 * 1024) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(block_size), b""):
            h.update(block)
    return h.hexdigest()

class Progress:
    def __init__(self) -> None:
        self.last_print = 0.0
    def __call__(self, block_num: int, block_size: int, total_size: int) -> None:
        now = time.time()
        if now - self.last_print < 1.0 and block_num != 0:
            return
        self.last_print = now
        downloaded = block_num * block_size
        if total_size > 0:
            pct = min(100.0, downloaded * 100.0 / total_size)
            print(f"\rDownloading {downloaded/(1024*1024):,.1f}/{total_size/(1024*1024):,.1f} MB ({pct:5.1f}%)", end="", flush=True)
        else:
            print(f"\rDownloading {downloaded/(1024*1024):,.1f} MB", end="", flush=True)

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Download the public IFREMER LJ 2018 NetCDF file used for the wave provenance audit.")
    parser.add_argument("--outdir", type=Path, default=DEFAULT_OUTDIR, help="Output directory.")
    parser.add_argument("--filename", default=DEFAULT_FILENAME, help="Output filename.")
    parser.add_argument("--url", default=LJ_2018_URL, help="Direct file URL.")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite an existing local file.")
    parser.add_argument("--sha256", default=None, help="Optional expected SHA256 checksum.")
    parser.add_argument("--no-download", action="store_true", help="Print the source information and exit.")
    args = parser.parse_args(argv)
    args.outdir.mkdir(parents=True, exist_ok=True)
    target = args.outdir / args.filename
    print("IFREMER/Sextant public stereo sea-surface data")
    print(f"DOI: {DOI}")
    print(f"URL: {args.url}")
    print(f"Target: {target}")
    if args.no_download:
        return 0
    if target.exists() and not args.overwrite:
        print(f"File already exists: {target}")
        print(f"SHA256: {sha256_file(target)}")
        print("Use --overwrite to download again.")
        return 0
    tmp = target.with_suffix(target.suffix + ".part")
    try:
        urllib.request.urlretrieve(args.url, tmp, reporthook=Progress())
        print()
        tmp.replace(target)
    except Exception as exc:
        if tmp.exists():
            tmp.unlink()
        print("\nDownload failed.", file=sys.stderr)
        print(f"Source DOI: {DOI}", file=sys.stderr)
        print(f"Direct URL: {args.url}", file=sys.stderr)
        print(f"Expected local path: {target}", file=sys.stderr)
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    digest = sha256_file(target)
    print(f"Downloaded: {target}")
    print(f"SHA256: {digest}")
    if args.sha256 and digest.lower() != args.sha256.lower():
        print("Checksum mismatch.", file=sys.stderr)
        print(f"Expected: {args.sha256}", file=sys.stderr)
        print(f"Observed: {digest}", file=sys.stderr)
        return 2
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
