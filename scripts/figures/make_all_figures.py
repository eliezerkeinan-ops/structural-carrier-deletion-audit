import runpy
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
ordered = [
    'make_fig1_structural_carrier_map.py',
    'make_fig2_rp_structural_carrier.py',
    'make_fig3_rp_carrier_audit_counts.py',
    'make_fig4_ks_transformation.py',
    'make_fig5_ks_ladder.py',
    'make_fig6_wave_LJ_provenance.py',
    'make_fig7_wave_selective_survival.py',
    'make_supp_rp_qa_overlay_grid.py',
    'make_supp_rp_sensitivity_panels.py',
]

old_argv = sys.argv[:]
try:
    for name in ordered:
        print(f'=== running {name} ===', flush=True)
        sys.argv = [str(here / name)]
        runpy.run_path(str(here / name), run_name='__main__')
finally:
    sys.argv = old_argv

print('All figure-generation wrappers completed successfully.', flush=True)
