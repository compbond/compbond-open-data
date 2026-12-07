#!/usr/bin/env python3
"""
CompBond Paper 1 — End-to-End Zero-Dependency Replication Script (v2026.12.7)
=============================================================================
Reproduces every cryptographic check, schema count, empirical benchmark,
statistical test (OLS + full 2x2 MacKinnon-White HC3 covariance, midrank
Spearman rho, exact combinatorial permutation & asymptotic Mann-Whitney U,
Kruskal-Wallis H, 43-industry Panel Fixed Effects with cluster-robust SEs,
leverage & legal-construct robustness audits), Booktabs tables, and
publication-grade CAVS 2.0 vector figures cited in:

  Yang, S. (2026). A Harmonized Relational Cross-State Dataset of U.S.
  Workers' Compensation Statutory Schedules, Commercial Surety Mandates,
  BLS QCEW Wages, and OSHA Injury Incidence (2019–2026).
  Zenodo Concept DOI: 10.5281/zenodo.24745495 (Release v2026.12.7)

Requirements: Python 3.9+ standard library only (zero third-party packages).
Optional: Google Chrome / Chromium on PATH or macOS default location to
rasterize 300-DPI PNG and vector PDF plates alongside lossless SVGs.

License: MIT License (code/scripts); underlying CompBond dataset CC BY 4.0.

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
import statistics
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

PAPER_DIR = Path(__file__).resolve().parent
REPO_ROOT = PAPER_DIR.parents[1]
DATA_DIR = REPO_ROOT / "data"
OUTPUT_DIR = PAPER_DIR / "outputs"
FIGURES_DIR = PAPER_DIR / "figures"

# ---------------------------------------------------------------------------
# Pure-Python Statistical & Rounding Primitives (Zero External Dependencies)
# ---------------------------------------------------------------------------

def r_half_up(val: float, ndigits: int = 2) -> float:
    """Standard half-away-from-zero rounding (matches DuckDB SQL ROUND & APA reporting)."""
    q = Decimal("1") if ndigits == 0 else Decimal("1." + "0" * ndigits)
    return float(Decimal(f"{val:.12f}").quantize(q, rounding=ROUND_HALF_UP))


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
    """Exact two-sided Student-t p-value via regularized incomplete beta continued fraction."""
    if t_abs == 0.0:
        return 1.0
    x = df / (df + t_abs * t_abs)
    a = 0.5 * df
    b = 0.5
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
    Simple OLS y = a + b*x with both homoskedastic SEs and the FULL 2x2
    MacKinnon-White (1985) HC3 covariance matrix V_HC3 = (X'X)^-1 M_HC3 (X'X)^-1,
    enabling exact HC3 pointwise confidence bands for predicted values y_hat(x0).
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

    # Exact (X'X)^-1 for X = [1, x]:
    # sum_x = n * mx, sum_x2 = sxx + n * mx^2, det = n * sxx
    sum_x = sum(x)
    sum_x2 = sum(xi * xi for xi in x)
    det = n * sum_x2 - sum_x * sum_x
    inv00 = sum_x2 / det
    inv01 = -sum_x / det
    inv11 = n / det

    # Meat matrix M_HC3 = sum_i w_i * [1, xi]'[1, xi], where w_i = e_i^2 / (1 - h_ii)^2
    m00 = 0.0
    m01 = 0.0
    m11 = 0.0
    for xi, ei in zip(x, resid):
        hi = 1.0 / n + ((xi - mx) ** 2) / sxx
        wi = (ei * ei) / ((1.0 - hi) ** 2)
        m00 += wi
        m01 += wi * xi
        m11 += wi * xi * xi

    # Sandwich V_HC3 = Inv * M * Inv
    t00 = inv00 * m00 + inv01 * m01
    t01 = inv00 * m01 + inv01 * m11
    t10 = inv01 * m00 + inv11 * m01
    t11 = inv01 * m01 + inv11 * m11

    v_hc3_aa = t00 * inv00 + t01 * inv01
    v_hc3_ab = t00 * inv01 + t01 * inv11
    v_hc3_bb = t10 * inv01 + t11 * inv11

    se_hc3_a = math.sqrt(v_hc3_aa)
    se_hc3_b = math.sqrt(v_hc3_bb)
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
        "se_hc3_intercept": se_hc3_a,
        "se_hc3_slope": se_hc3_b,
        "v_hc3_aa": v_hc3_aa,
        "v_hc3_ab": v_hc3_ab,
        "v_hc3_bb": v_hc3_bb,
        "t_hc3_slope": t_hc3_b,
        "p_hc3_slope": p_hc3_b,
        "t_crit_95": t_crit,
        "ci95_hc3_low": b - t_crit * se_hc3_b,
        "ci95_hc3_high": b + t_crit * se_hc3_b,
        "mean_x": mx,
        "sxx": sxx,
    }


def mann_whitney_u(g1: Sequence[float], g2: Sequence[float]) -> Dict[str, float]:
    """
    Two-sided Mann-Whitney U test returning:
      - Tie-corrected asymptotic normal z and two-sided p-value
      - Continuity-corrected asymptotic p-value
      - Exact combinatorial permutation p-value (exact integer DP over all C(N, n1)
        subsets using doubled midranks 2*r_i so ties are handled with zero rounding error).
    """
    n1, n2 = len(g1), len(g2)
    combined = list(g1) + list(g2)
    ranks = midranks(combined)
    r1 = sum(ranks[:n1])
    u1 = r1 - n1 * (n1 + 1) / 2.0
    u2 = n1 * n2 - u1

    # Tie-corrected asymptotic variance
    counts: Dict[float, int] = {}
    for v in combined:
        counts[v] = counts.get(v, 0) + 1
    n = n1 + n2
    tie_term = sum(c ** 3 - c for c in counts.values() if c > 1)
    mu = n1 * n2 / 2.0
    var_u = (n1 * n2 / 12.0) * ((n + 1.0) - tie_term / (n * (n - 1.0)))
    sd_u = math.sqrt(var_u)
    z = (u1 - mu) / sd_u
    z_cc = (abs(u1 - mu) - 0.5) / sd_u if abs(u1 - mu) > 0.5 else 0.0
    p_asymp = math.erfc(abs(z) / math.sqrt(2.0))
    p_cc = math.erfc(abs(z_cc) / math.sqrt(2.0))

    # Exact permutation distribution of S = sum of 2*rank_i over all C(n, n1) subsets
    two_ranks = [int(round(2.0 * rk)) for rk in ranks]
    obs_two_r1 = sum(two_ranks[:n1])
    expected_two_r1 = n1 * (n + 1)  # exact integer since E[R1] = n1*(n+1)/2
    obs_dev = abs(obs_two_r1 - expected_two_r1)

    dp: List[Dict[int, int]] = [dict() for _ in range(n1 + 1)]
    dp[0][0] = 1
    for idx, tr in enumerate(two_ranks):
        upper = min(n1, idx + 1)
        for k in range(upper, 0, -1):
            prev = dp[k - 1]
            curr = dp[k]
            for s_val, cnt in prev.items():
                ns = s_val + tr
                curr[ns] = curr.get(ns, 0) + cnt

    total_combs = math.comb(n, n1)
    assert sum(dp[n1].values()) == total_combs
    extreme_cnt = sum(cnt for s_val, cnt in dp[n1].items() if abs(s_val - expected_two_r1) >= obs_dev)
    p_exact_perm = extreme_cnt / total_combs

    return {
        "n1": n1,
        "n2": n2,
        "U1": u1,
        "U2": u2,
        "z": z,
        "p_two_sided": p_asymp,
        "p_continuity_corrected": p_cc,
        "p_exact_permutation": p_exact_perm,
        "total_combinations": total_combs,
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
    p_val = math.exp(-0.5 * h) if df == 2 else float("nan")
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
    settle_json = json.loads((DATA_DIR / "state-settlement-2026.json").read_text(encoding="utf-8"))
    release_ver = dp["version"]
    schema_ver = settle_json["schema_version"]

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

    # Spendable sensitivity excluding Iowa (4 vs 45)
    spendable_no_ia = [float(saww_by_st[s]["ttd_cap_to_bls_saww_pct"]) for s in spendable_states if s != "IA"]
    mw_spendable_no_ia = mann_whitney_u(spendable_no_ia, gross_adeq)

    # Bureau regime breakdown (Monopolistic / NCCI / Independent / All 50)
    bureau_order = ["Monopolistic State Fund", "NCCI", "Independent Bureau"]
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
            "dcbs_mean_exact": round(mean(dcbs_g), 4),
            "dcbs_mean": r_half_up(mean(dcbs_g), 2),
            "dcbs_median_exact": round(median(dcbs_g), 4),
            "dcbs_median": r_half_up(median(dcbs_g), 2),
            "adeq_mean": r_half_up(mean(adeq_g), 1),
            "adeq_median": r_half_up(median(adeq_g), 1),
            "ttd_mean": r_half_up(mean(ttd_g), 2),
            "ttd_median": r_half_up(median(ttd_g), 2),
        }
    all50_stats = {
        "n": 50,
        "dcbs_mean_exact": round(mean(dcbs_y), 4),
        "dcbs_mean": r_half_up(mean(dcbs_y), 2),
        "dcbs_median_exact": round(median(dcbs_y), 4),
        "dcbs_median": r_half_up(median(dcbs_y), 2),
        "ttd_mean_exact": round(mean(ttd_exact), 4),
        "ttd_mean": r_half_up(mean(ttd_exact), 2),
        "ttd_median_exact": round(median(ttd_exact), 4),
        "ttd_median": r_half_up(median(ttd_exact), 2),
        "adeq_mean": r_half_up(mean(adeq_all), 1),
        "adeq_median": r_half_up(median(adeq_all), 1),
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
            "saww_mean_51": r_half_up(mean(sawws), 2),
            "saww_median_51": r_half_up(median(sawws), 2),
            "suppressed_n": len(sup),
            "disclosed_n": 51 - len(sup),
            "construction_share_mean_disclosed": r_half_up(mean(disclosed_shares), 2),
        }

    total_cipsea = sum(len(v) for v in cipsea_by_period.values())
    saww_2019 = period_means["2019"]["saww_mean_51"]
    saww_2025 = period_means["2025"]["saww_mean_51"]
    cum_wage_growth_pct = (saww_2025 / saww_2019 - 1.0) * 100.0
    cagr_6yr_pct = ((saww_2025 / saww_2019) ** (1.0 / 6.0) - 1.0) * 100.0

    # Q1 bonus distortion across all 51 jurisdictions + exact adequacy pp depression (50 states)
    q1_vs_2025 = []
    q1_vs_q2 = []
    q1_adeq_depression = []
    for sc in all_51_codes:
        w25 = float(qcew_by_sp[(sc, "2025")]["total_covered_avg_weekly_wage_usd"])
        wq1 = float(qcew_by_sp[(sc, "2026 Q1")]["total_covered_avg_weekly_wage_usd"])
        wq2 = float(qcew_by_sp[(sc, "2026 Q2")]["total_covered_avg_weekly_wage_usd"])
        pct25 = r_half_up((wq1 / w25 - 1.0) * 100.0, 2)
        pctq2 = r_half_up((wq1 / wq2 - 1.0) * 100.0, 2)
        q1_vs_2025.append({"state_code": sc, "pct_above_2025": pct25, "pct_above_q2": pctq2, "w2025": w25, "wq1": wq1, "wq2": wq2})
        q1_vs_q2.append((wq1 / wq2 - 1.0) * 100.0)
        if sc in settle_by_st:
            ttd = float(settle_by_st[sc]["max_weekly_ttd_exact_usd"])
            a25 = (ttd / w25) * 100.0
            aq1 = (ttd / wq1) * 100.0
            aq2 = (ttd / wq2) * 100.0
            q1_adeq_depression.append({
                "state_code": sc,
                "drop_vs_2025_pp": r_half_up(a25 - aq1, 1),
                "drop_vs_q2_pp": r_half_up(aq2 - aq1, 1),
            })
    q1_vs_2025.sort(key=lambda d: -d["pct_above_2025"])
    q1_adeq_top6_vs_2025 = sorted(q1_adeq_depression, key=lambda d: -d["drop_vs_2025_pp"])[:6]
    q1_adeq_top6_vs_q2 = sorted(q1_adeq_depression, key=lambda d: -d["drop_vs_q2_pp"])[:6]

    # Two-sided quarterly seasonal bias audit (Q1 bonus surge vs Q2 negative seasonal trough)
    q2_yoy_51 = [float(qcew_by_sp[(sc, "2026 Q2")]["total_covered_yoy_wage_chg_pct"]) for sc in all_51_codes]
    q2_vs_25_51 = [
        {
            "state_code": sc,
            "q2_vs_2025_pct": r_half_up(
                (float(qcew_by_sp[(sc, "2026 Q2")]["total_covered_avg_weekly_wage_usd"])
                 / float(qcew_by_sp[(sc, "2025")]["total_covered_avg_weekly_wage_usd"]) - 1.0) * 100.0,
                2,
            ),
        }
        for sc in all_51_codes
    ]
    q2_vs_25_sorted = sorted(q2_vs_25_51, key=lambda d: d["q2_vs_2025_pct"])
    four_bench_rows = []
    for sc in sorted(settle_by_st.keys()):
        cap = float(settle_by_st[sc]["max_weekly_ttd_exact_usd"])
        w25 = float(qcew_by_sp[(sc, "2025")]["total_covered_avg_weekly_wage_usd"])
        wq1 = float(qcew_by_sp[(sc, "2026 Q1")]["total_covered_avg_weekly_wage_usd"])
        wq2 = float(qcew_by_sp[(sc, "2026 Q2")]["total_covered_avg_weekly_wage_usd"])
        yoy = float(qcew_by_sp[(sc, "2026 Q2")]["total_covered_yoy_wage_chg_pct"])
        wann26 = w25 * (1.0 + yoy / 100.0)
        rq1 = cap / wq1 * 100.0
        r25 = cap / w25 * 100.0
        rq2 = cap / wq2 * 100.0
        r26 = cap / wann26 * 100.0
        four_bench_rows.append({
            "state_code": sc,
            "q1_pct": r_half_up(rq1, 1),
            "ann25_pct": r_half_up(r25, 1),
            "q2_pct": r_half_up(rq2, 1),
            "ann26_pct": r_half_up(r26, 1),
            "q2_over_ann26_pp": r_half_up(rq2 - r26, 2),
            "raw_q1": rq1,
            "raw_ann25": r25,
            "raw_q2": rq2,
            "raw_ann26": r26,
            "raw_bias": rq2 - r26,
        })
    four_bench_by_bias = sorted(four_bench_rows, key=lambda d: -d["raw_bias"])
    two_sided_seasonal_bias = {
        "q2_yoy_median_pct": r_half_up(median(q2_yoy_51), 2),
        "q2_yoy_mean_pct": r_half_up(mean(q2_yoy_51), 2),
        "q2_vs_2025_median_pct": r_half_up(median([d["q2_vs_2025_pct"] for d in q2_vs_25_51]), 2),
        "q2_below_2025_count": sum(1 for d in q2_vs_25_51 if d["q2_vs_2025_pct"] < 0),
        "q2_vs_2025_lowest6": q2_vs_25_sorted[:6],
        "q2_overstated_vs_ann26_count": sum(1 for d in four_bench_rows if d["raw_bias"] > 0),
        "q2_overstatement_median_pp": r_half_up(median([d["raw_bias"] for d in four_bench_rows]), 2),
        "q2_overstatement_mean_pp": r_half_up(mean([d["raw_bias"] for d in four_bench_rows]), 2),
        "medians_50_states": {
            "q1_pct": r_half_up(median([d["raw_q1"] for d in four_bench_rows]), 1),
            "ann25_pct": r_half_up(median([d["raw_ann25"] for d in four_bench_rows]), 1),
            "q2_pct": r_half_up(median([d["raw_q2"] for d in four_bench_rows]), 1),
            "ann26_pct": r_half_up(median([d["raw_ann26"] for d in four_bench_rows]), 1),
        },
        "r38_100pct_saww_counts": {
            "q1": sum(1 for d in four_bench_rows if d["raw_q1"] >= 100.0),
            "ann25": sum(1 for d in four_bench_rows if d["raw_ann25"] >= 100.0),
            "q2": sum(1 for d in four_bench_rows if d["raw_q2"] >= 100.0),
            "ann26": sum(1 for d in four_bench_rows if d["raw_ann26"] >= 100.0),
        },
        "top6_q2_overstatement": [
            {k: d[k] for k in ("state_code", "q1_pct", "ann25_pct", "q2_pct", "ann26_pct", "q2_over_ann26_pp")}
            for d in four_bench_by_bias[:6]
        ],
        "notable_states": {
            d["state_code"]: {k: d[k] for k in ("q1_pct", "ann25_pct", "q2_pct", "ann26_pct", "q2_over_ann26_pp")}
            for d in four_bench_rows
            if d["state_code"] in ("IA", "CT", "IL", "MA", "NY", "GA", "NH", "RI")
        },
    }

    # CIPSEA size-selection (non-random missingness / small-state bias)
    sup_all3 = sorted(set(cipsea_by_period["2025"]) & set(cipsea_by_period["2026 Q1"]) & set(cipsea_by_period["2026 Q2"]))
    sup_ever = sorted(set(cipsea_by_period["2025"]) | set(cipsea_by_period["2026 Q1"]) | set(cipsea_by_period["2026 Q2"]))
    sup_never = sorted(set(all_51_codes) - set(sup_ever))
    cipsea_size_selection = {
        "all3_suppressed_n": len(sup_all3),
        "all3_suppressed_states": sup_all3,
        "all3_median_emp_2024": int(round(median([float(qcew_by_sp[(s, "2024")]["total_covered_employment"]) for s in sup_all3]))),
        "ever_suppressed_n": len(sup_ever),
        "ever_median_emp_2024": int(round(median([float(qcew_by_sp[(s, "2024")]["total_covered_employment"]) for s in sup_ever]))),
        "never_suppressed_n": len(sup_never),
        "never_median_emp_2024": int(round(median([float(qcew_by_sp[(s, "2024")]["total_covered_employment"]) for s in sup_never]))),
    }

    # Cap-binding threshold at 1.00x SAWW for gross-wage states + effective-period & institutional boundaries
    bind_vs_2025 = []
    bind_vs_q2 = []
    for sc in sorted(settle_by_st.keys()):
        sr = settle_by_st[sc]
        if sr["wage_base_type"] != "gross_aww":
            continue
        cap = float(sr["max_weekly_ttd_exact_usd"])
        rate = float(sr["wage_replacement_rate"])
        m25 = (cap / rate) / float(qcew_by_sp[(sc, "2025")]["total_covered_avg_weekly_wage_usd"])
        mq2 = (cap / rate) / float(qcew_by_sp[(sc, "2026 Q2")]["total_covered_avg_weekly_wage_usd"])
        if m25 <= 1.005:
            bind_vs_2025.append({"state_code": sc, "binding_saww_mult": r_half_up(m25, 3)})
        if mq2 <= 1.005:
            bind_vs_q2.append({"state_code": sc, "binding_saww_mult": r_half_up(mq2, 3)})
    eff_period_counts: Dict[str, int] = {}
    for sr in settle_by_st.values():
        ep = sr["rate_effective_period"]
        eff_period_counts[ep] = eff_period_counts.get(ep, 0) + 1
    post_q2_effective_n = sum(
        1 for sr in settle_by_st.values()
        if sr["rate_effective_period"][:10] >= "2026-07-01"
    )
    cap_binding_and_timing = {
        "gross_binding_at_1x_saww_vs_2025": sorted(bind_vs_2025, key=lambda d: d["binding_saww_mult"]),
        "gross_binding_at_1x_saww_vs_q2": sorted(bind_vs_q2, key=lambda d: d["binding_saww_mult"]),
        "distinct_effective_periods": len(eff_period_counts),
        "post_q2_effective_states_n": post_q2_effective_n,
        "effective_period_counts": dict(sorted(eff_period_counts.items(), key=lambda x: -x[1])),
    }

    # 6. Unified 46-NAICS BLS SOII Injury Incidence Panel (2021–2025, 230 rows) & Bridge
    soii_rows = csv_cache["bls-soii-injury-rates-2021-2025"]
    bridge_rows = csv_cache["naics-class-code-bridge-2026"]
    codes_rows = csv_cache["class-codes-2026"]

    soii_2025_leaf = [r for r in soii_rows if r["year"] == "2025" and r["is_leaf_industry"] == "true"]
    soii_2025_parent = [r for r in soii_rows if r["year"] == "2025" and r["is_leaf_industry"] == "false"]
    soii_2025_leaf_sorted = sorted(soii_2025_leaf, key=lambda r: -float(r["trc_rate_per_100_fte"]))

    # Panel FE across 43 leaf industries (2021-2025) + robustness (2022-2025 excl. healthcare 62xx)
    trc_panel: Dict[str, List[Tuple[float, float]]] = {}
    dart_panel: Dict[str, List[Tuple[float, float]]] = {}
    trc_panel_22_25_no62: Dict[str, List[Tuple[float, float]]] = {}
    for r in soii_rows:
        if r["is_leaf_industry"] != "true":
            continue
        code = r["naics_code"]
        yr = float(r["year"])
        trc_panel.setdefault(code, []).append((yr, float(r["trc_rate_per_100_fte"])))
        dart_panel.setdefault(code, []).append((yr, float(r["dart_rate_per_100_fte"])))
        if int(r["year"]) >= 2022 and not code.startswith("62"):
            trc_panel_22_25_no62.setdefault(code, []).append((yr, float(r["trc_rate_per_100_fte"])))
    fe_trc = panel_fe_time_trend(trc_panel)
    fe_dart = panel_fe_time_trend(dart_panel)
    fe_trc_robust_22_25_no62 = panel_fe_time_trend(trc_panel_22_25_no62)

    # Frequency-severity coupling across 43 leaf industries in 2025 + leverage sensitivity
    def _freq_sev_slice(rows_sub: List[Dict[str, str]]) -> Dict[str, Any]:
        xv = [float(r["trc_rate_per_100_fte"]) for r in rows_sub]
        yv = [(float(r["dart_rate_per_100_fte"]) / float(r["trc_rate_per_100_fte"])) * 100.0 for r in rows_sub]
        ols_res = ols_simple_hc3(xv, yv)
        return {
            "n": len(rows_sub),
            "ols": ols_res,
            "spearman_rho": spearman_rho(xv, yv),
        }

    freq_sev_full = _freq_sev_slice(soii_2025_leaf)
    freq_sev_no_492 = _freq_sev_slice([r for r in soii_2025_leaf if r["naics_code"] != "492"])
    freq_sev_no_492_481 = _freq_sev_slice([r for r in soii_2025_leaf if r["naics_code"] not in {"492", "481"}])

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
    non_1nf_display_rows = sum(1 for r in soii_rows if ";" in r.get("mapped_compbond_class_codes", ""))

    bridge_direct = sum(1 for r in bridge_rows if r["mapping_basis"] == "direct_trade_match")
    bridge_sector = sum(1 for r in bridge_rows if r["mapping_basis"] == "sector_alignment")
    bridge_unique_naics = len({r["naics_code"] for r in bridge_rows})
    bridge_unique_codes = len({r["class_code"] for r in bridge_rows})
    leaf_naics_set = {r["naics_code"] for r in soii_2025_leaf}
    parent_naics_set = {r["naics_code"] for r in soii_2025_parent}
    br_naics_set = {r["naics_code"] for r in bridge_rows}
    br_direct_naics = {r["naics_code"] for r in bridge_rows if r["mapping_basis"] == "direct_trade_match"}
    all_class_codes_set = {r["code"] for r in codes_rows}
    br_codes_set = {r["class_code"] for r in bridge_rows}
    bridge_coverage_attrition = {
        "unmapped_leaf_naics_n": len(leaf_naics_set - br_naics_set),
        "unmapped_leaf_naics_pct": r_half_up(len(leaf_naics_set - br_naics_set) / len(leaf_naics_set) * 100.0, 1),
        "unmapped_leaf_naics_codes": sorted(leaf_naics_set - br_naics_set),
        "parent_naics_in_bridge": sorted(parent_naics_set & br_naics_set),
        "unmapped_class_codes_n": len(all_class_codes_set - br_codes_set),
        "unmapped_class_codes_pct": r_half_up(len(all_class_codes_set - br_codes_set) / len(all_class_codes_set) * 100.0, 1),
        "direct_trade_leaf_matched_n": len(leaf_naics_set & br_direct_naics),
        "direct_trade_leaf_dropped_n": len(leaf_naics_set - br_direct_naics),
        "direct_trade_leaf_dropped_pct": r_half_up(len(leaf_naics_set - br_direct_naics) / len(leaf_naics_set) * 100.0, 1),
    }

    # 7. 50-State Commercial Surety Bonds & Construct Robustness + Class Codes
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

    # Legal-construct robustness slices:
    # (a) Statewide-mandatory only (contractor_scope == "Statewide")
    # (b) Excluding optional net-worth alternative NC ($175,000)
    statewide_only = [r for r in fixed_contractor if r["contractor_scope"] == "Statewide"]
    sw_c = [float(r["contractor_bond_baseline_usd"]) for r in statewide_only]
    sw_d = [float(r["dealer_bond_baseline_usd"]) for r in statewide_only]
    sw_gt = sum(1 for c, d in zip(sw_c, sw_d) if d > c)

    excl_nc = [r for r in fixed_contractor if r["state_code"] != "NC"]
    nc_c = [float(r["contractor_bond_baseline_usd"]) for r in excl_nc]
    nc_d = [float(r["dealer_bond_baseline_usd"]) for r in excl_nc]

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

    # 9. Extended Kaggle Verticals Audit (exact live dimensions)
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
            "version": f"v{release_ver}",
            "schema_version": schema_ver,
            "verified_date": "2026-12-06",
            "concept_doi": "10.5281/zenodo.24745495",
            "version_doi": "10.5281/zenodo.24917465",
            "prior_v2026_12_6_doi": "10.5281/zenodo.24890049",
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
            "dcbs_51_median": r_half_up(median(dcbs_51_rates), 2),
        },
        "statutory_adequacy": {
            "ttd_min": {"state": ttd_min_row["state_code"], "usd": float(ttd_min_row["max_weekly_ttd_exact_usd"])},
            "ttd_max": {"state": ttd_max_row["state_code"], "usd": float(ttd_max_row["max_weekly_ttd_exact_usd"])},
            "ttd_median_exact": round(median(ttd_exact), 4),
            "ttd_median": r_half_up(median(ttd_exact), 2),
            "ttd_mean_exact": round(mean(ttd_exact), 4),
            "ttd_mean": r_half_up(mean(ttd_exact), 2),
            "ttd_spread_ratio": r_half_up(max(ttd_exact) / min(ttd_exact), 2),
            "ppd_min": r_half_up(min(ppd_exact), 2),
            "ppd_median": r_half_up(median(ppd_exact), 2),
            "ppd_max": r_half_up(max(ppd_exact), 2),
            "adequacy_q2_median_pct": r_half_up(median(adeq_all), 1),
            "adequacy_q2_mean_pct": r_half_up(mean(adeq_all), 1),
            "adequacy_q2_min": {"state": adeq_min_row["state_code"], "pct": float(adeq_min_row["ttd_cap_to_bls_saww_pct"])},
            "adequacy_q2_max": {"state": adeq_max_row["state_code"], "pct": float(adeq_max_row["ttd_cap_to_bls_saww_pct"])},
            "monthly_converted_states": monthly_states,
            "spendable_states": spendable_states,
            "spendable_n": len(spendable_states),
            "gross_n": len(gross_states),
            "spendable_mean_pct": r_half_up(mean(spendable_adeq), 1),
            "spendable_median_pct": r_half_up(median(spendable_adeq), 1),
            "spendable_no_ia_mean_pct": r_half_up(mean(spendable_no_ia), 1),
            "spendable_no_ia_median_pct": r_half_up(median(spendable_no_ia), 1),
            "gross_mean_pct": r_half_up(mean(gross_adeq), 1),
            "gross_median_pct": r_half_up(median(gross_adeq), 1),
            "mann_whitney_spendable_vs_gross": mw_spendable,
            "mann_whitney_spendable_no_ia_vs_gross": mw_spendable_no_ia,
            "bureau_stats": bureau_stats,
            "all50_stats": all50_stats,
            "kruskal_wallis_adequacy_by_bureau": kw_adeq,
            "kruskal_wallis_dcbs_by_bureau": kw_dcbs,
            "ny_arm_exact_usd": float(settle_by_st["NY"]["arm_scheduled_max_usd"]),
            "cap_binding_and_timing": cap_binding_and_timing,
        },
        "qcew_panel": {
            "rows": len(qcew_rows),
            "jurisdictions": len(all_51_codes),
            "periods": len(periods_ordered),
            "saww_2019_mean": saww_2019,
            "saww_2025_mean": saww_2025,
            "cum_growth_2019_2025_pct": r_half_up(cum_wage_growth_pct, 1),
            "cagr_2019_2025_pct": r_half_up(cagr_6yr_pct, 2),
            "total_cipsea_suppressed_cells": total_cipsea,
            "cipsea_by_period": cipsea_by_period,
            "cipsea_size_selection": cipsea_size_selection,
            "period_summary": period_means,
            "q1_bonus_median_vs_2025_pct": r_half_up(median([d["pct_above_2025"] for d in q1_vs_2025]), 2),
            "q1_bonus_median_vs_q2_pct": r_half_up(median(q1_vs_q2), 2),
            "q1_bonus_top6": q1_vs_2025[:6],
            "q1_adeq_depression_top6_vs_2025": q1_adeq_top6_vs_2025,
            "q1_adeq_depression_top6_vs_q2": q1_adeq_top6_vs_q2,
            "two_sided_seasonal_bias": two_sided_seasonal_bias,
        },
        "soii_and_bridge": {
            "rows": len(soii_rows),
            "naics_total": len(soii_2025_leaf) + len(soii_2025_parent),
            "leaf_naics": len(soii_2025_leaf),
            "parent_naics": len(soii_2025_parent),
            "suppressed_cells": sup_soii,
            "non_1nf_display_rows": non_1nf_display_rows,
            "panel_fe_trc": fe_trc,
            "panel_fe_dart": fe_dart,
            "panel_fe_trc_2022_2025_excl_healthcare": fe_trc_robust_22_25_no62,
            "freq_severity_2025_ols": freq_sev_full["ols"],
            "freq_severity_2025_spearman_rho": freq_sev_full["spearman_rho"],
            "freq_severity_robustness": {
                "excl_492": freq_sev_no_492,
                "excl_492_481": freq_sev_no_492_481,
            },
            "top_5_leaf_2025": [
                {
                    "naics": r["naics_code"],
                    "title": r["industry_name"],
                    "trc": float(r["trc_rate_per_100_fte"]),
                    "dart": float(r["dart_rate_per_100_fte"]),
                    "dart_share_pct": r_half_up(float(r["dart_rate_per_100_fte"]) / float(r["trc_rate_per_100_fte"]) * 100.0, 1),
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
            "bridge_coverage_attrition": bridge_coverage_attrition,
        },
        "surety_and_class_codes": {
            "fixed_usd_contractor_states": len(fixed_contractor),
            "percentage_contractor_states": pct_contractor,
            "contractor_baseline_median_usd": r_half_up(median(c_baselines), 2),
            "contractor_baseline_mean_usd": r_half_up(mean(c_baselines), 2),
            "dealer_baseline_median_usd": r_half_up(median(d_baselines), 2),
            "dealer_gt_contractor_count": dealer_gt_contractor,
            "dealer_gt_contractor_pct": r_half_up(dealer_gt_contractor / len(fixed_contractor) * 100.0, 1),
            "dealer_to_contractor_median_ratio": r_half_up(median(ratios_d_c), 2),
            "dealer_to_contractor_mean_ratio": r_half_up(mean(ratios_d_c), 2),
            "dealer_contractor_pearson_r": r_half_up(r_d_c, 4),
            "dealer_contractor_spearman_rho": r_half_up(rho_d_c, 4),
            "robustness_statewide_mandatory": {
                "n": len(statewide_only),
                "states": sorted(r["state_code"] for r in statewide_only),
                "contractor_median_usd": r_half_up(median(sw_c), 2),
                "dealer_median_usd": r_half_up(median(sw_d), 2),
                "dealer_gt_contractor_count": sw_gt,
                "dealer_gt_contractor_pct": r_half_up(sw_gt / len(statewide_only) * 100.0, 1),
                "pearson_r": r_half_up(pearson_r(sw_c, sw_d), 4),
                "spearman_rho": r_half_up(spearman_rho(sw_c, sw_d), 4),
            },
            "robustness_excl_nc": {
                "n": len(excl_nc),
                "contractor_mean_usd": r_half_up(mean(nc_c), 2),
                "contractor_median_usd": r_half_up(median(nc_c), 2),
                "pearson_r": r_half_up(pearson_r(nc_c, nc_d), 4),
            },
            "municipal_null_board_states": municipal_null_boards,
            "tiered_contractor_states": tiered_n,
            "notary_required_states": len(notary_req),
            "notary_median_usd": r_half_up(median(notary_vals), 2),
            "notary_max_usd": r_half_up(max(notary_vals), 2),
            "class_code_median_mid": r_half_up(median(code_mids), 2),
            "class_code_mean_mid": r_half_up(mean(code_mids), 2),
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
    """Emit reproducible Booktabs Markdown tables directly from live metrics."""
    ver = m["release"]["version"]
    sver = m["release"]["schema_version"]
    md_lines = [
        f"# Reproducible Tables for Paper 1 ({ver})",
        "",
        f"## Table 1. Core Relational Dataset Inventory ({ver}, CompBond Schema {sver})",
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
        f"| **Total (11 Core Tables)** | **Tiers 1–4** | **{m['release']['core_rows']:,}** | **{m['release']['core_columns']}** | **100% Unique** | **{m['release']['declared_foreign_keys']}** | **22 SHA-256 Verified CSV + JSON Files** |"
    )

    ad = m["statutory_adequacy"]
    cc = m["concordance_tier4_vs_tier3"]
    qc = m["qcew_panel"]
    so = m["soii_and_bridge"]
    sb = m["surety_and_class_codes"]
    mw = ad["mann_whitney_spendable_vs_gross"]
    md_lines.extend(
        [
            "",
            f"## Table 2. Technical Validation & Cross-Table Empirical Benchmarks ({ver})",
            "",
            "| Validation Dimension | Sample / Scope | Live Verified Result | Epistemic Tier |",
            "| :--- | :--- | :--- | :--- |",
            f"| SHA-256 & Schema Audit | 22 files / 11 JSON Schemas | {m['release']['sha256_verified_files']}/22 digests OK; 0 PK/FK/type errors | All Tiers |",
            f"| Tier 4 vs. Tier 3 Concordance | $n = 50$ states (vs. Oregon DCBS 2024) | $r = {cc['ols']['r']:.4f}$, $\\rho = {cc['spearman_rho']:.4f}$ ($t_{{\\text{{HC3}}}} = {cc['ols']['t_hc3_slope']:.2f}$) | Tier 4 vs. Tier 3 |",
            f"| Exact-Cent Weekly TTD Cap | $n = 50$ states (active 2026) | ${ad['ttd_min']['usd']:,.2f} ({ad['ttd_min']['state']}) to ${ad['ttd_max']['usd']:,.2f} ({ad['ttd_max']['state']}); median ${ad['ttd_median']:,.2f} ({ad['ttd_spread_ratio']:.2f}×) | Tier 2 |",
            f"| 2026 Q2 SAWW Benefit Adequacy | $n = 50$ states (bonus-free Q2) | Median {ad['adequacy_q2_median_pct']:.1f}% (mean {ad['adequacy_q2_mean_pct']:.1f}%; range {ad['adequacy_q2_min']['pct']:.1f}% {ad['adequacy_q2_min']['state']} – {ad['adequacy_q2_max']['pct']:.1f}% {ad['adequacy_q2_max']['state']}) | Tier 2 ÷ Tier 1 |",
            f"| Spendable vs. Gross Wage Base | {ad['spendable_n']} Spendable vs. {ad['gross_n']} Gross states | {ad['spendable_mean_pct']:.1f}% vs. {ad['gross_mean_pct']:.1f}% (Mann–Whitney $U = {mw['U1']:.1f}$, $p_{{\\text{{exact}}}} = {mw['p_exact_permutation']:.4f}$) | Tier 2 ÷ Tier 1 |",
            f"| Bureau Cost vs. Adequacy Split | 35 NCCI / 11 Indep. / 4 Monop. | DCBS ${ad['bureau_stats']['NCCI']['dcbs_mean']:.2f}/${ad['bureau_stats']['Independent Bureau']['dcbs_mean']:.2f}/${ad['bureau_stats']['Monopolistic State Fund']['dcbs_mean']:.2f}; Adeq. {ad['bureau_stats']['NCCI']['adeq_mean']:.1f}%/{ad['bureau_stats']['Independent Bureau']['adeq_mean']:.1f}%/{ad['bureau_stats']['Monopolistic State Fund']['adeq_mean']:.1f}% | Tier 2 + Tier 3 + Tier 1 |",
            f"| BLS QCEW Panel & CIPSEA Nulls | 51 jur. × 9 periods (459 rows) | 2019–2025 CAGR {qc['cagr_2019_2025_pct']:.2f}%/yr (+{qc['cum_growth_2019_2025_pct']:.1f}%); {qc['total_cipsea_suppressed_cells']} CIPSEA cells coded `null` | Tier 1 |",
            f"| BLS Q1 Bonus Distortion | 51 jur. (2026 Q1 vs. 2025 / Q2) | Median +{qc['q1_bonus_median_vs_2025_pct']:.2f}% vs. 2025 (+{qc['q1_bonus_median_vs_q2_pct']:.2f}% vs. Q2); peak NY +{qc['q1_bonus_top6'][0]['pct_above_2025']:.2f}% | Tier 1 |",
            f"| BLS SOII 43-Leaf Injury Trend | 43 leaf NAICS × 5 yrs (215 rows) | Panel FE $\\beta = {so['panel_fe_trc']['beta_per_year']:.4f}$ TRC/yr ($p = {so['panel_fe_trc']['p_cluster']:.2e}$); 1 RSE cell `null` | Tier 1 |",
            f"| BLS SOII 2025 Freq–Severity | 43 leaf industries (2025) | $r = {so['freq_severity_2025_ols']['r']:.4f}$ ($p_{{\\text{{HC3}}}} = {so['freq_severity_2025_ols']['p_hc3_slope']:.4f}$, $\\rho = {so['freq_severity_2025_spearman_rho']:.4f}$; leverage-sensitive) | Tier 1 |",
            f"| Commercial Surety Asymmetry | 49 fixed-USD states (DE = 6% pct) | Dealer med ${sb['dealer_baseline_median_usd']:,.0f} vs. Contractor ${sb['contractor_baseline_median_usd']:,.0f} ({sb['dealer_gt_contractor_pct']:.1f}% higher; $r = {sb['dealer_contractor_pearson_r']:.4f}$) | Tier 2 |",
        ]
    )

    # Table 3: Bureau Regime Breakdown (exact half-up formatting matching DuckDB SQL)
    md_lines.extend(
        [
            "",
            "## Table 3. Statutory Actuarial Governance Comparison ($n = 50$ U.S. States)",
            "",
            "| Actuarial Governance Regime | States | Mean Oregon DCBS 2024 ($/$100) | Median DCBS ($/$100) | Mean 2026 Exact TTD ($/wk) | Mean 2026 Q2 Adequacy (%) | Median Q2 Adequacy (%) |",
            "| :--- | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    for bname, bs in ad["bureau_stats"].items():
        md_lines.append(
            f"| {bname} | {bs['n']} | ${bs['dcbs_mean']:.2f} | ${bs['dcbs_median']:.2f} | ${bs['ttd_mean']:,.2f} | {bs['adeq_mean']:.1f}% | {bs['adeq_median']:.1f}% |"
        )
    a50 = ad["all50_stats"]
    md_lines.append(
        f"| **All 50 U.S. States** | **{a50['n']}** | **${a50['dcbs_mean']:.2f}** | **${a50['dcbs_median']:.2f}** | **${a50['ttd_mean']:,.2f}** | **{a50['adeq_mean']:.1f}%** | **{a50['adeq_median']:.1f}%** |"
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
    mw = ad["mann_whitney_spendable_vs_gross"]
    mw_noia = ad["mann_whitney_spendable_no_ia_vs_gross"]

    print(f"=== COMPBOND PAPER 1 REPLICATION REPORT ({r['version']}) ===")
    print(f"Core Corpus          : {r['core_tables']} tables | {r['core_rows']} rows | {r['core_columns']} columns | {r['declared_foreign_keys']} FKs")
    print(f"SHA-256 Verification : {r['sha256_verified_files']}/22 files verified byte-identical")
    print(f"Documentation URIs   : {r['doc_uri_cells_total']} cells across {r['doc_uri_tables_count']}/11 tables")
    print(f"Tier 4 vs Tier 3     : r = {cc['ols']['r']:.4f} (R^2 = {cc['ols']['r2']:.4f}, t_HC3 = {cc['ols']['t_hc3_slope']:.3f}, p = {cc['ols']['p_hc3_slope']:.3e}) | Spearman rho = {cc['spearman_rho']:.4f}")
    print(f"Exact-Cent TTD Caps  : ${ad['ttd_min']['usd']:.2f} ({ad['ttd_min']['state']}) to ${ad['ttd_max']['usd']:.2f} ({ad['ttd_max']['state']}) | median ${ad['ttd_median']:.2f} (exact {ad['ttd_median_exact']}) | mean ${ad['ttd_mean']:.2f} ({ad['ttd_spread_ratio']:.2f}x)")
    print(f"2026 Q2 Adequacy     : median {ad['adequacy_q2_median_pct']:.1f}% | mean {ad['adequacy_q2_mean_pct']:.1f}% | range {ad['adequacy_q2_min']['pct']:.1f}% ({ad['adequacy_q2_min']['state']}) - {ad['adequacy_q2_max']['pct']:.1f}% ({ad['adequacy_q2_max']['state']})")
    print(f"Spendable vs Gross   : {ad['spendable_mean_pct']:.1f}% (n={ad['spendable_n']}, med {ad['spendable_median_pct']:.1f}%; {ad['spendable_no_ia_mean_pct']:.1f}% excl. IA) vs {ad['gross_mean_pct']:.1f}% (n={ad['gross_n']}, med {ad['gross_median_pct']:.1f}%)")
    print(f"  MW (5 vs 45)       : U={mw['U1']:.1f}, z={mw['z']:.3f}, p_asymp={mw['p_two_sided']:.4f}, p_exact={mw['p_exact_permutation']:.4f}")
    print(f"  MW excl IA (4v45)  : U={mw_noia['U1']:.1f}, z={mw_noia['z']:.3f}, p_asymp={mw_noia['p_two_sided']:.4f}, p_exact={mw_noia['p_exact_permutation']:.4f}")
    for bn, bs in ad["bureau_stats"].items():
        print(f"  Bureau {bn:23s}: n={bs['n']:2d} | DCBS mean=${bs['dcbs_mean']:.2f} (exact {bs['dcbs_mean_exact']}), med=${bs['dcbs_median']:.2f} (exact {bs['dcbs_median_exact']}) | TTD=${bs['ttd_mean']:,.2f} | Adeq mean={bs['adeq_mean']:.1f}%, med={bs['adeq_median']:.1f}%")
    print(f"  All 50             : DCBS mean=${ad['all50_stats']['dcbs_mean']:.2f}, med=${ad['all50_stats']['dcbs_median']:.2f} (exact {ad['all50_stats']['dcbs_median_exact']}) | TTD=${ad['all50_stats']['ttd_mean']:,.2f} | Adeq mean={ad['all50_stats']['adeq_mean']:.1f}%, med={ad['all50_stats']['adeq_median']:.1f}%")
    print(f"  Kruskal-Wallis     : Adeq H={ad['kruskal_wallis_adequacy_by_bureau']['H']:.3f} (p={ad['kruskal_wallis_adequacy_by_bureau']['p_value']:.4f}) | DCBS H={ad['kruskal_wallis_dcbs_by_bureau']['H']:.3f} (p={ad['kruskal_wallis_dcbs_by_bureau']['p_value']:.4f})")
    print(f"QCEW Panel & CIPSEA  : 2019->2025 +{qc['cum_growth_2019_2025_pct']:.1f}% ({qc['cagr_2019_2025_pct']:.2f}% CAGR) | {qc['total_cipsea_suppressed_cells']} CIPSEA nulls | Q1 bonus med +{qc['q1_bonus_median_vs_2025_pct']:.2f}% vs 2025 (+{qc['q1_bonus_median_vs_q2_pct']:.2f}% vs Q2)")
    print(f"  Q1 Adeq Drop vs 25 : {[(d['state_code'], d['drop_vs_2025_pp']) for d in qc['q1_adeq_depression_top6_vs_2025']]}")
    print(f"  Q1 Adeq Drop vs Q2 : {[(d['state_code'], d['drop_vs_q2_pp']) for d in qc['q1_adeq_depression_top6_vs_q2']]}")
    print(f"SOII 43-Leaf Panel   : TRC FE beta={so['panel_fe_trc']['beta_per_year']:.4f}/yr (SE={so['panel_fe_trc']['se_cluster']:.4f}, t={so['panel_fe_trc']['t_cluster']:.3f}, p={so['panel_fe_trc']['p_cluster']:.2e}) | DART FE beta={so['panel_fe_dart']['beta_per_year']:.4f}/yr (p={so['panel_fe_dart']['p_cluster']:.2e})")
    rob_fe = so["panel_fe_trc_2022_2025_excl_healthcare"]
    print(f"  FE 22-25 excl 62xx : n={rob_fe['n_entities']}, beta={rob_fe['beta_per_year']:.4f}/yr, t={rob_fe['t_cluster']:.3f}, p={rob_fe['p_cluster']:.2e}")
    print(f"  Freq-Sev (n=43)    : r={so['freq_severity_2025_ols']['r']:.4f}, t_HC3={so['freq_severity_2025_ols']['t_hc3_slope']:.3f}, p_HC3={so['freq_severity_2025_ols']['p_hc3_slope']:.4f}, rho={so['freq_severity_2025_spearman_rho']:.4f}")
    r492 = so["freq_severity_robustness"]["excl_492"]
    r492_481 = so["freq_severity_robustness"]["excl_492_481"]
    print(f"  Freq-Sev excl 492  : n={r492['n']}, r={r492['ols']['r']:.4f}, t_HC3={r492['ols']['t_hc3_slope']:.3f}, p_HC3={r492['ols']['p_hc3_slope']:.4f}")
    print(f"  Freq-Sev excl 492&481: n={r492_481['n']}, r={r492_481['ols']['r']:.4f}, t_HC3={r492_481['ols']['t_hc3_slope']:.3f}, p_HC3={r492_481['ols']['p_hc3_slope']:.4f}")
    print(f"  Top 5 Leaf 2025    : {[(t['naics'], t['trc'], t['dart_share_pct']) for t in so['top_5_leaf_2025']]}")
    sw = sb["robustness_statewide_mandatory"]
    xnc = sb["robustness_excl_nc"]
    print(f"Surety Asymmetry     : {sb['dealer_gt_contractor_count']}/{sb['fixed_usd_contractor_states']} ({sb['dealer_gt_contractor_pct']:.1f}%) dealer > contractor (med ratio {sb['dealer_to_contractor_median_ratio']:.2f}x, mean {sb['dealer_to_contractor_mean_ratio']:.2f}x, r={sb['dealer_contractor_pearson_r']:.4f}, rho={sb['dealer_contractor_spearman_rho']:.4f})")
    print(f"  Statewide (n={sw['n']})   : Contractor med=${sw['contractor_median_usd']:,.0f} vs Dealer med=${sw['dealer_median_usd']:,.0f} ({sw['dealer_gt_contractor_count']}/{sw['n']}={sw['dealer_gt_contractor_pct']:.1f}%, r={sw['pearson_r']:.4f})")
    print(f"  Excl NC (n={xnc['n']})     : Contractor mean=${r_half_up(xnc['contractor_mean_usd'], 0):,.0f} (vs ${r_half_up(sb['contractor_baseline_mean_usd'], 0):,.0f}), r={xnc['pearson_r']:.4f}")
    print(f"Vertical #3 files    : {[(f['file'], f['rows'], f['columns']) for f in metrics['extended_kaggle_verticals']['vertical_3_surety_regulatory']['files']]}")
    print(f"Outputs written      : {OUTPUT_DIR / 'paper1_metrics.json'} & {OUTPUT_DIR / 'tables_generated.md'}")

    if not args.skip_figures:
        sys.path.insert(0, str(PAPER_DIR))
        import render_figures  # noqa: E402
        render_figures.render_all(metrics, REPO_ROOT, FIGURES_DIR)


if __name__ == "__main__":
    main()
