from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from _common import FIGURES_DIR, DATA_DIR, REPO_ROOT, message

DEFAULT_RAW_NC = REPO_ROOT / 'data' / 'external' / 'ifremer_stereo' / 'LJ_2018' / '2018-01-03_09-39-38_10Hz' / 'nc' / 'Surfaces_20180103_093938_Grid1.nc'
DEFAULT_RAW_DERIVED = REPO_ROOT / 'results' / 'lj_raw_recomputed'
RECOMPUTE_SCRIPT = REPO_ROOT / 'scripts' / 'data' / 'recompute_lj_provenance_from_raw.py'


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description='Generate the LJ provenance figure either from bundled processed products or by recomputing from the raw public NetCDF file.')
    p.add_argument('--from-raw', action='store_true', help='Recompute the provenance products from the downloaded raw LJ NetCDF file before plotting.')
    p.add_argument('--raw-nc-path', type=Path, default=DEFAULT_RAW_NC, help='Path to the raw LJ NetCDF file.')
    p.add_argument('--raw-derived-outdir', type=Path, default=DEFAULT_RAW_DERIVED, help='Where to save products derived from the raw file.')
    p.add_argument('--max-frames', type=int, default=None, help='Optional cap passed through to raw recomputation for quick tests.')
    p.add_argument('--use-physical-spacing', action='store_true', help='Pass through to the raw recomputation script.')
    p.add_argument('--keep-output-name', action='store_true', help='Keep the canonical output figure name even when generating from raw.')
    return p.parse_args()


def ensure_raw_products(args: argparse.Namespace) -> Path:
    if not args.raw_nc_path.exists():
        raise FileNotFoundError(
            f'Raw LJ NetCDF not found: {args.raw_nc_path}\n'
            'Run `python scripts/data/download_ifremer_lj_2018.py` first, or pass --raw-nc-path.'
        )
    cmd = [sys.executable, str(RECOMPUTE_SCRIPT), '--nc-path', str(args.raw_nc_path), '--outdir', str(args.raw_derived_outdir)]
    if args.max_frames is not None:
        cmd += ['--max-frames', str(args.max_frames)]
    if args.use_physical_spacing:
        cmd += ['--use-physical-spacing']
    subprocess.run(cmd, check=True)
    return args.raw_derived_outdir


def build_figure(source_dir: Path, output_name: str, provenance_note: str) -> None:
    npz = np.load(source_dir / 'wave_LJ_selected_frames_Z_grad.npz', allow_pickle=True)
    meta = pd.read_csv(source_dir / 'wave_LJ_selected_frames_metadata.csv')
    summary = pd.read_csv(source_dir / 'wave_LJ_raw_recompute_summary.csv').iloc[0]
    g_z = np.load(source_dir / 'wave_LJ_steepness_g_zscore_train.npy')
    events = np.load(source_dir / 'wave_LJ_events_train_threshold.npy')
    lif = np.load(source_dir / 'wave_LJ_lif_memory.npy')
    fs = float(summary['fs_Hz'])
    t = np.arange(len(g_z)) / fs
    threshold = float(summary['theta_zscore']) if 'theta_zscore' in summary.index else 3.0
    high_row = meta.loc[meta['label'] == 'high'].iloc[0]
    t_center = float(high_row['time_sec'])
    t0, t1 = max(0.0, t_center - 45.0), min(float(t[-1]), t_center + 45.0)
    sl = (t >= t0) & (t <= t1)

    fig = plt.figure(figsize=(11.5, 8.5), dpi=220)
    gs = fig.add_gridspec(4, 3, height_ratios=[1.05, 1.05, 0.9, 0.9], hspace=0.28, wspace=0.15)

    labels = ['low', 'typical', 'high']
    field_arrays = [npz[f'Z_{k}'] for k in labels]
    grad_arrays = [npz[f'gradmag_{k}'] for k in labels]

    fig.suptitle('Structural-carrier provenance in LJ: rich wave field to event-memory audit', fontsize=14)

    for j, lab in enumerate(labels):
        row = meta.loc[meta['label'] == lab].iloc[0]
        ax = fig.add_subplot(gs[0, j])
        im = ax.imshow(field_arrays[j], cmap='viridis')
        ax.set_title(f"{lab} g(t)\nframe {int(row['frame_index'])}, t={row['time_sec']:.1f}s")
        ax.set_xticks([])
        ax.set_yticks([])
        if j == 0:
            ax.set_ylabel('rich field\nZ(x,y,t)')
        fig.colorbar(im, ax=ax, fraction=0.046, pad=0.02)

        ax2 = fig.add_subplot(gs[1, j])
        im2 = ax2.imshow(grad_arrays[j], cmap='viridis', vmin=0.0, vmax=1.55)
        ax2.set_title('mechanism-facing field |grad Z|')
        ax2.set_xticks([])
        ax2.set_yticks([])
        if j == 0:
            ax2.set_ylabel('steepness\ncarrier field')
        fig.colorbar(im2, ax=ax2, fraction=0.046, pad=0.02)

    ax3 = fig.add_subplot(gs[2, :])
    ax3.plot(t[sl], g_z[sl], lw=1.0, label='carrier trace g(t), train z-score')
    ax3.axhline(threshold, ls='--', lw=1.0, label='event threshold = train mean + 3 train sd')
    ymax = np.nanmax(g_z[sl]) if np.any(sl) else np.nanmax(g_z)
    for _, row in meta.iterrows():
        ax3.axvline(float(row['time_sec']), color='0.5', lw=0.8)
        ax3.text(float(row['time_sec']) + 0.4, ymax * 0.88, str(row['label']), rotation=90, va='top')
    ax3.set_ylabel('g(t)')
    ax3.set_title('compact structural-carrier trace: g(t) = max |grad Z(x,y,t)|')
    ax3.grid(True, alpha=0.25)
    ax3.legend(loc='upper right', fontsize=8)

    ax4 = fig.add_subplot(gs[3, :], sharex=ax3)
    ax4.plot(t[sl], events[sl], lw=1.0, label='crest events e(t)')
    ax4.plot(t[sl], lif[sl], lw=1.0, label='LIF memory V(t)')
    for _, row in meta.iterrows():
        ax4.axvline(float(row['time_sec']), color='0.5', lw=0.8)
    ax4.set_xlabel('time from record start (s)')
    ax4.set_ylabel('event / memory')
    ax4.set_title('controlled deletion: thresholded events and leaky memory')
    ax4.grid(True, alpha=0.25)
    ax4.legend(loc='upper right', fontsize=8)

    fig.text(0.99, 0.01, provenance_note, ha='right', va='bottom', fontsize=7, color='0.35')

    out = FIGURES_DIR / output_name
    fig.savefig(out, bbox_inches='tight')
    fig.savefig(out.with_suffix('.pdf'), bbox_inches='tight')
    plt.close(fig)
    message(f'Generated {output_name} from {source_dir}.')


def main() -> None:
    args = parse_args()
    if args.from_raw:
        source_dir = ensure_raw_products(args)
        output_name = 'fig6_wave_carrier_provenance.png' if args.keep_output_name else 'fig6_wave_LJ_raw_to_gt_provenance_from_raw.png'
        provenance_note = f'Generated from raw public NetCDF: {args.raw_nc_path.name}'
    else:
        source_dir = DATA_DIR
        output_name = 'fig6_wave_carrier_provenance.png'
        provenance_note = 'Generated from bundled processed LJ products'
    build_figure(source_dir, output_name, provenance_note)


if __name__ == '__main__':
    main()
