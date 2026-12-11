#!/usr/bin/env python3
"""
CompBond Academic Vertical #5 — Zero-Dependency 8-Point Academic QA & Empirical Auditor
=======================================================================================
Validates cryptographic integrity, RFC-4180 hygiene, zero-PII compliance, schema shape,
and computes core macro/institutional empirical benchmarks directly from the 15 CSVs in:
  kaggle-verticals/us-construction-labor-border-county-panel/

Usage:
  python3 analyze_construction_macro_panel.py
  python3 analyze_construction_macro_panel.py --json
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
    "bfs_state_quarterly_2019_2026.csv": (3162, 11),
    "bls_bed_construction_flows_2019_2026.csv": (14674, 10),
    "census_border_county_pairs.csv": (103, 9),
    "census_bps_state_annual_2019_2025.csv": (469, 9),
    "census_cbp_longitudinal_2010_2023.csv": (14261, 13),
    "census_cbp_size_and_payroll_2019_2023.csv": (12725, 12),
    "census_nes_nonemployers_2019_2024.csv": (18198, 9),
    "census_state_population_2020_2025.csv": (51, 11),
    "fhfa_state_hpi_quarterly_2000_2026.csv": (5457, 5),
    "gov_consumer_enforcement_claims_panel.csv": (35, 9),
    "qcew_border_counties_2019_2026.csv": (15058, 12),
    "qcew_size_class_q1_2019_2026.csv": (10503, 10),
    "qcew_state_4digit_2361_2362_2019_2026.csv": (7650, 12),
    "qcew_surety_did_panel_2019_2026.csv": (10710, 17),
    "surety_institutional_controls_50states.csv": (50, 37),
}

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
SSN_RE = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
PHONE_RE = re.compile(r"\b\(?\d{3}\)?[-.\s]\d{3}[-.\s]\d{4}\b")
BAD_TOKENS = {"NA", "N/A", "NAN", "NULL", "NONE", "INF", "-INF"}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_audit() -> dict:
    errors: list[str] = []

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

    total_rows = total_cols = total_bytes = pii_hits = bad_token_hits = 0

    for fn, (exp_rows, exp_cols) in EXPECTED_SCHEMA.items():
        fp = PKG_DIR / fn
        if not fp.exists():
            errors.append(f"Missing CSV: {fn}")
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
        hdr, data = rows[0], rows[1:]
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

    # Empirical 1: 2023 CBP Construction (NAICS 23) Partnership/LLC Share & California Lock-In Rank (Paper B)
    cbp_tot: dict[str, int] = {}
    cbp_p: dict[str, int] = {}
    with (PKG_DIR / "census_cbp_longitudinal_2010_2023.csv").open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["year"] == "2023" and r["naics"] == "23" and r["state_code"] != "DC":
                if r["lfo"] == "-":
                    cbp_tot[r["state_code"]] = int(r["estabs_total"])
                elif r["lfo"] == "P":
                    cbp_p[r["state_code"]] = int(r["estabs_total"])
    llc_shares = {st: 100.0 * cbp_p.get(st, 0) / cbp_tot[st] for st in cbp_tot if cbp_tot[st] > 0}
    ranked_llc = sorted(llc_shares.items(), key=lambda kv: kv[1])
    ca_llc_pct = llc_shares["CA"]
    ca_llc_rank = [st for st, _ in ranked_llc].index("CA") + 1
    us_llc_mean = sum(llc_shares.values()) / len(llc_shares)
    us_llc_weighted = 100.0 * sum(cbp_p.get(st, 0) for st in cbp_tot) / sum(cbp_tot.values())

    # Empirical 2: 2019 -> 2024 Construction 1099 Nonemployer Surge (NAICS 23, lfo='-')
    nes_by_yr = collections.defaultdict(int)
    nes_rcpt_by_yr = collections.defaultdict(int)
    with (PKG_DIR / "census_nes_nonemployers_2019_2024.csv").open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["naics"] == "23" and r["lfo"] == "-" and r["nonemp_estabs"]:
                yr = int(r["year"])
                nes_by_yr[yr] += int(r["nonemp_estabs"])
                nes_rcpt_by_yr[yr] += int(r["nonemp_receipts_1000usd"])
    nes_growth_pct = 100.0 * (nes_by_yr[2024] - nes_by_yr[2019]) / max(1, nes_by_yr[2019])

    # Empirical 3: FHFA 2000Q1 -> latest quarter mean HPI growth across 51 jurisdictions
    hpi_2000 = {}
    hpi_latest = {}
    latest_q = ""
    with (PKG_DIR / "fhfa_state_hpi_quarterly_2000_2026.csv").open("r", encoding="utf-8", newline="") as f:
        rows_h = list(csv.DictReader(f))
    latest_q = max(r["year_qtr"] for r in rows_h)
    for r in rows_h:
        if r["year_qtr"] == "2000Q1":
            hpi_2000[r["state_code"]] = float(r["hpi_all_trans"])
        elif r["year_qtr"] == latest_q:
            hpi_latest[r["state_code"]] = float(r["hpi_all_trans"])
    hpi_ratios = {st: (hpi_latest[st] / hpi_2000[st] - 1.0) * 100.0 for st in hpi_latest if st in hpi_2000}
    mean_hpi_growth = sum(hpi_ratios.values()) / len(hpi_ratios)

    # Empirical 4: 50-State Statutory Regime Split (Paper B)
    regimes = collections.Counter()
    n_rec_funds = 0
    n_cgl = 0
    with (PKG_DIR / "surety_institutional_controls_50states.csv").open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            regimes[r["shavell_regime_4cat"]] += 1
            if r["has_contractor_recovery_fund"].lower() == "true":
                n_rec_funds += 1
            if r["statewide_cgl_mandate"].lower() == "true":
                n_cgl += 1

    # Empirical 5: Border county pairs count
    border_segments = collections.Counter()
    with (PKG_DIR / "census_border_county_pairs.csv").open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            border_segments[r["border_segment"]] += 1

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
            "ca_2023_construction_llc_share_pct": round(ca_llc_pct, 2),
            "ca_2023_construction_llc_rank_of_50": ca_llc_rank,
            "us_2023_construction_llc_unweighted_mean_pct": round(us_llc_mean, 2),
            "us_2023_construction_llc_weighted_pct": round(us_llc_weighted, 2),
            "nes_2019_construction_1099_firms": nes_by_yr[2019],
            "nes_2024_construction_1099_firms": nes_by_yr[2024],
            "nes_2019_2024_growth_pct": round(nes_growth_pct, 2),
            "nes_2024_construction_receipts_usd_bn": round(nes_rcpt_by_yr[2024] / 1e6, 1),
            "fhfa_latest_quarter": latest_q,
            "fhfa_2000q1_to_latest_mean_growth_pct": round(mean_hpi_growth, 1),
            "border_county_pairs_total": sum(border_segments.values()),
            "border_segments_count": len(border_segments),
            "shavell_50state_regimes": dict(regimes),
            "states_with_recovery_fund": n_rec_funds,
            "states_with_statewide_cgl": n_cgl,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="CompBond Vertical #5 QA & Empirical Auditor")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON output")
    args = parser.parse_args()
    res = run_audit()
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        qa = res["qa"]
        emp = res["empirical"]
        print("=== CompBond Vertical #5 Academic QA & Empirical Audit ===")
        print(f"QA Status      : {'PASS' if qa['passed'] else 'FAIL'} ({qa['sha256_verified']} SHA-256)")
        print(f"Package Shape  : {qa['tables']} CSVs | {qa['total_rows']:,} rows | {qa['total_columns']} cols | {qa['total_mb']} MB")
        print(f"Hygiene        : PII hits={qa['pii_hits']}, placeholder tokens={qa['placeholder_token_hits']}")
        print(
            f"CA $100k LLC   : CA 2023 NAICS 23 Partnership/LLC share={emp['ca_2023_construction_llc_share_pct']}% "
            f"(#{emp['ca_2023_construction_llc_rank_of_50']}/50 lowest vs {emp['us_2023_construction_llc_weighted_pct']}% US weighted)"
        )
        print(
            f"1099 Nonemp    : Construction 1099 firms {emp['nes_2019_construction_1099_firms']:,} (2019) -> "
            f"{emp['nes_2024_construction_1099_firms']:,} (2024, +{emp['nes_2019_2024_growth_pct']}%, "
            f"${emp['nes_2024_construction_receipts_usd_bn']}B receipts)"
        )
        print(
            f"FHFA Housing   : 2000Q1 -> {emp['fhfa_latest_quarter']} mean HPI growth +{emp['fhfa_2000q1_to_latest_mean_growth_pct']}%"
        )
        print(
            f"50-State Regimes: {emp['shavell_50state_regimes']} | Recovery Funds={emp['states_with_recovery_fund']} | "
            f"Border Pairs={emp['border_county_pairs_total']} ({emp['border_segments_count']} segments)"
        )
        if not qa["passed"]:
            print("ERRORS:", qa["errors"], file=sys.stderr)
    return 0 if res["qa"]["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
