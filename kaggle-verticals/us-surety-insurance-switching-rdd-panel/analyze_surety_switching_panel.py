#!/usr/bin/env python3
"""
CompBond Academic Vertical #4 — Zero-Dependency 8-Point Academic QA & Empirical Auditor
=======================================================================================
Validates cryptographic integrity, RFC-4180 hygiene, zero-PII compliance, domain bounds,
and computes core empirical benchmarks directly from the 11 CSV files in:
  kaggle-verticals/us-surety-insurance-switching-rdd-panel/

Usage:
  python3 analyze_surety_switching_panel.py
  python3 analyze_surety_switching_panel.py --json
"""

from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

PKG_DIR = Path(__file__).resolve().parent

EXPECTED_SCHEMA: dict[str, tuple[int, int]] = {
    "wa_li_rd_incumbent_renewals_2022_2025.csv": (148967, 44),
    "wa_li_incumbent_carrier_switching.csv": (12011, 9),
    "wa_li_new_entrants_carriers_2019_2026.csv": (6037, 8),
    "wa_li_license_cohorts_2019_2026.csv": (5525, 8),
    "or_ccb_active_licenses_carriers_2023_2026.csv": (3628, 7),
    "wa_li_bonds_monthly_2019_2026.csv": (573, 6),
    "wa_li_bond_rider_vs_rewrite_2024_2026.csv": (174, 13),
    "wa_li_monthly_entrants_detrended_2019_2026.csv": (90, 13),
    "surety_credit_tier_pricing_benchmarks.csv": (11, 19),
    "gov_recovery_fund_severity_anchors.csv": (5, 13),
    "surety_reform_events_2022_2025.csv": (5, 18),
}

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
SSN_RE = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
PHONE_RE = re.compile(r"\b\(?\d{3}\)?[-.\s]\d{3}[-.\s]\d{4}\b")
BAD_TOKENS = {"NA", "N/A", "NAN", "NULL", "NONE", "INF", "-INF"}

RUNOFF_NAICS = {"0091", "0158-CF", "0084", "2538"}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_audit() -> dict:
    errors: list[str] = []

    # 1. Verify CHECKSUMS.sha256 (11/11)
    checksum_path = PKG_DIR / "CHECKSUMS.sha256"
    if not checksum_path.exists():
        errors.append("Missing CHECKSUMS.sha256")
        sha_verified = 0
    else:
        lines = [l.strip() for l in checksum_path.read_text(encoding="utf-8").splitlines() if l.strip()]
        if len(lines) != len(EXPECTED_SCHEMA):
            errors.append(f"CHECKSUMS.sha256 has {len(lines)} lines, expected {len(EXPECTED_SCHEMA)}")
        sha_verified = 0
        for line in lines:
            exp_hash, fn = line.split(None, 1)
            fp = PKG_DIR / fn
            if not fp.exists():
                errors.append(f"Checksummed file missing: {fn}")
                continue
            if sha256_file(fp) != exp_hash:
                errors.append(f"SHA-256 mismatch on {fn}")
            else:
                sha_verified += 1

    total_rows = 0
    total_cols = 0
    total_bytes = 0
    pii_hits = 0
    bad_token_hits = 0

    # 2–5. Per-file UTF-8, zero-BOM, rectangularity, schema shape, PII & placeholder scan
    for fn, (exp_rows, exp_cols) in EXPECTED_SCHEMA.items():
        fp = PKG_DIR / fn
        if not fp.exists():
            errors.append(f"Missing CSV file: {fn}")
            continue
        raw = fp.read_bytes()
        total_bytes += len(raw)
        if raw.startswith(b"\xef\xbb\xbf"):
            errors.append(f"UTF-8 BOM detected in {fn}")
        text = raw.decode("utf-8")
        if EMAIL_RE.search(text) or SSN_RE.search(text) or PHONE_RE.search(text):
            pii_hits += 1
            errors.append(f"Potential PII token matched in {fn}")
        rows = list(csv.reader(text.splitlines()))
        hdr = rows[0]
        data = rows[1:]
        if len(hdr) != exp_cols or len(data) != exp_rows:
            errors.append(f"Shape drift on {fn}: got {len(data)}x{len(hdr)}, expected {exp_rows}x{exp_cols}")
        for idx, r in enumerate(data, start=2):
            if len(r) != len(hdr):
                errors.append(f"Ragged row {idx} in {fn}")
                break
            for val in r:
                if val.strip().upper() in BAD_TOKENS:
                    bad_token_hits += 1
                    errors.append(f"Placeholder token {val!r} at {fn}:{idx}")
                    break
        total_rows += len(data)
        total_cols += len(hdr)

    # 6–8. Deep empirical checks on primary microdata & companion tables
    rd_path = PKG_DIR / "wa_li_rd_incumbent_renewals_2022_2025.csv"
    n_rd = 0
    n_non_renewed = 0
    n_switched_all = 0
    n_has_pre = 0
    pre_naic_mismatch = 0
    by_year = collections.Counter()

    # Pure 2024 CC_GEN/CC_SPEC around July 1 (±60 days) organic switching (excl. 4 run-off books)
    rd24_pre_sw = [0, 0]   # [switched, total]
    rd24_post_sw = [0, 0]
    rd24_pre_exit = [0, 0]
    rd24_post_exit = [0, 0]
    rd24_pre_upg = [0, 0]
    rd24_post_upg = [0, 0]

    with rd_path.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            n_rd += 1
            yr = int(row["cohort_year"])
            by_year[yr] += 1
            nr = int(row["non_renewed"])
            sw = int(row["switched_naic_at_renewal"])
            upg = int(row["upgraded_in_year"])
            hp = int(row["has_pre_bond"])
            post = int(row["post_jul1"])
            days = int(row["days_from_jul1"])
            if nr not in (0, 1) or sw not in (0, 1) or post not in (0, 1):
                errors.append("Binary indicator out of {0,1} domain in RD microdata")
                break
            if (hp == 1) != bool(row["pre_naic_code"]):
                pre_naic_mismatch += 1
            n_non_renewed += nr
            n_switched_all += sw
            n_has_pre += hp

            if yr == 2024 and row["license_type"] == "CC" and -60 <= days <= 60:
                if post == 0:
                    rd24_pre_exit[0] += nr
                    rd24_pre_exit[1] += 1
                    rd24_pre_upg[0] += upg
                    rd24_pre_upg[1] += 1
                else:
                    rd24_post_exit[0] += nr
                    rd24_post_exit[1] += 1
                    rd24_post_upg[0] += upg
                    rd24_post_upg[1] += 1
                if hp == 1 and row["pre_naic_code"] not in RUNOFF_NAICS:
                    if post == 0:
                        rd24_pre_sw[0] += sw
                        rd24_pre_sw[1] += 1
                    else:
                        rd24_post_sw[0] += sw
                        rd24_post_sw[1] += 1

    if pre_naic_mismatch > 0:
        errors.append(f"has_pre_bond vs pre_naic_code mismatch on {pre_naic_mismatch} rows")

    # Rider vs Rewrite check
    rider_stayed = 0
    rider_same_id = 0
    with (PKG_DIR / "wa_li_bond_rider_vs_rewrite_2024_2026.csv").open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if row["window"] == "ALL_24Q2_26Q2" and row["tier"] == "ALL_CC":
                rider_stayed += int(row["n_stayed_same_naic"])
                rider_same_id += int(row["n_stayed_exact_same_bond_id"])

    # Oregon CCB total active licenses check
    or_total_firms = 0
    with (PKG_DIR / "or_ccb_active_licenses_carriers_2023_2026.csv").open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            or_total_firms += int(row["n_active_licenses"])

    # Switching matrix total incumbent transitions
    sw_matrix_firms = 0
    sw_matrix_carriers = set()
    with (PKG_DIR / "wa_li_incumbent_carrier_switching.csv").open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            sw_matrix_firms += int(row["n_incumbents"])
            sw_matrix_carriers.add(row["old_carrier"])

    # New entrants total
    ne_total = 0
    with (PKG_DIR / "wa_li_new_entrants_carriers_2019_2026.csv").open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            ne_total += int(row["n_new_entrants"])

    pre_sw_pct = 100.0 * rd24_pre_sw[0] / max(1, rd24_pre_sw[1])
    post_sw_pct = 100.0 * rd24_post_sw[0] / max(1, rd24_post_sw[1])
    pre_exit_pct = 100.0 * rd24_pre_exit[0] / max(1, rd24_pre_exit[1])
    post_exit_pct = 100.0 * rd24_post_exit[0] / max(1, rd24_post_exit[1])
    pre_upg_pct = 100.0 * rd24_pre_upg[0] / max(1, rd24_pre_upg[1])
    post_upg_pct = 100.0 * rd24_post_upg[0] / max(1, rd24_post_upg[1])
    rider_same_pct = 100.0 * rider_same_id / max(1, rider_stayed)

    return {
        "qa": {
            "passed": len(errors) == 0,
            "errors": errors,
            "tables": len(EXPECTED_SCHEMA),
            "total_rows": total_rows,
            "total_columns": total_cols,
            "total_mb": round(total_bytes / (1024 * 1024), 2),
            "sha256_verified": f"{sha_verified}/{len(EXPECTED_SCHEMA)}",
            "pii_hits": pii_hits,
            "placeholder_token_hits": bad_token_hits,
        },
        "empirical": {
            "rd_micro_rows": n_rd,
            "rd_by_cohort_year": dict(sorted(by_year.items())),
            "non_renewed_rate_pct": round(100.0 * n_non_renewed / n_rd, 2),
            "switched_all_rate_pct": round(100.0 * n_switched_all / n_rd, 2),
            "has_pre_bond_rows": n_has_pre,
            "rd2024_pm60d_upgrade_pre_pct": round(pre_upg_pct, 2),
            "rd2024_pm60d_upgrade_post_pct": round(post_upg_pct, 2),
            "rd2024_pm60d_upgrade_jump_pp": round(post_upg_pct - pre_upg_pct, 2),
            "rd2024_pm60d_exit_pre_pct": round(pre_exit_pct, 2),
            "rd2024_pm60d_exit_post_pct": round(post_exit_pct, 2),
            "rd2024_pm60d_exit_diff_pp": round(post_exit_pct - pre_exit_pct, 2),
            "rd2024_pm60d_organic_switch_pre_pct": round(pre_sw_pct, 2),
            "rd2024_pm60d_organic_switch_post_pct": round(post_sw_pct, 2),
            "rd2024_pm60d_organic_switch_jump_pp": round(post_sw_pct - pre_sw_pct, 2),
            "rider_stayed_upgrades": rider_stayed,
            "rider_exact_same_bond_id_pct": round(rider_same_pct, 2),
            "oregon_ccb_active_licenses": or_total_firms,
            "switching_matrix_firm_transitions": sw_matrix_firms,
            "switching_matrix_unique_origin_carriers": len(sw_matrix_carriers),
            "new_entrants_carrier_observations": ne_total,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="CompBond Vertical #4 QA & Empirical Auditor")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON output")
    args = parser.parse_args()
    res = run_audit()
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        qa = res["qa"]
        emp = res["empirical"]
        print("=== CompBond Vertical #4 Academic QA & Empirical Audit ===")
        print(f"QA Status      : {'PASS' if qa['passed'] else 'FAIL'} ({qa['sha256_verified']} SHA-256)")
        print(f"Package Shape  : {qa['tables']} CSVs | {qa['total_rows']:,} rows | {qa['total_columns']} cols | {qa['total_mb']} MB")
        print(f"Hygiene        : PII hits={qa['pii_hits']}, placeholder tokens={qa['placeholder_token_hits']}")
        print(f"RD Microdata   : N={emp['rd_micro_rows']:,} (Non-renewed={emp['non_renewed_rate_pct']}%, Switched={emp['switched_all_rate_pct']}%)")
        print(
            f"2024 ±60d RDD  : First-stage upgrade {emp['rd2024_pm60d_upgrade_pre_pct']}% -> {emp['rd2024_pm60d_upgrade_post_pct']}% "
            f"(+{emp['rd2024_pm60d_upgrade_jump_pp']} pp) | Exit {emp['rd2024_pm60d_exit_pre_pct']}% -> {emp['rd2024_pm60d_exit_post_pct']}% "
            f"({emp['rd2024_pm60d_exit_diff_pp']:+.2f} pp) | Organic Switching {emp['rd2024_pm60d_organic_switch_pre_pct']}% -> "
            f"{emp['rd2024_pm60d_organic_switch_post_pct']}% (+{emp['rd2024_pm60d_organic_switch_jump_pp']} pp)"
        )
        print(
            f"Rider Audit    : {emp['rider_stayed_upgrades']:,} staying upgrades ({emp['rider_exact_same_bond_id_pct']}% exact same bond ID)"
        )
        print(
            f"Cross-State OR : {emp['oregon_ccb_active_licenses']:,} active Oregon CCB contractor licenses"
        )
        if not qa["passed"]:
            print("ERRORS:", qa["errors"], file=sys.stderr)
    return 0 if res["qa"]["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
