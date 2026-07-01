# Figure and table provenance

| Manuscript item | Output file | Script | Main bundled inputs | Notes |
|---|---|---|---|---|
| Figure 1 | `figures/fig1_structural_carrier_map.png` | packaged explanatory figure | none | Conceptual map retained as final manuscript asset. |
| Figure 2 | `figures/fig2_rp_structural_carrier.png` | packaged RP schematic | optional raw Mendeley pair | Raw pair is external; final schematic is bundled. |
| Figure 3 | `figures/fig3_rp_carrier_audit_counts.png` | `scripts/figures/make_fig3_rp_carrier_audit_counts.py` | `data/processed/rp_carrier_audit_metrics.csv` | RP count comparison. |
| Figure 4 | `figures/fig4_ks_transformation.png` | `scripts/figures/make_fig4_ks_transformation.py` | deterministic helper | KS deletion-pathway schematic. |
| Figure 5 | `figures/fig5_ks_information_ladder.png` | `scripts/figures/make_fig5_ks_ladder.py` | values embedded from audit summary | KS AUC ladder. |
| Figure 6 | `figures/fig6_wave_carrier_provenance.png` | `scripts/figures/make_fig6_wave_LJ_provenance.py` | `data/processed/wave_LJ_selected_frames_Z_grad.npz` and related LJ arrays | LJ wave provenance figure. |
| Figure 7 | `figures/fig7_wave_selective_survival.png` | `scripts/figures/make_fig7_wave_selective_survival.py` | `data/processed/wave_fixed_protocol_audit.csv` | AA/LJ retained-excess-AUC display. |
| Figure 8 | `figures/fig8_bs_nonstationarity_context.png` | `scripts/figures/make_fig7_wave_selective_survival.py` | `data/processed/wave_bs_wind_context_summary.csv` | BS wind-regime context. |
| Supplement RP QA | `figures/supp_rp_qa_overlay_grid.png` | packaged supplement figure | `data/processed/rp_qa_annotations.csv` | Raw QA images not bundled. |
| Supplement RP sensitivity | `figures/supp_rp_sensitivity_*.png` | `scripts/figures/make_supp_rp_sensitivity_panels.py` | `data/processed/rp_sensitivity_by_variant.csv` | Sensitivity panels. |

The main numerical consistency checks are implemented in `reproduce_all.py`.
