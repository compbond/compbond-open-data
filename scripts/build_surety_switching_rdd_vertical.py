#!/usr/bin/env python3
"""
CompBond Academic Vertical #4 — Deterministic Dataset Builder
=============================================================
Compiles `kaggle-verticals/us-surety-insurance-switching-rdd-panel/` from
the frozen Paper 4 (Flagship Paper A) administrative microdata without ever
modifying the upstream Zenodo-checksummed files in `papers/paper4-surety-asymmetry/data/`.

Clean Kaggle hygiene transformations (transparently documented):
  1. `wa_li_bond_rider_vs_rewrite_2024_2026.csv`: removes the constant-zero
     `mean_filing_lead_days_stayed` column (0.0 on all 174 rows because WA L&I
     Socrata `bzff-4fmt` does not expose `received_date`).
  2. `gov_recovery_fund_severity_anchors.csv`: normalizes literal `"NA"` tokens
     in `observed_mean_payout_usd` and `implied_annual_fund_rate_pct` to true
     RFC-4180 empty CSV nulls so pandas/R/DuckDB/Kaggle infer pure numeric types.
  3. All other 9 CSV tables (176,847 rows) are copied byte-for-byte identical
     to the Paper 4 Zenodo archive (`10.5281/zenodo.25044367`).
"""

from __future__ import annotations

import csv
import hashlib
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "papers" / "paper4-surety-asymmetry" / "data"
OUT_DIR = ROOT / "kaggle-verticals" / "us-surety-insurance-switching-rdd-panel"

BYTE_IDENTICAL_FILES = [
    "wa_li_rd_incumbent_renewals_2022_2025.csv",
    "wa_li_incumbent_carrier_switching.csv",
    "wa_li_new_entrants_carriers_2019_2026.csv",
    "wa_li_license_cohorts_2019_2026.csv",
    "or_ccb_active_licenses_carriers_2023_2026.csv",
    "wa_li_bonds_monthly_2019_2026.csv",
    "wa_li_monthly_entrants_detrended_2019_2026.csv",
    "surety_reform_events_2022_2025.csv",
]

ALL_CSV_FILES = [
    "wa_li_rd_incumbent_renewals_2022_2025.csv",
    "wa_li_incumbent_carrier_switching.csv",
    "wa_li_new_entrants_carriers_2019_2026.csv",
    "wa_li_license_cohorts_2019_2026.csv",
    "or_ccb_active_licenses_carriers_2023_2026.csv",
    "wa_li_bonds_monthly_2019_2026.csv",
    "wa_li_bond_rider_vs_rewrite_2024_2026.csv",
    "wa_li_monthly_entrants_detrended_2019_2026.csv",
    "surety_credit_tier_pricing_benchmarks.csv",
    "gov_recovery_fund_severity_anchors.csv",
    "surety_reform_events_2022_2025.csv",
]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def clean_rider_csv(src: Path, dst: Path) -> None:
    drop_col = "mean_filing_lead_days_stayed"
    with src.open("r", encoding="utf-8", newline="") as fin:
        rows = list(csv.reader(fin))
    hdr = rows[0]
    assert drop_col in hdr, f"Expected {drop_col} in {src.name}"
    drop_idx = hdr.index(drop_col)
    # Verify it really is constant 0.0 before dropping
    for r in rows[1:]:
        assert float(r[drop_idx]) == 0.0, f"Unexpected non-zero value in {drop_col}: {r[drop_idx]}"
    new_hdr = [c for i, c in enumerate(hdr) if i != drop_idx]
    with dst.open("w", encoding="utf-8", newline="") as fout:
        w = csv.writer(fout, lineterminator="\n")
        w.writerow(new_hdr)
        for r in rows[1:]:
            w.writerow([v for i, v in enumerate(r) if i != drop_idx])


def clean_recovery_csv(src: Path, dst: Path) -> None:
    na_cols = {"observed_mean_payout_usd", "implied_annual_fund_rate_pct"}
    with src.open("r", encoding="utf-8", newline="") as fin:
        rows = list(csv.reader(fin))
    hdr = rows[0]
    idxs = {hdr.index(c) for c in na_cols}
    with dst.open("w", encoding="utf-8", newline="") as fout:
        w = csv.writer(fout, lineterminator="\n")
        w.writerow(hdr)
        for r in rows[1:]:
            cleaned = [("" if (i in idxs and v.strip().upper() == "NA") else v) for i, v in enumerate(r)]
            w.writerow(cleaned)


def clean_credit_benchmarks_csv(src: Path, dst: Path) -> None:
    """Replace literal 'None' in collateral_underwriting_tier with 'No_Collateral' to prevent pandas default-NA parsing."""
    with src.open("r", encoding="utf-8", newline="") as fin:
        rows = list(csv.reader(fin))
    hdr = rows[0]
    col_idx = hdr.index("collateral_underwriting_tier")
    with dst.open("w", encoding="utf-8", newline="") as fout:
        w = csv.writer(fout, lineterminator="\n")
        w.writerow(hdr)
        for r in rows[1:]:
            cleaned = [
                ("No_Collateral" if (i == col_idx and v.strip() == "None") else v)
                for i, v in enumerate(r)
            ]
            w.writerow(cleaned)


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for fn in BYTE_IDENTICAL_FILES:
        src = SRC_DIR / fn
        if not src.exists():
            raise FileNotFoundError(f"Missing Paper 4 source file: {src}")
        shutil.copy2(src, OUT_DIR / fn)

    clean_rider_csv(
        SRC_DIR / "wa_li_bond_rider_vs_rewrite_2024_2026.csv",
        OUT_DIR / "wa_li_bond_rider_vs_rewrite_2024_2026.csv",
    )
    clean_recovery_csv(
        SRC_DIR / "gov_recovery_fund_severity_anchors.csv",
        OUT_DIR / "gov_recovery_fund_severity_anchors.csv",
    )
    clean_credit_benchmarks_csv(
        SRC_DIR / "surety_credit_tier_pricing_benchmarks.csv",
        OUT_DIR / "surety_credit_tier_pricing_benchmarks.csv",
    )

    # Write deterministic SHA-256 checksums for all 11 CSVs
    checksum_lines = [f"{sha256_file(OUT_DIR / fn)}  {fn}" for fn in sorted(ALL_CSV_FILES)]
    (OUT_DIR / "CHECKSUMS.sha256").write_text("\n".join(checksum_lines) + "\n", encoding="utf-8")

    total_rows = 0
    total_cols = 0
    total_bytes = 0
    for fn in ALL_CSV_FILES:
        fp = OUT_DIR / fn
        total_bytes += fp.stat().st_size
        with fp.open("r", encoding="utf-8", newline="") as f:
            r = csv.reader(f)
            hdr = next(r)
            rc = sum(1 for _ in r)
        total_rows += rc
        total_cols += len(hdr)
        print(f"  built {fn:48s} | {rc:7,d} rows x {len(hdr):2d} cols | {fp.stat().st_size/1024:7.1f} KB")

    print(
        f"\nDONE: Staged {len(ALL_CSV_FILES)} CSVs + CHECKSUMS.sha256 "
        f"({total_rows:,} rows, {total_cols} columns, {total_bytes/1024/1024:.2f} MB) in {OUT_DIR}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
