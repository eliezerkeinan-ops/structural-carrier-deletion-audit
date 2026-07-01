#!/usr/bin/env python3
"""Reviewer-facing reproduction entry point.

This script reruns the processed-data figure wrappers and performs a small set
of headline numerical consistency checks. It intentionally does not download or
recompute large external raw datasets by default.
"""
from __future__ import annotations

import math
import subprocess
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent


def run(cmd: list[str]) -> None:
    print("\n$ " + " ".join(cmd), flush=True)
    subprocess.run(cmd, cwd=ROOT, check=True)


def approx(value: float, target: float, tol: float, label: str) -> None:
    if not math.isfinite(value) or abs(value - target) > tol:
        raise AssertionError(f"{label}: got {value}, expected {target} ± {tol}")
    print(f"[ok] {label}: {value:.6g}")


def metric_checks() -> None:
    print("\n=== headline metric checks ===", flush=True)
    ks = pd.read_csv(ROOT / "data/processed/ks_audit_across_seed_summary.csv")
    if "reader" in ks.columns:
        name_col = "reader"
    elif "model" in ks.columns:
        name_col = "model"
    else:
        name_col = ks.columns[0]
    auc_col = "AUC_mean" if "AUC_mean" in ks.columns else ("auc" if "auc" in ks.columns else "AUC")
    records = {str(r[name_col]): r for _, r in ks.iterrows()}
    def find_row(label: str):
        if label in records:
            return records[label]
        for k, r in records.items():
            if label.lower() in k.lower():
                return r
        raise KeyError(label)
    approx(float(find_row("continuous_window_logistic")[auc_col]), 0.772, 0.005, "KS continuous-window AUC")
    approx(float(find_row("event_window_logistic")[auc_col]), 0.631, 0.01, "KS event AUC")
    approx(float(find_row("count_only_logistic")[auc_col]), 0.629, 0.01, "KS count-only AUC")
    approx(float(find_row("time_shuffled_event_window_logistic")[auc_col]), 0.519, 0.01, "KS shuffled AUC")
    approx(float(find_row("LIF_event_memory_logistic")[auc_col]), 0.646, 0.01, "KS LIF AUC")

    lyap = pd.read_csv(ROOT / "data/processed/ks_lyapunov_summary.csv")
    # Accept common column names; print full row if schema is unexpected.
    cols = {c.lower(): c for c in lyap.columns}
    if "lambda_mean" in cols:
        lam = float(lyap[cols["lambda_mean"]].iloc[0])
    elif "lambda_max_mean" in cols:
        lam = float(lyap[cols["lambda_max_mean"]].iloc[0])
    else:
        lam = float(lyap.select_dtypes("number").iloc[0, 0])
    approx(lam, 0.079, 0.005, "KS lambda max mean")

    dt = float(lyap["dt_sample"].iloc[0])
    approx(14 * dt, 2.67, 0.05, "KS 14-sample window duration")
    approx(float(lyap["tau_L_mean"].iloc[0]), 12.6, 0.2, "KS Lyapunov time")

    wave = pd.read_csv(ROOT / "data/processed/wave_fixed_protocol_audit.csv")
    # Check the two continuous references used in manuscript-level reporting.
    site_col = "dataset"
    label_col = "model"
    wauc = "AUC"
    for site, target in [("AA", 0.840), ("LJ", 0.776)]:
        sub = wave[(wave[site_col].astype(str).str.startswith(site)) & wave[label_col].astype(str).str.contains("Continuous", case=False, na=False)]
        approx(float(sub[wauc].iloc[0]), target, 0.01, f"{site} continuous AUC")

    rp = pd.read_csv(ROOT / "data/processed/rp_carrier_audit_metrics.csv")
    if {"bead_neck_enrichment_fraction", "n_frames"}.issubset(rp.columns):
        p = float((rp["bead_neck_enrichment_fraction"] * rp["n_frames"]).sum() / rp["n_frames"].sum())
        approx(p, 0.972, 0.005, "RP weighted P(N_bead > N_cc,clean)")
    if {"mean_bead_excess_over_cc", "n_frames"}.issubset(rp.columns):
        ex = float((rp["mean_bead_excess_over_cc"] * rp["n_frames"]).sum() / rp["n_frames"].sum())
        approx(ex, 2.29, 0.05, "RP weighted mean bead excess over clean CC")


def main() -> None:
    run([sys.executable, "scripts/figures/make_all_figures.py"])
    metric_checks()
    print("\nAll bundled processed-data reproduction checks completed successfully.", flush=True)


if __name__ == "__main__":
    main()
