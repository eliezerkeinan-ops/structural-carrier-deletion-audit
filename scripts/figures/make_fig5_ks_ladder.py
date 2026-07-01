from __future__ import annotations

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from _common import DATA_DIR, FIGURES_DIR, message

ORDER = [
    ("continuous_window_logistic", "Continuous\namp. + timing"),
    ("event_window_logistic", "Events\ntiming only"),
    ("count_only_logistic", "Count-only\nabundance only"),
    ("time_shuffled_event_window_logistic", "Shuffled\nchronology disrupted"),
    ("LIF_event_memory_logistic", "LIF memory\nleaky persistence"),
]


def _load_auc_values() -> np.ndarray:
    summary_path = DATA_DIR / 'ks_audit_across_seed_summary.csv'
    df = pd.read_csv(summary_path)
    if 'reader' not in df.columns or 'AUC_mean' not in df.columns:
        raise ValueError(f'Unexpected KS summary schema in {summary_path}: {df.columns.tolist()}')
    series = df.set_index('reader')['AUC_mean']
    missing = [reader for reader, _ in ORDER if reader not in series.index]
    if missing:
        raise KeyError(f'Missing readers in {summary_path}: {missing}')
    return np.array([float(series.loc[reader]) for reader, _ in ORDER])


labels = [label for _, label in ORDER]
auc = _load_auc_values()
chance = 0.5
reference = auc[0]
retained_excess = (auc - chance) / (reference - chance)

fig, ax = plt.subplots(figsize=(8.8, 5.0), dpi=220)
x = np.arange(len(labels))
bars = ax.bar(x, auc, width=0.66)
ax.axhline(chance, linestyle='--', linewidth=1.2)
ax.text(len(labels) - 0.05, chance + 0.006, 'chance = 0.5', ha='right', va='bottom', fontsize=9)
for i, (bar, y) in enumerate(zip(bars, auc)):
    label = f'{y:.3f}\nreference' if i == 0 else f'{y:.3f}\n$R_{{AUC}}={retained_excess[i]:.2f}$'
    ax.text(bar.get_x() + bar.get_width() / 2, y + 0.010, label,
            ha='center', va='bottom', fontsize=9.5, linespacing=1.25)
ax.set_ylabel('Held-out ROC-AUC')
ax.set_ylim(0.48, 0.84)
ax.set_xticks(x)
ax.set_xticklabels(labels, fontsize=9)
ax.set_title('KS information ladder under controlled deletion', pad=14)
ax.grid(axis='y', linestyle=':', linewidth=0.8)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
fig.text(0.5, 0.015, 'Readers are ordered by conceptual information removal, not by model complexity.',
         ha='center', va='bottom', fontsize=9)
fig.tight_layout(rect=(0.03, 0.07, 0.99, 0.96), pad=1.2)

out = FIGURES_DIR / 'fig5_ks_information_ladder.png'
fig.savefig(out, bbox_inches='tight')
fig.savefig(out.with_suffix('.pdf'), bbox_inches='tight')
plt.close(fig)
message('Generated fig5_ks_information_ladder.png from ks_audit_across_seed_summary.csv')
