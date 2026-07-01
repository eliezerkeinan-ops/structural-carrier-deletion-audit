#!/usr/bin/env python3
"""
Recompute the LJ steepness-provenance products directly from the public
IFREMER/Sextant NetCDF surface-reconstruction file.

This script produces the products used by the Figure 6 provenance panel:
- g(t) = max_{x,y} |grad Z(x,y,t)|
- train-z-scored g(t)
- thresholded events
- LIF memory trace
- selected low/typical/high frames and their gradient maps
- summary CSV tables

By default, outputs are written to:
    results/lj_raw_recomputed/

The script does not redistribute the large source NetCDF; use
`download_ifremer_lj_2018.py` first, or provide `--nc-path` explicitly.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_NC_PATH = REPO_ROOT / 'data' / 'external' / 'ifremer_stereo' / 'LJ_2018' / '2018-01-03_09-39-38_10Hz' / 'nc' / 'Surfaces_20180103_093938_Grid1.nc'
DEFAULT_OUTDIR = REPO_ROOT / 'results' / 'lj_raw_recomputed'


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description='Recompute LJ g(t), eventization, and representative frames directly from the raw public NetCDF file.')
    p.add_argument('--nc-path', type=Path, default=DEFAULT_NC_PATH, help='Path to the LJ 2018 NetCDF file.')
    p.add_argument('--outdir', type=Path, default=DEFAULT_OUTDIR, help='Directory where derived products will be written.')
    p.add_argument('--fs', type=float, default=10.0, help='Sampling rate in Hz used downstream for time conversion and event-memory audit.')
    p.add_argument('--train-fraction', type=float, default=0.60, help='Training fraction used for threshold statistics.')
    p.add_argument('--threshold-k', type=float, default=3.0, help='Threshold in train standard deviations above the train mean.')
    p.add_argument('--tau-m-sec', type=float, default=8.0, help='LIF memory time constant in seconds.')
    p.add_argument('--max-frames', type=int, default=None, help='Optional cap on processed frames for quick tests.')
    p.add_argument('--chunk-size', type=int, default=100, help='xarray chunk size along the time dimension.')
    p.add_argument('--use-physical-spacing', action='store_true', help='Use coordinate vectors in np.gradient if trustworthy monotone 1D coordinates exist.')
    p.add_argument('--compare-reference-dir', type=Path, default=REPO_ROOT / 'data' / 'processed', help='Optional directory containing bundled reference outputs for consistency checks.')
    return p.parse_args()


def infer_surface_var(ds: xr.Dataset) -> xr.DataArray:
    if 'Z' in ds.data_vars:
        return ds['Z']
    candidates = []
    for name, arr in ds.data_vars.items():
        if arr.ndim >= 3 and np.issubdtype(arr.dtype, np.number):
            candidates.append(name)
    if not candidates:
        raise ValueError('No 3D numeric surface variable found; expected a variable like Z(time,y,x).')
    return ds[candidates[0]]


def infer_dims(arr: xr.DataArray) -> tuple[str, str, str]:
    dims = list(arr.dims)
    time_dim = None
    for d in dims:
        if d.lower() in ['time', 't', 'frame', 'frames']:
            time_dim = d
            break
    if time_dim is None:
        time_dim = dims[0]
    spatial = [d for d in dims if d != time_dim]
    if len(spatial) < 2:
        raise ValueError(f'Expected at least two spatial dimensions, got dims={dims}')
    y_dim = None
    x_dim = None
    for d in spatial:
        dl = d.lower()
        if dl in ['y', 'lat', 'eta_y', 'coord_y']:
            y_dim = d
        if dl in ['x', 'lon', 'eta_x', 'coord_x']:
            x_dim = d
    if y_dim is None or x_dim is None:
        y_dim, x_dim = spatial[-2], spatial[-1]
    return time_dim, y_dim, x_dim


def get_1d_coord(ds: xr.Dataset, dim: str, expected_len: int):
    if dim in ds.coords:
        c = np.asarray(ds.coords[dim].values)
        if c.ndim == 1 and len(c) == expected_len and np.all(np.isfinite(c)):
            if np.all(np.diff(c) > 0) or np.all(np.diff(c) < 0):
                return c
    return None


def gradient_magnitude(frame: np.ndarray, x=None, y=None, use_physical_spacing: bool = False) -> np.ndarray:
    frame = np.asarray(frame, dtype=float)
    if use_physical_spacing and (x is not None) and (y is not None):
        gy, gx = np.gradient(frame, y, x)
    else:
        gy, gx = np.gradient(frame)
    return np.sqrt(gx ** 2 + gy ** 2)


def summarize_compare(reference_dir: Path, outdir: Path, g_raw: np.ndarray, g_z: np.ndarray) -> None:
    reference_dir = Path(reference_dir)
    raw_ref = reference_dir / 'g_t_LJ_from_reconstructed_Z_maxgrad_raw.npy'
    z_ref = reference_dir / 'g_t_LJ_from_reconstructed_Z_maxgrad_zscore_train60.npy'
    rows = []
    if raw_ref.exists():
        ref = np.load(raw_ref)
        m = min(len(ref), len(g_raw))
        mask = np.isfinite(ref[:m]) & np.isfinite(g_raw[:m])
        corr = float(np.corrcoef(ref[:m][mask], g_raw[:m][mask])[0, 1]) if np.any(mask) else np.nan
        max_abs = float(np.nanmax(np.abs(ref[:m][mask] - g_raw[:m][mask]))) if np.any(mask) else np.nan
        rows.append({'signal': 'g_raw', 'n_compared': int(m), 'corr': corr, 'max_abs_diff': max_abs})
    if z_ref.exists():
        ref = np.load(z_ref)
        m = min(len(ref), len(g_z))
        mask = np.isfinite(ref[:m]) & np.isfinite(g_z[:m])
        corr = float(np.corrcoef(ref[:m][mask], g_z[:m][mask])[0, 1]) if np.any(mask) else np.nan
        max_abs = float(np.nanmax(np.abs(ref[:m][mask] - g_z[:m][mask]))) if np.any(mask) else np.nan
        rows.append({'signal': 'g_z', 'n_compared': int(m), 'corr': corr, 'max_abs_diff': max_abs})
    if rows:
        pd.DataFrame(rows).to_csv(outdir / 'reference_comparison_summary.csv', index=False)


def main() -> None:
    args = parse_args()
    if not args.nc_path.exists():
        raise FileNotFoundError(
            f'NetCDF file not found: {args.nc_path}\n'
            'Run `python scripts/data/download_ifremer_lj_2018.py` first, or pass --nc-path.'
        )

    outdir = args.outdir
    outdir.mkdir(parents=True, exist_ok=True)

    try:
        ds = xr.open_dataset(args.nc_path, chunks={'time': args.chunk_size})
    except ImportError:
        # Fall back to unchunked opening when dask is not installed.
        ds = xr.open_dataset(args.nc_path)
    Z = infer_surface_var(ds)
    time_dim, y_dim, x_dim = infer_dims(Z)
    Zt = Z.transpose(time_dim, y_dim, x_dim)

    n_total = int(Zt.sizes[time_dim])
    n_proc = n_total if args.max_frames is None else min(int(args.max_frames), n_total)
    x_coord = get_1d_coord(ds, x_dim, Zt.sizes[x_dim])
    y_coord = get_1d_coord(ds, y_dim, Zt.sizes[y_dim])

    g_raw = np.full(n_proc, np.nan, dtype=float)
    max_y = np.full(n_proc, np.nan, dtype=float)
    max_x = np.full(n_proc, np.nan, dtype=float)

    progress_every = max(1, n_proc // 20)
    for i in range(n_proc):
        frame = np.squeeze(Zt.isel({time_dim: i}).load().values)
        if frame.ndim != 2 or np.isnan(frame).all():
            continue
        mag = gradient_magnitude(frame, x=x_coord, y=y_coord, use_physical_spacing=args.use_physical_spacing)
        if np.isnan(mag).all():
            continue
        g_raw[i] = np.nanmax(mag)
        iy, ix = np.unravel_index(np.nanargmax(mag), mag.shape)
        max_y[i] = iy
        max_x[i] = ix
        if (i + 1) % progress_every == 0 or (i + 1) == n_proc:
            print(f'Processed {i+1}/{n_proc} frames ({100*(i+1)/n_proc:.1f}%)')

    train_size = int(args.train_fraction * len(g_raw))
    g_train = g_raw[:train_size]
    mu_train = float(np.nanmean(g_train))
    sd_train = float(np.nanstd(g_train))
    theta = mu_train + args.threshold_k * sd_train

    g_z = (g_raw - mu_train) / sd_train
    e = (g_raw >= theta).astype(int)
    e[~np.isfinite(g_raw)] = 0

    dt = 1.0 / args.fs
    alpha = math.exp(-dt / args.tau_m_sec)
    V = np.zeros(len(g_raw), dtype=float)
    for i in range(1, len(g_raw)):
        V[i] = alpha * V[i - 1] + e[i]

    finite_idx = np.where(np.isfinite(g_z))[0]
    if len(finite_idx) == 0:
        raise RuntimeError('No finite g(t) values were computed.')
    q_low = np.nanquantile(g_z, 0.10)
    q_typ = np.nanquantile(g_z, 0.50)
    idx_low = int(finite_idx[np.nanargmin(np.abs(g_z[finite_idx] - q_low))])
    idx_typ = int(finite_idx[np.nanargmin(np.abs(g_z[finite_idx] - q_typ))])
    idx_high = int(finite_idx[np.nanargmax(g_z[finite_idx])])
    selected = {'low': idx_low, 'typical': idx_typ, 'high': idx_high}

    frames = {}
    grads = {}
    for label, idx in selected.items():
        frame = np.squeeze(Zt.isel({time_dim: idx}).load().values).astype(float)
        mag = gradient_magnitude(frame, x=x_coord, y=y_coord, use_physical_spacing=args.use_physical_spacing)
        frames[label] = frame
        grads[label] = mag

    # Save products using the same names expected by the figure wrapper.
    np.save(outdir / 'g_t_LJ_from_reconstructed_Z_maxgrad_raw.npy', g_raw)
    np.save(outdir / 'g_t_LJ_from_reconstructed_Z_maxgrad_zscore_train60.npy', g_z)
    np.save(outdir / 'events_LJ_from_reconstructed_Z_maxgrad_train60.npy', e)
    np.save(outdir / 'lif_memory_LJ_from_reconstructed_Z_maxgrad_train60.npy', V)
    np.save(outdir / 'g_t_LJ_from_reconstructed_Z_maxgrad_argmax_y.npy', max_y)
    np.save(outdir / 'g_t_LJ_from_reconstructed_Z_maxgrad_argmax_x.npy', max_x)

    np.savez_compressed(
        outdir / 'wave_LJ_selected_frames_Z_grad.npz',
        **{f'Z_{k}': v for k, v in frames.items()},
        **{f'gradmag_{k}': v for k, v in grads.items()},
        selected_indices=np.array([idx_low, idx_typ, idx_high]),
        selected_labels=np.array(['low', 'typical', 'high']),
        selected_times_sec=np.array([idx_low / args.fs, idx_typ / args.fs, idx_high / args.fs]),
        selected_g_raw=np.array([g_raw[idx_low], g_raw[idx_typ], g_raw[idx_high]]),
        selected_g_z=np.array([g_z[idx_low], g_z[idx_typ], g_z[idx_high]]),
    )

    pd.DataFrame({
        'label': ['low', 'typical', 'high'],
        'frame_index': [idx_low, idx_typ, idx_high],
        'time_sec': [idx_low / args.fs, idx_typ / args.fs, idx_high / args.fs],
        'g_raw': [g_raw[idx_low], g_raw[idx_typ], g_raw[idx_high]],
        'g_zscore_train60': [g_z[idx_low], g_z[idx_typ], g_z[idx_high]],
        'event': [e[idx_low], e[idx_typ], e[idx_high]],
    }).to_csv(outdir / 'wave_LJ_selected_frames_metadata.csv', index=False)

    pd.DataFrame([{
        'record': 'LJ_2018',
        'fs_Hz': args.fs,
        'n_total_frames': n_total,
        'n_processed_frames': n_proc,
        'g_definition': 'framewise max spatial-gradient magnitude: max_{x,y}|grad Z(x,y,t)|',
        'use_physical_spacing': bool(args.use_physical_spacing),
        'train_fraction': args.train_fraction,
        'threshold_k': args.threshold_k,
        'tau_m_sec': args.tau_m_sec,
        'theta_raw': theta,
        'theta_zscore': args.threshold_k,
        'g_min': float(np.nanmin(g_raw)),
        'g_mean': float(np.nanmean(g_raw)),
        'g_std': float(np.nanstd(g_raw)),
        'g_max': float(np.nanmax(g_raw)),
        'event_rate_all': float(np.mean(e)),
        'selected_low_frame': idx_low,
        'selected_typical_frame': idx_typ,
        'selected_high_frame': idx_high,
    }]).to_csv(outdir / 'wave_LJ_raw_recompute_summary.csv', index=False)

    config = {
        'nc_path': str(args.nc_path),
        'time_dim': time_dim,
        'y_dim': y_dim,
        'x_dim': x_dim,
        'x_coord_available': bool(x_coord is not None),
        'y_coord_available': bool(y_coord is not None),
        'fs_Hz': args.fs,
        'n_total_frames': n_total,
        'n_processed_frames': n_proc,
        'train_fraction': args.train_fraction,
        'threshold_k': args.threshold_k,
        'tau_m_sec': args.tau_m_sec,
        'use_physical_spacing': bool(args.use_physical_spacing),
        'selected': selected,
    }
    (outdir / 'recompute_config.json').write_text(json.dumps(config, indent=2))

    if args.compare_reference_dir is not None:
        summarize_compare(args.compare_reference_dir, outdir, g_raw, g_z)

    print(f'Wrote LJ raw-recomputed provenance products to: {outdir}')


if __name__ == '__main__':
    main()
