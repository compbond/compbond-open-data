#!/usr/bin/env python3
"""
CompBond Academic Vertical #5 — Deterministic Dataset Builder
=============================================================
Compiles `kaggle-verticals/us-construction-labor-border-county-panel/` from
the 15 macro, border-county, legal-form (CBP), 1099 nonemployer (NES), BLS BED/QCEW,
FHFA housing, and 50-state institutional tables supporting Paper A (macro external
validity) and Sister Paper B (50-state statutory architecture & CA $100k LLC lock-in),
with ZERO overlap with Kaggle Verticals #1-#4 and ZERO modification to upstream
frozen files in `papers/paper4-surety-asymmetry/data/`.

Clean Kaggle hygiene transformation (transparently documented):
  - `surety_institutional_controls_50states.csv`: normalizes lowercase `"none"`
    tokens in `recovery_fund_status` and `deposit_cap_rule_type` to explicit
    categorical labels `"no_recovery_fund"` and `"no_deposit_cap"`.
  - All other 14 CSV tables (113,056 rows) are copied byte-for-byte identical.
"""

from __future__ import annotations

import csv
import hashlib
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "papers" / "paper4-surety-asymmetry" / "data"
OUT_DIR = ROOT / "kaggle-verticals" / "us-construction-labor-border-county-panel"

BYTE_IDENTICAL_FILES = [
    "bfs_state_quarterly_2019_2026.csv",
    "bls_bed_construction_flows_2019_2026.csv",
    "census_border_county_pairs.csv",
    "census_bps_state_annual_2019_2025.csv",
    "census_cbp_longitudinal_2010_2023.csv",
    "census_cbp_size_and_payroll_2019_2023.csv",
    "census_nes_nonemployers_2019_2024.csv",
    "census_state_population_2020_2025.csv",
    "fhfa_state_hpi_quarterly_2000_2026.csv",
    "gov_consumer_enforcement_claims_panel.csv",
    "qcew_border_counties_2019_2026.csv",
    "qcew_size_class_q1_2019_2026.csv",
    "qcew_state_4digit_2361_2362_2019_2026.csv",
    "qcew_surety_did_panel_2019_2026.csv",
]

ALL_CSV_FILES = sorted(BYTE_IDENTICAL_FILES + ["surety_institutional_controls_50states.csv"])


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def clean_institutional_controls(src: Path, dst: Path) -> None:
    with src.open("r", encoding="utf-8", newline="") as fin:
        rows = list(csv.reader(fin))
    hdr = rows[0]
    i_rf = hdr.index("recovery_fund_status")
    i_dc = hdr.index("deposit_cap_rule_type")
    with dst.open("w", encoding="utf-8", newline="") as fout:
        w = csv.writer(fout, lineterminator="\n")
        w.writerow(hdr)
        for r in rows[1:]:
            cleaned = list(r)
            if cleaned[i_rf].strip().lower() == "none":
                cleaned[i_rf] = "no_recovery_fund"
            if cleaned[i_dc].strip().lower() == "none":
                cleaned[i_dc] = "no_deposit_cap"
            w.writerow(cleaned)


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for fn in BYTE_IDENTICAL_FILES:
        src = SRC_DIR / fn
        if not src.exists():
            raise FileNotFoundError(f"Missing source file: {src}")
        shutil.copy2(src, OUT_DIR / fn)

    clean_institutional_controls(
        SRC_DIR / "surety_institutional_controls_50states.csv",
        OUT_DIR / "surety_institutional_controls_50states.csv",
    )

    checksum_lines = [f"{sha256_file(OUT_DIR / fn)}  {fn}" for fn in ALL_CSV_FILES]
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
        print(f"  built {fn:46s} | {rc:6,d} rows x {len(hdr):2d} cols | {fp.stat().st_size/1024:6.1f} KB")

    print(
        f"\nDONE: Staged {len(ALL_CSV_FILES)} CSVs + CHECKSUMS.sha256 "
        f"({total_rows:,} rows, {total_cols} columns, {total_bytes/1024/1024:.2f} MB) in {OUT_DIR}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
