import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from _common import FIGURES_DIR, DATA_DIR, message

df = pd.read_csv(DATA_DIR / 'rp_sensitivity_by_variant.csv')
df = df.sort_values('variant').reset_index(drop=True)

# Enrichment probability panel
fig, ax = plt.subplots(figsize=(9, 4.8), dpi=220)
ax.bar(df['variant'], df['P_n_bead_gt_cc'])
ax.set_ylabel('Enrichment probability')
ax.set_title('RP sensitivity: enrichment probability across rule variants')
ax.grid(True, axis='y', alpha=0.3)
ax.tick_params(axis='x', rotation=45)
fig.tight_layout()
out1 = FIGURES_DIR / 'supp_rp_sensitivity_enrichment_probability.png'
fig.savefig(out1, bbox_inches='tight')
fig.savefig(out1.with_suffix('.pdf'), bbox_inches='tight')
plt.close(fig)

# Median delta panel
fig, ax = plt.subplots(figsize=(9, 4.8), dpi=220)
ax.bar(df['variant'], df['median_delta'])
ax.set_ylabel('Median delta')
ax.set_title('RP sensitivity: median structural gain across rule variants')
ax.grid(True, axis='y', alpha=0.3)
ax.tick_params(axis='x', rotation=45)
fig.tight_layout()
out2 = FIGURES_DIR / 'supp_rp_sensitivity_median_delta.png'
fig.savefig(out2, bbox_inches='tight')
fig.savefig(out2.with_suffix('.pdf'), bbox_inches='tight')
plt.close(fig)

message('Generated supplementary RP sensitivity panels from processed by-variant summary data.')
