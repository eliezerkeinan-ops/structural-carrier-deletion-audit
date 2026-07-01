import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from _common import FIGURES_DIR, DATA_DIR, message

audit = pd.read_csv(DATA_DIR / 'wave_fixed_protocol_audit.csv')
bs = pd.read_csv(DATA_DIR / 'wave_bs_wind_context_summary.csv')


def make_selective_survival():
    datasets = ['AA_2014', 'LJ_2018']
    order = [
        ('Continuous Window', 'Continuous'),
        ('Event Window', 'Events'),
        ('LIF Event Memory', 'LIF memory'),
        ('Count-Only', 'Count-only'),
        ('Time-Shuffled Control', 'Shuffled'),
    ]
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 5.2), sharey=True, dpi=220)
    fig.suptitle('Ocean-wave selective survival: AA and LJ cases', fontsize=16, fontweight='bold', y=0.98)
    for ax, ds in zip(axes, datasets):
        sub = audit[audit['dataset'] == ds].set_index('model')
        aucs = np.array([sub.loc[m, 'AUC'] for m, _ in order])
        lo = np.array([sub.loc[m, 'AUC_CI_low'] for m, _ in order])
        hi = np.array([sub.loc[m, 'AUC_CI_high'] for m, _ in order])
        yerr = np.vstack([aucs - lo, hi - aucs])
        labels = [lab for _, lab in order]
        x = np.arange(len(order))
        ax.bar(x, aucs, yerr=yerr, capsize=4, edgecolor='black', linewidth=0.8)
        ax.axhline(0.5, color='black', ls='--', lw=1.0)
        ax.text(-0.48, 0.503, 'chance', va='bottom', fontsize=9)
        for i, (_, lab) in enumerate(order):
            if lab != 'Continuous':
                r = (aucs[i] - 0.5) / (aucs[0] - 0.5)
                ax.text(i, hi[i] + 0.015, f'{r:.2f}', ha='center', fontsize=10)
        ax.set_xticks(x)
        ax.set_xticklabels(labels, rotation=25, ha='right')
        ax.set_ylim(0.45, max(0.96, hi.max() + 0.05))
        title = 'AA 2014' if ds == 'AA_2014' else 'LJ 2018'
        ax.set_title(title, fontsize=15)
        ax.grid(True, axis='y', alpha=0.3)
        fs = float(sub['fs_Hz'].iloc[0])
        yfrac = float(sub['target_positive_fraction_test'].iloc[0])
        er = float(sub['event_rate_test'].iloc[0])
        ax.text(0.02, 0.03, f'fs={fs:.0f} Hz; test y+={yfrac:.3f}; event rate={er:.3f}', transform=ax.transAxes, fontsize=9)
        ax.text(0.30, 0.94, r'$R_{AUC}$ above compressed bars', transform=ax.transAxes, fontsize=12)
        if ds == 'LJ_2018':
            lif_i = labels.index('LIF memory')
            ev_i = labels.index('Events')
            y = max(hi[lif_i], hi[ev_i]) + 0.03
            ax.plot([ev_i, ev_i, lif_i, lif_i], [y - 0.01, y, y, y - 0.01], color='black', lw=1)
            ax.text((ev_i + lif_i) / 2, y + 0.01,
                    f'LIF ~ Event\n({aucs[lif_i]:.3f} vs {aucs[ev_i]:.3f})',
                    ha='center', fontsize=10)
    axes[0].set_ylabel('Held-out ROC-AUC')
    fig.text(0.5, 0.02,
             'Continuous uses the full crest-score history; Events use binary threshold crossings; LIF compresses events to one leaky memory state.',
             ha='center', fontsize=10)
    out = FIGURES_DIR / 'fig7_wave_selective_survival.png'
    fig.tight_layout(rect=[0, 0.05, 1, 0.93])
    fig.savefig(out, bbox_inches='tight')
    fig.savefig(out.with_suffix('.pdf'), bbox_inches='tight')
    plt.close(fig)


def make_bs_context():
    t = np.arange(len(bs), dtype=float)

    def z(x):
        x = np.asarray(x, dtype=float)
        return (x - np.nanmean(x)) / (np.nanstd(x) + 1e-12)

    gz = z(bs['g_t_10s_ma'])
    wz = z(bs['wind_30s_ma'])
    idx = int(np.argmax(np.abs(np.diff(gz)))) + 1
    fig, ax = plt.subplots(figsize=(12.2, 5.6), dpi=220)
    ax.plot(t, gz, lw=2.0, label='crest score $g(t)$, 10 s moving average')
    ax.plot(t, wz, lw=2.0, label='wind speed, 30 s moving average')
    ax.axhline(0, color='black', lw=0.8)
    ax.axvline(idx, color='black', ls='--', lw=1.5)
    ax.text(idx + 8, max(gz.max(), wz.max()) * 0.82, 'candidate regime transition\n16:24:21 UTC', fontsize=12)
    ax.set_title('BS case: physical nonstationarity context', fontsize=18, fontweight='bold')
    ax.set_xlabel('Elapsed time from record start (s)')
    ax.set_ylabel('Normalized moving-average signal (z-score)')
    ax.grid(True, alpha=0.35, linestyle=':')
    ax.legend(loc='upper left', frameon=True)
    ax.set_xlim(0, len(t) - 1)
    fig.text(0.5, 0.02,
             'BS is treated as a physical nonstationarity stress test rather than as a stationary benchmark.',
             ha='center', fontsize=11)
    out = FIGURES_DIR / 'fig8_bs_nonstationarity_context.png'
    fig.tight_layout(rect=[0, 0.06, 1, 0.96])
    fig.savefig(out, bbox_inches='tight')
    fig.savefig(out.with_suffix('.pdf'), bbox_inches='tight')
    plt.close(fig)


make_selective_survival()
make_bs_context()
message('Generated wave selective-survival and BS nonstationarity figures from processed wave-audit CSV files.')
