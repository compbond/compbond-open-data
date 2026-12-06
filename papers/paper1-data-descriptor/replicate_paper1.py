#!/usr/bin/env python3
"""
CompBond Paper 1 — End-to-End Zero-Dependency Replication Script
================================================================
Reproduces every cryptographic check, schema count, empirical benchmark,
statistical test (OLS + MacKinnon-White HC3 SEs, Spearman rho, Mann-Whitney U,
Kruskal-Wallis H, 43-industry Panel Fixed Effects with cluster-robust SEs),
Booktabs Markdown/LaTeX tables, and publication-grade CAVS 2.0 vector figures
cited in:

  Yang, S. (2026). A Harmonized Relational Cross-State Dataset of U.S.
  Workers' Compensation Statutory Schedules, Commercial Surety Mandates,
  BLS QCEW Wages, and OSHA Injury Incidence (2019–2026).
  Zenodo Concept DOI: 10.5281/zenodo.24745495
  Release v2026.12.6 DOI: 10.5281/zenodo.24890049

Requirements: Python 3.9+ standard library only (zero third-party packages).
Optional: Google Chrome / Chromium on PATH or macOS default location to
rasterize 300-DPI PNG and vector PDF plates alongside lossless SVGs.

Usage:
  python3 papers/paper1-data-descriptor/replicate_paper1.py
  python3 papers/paper1-data-descriptor/replicate_paper1.py --skip-figures
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import statistics
import sys
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

PAPER_DIR = Path(__file__).resolve().parent
REPO_ROOT = PAPER_DIR.parents[1]
DATA_DIR = REPO_ROOT / "data"
OUTPUT_DIR = PAPER_DIR / "outputs"
FIGURES_DIR = PAPER_DIR / "figures"

# ---------------------------------------------------------------------------
# Pure-Python Statistical Primitives (Zero External Dependencies)
# ---------------------------------------------------------------------------

def mean(vals: Sequence[float]) -> float:
    return sum(vals) / len(vals)


def median(vals: Sequence[float]) -> float:
    return statistics.median(vals)


def stdev(vals: Sequence[float]) -> float:
    return statistics.stdev(vals)


def midranks(vals: Sequence[float]) -> List[float]:
    n = len(vals)
    order = sorted(range(n), key=lambda i: vals[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        avg_rank = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg_rank
        i = j + 1
    return ranks


def pearson_r(x: Sequence[float], y: Sequence[float]) -> float:
    mx, my = mean(x), mean(y)
    num = sum((a - mx) * (b - my) for a, b in zip(x, y))
    dx = math.sqrt(sum((a - mx) ** 2 for a in x))
    dy = math.sqrt(sum((b - my) ** 2 for b in y))
    return num / (dx * dy)


def spearman_rho(x: Sequence[float], y: Sequence[float]) -> float:
    return pearson_r(midranks(x), midranks(y))


def student_t_cdf_two_sided_p(t_abs: float, df: int) -> float:
    """Two-sided p-value for Student's t using adaptive Simpson integration of t PDF."""
    if t_abs == 0.0:
        return 1.0
    # Regularized incomplete beta I_x(df/2, 1/2) where x = df / (df + t^2)
    x = df / (df + t_abs * t_abs)
    a = 0.5 * df
    b = 0.5
    # Continued fraction (Lentz's method) for regularized incomplete beta
    log_beta = math.lgamma(a) + math.lgamma(b) - math.lgamma(a + b)
    front = math.exp(a * math.log(x) + b * math.log(1.0 - x) - log_beta)

    def betacf(aa: float, bb: float, xx: float) -> float:
        max_iter = 200
        eps = 3.0e-12
        fpmin = 1.0e-30
        qab = aa + bb
        qap = aa + 1.0
        qam = aa - 1.0
        c = 1.0
        d = 1.0 - qab * xx / qap
        if abs(d) < fpmin:
            d = fpmin
        d = 1.0 / d
        h = d
        for m in range(1, max_iter + 1):
            m2 = 2 * m
            num = m * (bb - m) * xx / ((qam + m2) * (aa + m2))
            d = 1.0 + num * d
            if abs(d) < fpmin:
                d = fpmin
            c = 1.0 + num / c
            if abs(c) < fpmin:
                c = fpmin
            d = 1.0 / d
            h *= d * c
            num = -(aa + m) * (qab + m) * xx / ((aa + m2) * (qap + m2))
            d = 1.0 + num * d
            if abs(d) < fpmin:
                d = fpmin
            c = 1.0 + num / c
            if abs(c) < fpmin:
                c = fpmin
            d = 1.0 / d
            delta = d * c
            h *= delta
            if abs(delta - 1.0) < eps:
                break
        return h

    if x < (a + 1.0) / (a + b + 2.0):
        return front * betacf(a, b, x) / a
    return 1.0 - front * betacf(b, a, 1.0 - x) / b


def student_t_crit_95(df: int) -> float:
    """Two-sided 95% critical t-value via bisection on exact Student-t p-value."""
    lo, hi = 1.9, 13.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if student_t_cdf_two_sided_p(mid, df) > 0.05:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def ols_simple_hc3(x: Sequence[float], y: Sequence[float]) -> Dict[str, float]:
    """
    Simple OLS y = a + b*x with both homoskedastic and MacKinnon-White (1985) HC3
    heteroskedasticity-consistent standard errors.
    """
    n = len(x)
    mx, my = mean(x), mean(y)
    sxx = sum((xi - mx) ** 2 for xi in x)
    sxy = sum((xi - mx) * (yi - my) for xi, yi in zip(x, y))
    syy = sum((yi - my) ** 2 for yi in y)
    b = sxy / sxx
    a = my - b * mx
    yhat = [a + b * xi for xi in x]
    resid = [yi - yhi for yi, yhi in zip(y, yhat)]
    rss = sum(e * e for e in resid)
    r2 = 1.0 - rss / syy
    r = sxy / math.sqrt(sxx * syy)
    df = n - 2
    s2 = rss / df
    se_ols_b = math.sqrt(s2 / sxx)

    # Leverage h_i = 1/n + (x_i - mx)^2 / sxx
    # HC3 covariance matrix (X'X)^-1 (sum_i x_i x_i' * e_i^2 / (1 - h_i)^2) (X'X)^-1
    # For centered slope: Var_HC3(b) = sum_i ((x_i - mx)^2 * e_i^2 / (1 - h_i)^2) / sxx^2
    hc3_num = 0.0
    for xi, ei in zip(x, resid):
        hi = 1.0 / n + ((xi - mx) ** 2) / sxx
        hc3_num += ((xi - mx) ** 2) * (ei ** 2) / ((1.0 - hi) ** 2)
    se_hc3_b = math.sqrt(hc3_num / (sxx ** 2))
    t_hc3_b = b / se_hc3_b
    p_hc3_b = student_t_cdf_two_sided_p(abs(t_hc3_b), df)
    t_ols_b = b / se_ols_b
    p_ols_b = student_t_cdf_two_sided_p(abs(t_ols_b), df)
    t_crit = student_t_crit_95(df)

    return {
        "n": n,
        "df": df,
        "intercept": a,
        "slope": b,
        "r": r,
        "r2": r2,
        "s2": s2,
        "rmse": math.sqrt(s2),
        "se_ols_slope": se_ols_b,
        "t_ols_slope": t_ols_b,
        "p_ols_slope": p_ols_b,
        "se_hc3_slope": se_hc3_b,
        "t_hc3_slope": t_hc3_b,
        "p_hc3_slope": p_hc3_b,
        "t_crit_95": t_crit,
        "ci95_hc3_low": b - t_crit * se_hc3_b,
        "ci95_hc3_high": b + t_crit * se_hc3_b,
        "mean_x": mx,
        "sxx": sxx,
    }


def mann_whitney_u(g1: Sequence[float], g2: Sequence[float]) -> Dict[str, float]:
    """Two-sided Mann-Whitney U with tie correction (normal approximation)."""
    n1, n2 = len(g1), len(g2)
    combined = list(g1) + list(g2)
    ranks = midranks(combined)
    r1 = sum(ranks[:n1])
    u1 = r1 - n1 * (n1 + 1) / 2.0
    u2 = n1 * n2 - u1
    # Tie correction
    counts: Dict[float, int] = {}
    for v in combined:
        counts[v] = counts.get(v, 0) + 1
    n = n1 + n2
    tie_term = sum(c ** 3 - c for c in counts.values() if c > 1)
    mu = n1 * n2 / 2.0
    var_u = (n1 * n2 / 12.0) * ((n + 1.0) - tie_term / (n * (n - 1.0)))
    sd_u = math.sqrt(var_u)
    z = (u1 - mu) / sd_u
    # Continuity-corrected z as well for transparency
    z_cc = (abs(u1 - mu) - 0.5) / sd_u if abs(u1 - mu) > 0.5 else 0.0
    p_asymp = math.erfc(abs(z) / math.sqrt(2.0))
    p_cc = math.erfc(abs(z_cc) / math.sqrt(2.0))
    return {
        "n1": n1,
        "n2": n2,
        "U1": u1,
        "U2": u2,
        "z": z,
        "p_two_sided": p_asymp,
        "p_continuity_corrected": p_cc,
    }


def kruskal_wallis_h(groups: Sequence[Sequence[float]]) -> Dict[str, float]:
    """Kruskal-Wallis H statistic with tie correction and chi-square p-value (k=3 -> df=2)."""
    combined: List[float] = []
    sizes: List[int] = []
    for g in groups:
        combined.extend(g)
        sizes.append(len(g))
    n = len(combined)
    ranks = midranks(combined)
    idx = 0
    sum_term = 0.0
    for sz in sizes:
        rg = sum(ranks[idx : idx + sz])
        sum_term += (rg * rg) / sz
        idx += sz
    h_raw = (12.0 / (n * (n + 1.0))) * sum_term - 3.0 * (n + 1.0)
    counts: Dict[float, int] = {}
    for v in combined:
        counts[v] = counts.get(v, 0) + 1
    tie_term = sum(c ** 3 - c for c in counts.values() if c > 1)
    denom = 1.0 - tie_term / (n ** 3 - n)
    h = h_raw / denom
    df = len(groups) - 1
    # Exact chi-square survival for df=2 is exp(-h/2)
    if df == 2:
        p_val = math.exp(-0.5 * h)
    else:
        p_val = float("nan")
    return {"H": h, "df": df, "p_value": p_val}


def panel_fe_time_trend(panel_by_entity: Dict[str, List[Tuple[float, float]]]) -> Dict[str, float]:
    """
    Entity fixed-effects linear time trend y_it = alpha_i + beta * t + e_it
    with Liang-Zeger / Arellano entity-clustered standard errors (small-sample G/(G-1) correction).
    """
    g_count = len(panel_by_entity)
    num = 0.0
    den = 0.0
    n_obs = 0
    demeaned: Dict[str, List[Tuple[float, float]]] = {}
    for ent, obs in panel_by_entity.items():
        mt = mean([t for t, _ in obs])
        my = mean([y for _, y in obs])
        dm = [(t - mt, y - my) for t, y in obs]
        demeaned[ent] = dm
        for dt, dy in dm:
            num += dt * dy
            den += dt * dt
            n_obs += 1
    beta = num / den
    # Cluster-robust variance: [G / (G - 1)] * [(N - 1) / (N - G - 1)] * sum_g (sum_t dt_gt * e_gt)^2 / den^2
    meat = 0.0
    for ent, dm in demeaned.items():
        score_g = sum(dt * (dy - beta * dt) for dt, dy in dm)
        meat += score_g * score_g
    dof_adj = (g_count / (g_count - 1.0)) * ((n_obs - 1.0) / (n_obs - g_count - 1.0))
    se_cluster = math.sqrt(dof_adj * meat / (den * den))
    t_stat = beta / se_cluster
    p_val = student_t_cdf_two_sided_p(abs(t_stat), g_count - 1)
    return {
        "n_entities": g_count,
        "n_obs": n_obs,
        "beta_per_year": beta,
        "se_cluster": se_cluster,
        "t_cluster": t_stat,
        "df_cluster": g_count - 1,
        "p_cluster": p_val,
    }


# ---------------------------------------------------------------------------
# Data Loading & Cryptographic / Relational Audit
# ---------------------------------------------------------------------------

def load_csv(path: Path) -> List[Dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_replication() -> Dict[str, Any]:
    dp = json.loads((REPO_ROOT / "datapackage.json").read_text(encoding="utf-8"))
    checksum_lines = [
        l.strip()
        for l in (REPO_ROOT / "CHECKSUMS.sha256").read_text(encoding="utf-8").splitlines()
        if l.strip()
    ]

    # 1. Cryptographic SHA-256 verification (22 files)
    sha_ok = 0
    sha_records: List[Dict[str, str]] = []
    for line in checksum_lines:
        expected, rel_path = line.split()
        target = REPO_ROOT / rel_path
        actual = sha256_file(target)
        assert actual == expected, f"SHA-256 mismatch on {rel_path}"
        sha_ok += 1
        sha_records.append({"file": rel_path, "sha256": actual, "bytes": str(target.stat().st_size)})

    # 2. Inventory & Frictionless PK/FK audit across all 11 core tables
    table_tier_map = {
        "panel-bls-qcew-2019-2026": ("Tier 1", "Official Federal API (BLS QCEW)"),
        "bls-saww-2026": ("Tier 1", "Official Federal API (BLS QCEW 2026 Q2)"),
        "bls-soii-injury-rates-2021-2025": ("Tier 1", "Official Federal API (BLS SOII 46-NAICS)"),
        "state-settlement-2026": ("Tier 2", "Primary Statutory Codification (Exact-Cent)"),
        "state-bonds-2026": ("Tier 2", "Primary Statutory Codification (Surety/DMV)"),
        "federal-and-intl-statutes-2026": ("Tier 2", "Primary Federal & UK Statutes (91 FR 45661)"),
        "compliance-enforcement-2026": ("Tier 2", "Primary Statutory & Regulatory Deadlines"),
        "state-wc-2026": ("Mixed Tier 2/3/4", "Statutes (T2) + Oregon DCBS (T3) + Multiplier (T4)"),
        "oregon-dcbs-wc-rate-ranking-2024": ("Tier 3", "Verbatim Official Agency Report (440-2083)"),
        "class-codes-2026": ("Tier 4", "Heuristic Public Benchmark Ranges"),
        "naics-class-code-bridge-2026": ("Tier 4", "Atomic 1NF Many-to-Many Crosswalk Bridge"),
    }

    inventory: List[Dict[str, Any]] = []
    total_rows = 0
    total_cols = 0
    total_fks = 0
    doc_uri_by_table: Dict[str, int] = {}
    csv_cache: Dict[str, List[Dict[str, str]]] = {}

    for res in dp["resources"]:
        name = res["name"]
        csv_path = REPO_ROOT / res["path"]
        rows = load_csv(csv_path)
        csv_cache[name] = rows
        fields = res["schema"]["fields"]
        pk = res["schema"].get("primaryKey")
        pk_cols = [pk] if isinstance(pk, str) else list(pk)
        pk_tuples = [tuple(r[c] for c in pk_cols) for r in rows]
        assert len(pk_tuples) == len(set(pk_tuples)), f"Primary key violation in {name}"
        fks = res["schema"].get("foreignKeys", [])
        total_fks += len(fks)
        total_rows += len(rows)
        total_cols += len(fields)

        doc_uris = sum(1 for row in rows for v in row.values() if "compbond.com" in str(v))
        if doc_uris:
            doc_uri_by_table[name] = doc_uris

        tier, tier_desc = table_tier_map[name]
        inventory.append(
            {
                "name": name,
                "rows": len(rows),
                "columns": len(fields),
                "primary_key": pk_cols,
                "foreign_keys": len(fks),
                "tier": tier,
                "tier_desc": tier_desc,
                "csv_bytes": csv_path.stat().st_size,
                "doc_uri_cells": doc_uris,
            }
        )

    # Verify all declared FKs
    fk_pairs: List[str] = []
    for res in dp["resources"]:
        src = res["name"]
        src_rows = csv_cache[src]
        for fk in res["schema"].get("foreignKeys", []):
            src_f = [fk["fields"]] if isinstance(fk["fields"], str) else fk["fields"]
            tgt = fk["reference"]["resource"]
            tgt_f = (
                [fk["reference"]["fields"]]
                if isinstance(fk["reference"]["fields"], str)
                else fk["reference"]["fields"]
            )
            tgt_keys = {tuple(r[c] for c in tgt_f) for r in csv_cache[tgt]}
            for r in src_rows:
                key = tuple(r[c] for c in src_f)
                assert key in tgt_keys, f"FK violation {src}.{src_f}={key} -> {tgt}.{tgt_f}"
            fk_pairs.append(f"{src}.{','.join(src_f)} -> {tgt}.{','.join(tgt_f)}")

    # 3. Tier 3 vs Tier 4 Concordance Audit (state-wc-2026 x oregon-dcbs-wc-rate-ranking-2024)
    wc_rows = csv_cache["state-wc-2026"]
    dcbs_rows = csv_cache["oregon-dcbs-wc-rate-ranking-2024"]
    mult_x = [float(r["rate_multiplier"]) for r in wc_rows]
    dcbs_y = [float(r["oregon_dcbs_2024_index_usd"]) for r in wc_rows]
    concordance_ols = ols_simple_hc3(mult_x, dcbs_y)
    concordance_rho = spearman_rho(mult_x, dcbs_y)
    concordance_t_rho = concordance_rho * math.sqrt(48.0 / (1.0 - concordance_rho ** 2))
    concordance_p_rho = student_t_cdf_two_sided_p(abs(concordance_t_rho), 48)

    dcbs_51_rates = [float(r["index_rate_per_100_payroll_usd"]) for r in dcbs_rows]
    dcbs_min_row = min(dcbs_rows, key=lambda r: float(r["index_rate_per_100_payroll_usd"]))
    dcbs_max_row = max(dcbs_rows, key=lambda r: float(r["index_rate_per_100_payroll_usd"]))

    # 4. Exact-Cent TTD/PPD Caps & 2026 Q2 BLS SAWW Adequacy
    settle_rows = csv_cache["state-settlement-2026"]
    saww_rows = csv_cache["bls-saww-2026"]
    wc_by_st = {r["state_code"]: r for r in wc_rows}
    settle_by_st = {r["state_code"]: r for r in settle_rows}
    saww_by_st = {r["state_code"]: r for r in saww_rows}

    ttd_exact = [float(r["max_weekly_ttd_exact_usd"]) for r in settle_rows]
    ppd_exact = [float(r["max_weekly_ppd_exact_usd"]) for r in settle_rows]
    adeq_all = [float(r["ttd_cap_to_bls_saww_pct"]) for r in saww_rows]
    ttd_min_row = min(settle_rows, key=lambda r: float(r["max_weekly_ttd_exact_usd"]))
    ttd_max_row = max(settle_rows, key=lambda r: float(r["max_weekly_ttd_exact_usd"]))
    adeq_min_row = min(saww_rows, key=lambda r: float(r["ttd_cap_to_bls_saww_pct"]))
    adeq_max_row = max(saww_rows, key=lambda r: float(r["ttd_cap_to_bls_saww_pct"]))

    monthly_states = sorted(r["state_code"] for r in settle_rows if r["is_monthly_converted"] == "true")
    spendable_states = sorted(r["state_code"] for r in settle_rows if r["wage_base_type"] == "spendable_after_tax")
    gross_states = sorted(r["state_code"] for r in settle_rows if r["wage_base_type"] == "gross_aww")

    spendable_adeq = [float(saww_by_st[s]["ttd_cap_to_bls_saww_pct"]) for s in spendable_states]
    gross_adeq = [float(saww_by_st[s]["ttd_cap_to_bls_saww_pct"]) for s in gross_states]
    mw_spendable = mann_whitney_u(spendable_adeq, gross_adeq)

    # Spendable sensitivity excluding Iowa
    spendable_no_ia = [float(saww_by_st[s]["ttd_cap_to_bls_saww_pct"]) for s in spendable_states if s != "IA"]

    # Bureau regime breakdown (NCCI / Independent / Monopolistic)
    bureau_order = ["NCCI", "Independent Bureau", "Monopolistic State Fund"]
    bureau_stats: Dict[str, Dict[str, Any]] = {}
    bureau_adeq_groups: List[List[float]] = []
    bureau_dcbs_groups: List[List[float]] = []
    for b in bureau_order:
        sts = sorted(r["state_code"] for r in wc_rows if r["bureau_type"] == b)
        dcbs_g = [float(wc_by_st[s]["oregon_dcbs_2024_index_usd"]) for s in sts]
        adeq_g = [float(saww_by_st[s]["ttd_cap_to_bls_saww_pct"]) for s in sts]
        ttd_g = [float(settle_by_st[s]["max_weekly_ttd_exact_usd"]) for s in sts]
        bureau_adeq_groups.append(adeq_g)
        bureau_dcbs_groups.append(dcbs_g)
        bureau_stats[b] = {
            "n": len(sts),
            "states": sts,
            "dcbs_mean": round(mean(dcbs_g), 4),
            "dcbs_median": round(median(dcbs_g), 4),
            "adeq_mean": round(mean(adeq_g), 2),
            "adeq_median": round(median(adeq_g), 2),
            "ttd_mean": round(mean(ttd_g), 2),
            "ttd_median": round(median(ttd_g), 2),
        }
    kw_adeq = kruskal_wallis_h(bureau_adeq_groups)
    kw_dcbs = kruskal_wallis_h(bureau_dcbs_groups)

    # 5. Longitudinal BLS QCEW Panel (2019–2026 Q2, 459 rows) & CIPSEA Disclosure Audit
    qcew_rows = csv_cache["panel-bls-qcew-2019-2026"]
    periods_ordered = ["2019", "2020", "2021", "2022", "2023", "2024", "2025", "2026 Q1", "2026 Q2"]
    qcew_by_sp = {(r["state_code"], r["period_label"]): r for r in qcew_rows}
    all_51_codes = sorted({r["state_code"] for r in qcew_rows})

    cipsea_by_period: Dict[str, List[str]] = {p: [] for p in periods_ordered}
    period_means: Dict[str, Dict[str, Any]] = {}
    for p in periods_ordered:
        prows = [qcew_by_sp[(sc, p)] for sc in all_51_codes]
        sawws = [float(r["total_covered_avg_weekly_wage_usd"]) for r in prows]
        sup = [r["state_code"] for r in prows if r["construction_disclosure_suppressed"] == "true"]
        cipsea_by_period[p] = sup
        disclosed_shares = [
            float(r["construction_payroll_share_pct"])
            for r in prows
            if r["construction_disclosure_suppressed"] == "false"
        ]
        period_means[p] = {
            "saww_mean_51": round(mean(sawws), 2),
            "saww_median_51": round(median(sawws), 2),
            "suppressed_n": len(sup),
            "disclosed_n": 51 - len(sup),
            "construction_share_mean_disclosed": round(mean(disclosed_shares), 2),
        }

    total_cipsea = sum(len(v) for v in cipsea_by_period.values())
    saww_2019 = period_means["2019"]["saww_mean_51"]
    saww_2025 = period_means["2025"]["saww_mean_51"]
    cum_wage_growth_pct = (saww_2025 / saww_2019 - 1.0) * 100.0
    cagr_6yr_pct = ((saww_2025 / saww_2019) ** (1.0 / 6.0) - 1.0) * 100.0

    # Q1 bonus distortion across all 51 jurisdictions
    q1_vs_2025 = []
    q1_vs_q2 = []
    for sc in all_51_codes:
        w25 = float(qcew_by_sp[(sc, "2025")]["total_covered_avg_weekly_wage_usd"])
        wq1 = float(qcew_by_sp[(sc, "2026 Q1")]["total_covered_avg_weekly_wage_usd"])
        wq2 = float(qcew_by_sp[(sc, "2026 Q2")]["total_covered_avg_weekly_wage_usd"])
        q1_vs_2025.append({"state_code": sc, "pct_above_2025": round((wq1 / w25 - 1.0) * 100.0, 2), "pct_above_q2": round((wq1 / wq2 - 1.0) * 100.0, 2), "w2025": w25, "wq1": wq1, "wq2": wq2})
        q1_vs_q2.append((wq1 / wq2 - 1.0) * 100.0)
    q1_vs_2025.sort(key=lambda d: -d["pct_above_2025"])

    # 6. Unified 46-NAICS BLS SOII Injury Incidence Panel (2021–2025, 230 rows) & Bridge
    soii_rows = csv_cache["bls-soii-injury-rates-2021-2025"]
    bridge_rows = csv_cache["naics-class-code-bridge-2026"]
    codes_rows = csv_cache["class-codes-2026"]

    soii_2025_leaf = [r for r in soii_rows if r["year"] == "2025" and r["is_leaf_industry"] == "true"]
    soii_2025_parent = [r for r in soii_rows if r["year"] == "2025" and r["is_leaf_industry"] == "false"]
    soii_2025_leaf_sorted = sorted(soii_2025_leaf, key=lambda r: -float(r["trc_rate_per_100_fte"]))

    # Panel FE across 43 leaf industries (2021-2025)
    trc_panel: Dict[str, List[Tuple[float, float]]] = {}
    dart_panel: Dict[str, List[Tuple[float, float]]] = {}
    for r in soii_rows:
        if r["is_leaf_industry"] != "true":
            continue
        code = r["naics_code"]
        yr = float(r["year"])
        trc_panel.setdefault(code, []).append((yr, float(r["trc_rate_per_100_fte"])))
        dart_panel.setdefault(code, []).append((yr, float(r["dart_rate_per_100_fte"])))
    fe_trc = panel_fe_time_trend(trc_panel)
    fe_dart = panel_fe_time_trend(dart_panel)

    # Frequency-severity coupling across 43 leaf industries in 2025
    trc_2025_vec = [float(r["trc_rate_per_100_fte"]) for r in soii_2025_leaf]
    dart_share_2025_vec = [
        (float(r["dart_rate_per_100_fte"]) / float(r["trc_rate_per_100_fte"])) * 100.0
        for r in soii_2025_leaf
    ]
    freq_sev_ols = ols_simple_hc3(trc_2025_vec, dart_share_2025_vec)
    freq_sev_rho = spearman_rho(trc_2025_vec, dart_share_2025_vec)

    sup_soii = [
        {
            "naics_code": r["naics_code"],
            "industry_name": r["industry_name"],
            "year": int(r["year"]),
            "missing_field": "dafw_rate_per_100_fte" if r["dafw_rate_per_100_fte"] == "" else "other",
            "series_id": r["bls_series_id_dafw"],
        }
        for r in soii_rows
        if r["trc_rate_per_100_fte"] == "" or r["dart_rate_per_100_fte"] == "" or r["dafw_rate_per_100_fte"] == ""
    ]

    bridge_direct = sum(1 for r in bridge_rows if r["mapping_basis"] == "direct_trade_match")
    bridge_sector = sum(1 for r in bridge_rows if r["mapping_basis"] == "sector_alignment")
    bridge_unique_naics = len({r["naics_code"] for r in bridge_rows})
    bridge_unique_codes = len({r["class_code"] for r in bridge_rows})

    # 7. 50-State Commercial Surety Bonds & Class Codes
    bonds_rows = csv_cache["state-bonds-2026"]
    fixed_contractor = [r for r in bonds_rows if r["is_percentage_based_bond"] == "false"]
    pct_contractor = [r["state_code"] for r in bonds_rows if r["is_percentage_based_bond"] == "true"]
    c_baselines = [float(r["contractor_bond_baseline_usd"]) for r in fixed_contractor]
    d_baselines = [float(r["dealer_bond_baseline_usd"]) for r in bonds_rows]
    dealer_gt_contractor = sum(
        1
        for r in fixed_contractor
        if float(r["dealer_bond_baseline_usd"]) > float(r["contractor_bond_baseline_usd"])
    )
    ratios_d_c = [
        float(r["dealer_bond_baseline_usd"]) / float(r["contractor_bond_baseline_usd"])
        for r in fixed_contractor
    ]
    r_d_c = pearson_r(
        [float(r["contractor_bond_baseline_usd"]) for r in fixed_contractor],
        [float(r["dealer_bond_baseline_usd"]) for r in fixed_contractor],
    )
    rho_d_c = spearman_rho(
        [float(r["contractor_bond_baseline_usd"]) for r in fixed_contractor],
        [float(r["dealer_bond_baseline_usd"]) for r in fixed_contractor],
    )
    municipal_null_boards = sorted(r["state_code"] for r in bonds_rows if r["contractor_board_url"] == "")
    tiered_n = sum(1 for r in bonds_rows if r["contractor_is_tiered"] == "true")
    notary_req = [r for r in bonds_rows if r["notary_bond_required"] == "true"]
    notary_vals = [float(r["notary_bond_usd"]) for r in notary_req]

    code_mids = [float(r["benchmark_mid_per_100"]) for r in codes_rows]
    code_min_row = min(codes_rows, key=lambda r: float(r["benchmark_mid_per_100"]))
    code_max_row = max(codes_rows, key=lambda r: float(r["benchmark_mid_per_100"]))

    # 8. Federal/UK Statutes & Compliance Enforcement
    fed_rows = csv_cache["federal-and-intl-statutes-2026"]
    comp_rows = csv_cache["compliance-enforcement-2026"]
    comp_us_state = sum(1 for r in comp_rows if r["iso_3166_2"] != "")
    comp_non_state = sum(1 for r in comp_rows if r["iso_3166_2"] == "")

    # 9. Optional Extended Kaggle Verticals Audit (if present in repo)
    verticals_summary: Dict[str, Any] = {}
    v2_dir = REPO_ROOT / "kaggle-verticals" / "us-workplace-safety-wages-osha-panel"
    v3_dir = REPO_ROOT / "kaggle-verticals" / "us-commercial-surety-bond-dmv-rules-2026"
    for key, vdir in [("vertical_2_workplace_safety", v2_dir), ("vertical_3_surety_regulatory", v3_dir)]:
        if vdir.exists():
            csvs = sorted(vdir.glob("*.csv"))
            v_rows = 0
            v_cols = 0
            v_tables = []
            for cp in csvs:
                rr = load_csv(cp)
                cc = len(rr[0]) if rr else 0
                v_rows += len(rr)
                v_cols += cc
                v_tables.append({"file": cp.name, "rows": len(rr), "columns": cc})
            verticals_summary[key] = {"tables": len(csvs), "rows": v_rows, "columns": v_cols, "files": v_tables}

    metrics: Dict[str, Any] = {
        "release": {
            "version": "v2026.12.6",
            "schema_version": dp.get("version", "2.3.0"),
            "verified_date": "2026-12-06",
            "concept_doi": "10.5281/zenodo.24745495",
            "version_doi": "10.5281/zenodo.24890049",
            "orcid": "0009-0006-5709-4716",
            "sha256_verified_files": sha_ok,
            "core_tables": len(inventory),
            "core_rows": total_rows,
            "core_columns": total_cols,
            "declared_foreign_keys": total_fks,
            "foreign_key_list": fk_pairs,
            "doc_uri_cells_total": sum(doc_uri_by_table.values()),
            "doc_uri_tables_count": len(doc_uri_by_table),
            "doc_uri_by_table": doc_uri_by_table,
        },
        "inventory": inventory,
        "concordance_tier4_vs_tier3": {
            "ols": concordance_ols,
            "spearman_rho": concordance_rho,
            "spearman_p": concordance_p_rho,
            "dcbs_51_min": {"state": dcbs_min_row["state_code"], "rate": float(dcbs_min_row["index_rate_per_100_payroll_usd"]), "rank": int(dcbs_min_row["rank_2024"])},
            "dcbs_51_max": {"state": dcbs_max_row["state_code"], "rate": float(dcbs_max_row["index_rate_per_100_payroll_usd"]), "rank": int(dcbs_max_row["rank_2024"])},
            "dcbs_51_median": round(median(dcbs_51_rates), 2),
        },
        "statutory_adequacy": {
            "ttd_min": {"state": ttd_min_row["state_code"], "usd": float(ttd_min_row["max_weekly_ttd_exact_usd"])},
            "ttd_max": {"state": ttd_max_row["state_code"], "usd": float(ttd_max_row["max_weekly_ttd_exact_usd"])},
            "ttd_median": round(median(ttd_exact), 2),
            "ttd_spread_ratio": round(max(ttd_exact) / min(ttd_exact), 2),
            "ppd_min": round(min(ppd_exact), 2),
            "ppd_median": round(median(ppd_exact), 2),
            "ppd_max": round(max(ppd_exact), 2),
            "adequacy_q2_median_pct": round(median(adeq_all), 1),
            "adequacy_q2_mean_pct": round(mean(adeq_all), 1),
            "adequacy_q2_min": {"state": adeq_min_row["state_code"], "pct": float(adeq_min_row["ttd_cap_to_bls_saww_pct"])},
            "adequacy_q2_max": {"state": adeq_max_row["state_code"], "pct": float(adeq_max_row["ttd_cap_to_bls_saww_pct"])},
            "monthly_converted_states": monthly_states,
            "spendable_states": spendable_states,
            "spendable_mean_pct": round(mean(spendable_adeq), 1),
            "spendable_no_ia_mean_pct": round(mean(spendable_no_ia), 1),
            "gross_mean_pct": round(mean(gross_adeq), 1),
            "mann_whitney_spendable_vs_gross": mw_spendable,
            "bureau_stats": bureau_stats,
            "kruskal_wallis_adequacy_by_bureau": kw_adeq,
            "kruskal_wallis_dcbs_by_bureau": kw_dcbs,
            "ny_arm_exact_usd": float(settle_by_st["NY"]["arm_scheduled_max_usd"]),
        },
        "qcew_panel": {
            "rows": len(qcew_rows),
            "jurisdictions": len(all_51_codes),
            "periods": len(periods_ordered),
            "saww_2019_mean": saww_2019,
            "saww_2025_mean": saww_2025,
            "cum_growth_2019_2025_pct": round(cum_wage_growth_pct, 1),
            "cagr_2019_2025_pct": round(cagr_6yr_pct, 2),
            "total_cipsea_suppressed_cells": total_cipsea,
            "cipsea_by_period": cipsea_by_period,
            "period_summary": period_means,
            "q1_bonus_median_vs_2025_pct": round(median([d["pct_above_2025"] for d in q1_vs_2025]), 2),
            "q1_bonus_median_vs_q2_pct": round(median(q1_vs_q2), 2),
            "q1_bonus_top6": q1_vs_2025[:6],
        },
        "soii_and_bridge": {
            "rows": len(soii_rows),
            "naics_total": len(soii_2025_leaf) + len(soii_2025_parent),
            "leaf_naics": len(soii_2025_leaf),
            "parent_naics": len(soii_2025_parent),
            "suppressed_cells": sup_soii,
            "panel_fe_trc": fe_trc,
            "panel_fe_dart": fe_dart,
            "freq_severity_2025_ols": freq_sev_ols,
            "freq_severity_2025_spearman_rho": freq_sev_rho,
            "top_5_leaf_2025": [
                {
                    "naics": r["naics_code"],
                    "title": r["industry_name"],
                    "trc": float(r["trc_rate_per_100_fte"]),
                    "dart": float(r["dart_rate_per_100_fte"]),
                    "dart_share_pct": round(float(r["dart_rate_per_100_fte"]) / float(r["trc_rate_per_100_fte"]) * 100.0, 1),
                }
                for r in soii_2025_leaf_sorted[:5]
            ],
            "bottom_3_leaf_2025": [
                {
                    "naics": r["naics_code"],
                    "title": r["industry_name"],
                    "trc": float(r["trc_rate_per_100_fte"]),
                    "dart": float(r["dart_rate_per_100_fte"]),
                }
                for r in soii_2025_leaf_sorted[-3:]
            ],
            "bridge_pairs": len(bridge_rows),
            "bridge_direct_trade_match": bridge_direct,
            "bridge_sector_alignment": bridge_sector,
            "bridge_unique_naics": bridge_unique_naics,
            "bridge_unique_class_codes": bridge_unique_codes,
        },
        "surety_and_class_codes": {
            "fixed_usd_contractor_states": len(fixed_contractor),
            "percentage_contractor_states": pct_contractor,
            "contractor_baseline_median_usd": round(median(c_baselines), 2),
            "contractor_baseline_mean_usd": round(mean(c_baselines), 2),
            "dealer_baseline_median_usd": round(median(d_baselines), 2),
            "dealer_gt_contractor_count": dealer_gt_contractor,
            "dealer_gt_contractor_pct": round(dealer_gt_contractor / len(fixed_contractor) * 100.0, 1),
            "dealer_to_contractor_median_ratio": round(median(ratios_d_c), 2),
            "dealer_to_contractor_mean_ratio": round(mean(ratios_d_c), 2),
            "dealer_contractor_pearson_r": round(r_d_c, 4),
            "dealer_contractor_spearman_rho": round(rho_d_c, 4),
            "municipal_null_board_states": municipal_null_boards,
            "tiered_contractor_states": tiered_n,
            "notary_required_states": len(notary_req),
            "notary_median_usd": round(median(notary_vals), 2),
            "notary_max_usd": round(max(notary_vals), 2),
            "class_code_median_mid": round(median(code_mids), 2),
            "class_code_mean_mid": round(mean(code_mids), 2),
            "class_code_min": {"code": code_min_row["code"], "title": code_min_row["short_title"], "mid": float(code_min_row["benchmark_mid_per_100"])},
            "class_code_max": {"code": code_max_row["code"], "title": code_max_row["short_title"], "mid": float(code_max_row["benchmark_mid_per_100"])},
            "federal_intl_statutes": len(fed_rows),
            "compliance_rules_total": len(comp_rows),
            "compliance_us_state_rules": comp_us_state,
            "compliance_non_state_rules": comp_non_state,
        },
        "extended_kaggle_verticals": verticals_summary,
        "sha256_manifest": sha_records,
    }

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUTPUT_DIR / "paper1_metrics.json").write_text(
        json.dumps(metrics, indent=2) + "\n", encoding="utf-8"
    )
    write_generated_tables(metrics)
    return metrics


def write_generated_tables(m: Dict[str, Any]) -> None:
    """Emit reproducible Markdown and LaTeX Booktabs tables directly from live metrics."""
    # Table 1: 11-table core inventory
    md_lines = [
        "# Reproducible Tables for Paper 1 (`v2026.12.6`)",
        "",
        "## Table 1. Core Relational Dataset Inventory (`v2026.12.6`, Schema `2.3.0`)",
        "",
        "| Table Name | Epistemic Tier | Rows | Cols | Primary Key | FKs | Primary Provenance |",
        "| :--- | :--- | ---: | ---: | :--- | ---: | :--- |",
    ]
    for t in m["inventory"]:
        pk_str = ", ".join(t["primary_key"])
        md_lines.append(
            f"| `{t['name']}` | {t['tier']} | {t['rows']} | {t['columns']} | `{pk_str}` | {t['foreign_keys']} | {t['tier_desc']} |"
        )
    md_lines.append(
        f"| **Total (11 Core Tables)** | **Tiers 1–4** | **{m['release']['core_rows']}** | **{m['release']['core_columns']}** | **100% Unique** | **{m['release']['declared_foreign_keys']}** | **22 SHA-256 Verified CSV + JSON Files** |"
    )

    # Table 2: Technical validation & empirical coverage summary
    ad = m["statutory_adequacy"]
    cc = m["concordance_tier4_vs_tier3"]
    qc = m["qcew_panel"]
    so = m["soii_and_bridge"]
    sb = m["surety_and_class_codes"]
    md_lines.extend(
        [
            "",
            "## Table 2. Technical Validation & Cross-Table Empirical Benchmarks (`v2026.12.6`)",
            "",
            "| Validation Dimension | Sample / Scope | Live Verified Result | Epistemic Tier |",
            "| :--- | :--- | :--- | :--- |",
            f"| SHA-256 & Schema Audit | 22 files / 11 JSON Schemas | {m['release']['sha256_verified_files']}/22 digests OK; 0 PK/FK/type errors | All Tiers |",
            f"| Tier 4 vs. Tier 3 Concordance | $n = 50$ states (vs. Oregon DCBS 2024) | $r = {cc['ols']['r']:.4f}$, $\\rho = {cc['spearman_rho']:.4f}$ ($t_{{\\text{{HC3}}}} = {cc['ols']['t_hc3_slope']:.2f}$) | Tier 4 vs. Tier 3 |",
            f"| Exact-Cent Weekly TTD Cap | $n = 50$ states (active 2026) | \\${ad['ttd_min']['usd']:,.2f} ({ad['ttd_min']['state']}) to \\${ad['ttd_max']['usd']:,.2f} ({ad['ttd_max']['state']}); median \\${ad['ttd_median']:,.2f} ({ad['ttd_spread_ratio']}×) | Tier 2 |",
            f"| 2026 Q2 SAWW Benefit Adequacy | $n = 50$ states (bonus-free Q2) | Median {ad['adequacy_q2_median_pct']:.1f}% (range {ad['adequacy_q2_min']['pct']:.1f}% {ad['adequacy_q2_min']['state']} – {ad['adequacy_q2_max']['pct']:.1f}% {ad['adequacy_q2_max']['state']}) | Tier 2 ÷ Tier 1 |",
            f"| Spendable vs. Gross Wage Base | 6 Spendable vs. 44 Gross states | {ad['spendable_mean_pct']:.1f}% vs. {ad['gross_mean_pct']:.1f}% (Mann-Whitney $U = {ad['mann_whitney_spendable_vs_gross']['U1']:.0f}, p = {ad['mann_whitney_spendable_vs_gross']['p_two_sided']:.4f}$) | Tier 2 ÷ Tier 1 |",
            f"| Bureau Cost vs. Adequacy Split | 35 NCCI / 11 Indep. / 4 Monop. | DCBS \\${ad['bureau_stats']['NCCI']['dcbs_mean']:.2f}/\\${ad['bureau_stats']['Independent Bureau']['dcbs_mean']:.2f}/\\${ad['bureau_stats']['Monopolistic State Fund']['dcbs_mean']:.2f}; Adeq. {ad['bureau_stats']['NCCI']['adeq_mean']:.1f}%/{ad['bureau_stats']['Independent Bureau']['adeq_mean']:.1f}%/{ad['bureau_stats']['Monopolistic State Fund']['adeq_mean']:.1f}% | Tier 2 + Tier 3 + Tier 1 |",
            f"| BLS QCEW Panel & CIPSEA Nulls | 51 jur. × 9 periods (459 rows) | 2019–2025 CAGR {qc['cagr_2019_2025_pct']:.2f}%/yr (+{qc['cum_growth_2019_2025_pct']:.1f}%); {qc['total_cipsea_suppressed_cells']} CIPSEA cells coded `null` | Tier 1 |",
            f"| BLS Q1 Bonus Distortion | 51 jur. (2026 Q1 vs. 2025 annual) | Median +{qc['q1_bonus_median_vs_2025_pct']:.2f}% (peak NY +{qc['q1_bonus_top6'][0]['pct_above_2025']:.2f}%, CT +{qc['q1_bonus_top6'][1]['pct_above_2025']:.2f}%) | Tier 1 |",
            f"| BLS SOII 43-Leaf Injury Trend | 43 leaf NAICS × 5 yrs (215 rows) | Panel FE $\\beta = {so['panel_fe_trc']['beta_per_year']:.4f}$ TRC/yr ($p = {so['panel_fe_trc']['p_cluster']:.2e}$); 1 RSE cell `null` | Tier 1 |",
            f"| Commercial Surety Asymmetry | 49 fixed-USD states (DE = 6% pct) | Dealer median \\${sb['dealer_baseline_median_usd']:,.0f} vs. Contractor \\${sb['contractor_baseline_median_usd']:,.0f} ({sb['dealer_gt_contractor_pct']:.1f}% higher; $r = {sb['dealer_contractor_pearson_r']:.4f}$) | Tier 2 |",
        ]
    )

    # Table 3: Bureau Regime Breakdown
    md_lines.extend(
        [
            "",
            "## Table 3. Statutory Actuarial Governance Comparison (`n = 50` U.S. States)",
            "",
            "| Actuarial Governance Regime | States | Mean Oregon DCBS 2024 ($/$100) | Mean 2026 Exact TTD ($/wk) | Mean 2026 Q2 Adequacy (%) | Median Adequacy (%) |",
            "| :--- | ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    for bname, bs in ad["bureau_stats"].items():
        md_lines.append(
            f"| {bname} | {bs['n']} | \\${bs['dcbs_mean']:.2f} | \\${bs['ttd_mean']:,.2f} | {bs['adeq_mean']:.1f}% | {bs['adeq_median']:.1f}% |"
        )

    # Table 4: CIPSEA 40-Cell Missingness Ledger
    md_lines.extend(
        [
            "",
            "## Table 4. Complete BLS QCEW CIPSEA Complementary Disclosure Suppression Ledger (40 Cells)",
            "",
            "| Period | Disclosed Jur. | Suppressed Jur. | Suppressed Jurisdictions (`disclosure_code = \"N\"`) |",
            "| :--- | ---: | ---: | :--- |",
        ]
    )
    for p, states in qc["cipsea_by_period"].items():
        s_str = ", ".join(states) if states else "None (100% disclosed)"
        md_lines.append(f"| `{p}` | {51 - len(states)} / 51 | {len(states)} | {s_str} |")

    (OUTPUT_DIR / "tables_generated.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Replicate all CompBond Paper 1 statistics, tables, and figures.")
    parser.add_argument("--skip-figures", action="store_true", help="Skip figure SVG/PNG/PDF generation.")
    args = parser.parse_args()

    metrics = run_replication()
    r = metrics["release"]
    cc = metrics["concordance_tier4_vs_tier3"]
    ad = metrics["statutory_adequacy"]
    qc = metrics["qcew_panel"]
    so = metrics["soii_and_bridge"]
    sb = metrics["surety_and_class_codes"]

    print("=== COMPBOND PAPER 1 REPLICATION REPORT (v2026.12.6) ===")
    print(f"Core Corpus          : {r['core_tables']} tables | {r['core_rows']} rows | {r['core_columns']} columns | {r['declared_foreign_keys']} FKs")
    print(f"SHA-256 Verification : {r['sha256_verified_files']}/22 files verified byte-identical")
    print(f"Documentation URIs   : {r['doc_uri_cells_total']} cells across {r['doc_uri_tables_count']}/11 tables")
    print(f"Tier 4 vs Tier 3     : r = {cc['ols']['r']:.4f} (R^2 = {cc['ols']['r2']:.4f}, t_HC3 = {cc['ols']['t_hc3_slope']:.3f}, p = {cc['ols']['p_hc3_slope']:.3e}) | Spearman rho = {cc['spearman_rho']:.4f}")
    print(f"Exact-Cent TTD Caps  : ${ad['ttd_min']['usd']:.2f} ({ad['ttd_min']['state']}) to ${ad['ttd_max']['usd']:.2f} ({ad['ttd_max']['state']}) | median ${ad['ttd_median']:.2f} ({ad['ttd_spread_ratio']}x)")
    print(f"2026 Q2 Adequacy     : median {ad['adequacy_q2_median_pct']:.1f}% | mean {ad['adequacy_q2_mean_pct']:.1f}% | range {ad['adequacy_q2_min']['pct']:.1f}% ({ad['adequacy_q2_min']['state']}) - {ad['adequacy_q2_max']['pct']:.1f}% ({ad['adequacy_q2_max']['state']})")
    print(f"Spendable vs Gross   : {ad['spendable_mean_pct']:.1f}% (n=6; {ad['spendable_no_ia_mean_pct']:.1f}% excl. IA) vs {ad['gross_mean_pct']:.1f}% (n=44) | MW U={ad['mann_whitney_spendable_vs_gross']['U1']:.1f}, z={ad['mann_whitney_spendable_vs_gross']['z']:.3f}, p={ad['mann_whitney_spendable_vs_gross']['p_two_sided']:.4f}")
    print(f"Bureau Regimes       : NCCI (${ad['bureau_stats']['NCCI']['dcbs_mean']:.2f} / {ad['bureau_stats']['NCCI']['adeq_mean']:.1f}%), Indep. (${ad['bureau_stats']['Independent Bureau']['dcbs_mean']:.2f} / {ad['bureau_stats']['Independent Bureau']['adeq_mean']:.1f}%), Monop. (${ad['bureau_stats']['Monopolistic State Fund']['dcbs_mean']:.2f} / {ad['bureau_stats']['Monopolistic State Fund']['adeq_mean']:.1f}%) | KW Adeq H={ad['kruskal_wallis_adequacy_by_bureau']['H']:.3f} (p={ad['kruskal_wallis_adequacy_by_bureau']['p_value']:.4f}), KW DCBS H={ad['kruskal_wallis_dcbs_by_bureau']['H']:.3f} (p={ad['kruskal_wallis_dcbs_by_bureau']['p_value']:.4f})")
    print(f"QCEW Panel & CIPSEA  : 2019->2025 +{qc['cum_growth_2019_2025_pct']:.1f}% ({qc['cagr_2019_2025_pct']:.2f}% CAGR) | {qc['total_cipsea_suppressed_cells']} CIPSEA nulls (2025:{len(qc['cipsea_by_period']['2025'])}, Q1:{len(qc['cipsea_by_period']['2026 Q1'])}, Q2:{len(qc['cipsea_by_period']['2026 Q2'])}) | Q1 bonus med +{qc['q1_bonus_median_vs_2025_pct']:.2f}% (NY +{qc['q1_bonus_top6'][0]['pct_above_2025']:.2f}%)")
    print(f"SOII 43-Leaf Panel   : TRC FE beta={so['panel_fe_trc']['beta_per_year']:.4f}/yr (SE={so['panel_fe_trc']['se_cluster']:.4f}, t={so['panel_fe_trc']['t_cluster']:.3f}, p={so['panel_fe_trc']['p_cluster']:.2e}) | DART FE beta={so['panel_fe_dart']['beta_per_year']:.4f}/yr (p={so['panel_fe_dart']['p_cluster']:.2e}) | Freq-Sev r={so['freq_severity_2025_ols']['r']:.4f} (p_HC3={so['freq_severity_2025_ols']['p_hc3_slope']:.4f})")
    print(f"Surety Asymmetry     : {sb['dealer_gt_contractor_count']}/{sb['fixed_usd_contractor_states']} ({sb['dealer_gt_contractor_pct']:.1f}%) dealer > contractor (med ratio {sb['dealer_to_contractor_median_ratio']:.2f}x, r={sb['dealer_contractor_pearson_r']:.4f}, rho={sb['dealer_contractor_spearman_rho']:.4f}) | {len(sb['municipal_null_board_states'])} municipal null URLs")
    print(f"Outputs written      : {OUTPUT_DIR / 'paper1_metrics.json'} & {OUTPUT_DIR / 'tables_generated.md'}")

    if not args.skip_figures:
        sys.path.insert(0, str(PAPER_DIR))
        import render_figures  # noqa: E402
        render_figures.render_all(metrics, REPO_ROOT, FIGURES_DIR)


if __name__ == "__main__":
    main()
