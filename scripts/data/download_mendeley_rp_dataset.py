#!/usr/bin/env python3
"""
Download the public Mendeley Data Rayleigh--Plateau / CIJ image dataset.

Dataset:
    Comprehensive Experimental Dataset on Large-Amplitude Rayleigh-Plateau
    Instability in Continuous InkJet Printing regime

DOI:
    10.17632/9r8w23sy2v.1

Landing page:
    https://data.mendeley.com/datasets/9r8w23sy2v/1

License:
    CC BY 4.0

The script first tries to parse public file-download links from the dataset
landing page. If Mendeley changes its page/API structure, pass a direct zip or
file URL with --url. The script is intentionally conservative: raw external
files are downloaded to data/external and are not redistributed in this repo.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

DATASET_ID = "9r8w23sy2v"
VERSION = "1"
DOI = "10.17632/9r8w23sy2v.1"
LANDING_URL = f"https://data.mendeley.com/datasets/{DATASET_ID}/{VERSION}"
DEFAULT_OUTDIR = Path("data/external/rp_mendeley")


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
            print(
                f"\rDownloading {downloaded/(1024*1024):,.1f}/{total_size/(1024*1024):,.1f} MB ({pct:5.1f}%)",
                end="",
                flush=True,
            )
        else:
            print(f"\rDownloading {downloaded/(1024*1024):,.1f} MB", end="", flush=True)


def urlopen_text(url: str, timeout: int = 60) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def find_file_download_links(html: str) -> list[str]:
    # Mendeley public file links commonly follow:
    # https://data.mendeley.com/public-files/datasets/<dataset>/files/<uuid>/file_downloaded
    patterns = [
        rf"https://data\.mendeley\.com/public-files/datasets/{DATASET_ID}/files/[0-9a-fA-F-]+/file_downloaded",
        rf"/public-files/datasets/{DATASET_ID}/files/[0-9a-fA-F-]+/file_downloaded",
    ]
    links: list[str] = []
    for pat in patterns:
        for m in re.findall(pat, html):
            if m.startswith("/"):
                m = "https://data.mendeley.com" + m
            links.append(m)
    # preserve order and remove duplicates
    seen = set()
    out = []
    for link in links:
        if link not in seen:
            seen.add(link)
            out.append(link)
    return out


def filename_from_response(url: str, headers) -> str:
    cd = headers.get("Content-Disposition") or headers.get("content-disposition") or ""
    m = re.search(r'filename\*?=(?:UTF-8\'\')?"?([^";]+)"?', cd)
    if m:
        return urllib.parse.unquote(m.group(1))
    name = Path(urllib.parse.urlparse(url).path).name
    return name if name and name != "file_downloaded" else "mendeley_file_downloaded.bin"


def download_one(url: str, outdir: Path, overwrite: bool = False) -> Path:
    outdir.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        filename = filename_from_response(url, r.headers)
    target = outdir / filename
    if target.exists() and not overwrite:
        print(f"Already exists: {target}")
        print(f"SHA256: {sha256_file(target)}")
        return target
    tmp = target.with_suffix(target.suffix + ".part")
    try:
        urllib.request.urlretrieve(url, tmp, reporthook=Progress())
        print()
        tmp.replace(target)
    except Exception:
        if tmp.exists():
            tmp.unlink()
        raise
    print(f"Downloaded: {target}")
    print(f"SHA256: {sha256_file(target)}")
    return target


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Download the public Mendeley RP/CIJ dataset or a user-provided direct Mendeley file/zip URL.")
    p.add_argument("--outdir", type=Path, default=DEFAULT_OUTDIR, help="Output directory.")
    p.add_argument("--url", action="append", default=None, help="Direct file/zip URL to download. Can be supplied multiple times.")
    p.add_argument("--overwrite", action="store_true", help="Overwrite existing files.")
    p.add_argument("--no-download", action="store_true", help="Print source metadata and exit.")
    args = p.parse_args(argv)

    print("Mendeley Data RP/CIJ dataset")
    print(f"DOI: {DOI}")
    print(f"Landing page: {LANDING_URL}")
    print("License: CC BY 4.0")
    print(f"Target directory: {args.outdir}")

    if args.no_download:
        return 0

    urls = args.url or []
    if not urls:
        try:
            html = urlopen_text(LANDING_URL)
            urls = find_file_download_links(html)
        except Exception as exc:
            print(f"Could not parse Mendeley landing page: {exc}", file=sys.stderr)
            urls = []

    if not urls:
        print("No direct file links were discovered automatically.", file=sys.stderr)
        print("Open the landing page, use 'Download All' or copy a file download URL, then rerun:", file=sys.stderr)
        print("  python scripts/data/download_mendeley_rp_dataset.py --url <DIRECT_FILE_OR_ZIP_URL>", file=sys.stderr)
        print(f"Landing page: {LANDING_URL}", file=sys.stderr)
        return 2

    failures = 0
    for url in urls:
        try:
            print(f"\nURL: {url}")
            download_one(url, args.outdir, overwrite=args.overwrite)
        except Exception as exc:
            failures += 1
            print(f"Download failed for {url}: {exc}", file=sys.stderr)

    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
