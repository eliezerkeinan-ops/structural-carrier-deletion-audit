from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_core_files_exist():
    required = [
        'README.md',
        'CITATION.cff',
        'docs/AUDIT_DESIGN.md',
        'docs/DATA_AVAILABILITY.md',
        'docs/FIGURE_TABLE_PROVENANCE.md',
        'manuscript/pdf/main.pdf',
        'manuscript/pdf/supplement.pdf',
        'data/processed/wave_fixed_protocol_audit.csv',
        'data/processed/rp_carrier_audit_metrics.csv',
        'data/processed/ks_audit_across_seed_summary.csv',
        'reproduce_all.py',
    ]
    for rel in required:
        assert (ROOT / rel).exists(), rel


def test_no_large_external_raw_files_are_bundled():
    external = ROOT / 'data' / 'external'
    if not external.exists():
        return
    raw_files = [p for p in external.rglob('*') if p.is_file()]
    assert raw_files == []
