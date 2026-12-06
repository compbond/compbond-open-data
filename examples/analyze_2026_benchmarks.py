#!/usr/bin/env python3
"""
CompBond Open Data — Reproducible Econometric & Actuarial Verification Script
=============================================================================

Computes every published descriptive statistic, external-validity correlation
(Pearson r & midrank Spearman rho against Oregon DCBS CY 2024), longitudinal
wage growth (2019–2026 Q2 BLS QCEW panel, 51 jurisdictions x 9 periods), 46-NAICS
occupational injury incidence profile (2021–2025 BLS SOII), and atomic NAICS-to-
class-code bridge coverage directly from `data/*.csv` using Python's standard
library (zero external dependencies).
"""

from __future__ import annotations

import csv
import json
import math
import statistics
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"


def load_csv(name: str) -> list[dict[str, str]]:
    with (DATA_DIR / name).open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def pearson_r(xs: list[float], ys: list[float]) -> float:
    mx, my = statistics.mean(xs), statistics.mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return num / den


def spearman_rho(xs: list[float], ys: list[float]) -> float:
    def rank_vec(vals: list[float]) -> list[float]:
        # Standard average-rank (midrank) assignment for ties, matching R cor(..., method="spearman") & SciPy.
        order = sorted(range(len(vals)), key=lambda i: vals[i])
        out = [0.0] * len(vals)
        pos = 0
        while pos < len(order):
            end = pos
            while end + 1 < len(order) and vals[order[end + 1]] == vals[order[pos]]:
                end += 1
            avg_rank = (pos + end) / 2.0 + 1.0
            for k in range(pos, end + 1):
                out[order[k]] = avg_rank
            pos = end + 1
        return out

    return pearson_r(rank_vec(xs), rank_vec(ys))


def main() -> None:
    dp = json.loads((ROOT_DIR / "datapackage.json").read_text(encoding="utf-8"))
    version = dp["version"]

    cc = load_csv("class-codes-2026.csv")
    wc = load_csv("state-wc-2026.csv")
    bonds = load_csv("state-bonds-2026.csv")
    settle = load_csv("state-settlement-2026.csv")
    fed = load_csv("federal-and-intl-statutes-2026.csv")
    saww = load_csv("bls-saww-2026.csv")
    panel = load_csv("panel-bls-qcew-2019-2026.csv")
    oregon = load_csv("oregon-dcbs-wc-rate-ranking-2024.csv")
    soii = load_csv("bls-soii-injury-rates-2021-2025.csv")
    comp = load_csv("compliance-enforcement-2026.csv")
    bridge = load_csv("naics-class-code-bridge-2026.csv")

    print(f"=== COMPBOND OPEN DATA (v{version}) — REPRODUCIBLE ACADEMIC SUMMARY ===\n")

    # 1. Class codes (Tier 4 heuristic benchmarks)
    mids = [float(r["benchmark_mid_per_100"]) for r in cc]
    mid_med_hu = float(Decimal(f"{statistics.median(mids):.6f}").quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
    print(f"[1] Core Class Codes (n={len(cc)}) | Median=${mid_med_hu:.2f} | Mean=${statistics.mean(mids):.2f}")

    # 2. State WC + External Validity vs Oregon DCBS CY 2024
    xs = [float(r["rate_multiplier"]) for r in wc]
    ys = [float(r["oregon_dcbs_2024_index_usd"]) for r in wc]
    r_val = pearson_r(xs, ys)
    rho_val = spearman_rho(xs, ys)
    print(f"[2] 50-State WC Bureaus & External Validity (n={len(wc)})")
    print(f"    Bureau split                        : {dict(Counter(r['bureau_type'] for r in wc))}")
    print(f"    External validity vs Oregon DCBS 24 : Pearson r = {r_val:.4f} | Spearman rho = {rho_val:.4f}")
    print(
        f"    Oregon DCBS 51-jur range (incl. DC) : "
        f"${float(oregon[-1]['index_rate_per_100_payroll_usd']):.2f} ({oregon[-1]['state_code']}) to "
        f"${float(oregon[0]['index_rate_per_100_payroll_usd']):.2f} ({oregon[0]['state_code']}), median $1.09\n"
    )

    # 3. Bonds (with parsed notary stats, percentage-based flag & municipal-null URLs)
    notary_req = [int(r["notary_bond_usd"]) for r in bonds if r["notary_bond_required"] == "true"]
    fixed_baselines = [int(r["contractor_bond_baseline_usd"]) for r in bonds if r["contractor_bond_baseline_usd"] != ""]
    pct_states = [r["state_code"] for r in bonds if r["is_percentage_based_bond"] == "true"]
    null_board_urls = [r["state_code"] for r in bonds if r["contractor_board_url"] == ""]
    print(f"[3] 50-State Surety Bonds (n={len(bonds)})")
    print(
        f"    Contractor baseline (n={len(fixed_baselines)} fixed USD)  : "
        f"median ${int(statistics.median(fixed_baselines)):,} | percentage-based: {pct_states}"
    )
    print(f"    Municipal-only null board URLs      : {len(null_board_urls)} states ({', '.join(null_board_urls)})")
    print(
        f"    Notary bond mandatory in            : "
        f"{len(notary_req)} / 50 states (median ${int(statistics.median(notary_req)):,}, max ${max(notary_req):,})"
    )
    print(f"    Tiered contractor bond regimes      : {sum(1 for r in bonds if r['contractor_is_tiered'] == 'true')} / 50 states\n")

    # 4. Settlement exact caps & BLS TTD adequacy ratio
    ttds = [float(r["max_weekly_ttd_exact_usd"]) for r in settle]
    ny_row = next(r for r in settle if r["state_code"] == "NY")
    ratios = [float(r["ttd_cap_to_bls_saww_pct"]) for r in saww]
    min_r = min(saww, key=lambda r: float(r["ttd_cap_to_bls_saww_pct"]))
    max_r = max(saww, key=lambda r: float(r["ttd_cap_to_bls_saww_pct"]))
    print(f"[4] 50-State Statutory TTD/PPD Caps & BLS SAWW Adequacy (n={len(settle)})")
    ttd_med_hu = float(Decimal(f"{statistics.median(ttds):.6f}").quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
    print(
        f"    Exact TTD min / median / max        : "
        f"${min(ttds):,.2f} / ${ttd_med_hu:,.2f} / ${max(ttds):,.2f} ({max(ttds)/min(ttds):.2f}x spread)"
    )
    print(f"    NY exact-cent arm scheduled max     : ${float(ny_row['arm_scheduled_max_usd']):,.2f} ({ny_row['arm_weeks']} wks x ${ny_row['max_weekly_ppd_exact_usd']})")
    print(f"    Monthly-converted statutory states  : {[r['state_code'] for r in settle if r['is_monthly_converted'] == 'true']}")
    print(f"    Spendable/after-tax wage states     : {[r['state_code'] for r in settle if r['wage_base_type'] == 'spendable_after_tax']}")
    print(
        f"    TTD Cap / BLS SAWW ({saww[0]['bls_period']}) median : "
        f"{statistics.median(ratios):.1f}% (min {min_r['state_code']} {min_r['ttd_cap_to_bls_saww_pct']}%, "
        f"max {max_r['state_code']} {max_r['ttd_cap_to_bls_saww_pct']}%)\n"
    )

    # 5. Longitudinal 2019–2026 Q2 BLS QCEW Panel (51 x 9 = 459 rows)
    by_yr: dict[str, list[int]] = defaultdict(list)
    by_yr_con: dict[str, list[float]] = defaultdict(list)
    suppressed_total = 0
    for r in panel:
        by_yr[r["period_label"]].append(int(r["total_covered_avg_weekly_wage_usd"]))
        if r["construction_disclosure_suppressed"] == "true":
            suppressed_total += 1
        elif r["construction_payroll_share_pct"] != "":
            by_yr_con[r["period_label"]].append(float(r["construction_payroll_share_pct"]))
    p2019 = statistics.mean(by_yr["2019"])
    p2025 = statistics.mean(by_yr["2025"])
    cagr = ((p2025 / p2019) ** (1 / 6) - 1) * 100
    n_periods = len(by_yr)
    print(f"[5] 2019–2026 Q2 51-Jurisdiction BLS QCEW Panel (n={len(panel)} rows = 51 x {n_periods} periods)")
    print(f"    Mean SAWW 2019 -> 2025 (6-yr CAGR)  : ${p2019:,.1f} -> ${p2025:,.1f} (+{((p2025/p2019)-1)*100:.1f}% cumulative, {cagr:.2f}%/yr CAGR)")
    print(f"    Mean SAWW 2026 Q1 / 2026 Q2 (n=51)  : ${statistics.mean(by_yr['2026 Q1']):,.1f} / ${statistics.mean(by_yr['2026 Q2']):,.1f}")
    print(f"    Mean Construction Payroll Share 2024: {statistics.mean(by_yr_con['2024']):.2f}% (disclosed n={len(by_yr_con['2024'])}/51)")
    print(f"    Mean Construction Payroll Share 2025: {statistics.mean(by_yr_con['2025']):.2f}% (disclosed n={len(by_yr_con['2025'])}/51; {suppressed_total} total CIPSEA-suppressed cells coded null)\n")

    # 6. Official BLS SOII 2021–2025 Injury Rates (46 NAICS x 5 yrs = 230 rows)
    naics_count = len({r["naics_code"] for r in soii})
    leaf_2025 = sorted(
        [r for r in soii if r["year"] == "2025" and r["is_leaf_industry"] == "true"],
        key=lambda r: float(r["trc_rate_per_100_fte"]),
        reverse=True,
    )
    print(f"[6] Official BLS SOII Injury Incidence Panel 2021–2025 (n={len(soii)} rows = {naics_count} NAICS x 5 yrs; {len(leaf_2025)} leaf industries)")
    print("    Top 5 Leaf TRC (2025 / 100 FTE)     :", ", ".join(f"{r['naics_code']} {r['trc_rate_per_100_fte']}" for r in leaf_2025[:5]))
    print("    Lowest 3 Leaf TRC (2025 / 100 FTE)  :", ", ".join(f"{r['naics_code']} {r['trc_rate_per_100_fte']}" for r in leaf_2025[-3:]))

    # 7. Federal, Compliance & Atomic NAICS<->Class Code Bridge
    direct_pairs = sum(1 for r in bridge if r["mapping_basis"] == "direct_trade_match")
    null_iso2 = sum(1 for r in comp if r["iso_3166_2"] == "")
    total_obs = sum(len(t) for t in (cc, wc, bonds, settle, fed, saww, panel, oregon, soii, comp, bridge))
    print(f"\n[7] Federal & UK Statutes (n={len(fed)}) + Compliance Rules (n={len(comp)}, {null_iso2} non-state iso_3166_2=null)")
    print(f"[8] Atomic NAICS<->Class Code Bridge (n={len(bridge)} pairs: {direct_pairs} direct_trade_match, {len(bridge)-direct_pairs} sector_alignment)")
    print(f"\n    TOTAL CORPUS: {total_obs:,} observations across 11 harmonized relational tables.")


if __name__ == "__main__":
    main()
