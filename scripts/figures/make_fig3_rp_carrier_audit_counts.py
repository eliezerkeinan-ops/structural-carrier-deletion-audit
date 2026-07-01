
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from _common import FIGURES_DIR, DATA_DIR, message

df = pd.read_csv(DATA_DIR / 'rp_carrier_audit_metrics.csv')
df['voltage_num'] = df['voltage'].astype(str).str.extract(r'(\d+)').astype(int)
df['label'] = df['fluid'].astype(str) + ' ' + df['voltage_num'].astype(str) + 'V'
order = ['EMKAROX681_18%', 'Ethanol', 'PEG10-2', 'Water1']
df['fluid_order'] = df['fluid'].map({k:i for i,k in enumerate(order)})
df = df.sort_values(['fluid_order', 'voltage_num']).reset_index(drop=True)

fig, ax = plt.subplots(figsize=(12, 6), dpi=220)
x = range(len(df))
width = 0.38
ax.bar([i - width/2 for i in x], df['mean_clean_cc'], width=width, label='Clean connected components')
ax.bar([i + width/2 for i in x], df['mean_n_bead'], width=width, label='Bead-neck carrier: bead count')
ax.set_xticks(list(x))
ax.set_xticklabels(df['label'], rotation=45, ha='right')
ax.set_ylabel('Mean count per frame')
ax.set_title('RP carrier audit: bead-neck morphology retains internal structure beyond connected topology')
ax.legend(frameon=True)
ax.grid(True, axis='y', alpha=0.3)
fig.tight_layout()
out = FIGURES_DIR / 'fig3_rp_carrier_audit_counts.png'
fig.savefig(out, bbox_inches='tight')
fig.savefig(out.with_suffix('.pdf'), bbox_inches='tight')
plt.close(fig)
message('Generated fig3_rp_carrier_audit_counts.png from processed RP summary data.')
