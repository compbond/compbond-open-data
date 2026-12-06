#!/usr/bin/env python3
"""
CompBond Academic Vertical Package #2 — QA Auditor & Econometric Reproduction Script
====================================================================================
Dataset : US Workplace Safety, Wages & OSHA Injury Panel (2019-2026)
Slug    : compbond/us-workplace-safety-wages-osha-panel
DOI     : https://doi.org/10.5281/zenodo.24745495 (Concept DOI — resolves to latest release)
License : CC BY 4.0 (canonical upstream) / CC BY-SA 4.0 (Kaggle distribution)

Zero external dependencies (Python 3.9+ standard library only).
Runs a 7-point academic integrity & relational verification audit across all 4 CSV tables
(791 observations, 91 columns) and reproduces every econometric test, correlation,
OLS regression, Student-t p-value, and regional/institutional summary reported in
the dataset descriptor.

Usage:
  python3 analyze_workplace_safety_panel.py
  python3 analyze_workplace_safety_panel.py --json
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent


# ---------------------------------------------------------------------------
# Pure-Python exact statistical utilities (zero third-party dependencies)
# ---------------------------------------------------------------------------

def _betacf(a: float, b: float, x: float) -> float:
    """Lentz's continued fraction for the regularized incomplete beta function."""
    max_iter = 200
    eps = 3.0e-12
    fpmin = 1.0e-300
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, max_iter + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def betainc_reg(a: float, b: float, x: float) -> float:
    """Regularized incomplete beta function I_x(a, b)."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    bt = math.exp(
        math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
        + a * math.log(x) + b * math.log(1.0 - x)
    )
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def student_t_two_tailed_p(t_stat: float, df: float) -> float:
    """Exact two-tailed p-value for Student's t-distribution (supports continuous Satterthwaite df)."""
    if df <= 0.0:
        return float("nan")
    if math.isinf(t_stat):
        return 0.0
    x = df / (df + t_stat * t_stat)
    return betainc_reg(df / 2.0, 0.5, x)


def midranks(values: list[float]) -> list[float]:
    """Compute average (midrank) ranks for Spearman's rho with proper tie handling."""
    indexed = sorted(enumerate(values), key=lambda kv: kv[1])
    ranks = [0.0] * len(values)
    i = 0
    n = len(indexed)
    while i < n:
        j = i
        while j + 1 < n and indexed[j + 1][1] == indexed[i][1]:
            j += 1
        avg_rank = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            ranks[indexed[k][0]] = avg_rank
        i = j + 1
    return ranks


def ols_and_corr(xs: list[float], ys: list[float]) -> dict[str, float]:
    """Return n, Pearson r, R^2, OLS slope/intercept, t-stat, exact p-value, and midrank Spearman rho."""
    n = len(xs)
    assert n == len(ys) and n >= 3
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))

    r = sxy / math.sqrt(sxx * syy) if (sxx > 0 and syy > 0) else 0.0
    slope = sxy / sxx if sxx > 0 else 0.0
    intercept = my - slope * mx
    r2 = r * r
    df = n - 2
    t_r = r * math.sqrt(df / max(1e-15, 1.0 - r2)) if abs(r) < 1.0 else math.copysign(float("inf"), r)
    p_r = student_t_two_tailed_p(t_r, df)

    rx = midranks(xs)
    ry = midranks(ys)
    mrx = sum(rx) / n
    mry = sum(ry) / n
    srxx = sum((x - mrx) ** 2 for x in rx)
    sryy = sum((y - mry) ** 2 for y in ry)
    srxy = sum((x - mrx) * (y - mry) for x, y in zip(rx, ry))
    rho = srxy / math.sqrt(srxx * sryy) if (srxx > 0 and sryy > 0) else 0.0
    t_rho = rho * math.sqrt(df / max(1e-15, 1.0 - rho * rho)) if abs(rho) < 1.0 else math.copysign(float("inf"), rho)
    p_rho = student_t_two_tailed_p(t_rho, df)

    return {
        "n": n,
        "pearson_r": round(r, 4),
        "r_squared": round(r2, 4),
        "ols_slope": round(slope, 6),
        "ols_intercept": round(intercept, 4),
        "t_stat": round(t_r, 3),
        "p_value": p_r,
        "spearman_rho": round(rho, 4),
        "spearman_t": round(t_rho, 3),
        "spearman_p": p_rho,
    }


def welch_t_test(a: list[float], b: list[float]) -> dict[str, float]:
    """Two-sample Welch's t-test with Satterthwaite degrees of freedom."""
    na, nb = len(a), len(b)
    ma, mb = statistics.mean(a), statistics.mean(b)
    va = statistics.variance(a)
    vb = statistics.variance(b)
    se2 = va / na + vb / nb
    t_stat = (ma - mb) / math.sqrt(se2)
    df = (se2 * se2) / ((va / na) ** 2 / (na - 1) + (vb / nb) ** 2 / (nb - 1))
    p_val = student_t_two_tailed_p(t_stat, df)
    return {
        "n_a": na,
        "mean_a": round(ma, 2),
        "n_b": nb,
        "mean_b": round(mb, 2),
        "diff_a_minus_b": round(ma - mb, 2),
        "welch_t": round(t_stat, 3),
        "df_approx": round(df, 2),
        "p_value": p_val,
    }


def hc3_bivariate(xs: list[float], ys: list[float]) -> dict[str, float]:
    """Compute bivariate OLS with HC3 heteroskedasticity-robust SE and exact p-value."""
    base = ols_and_corr(xs, ys)
    n = len(xs)
    mx = sum(xs) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    b0, b1 = base["ols_intercept"], base["ols_slope"]
    resids = [y - (b0 + b1 * x) for x, y in zip(xs, ys)]
    h_vals = [1.0 / n + ((x - mx) ** 2) / sxx for x in xs]
    hc3_num = sum(((x - mx) ** 2) * ((e / (1.0 - h)) ** 2) for x, e, h in zip(xs, resids, h_vals))
    se_hc3 = math.sqrt(hc3_num) / sxx
    t_hc3 = b1 / se_hc3
    p_hc3 = student_t_two_tailed_p(t_hc3, float(n - 2))
    base["hc3_t"] = round(t_hc3, 3)
    base["hc3_p"] = p_hc3
    return base


def mann_whitney_u(a: list[float], b: list[float]) -> dict[str, float]:
    """Two-sample Mann-Whitney U test with tie correction."""
    from collections import Counter
    na, nb = len(a), len(b)
    comb = a + b
    rk = midranks(comb)
    u_a = sum(rk[:na]) - na * (na + 1) / 2.0
    mu = na * nb / 2.0
    n_tot = na + nb
    tc = sum(t ** 3 - t for t in Counter(comb).values())
    sigma = math.sqrt((na * nb / 12.0) * ((n_tot + 1) - tc / (n_tot * (n_tot - 1))))
    z = (u_a - mu) / sigma
    p = math.erfc(abs(z) / math.sqrt(2.0))
    return {"u_stat": round(u_a, 1), "z_stat": round(z, 3), "p_value": p}


def kruskal_wallis_3(groups: list[list[float]]) -> dict[str, float]:
    """Kruskal-Wallis H test for k=3 independent groups (chi-square df=2)."""
    vals = [x for g in groups for x in g]
    rk = midranks(vals)
    n_tot = len(vals)
    pos = 0
    h_sum = 0.0
    for g in groups:
        rs = sum(rk[pos : pos + len(g)])
        h_sum += (rs * rs) / len(g)
        pos += len(g)
    h_stat = (12.0 / (n_tot * (n_tot + 1))) * h_sum - 3.0 * (n_tot + 1)
    p_val = math.exp(-h_stat / 2.0)
    return {"h_stat": round(h_stat, 3), "df": 2, "p_value": p_val}


def load_csv(filename: str) -> list[dict[str, str]]:
    with (DATA_DIR / filename).open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def fnum(val: str) -> float | None:
    return None if val == "" else float(val)


def fmt_p(p: float) -> str:
    if p < 1e-4:
        return f"{p:.2e}"
    return f"{p:.4f}"


# ---------------------------------------------------------------------------
# Part I: 7-Point Academic Integrity & 1NF Audit
# ---------------------------------------------------------------------------

def run_qa_audit() -> dict:
    errors: list[str] = []

    # 1. Verify SHA-256 checksums
    checksum_path = DATA_DIR / "CHECKSUMS.sha256"
    expected_hashes: dict[str, str] = {}
    for line in checksum_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        digest, fname = line.split()
        expected_hashes[fname] = digest

    verified_hashes = 0
    for fname, expected in expected_hashes.items():
        actual = hashlib.sha256((DATA_DIR / fname).read_bytes()).hexdigest()
        if actual != expected:
            errors.append(f"SHA-256 mismatch for {fname}: expected {expected}, got {actual}")
        else:
            verified_hashes += 1

    # 2. Load & verify exact table dimensions
    expected_dims = {
        "bls-soii-46-naics-injury-panel-2021-2025.csv": (230, 20),
        "bls-qcew-51-jurisdiction-panel-2019-2026.csv": (459, 25),
        "state-wage-inflation-and-wc-adequacy-2019-2026.csv": (51, 30),
        "oregon-dcbs-wc-rate-ranking-2024.csv": (51, 16),
    }
    tables: dict[str, list[dict[str, str]]] = {}
    for fname, (exp_r, exp_c) in expected_dims.items():
        rows = load_csv(fname)
        tables[fname] = rows
        cols = len(rows[0]) if rows else 0
        if (len(rows), cols) != (exp_r, exp_c):
            errors.append(f"Dimension mismatch for {fname}: expected ({exp_r}, {exp_c}), got ({len(rows)}, {cols})")

    soii = tables["bls-soii-46-naics-injury-panel-2021-2025.csv"]
    qcew = tables["bls-qcew-51-jurisdiction-panel-2019-2026.csv"]
    cross = tables["state-wage-inflation-and-wc-adequacy-2019-2026.csv"]
    oregon = tables["oregon-dcbs-wc-rate-ranking-2024.csv"]

    # 3. Text hygiene & PK uniqueness
    mojibake_tokens = ("\ufffd", "Ã", "Â", "â€™", "â€”", "â€“")
    text_issues = 0
    for fname, rows in tables.items():
        raw_bytes = (DATA_DIR / fname).read_bytes()
        if b"\r\n" in raw_bytes:
            errors.append(f"CRLF detected in {fname} (expected LF)")
        for idx, r in enumerate(rows, 2):
            for k, v in r.items():
                if any(tok in v for tok in mojibake_tokens) or "!" in v:
                    text_issues += 1
                    errors.append(f"Text hygiene issue in {fname}:{idx} col {k}: {v!r}")

    pk_checks = [
        ("SOII (naics_code, year)", [(r["naics_code"], r["year"]) for r in soii]),
        ("QCEW (state_fips, period_label)", [(r["state_fips"], r["period_label"]) for r in qcew]),
        ("Cross-Section (state_fips)", [r["state_fips"] for r in cross]),
        ("Oregon DCBS (state_fips)", [r["state_fips"] for r in oregon]),
    ]
    for label, keys in pk_checks:
        if len(keys) != len(set(keys)):
            errors.append(f"Duplicate primary key in {label}")

    # 4. Cross-table 51-jurisdiction FIPS/ISO referential integrity
    fips_qcew = {(r["state_fips"], r["state_code"], r["iso_3166_2"]) for r in qcew}
    fips_cross = {(r["state_fips"], r["state_code"], r["iso_3166_2"]) for r in cross}
    fips_oregon = {(r["state_fips"], r["state_code"], r["iso_3166_2"]) for r in oregon}
    if not (len(fips_qcew) == 51 and fips_qcew == fips_cross == fips_oregon):
        errors.append("51-jurisdiction FIPS/ISO join key mismatch across Tables 2-4")

    # 5. OSHA Recordkeeping Invariant (0 <= DAFW <= DART <= TRC) + BLS suppression audit
    suppressed_soii: list[tuple[str, str, str]] = []
    for r in soii:
        trc = fnum(r["trc_rate_per_100_fte"])
        dart = fnum(r["dart_rate_per_100_fte"])
        dafw = fnum(r["dafw_rate_per_100_fte"])
        if trc is None or dart is None:
            errors.append(f"Unexpected null TRC/DART for {r['naics_code']} {r['year']}")
            continue
        if dafw is None:
            suppressed_soii.append((r["naics_code"], r["year"], r["bls_series_id_dafw"]))
        if not (0.0 <= dart <= trc + 1e-9):
            errors.append(f"OSHA invariant failed (DART > TRC): {r['naics_code']} {r['year']}")
        if dafw is not None and not (0.0 <= dafw <= dart + 1e-9):
            errors.append(f"OSHA invariant failed (DAFW > DART): {r['naics_code']} {r['year']}")
        # Verify derived shares
        sev = fnum(r["severity_share_dart_of_trc_pct"])
        exp_sev = round((dart / trc) * 100.0, 1)
        if sev is None or abs(sev - exp_sev) > 0.11:
            errors.append(f"Derived severity share mismatch: {r['naics_code']} {r['year']}")
        if dafw is not None and dart > 0:
            lw = fnum(r["lost_workday_share_dafw_of_dart_pct"])
            exp_lw = round((dafw / dart) * 100.0, 1)
            if lw is None or abs(lw - exp_lw) > 0.11:
                errors.append(f"Derived DAFW/DART share mismatch: {r['naics_code']} {r['year']}")

    # 6. BLS QCEW CIPSEA confidentiality audit
    cipsea_cols = [
        "construction_avg_weekly_wage_usd",
        "construction_yoy_wage_chg_pct",
        "construction_employment",
        "construction_wages_usd",
        "construction_payroll_share_pct",
        "construction_employment_share_pct",
    ]
    cipsea_suppressed_rows = 0
    for r in qcew:
        is_supp = r["construction_disclosure_suppressed"] == "true"
        if is_supp:
            cipsea_suppressed_rows += 1
            for col in cipsea_cols:
                if r[col] != "":
                    errors.append(f"CIPSEA suppressed row has non-empty {col}: {r['state_code']} {r['year']}")
        else:
            for col in cipsea_cols:
                if r[col] == "":
                    errors.append(f"Non-suppressed QCEW row has empty {col}: {r['state_code']} {r['year']}")

    # 7. Cross-section arithmetic, string parity & DC null-cleanliness audit
    dc_rows = [r for r in cross if r["state_code"] == "DC"]
    state_rows = [r for r in cross if r["state_code"] != "DC"]
    oregon_by_sc = {r["state_code"]: r for r in oregon}
    if len(dc_rows) != 1 or len(state_rows) != 50:
        errors.append("Cross-section must contain exactly 50 states + DC")
    leaf_rows = [r for r in soii if r["is_leaf_industry"] == "true"]
    if len(leaf_rows) != 215:
        errors.append(f"Expected 215 leaf industry-year rows (43 leaves x 5 yrs), got {len(leaf_rows)}")
    for r in cross:
        s19 = float(r["saww_2019_annual_usd"])
        s25 = float(r["saww_2025_annual_usd"])
        s26q1 = float(r["saww_2026_q1_usd"])
        s26q2 = float(r["saww_2026_q2_usd"])
        exp_cum = round(((s25 - s19) / s19) * 100.0, 2)
        exp_cagr = round((((s25 / s19) ** (1.0 / 6.0)) - 1.0) * 100.0, 2)
        if abs(float(r["saww_6yr_cum_growth_pct"]) - exp_cum) > 0.02:
            errors.append(f"6yr growth mismatch for {r['state_code']}")
        if abs(float(r["saww_6yr_cagr_pct"]) - exp_cagr) > 0.02:
            errors.append(f"6yr CAGR mismatch for {r['state_code']}")
        if r["oregon_dcbs_2024_index_usd"] != oregon_by_sc[r["state_code"]]["index_rate_per_100_payroll_usd"]:
            errors.append(f"DCBS 2-decimal format mismatch for {r['state_code']}")
        if r["state_code"] != "DC":
            ttd = float(r["max_weekly_ttd_exact_usd"])
            exp_adeq_25 = round((ttd / s25) * 100.0, 1)
            exp_adeq_26q1 = round((ttd / s26q1) * 100.0, 1)
            exp_adeq_26q2 = round((ttd / s26q2) * 100.0, 1)
            if abs(float(r["ttd_to_saww_2025_annual_pct"]) - exp_adeq_25) > 1e-6:
                errors.append(f"TTD 2025 adequacy mismatch for {r['state_code']}")
            if abs(float(r["ttd_to_saww_2026_q1_pct"]) - exp_adeq_26q1) > 1e-6:
                errors.append(f"TTD 2026 Q1 adequacy mismatch for {r['state_code']}")
            if abs(float(r["ttd_to_saww_2026_q2_pct"]) - exp_adeq_26q2) > 1e-6:
                errors.append(f"TTD 2026 Q2 adequacy mismatch for {r['state_code']}")

    return {
        "passed": len(errors) == 0,
        "errors": errors,
        "sha256_verified": f"{verified_hashes}/{len(expected_hashes)}",
        "total_rows": sum(len(v) for v in tables.values()),
        "total_columns": sum(len(v[0]) for v in tables.values()),
        "soii_bls_suppressed_cells": suppressed_soii,
        "qcew_cipsea_suppressed_rows": cipsea_suppressed_rows,
        "text_hygiene_issues": text_issues,
        "tables": tables,
    }


# ---------------------------------------------------------------------------
# Part II: Publication-Grade Econometric & Empirical Analysis
# ---------------------------------------------------------------------------

def run_econometrics(tables: dict[str, list[dict[str, str]]]) -> dict:
    soii = tables["bls-soii-46-naics-injury-panel-2021-2025.csv"]
    cross = tables["state-wage-inflation-and-wc-adequacy-2019-2026.csv"]

    # --- Module A: 46-NAICS Occupational Injury Frequency vs. Severity (2021-2025) ---
    soii_2025_all = [r for r in soii if r["year"] == "2025"]
    soii_2025_ind = [r for r in soii_2025_all if r["naics_code"] != "000000"]
    benchmark_2025 = next(r for r in soii_2025_all if r["naics_code"] == "000000")

    top10_trc = sorted(soii_2025_ind, key=lambda r: float(r["trc_rate_per_100_fte"]), reverse=True)[:10]
    bot5_trc = sorted(soii_2025_ind, key=lambda r: float(r["trc_rate_per_100_fte"]))[:5]
    top5_sev = sorted(soii_2025_ind, key=lambda r: float(r["severity_share_dart_of_trc_pct"]), reverse=True)[:5]
    bot5_sev = sorted(soii_2025_ind, key=lambda r: float(r["severity_share_dart_of_trc_pct"]))[:5]

    improved = sorted(soii_2025_ind, key=lambda r: float(r["trc_2021_to_2025_pct_change"]))[:5]
    worsened = sorted(
        [r for r in soii_2025_ind if float(r["trc_2021_to_2025_pct_change"]) > 0],
        key=lambda r: float(r["trc_2021_to_2025_pct_change"]),
        reverse=True,
    )

    by_super: dict[str, list[dict[str, str]]] = defaultdict(list)
    for r in soii_2025_ind:
        by_super[r["supersector_name"]].append(r)

    supersector_summary = []
    for sname, srows in sorted(
        by_super.items(),
        key=lambda kv: statistics.mean(float(x["trc_rate_per_100_fte"]) for x in kv[1]),
        reverse=True,
    ):
        supersector_summary.append({
            "supersector": sname,
            "n_industries": len(srows),
            "mean_trc_2025": round(statistics.mean(float(x["trc_rate_per_100_fte"]) for x in srows), 2),
            "mean_dart_2025": round(statistics.mean(float(x["dart_rate_per_100_fte"]) for x in srows), 2),
            "mean_severity_share_pct": round(statistics.mean(float(x["severity_share_dart_of_trc_pct"]) for x in srows), 1),
            "mean_5yr_trc_chg_pct": round(statistics.mean(float(x["trc_2021_to_2025_pct_change"]) for x in srows), 1),
        })

    # Frequency vs Severity Share correlation across n=45 private industries (2025)
    freq_vs_sev = ols_and_corr(
        [float(r["trc_rate_per_100_fte"]) for r in soii_2025_ind],
        [float(r["severity_share_dart_of_trc_pct"]) for r in soii_2025_ind],
    )

    # --- Module B: 51-Jurisdiction Wage Inflation & Regional Beta-Convergence (2019-2025) ---
    saww19 = [float(r["saww_2019_annual_usd"]) for r in cross]
    saww25 = [float(r["saww_2025_annual_usd"]) for r in cross]
    saww26q1 = [float(r["saww_2026_q1_usd"]) for r in cross]
    saww26q2 = [float(r["saww_2026_q2_usd"]) for r in cross]
    cum_g = [float(r["saww_6yr_cum_growth_pct"]) for r in cross]
    cagrs = [float(r["saww_6yr_cagr_pct"]) for r in cross]

    beta_convergence = ols_and_corr(
        [math.log(float(r["saww_2019_annual_usd"])) for r in cross],
        [float(r["saww_6yr_cum_growth_pct"]) for r in cross],
    )

    by_region: dict[str, list[dict[str, str]]] = defaultdict(list)
    for r in cross:
        by_region[r["census_region"]].append(r)

    region_summary = []
    for reg in ("Northeast", "Midwest", "South", "West"):
        rrows = by_region[reg]
        st_only = [x for x in rrows if x["state_code"] != "DC"]
        region_summary.append({
            "census_region": reg,
            "n_jurisdictions": len(rrows),
            "mean_saww_2019_usd": round(statistics.mean(float(x["saww_2019_annual_usd"]) for x in rrows), 1),
            "mean_saww_2025_usd": round(statistics.mean(float(x["saww_2025_annual_usd"]) for x in rrows), 1),
            "mean_6yr_growth_pct": round(statistics.mean(float(x["saww_6yr_cum_growth_pct"]) for x in rrows), 2),
            "mean_cagr_pct": round(statistics.mean(float(x["saww_6yr_cagr_pct"]) for x in rrows), 2),
            "mean_oregon_dcbs_2024_usd": round(statistics.mean(float(x["oregon_dcbs_2024_index_usd"]) for x in rrows), 2),
            "mean_ttd_adeq_2025_pct": round(statistics.mean(float(x["ttd_to_saww_2025_annual_pct"]) for x in st_only), 1),
        })

    top5_wage_growth = sorted(cross, key=lambda r: float(r["saww_6yr_cum_growth_pct"]), reverse=True)[:5]
    bot5_wage_growth = sorted(cross, key=lambda r: float(r["saww_6yr_cum_growth_pct"]))[:5]

    # --- Module C: 2024 Construction Wage Premium (n=51 Disclosed Jurisdictions) ---
    prem = [float(r["construction_wage_premium_ratio_2024"]) for r in cross]
    top5_prem = sorted(cross, key=lambda r: float(r["construction_wage_premium_ratio_2024"]), reverse=True)[:5]
    bot5_prem = sorted(cross, key=lambda r: float(r["construction_wage_premium_ratio_2024"]))[:5]
    prem_vs_saww = ols_and_corr(
        [float(r["saww_2025_annual_usd"]) for r in cross],
        prem,
    )

    # --- Module D: 50-State WC Adequacy, Rate Regimes & External Validity ---
    states = [r for r in cross if r["state_code"] != "DC"]

    ext_validity = ols_and_corr(
        [float(r["compbond_rate_multiplier"]) for r in states],
        [float(r["oregon_dcbs_2024_index_usd"]) for r in states],
    )
    h1_inflation_vs_adeq25 = ols_and_corr(
        [float(r["saww_6yr_cum_growth_pct"]) for r in states],
        [float(r["ttd_to_saww_2025_annual_pct"]) for r in states],
    )
    h1_inflation_vs_adeq26 = ols_and_corr(
        [float(r["saww_6yr_cum_growth_pct"]) for r in states],
        [float(r["ttd_to_saww_2026_q1_pct"]) for r in states],
    )
    h2_saww_level_vs_adeq25 = ols_and_corr(
        [float(r["saww_2025_annual_usd"]) for r in states],
        [float(r["ttd_to_saww_2025_annual_pct"]) for r in states],
    )
    h3_dcbs_cost_vs_adeq25 = ols_and_corr(
        [float(r["oregon_dcbs_2024_index_usd"]) for r in states],
        [float(r["ttd_to_saww_2025_annual_pct"]) for r in states],
    )

    # Institutional rating regime (bureau_type)
    by_bureau: dict[str, list[dict[str, str]]] = defaultdict(list)
    for r in states:
        by_bureau[r["bureau_type"]].append(r)

    bureau_summary = []
    for btype in ("NCCI", "Independent Bureau", "Monopolistic State Fund"):
        brows = by_bureau[btype]
        bureau_summary.append({
            "bureau_type": btype,
            "n_states": len(brows),
            "mean_oregon_dcbs_2024_usd": round(statistics.mean(float(x["oregon_dcbs_2024_index_usd"]) for x in brows), 2),
            "mean_compbond_mult": round(statistics.mean(float(x["compbond_rate_multiplier"]) for x in brows), 3),
            "mean_max_ttd_usd": round(statistics.mean(float(x["max_weekly_ttd_exact_usd"]) for x in brows), 2),
            "mean_ttd_adeq_2025_pct": round(statistics.mean(float(x["ttd_to_saww_2025_annual_pct"]) for x in brows), 1),
            "mean_saww_6yr_growth_pct": round(statistics.mean(float(x["saww_6yr_cum_growth_pct"]) for x in brows), 2),
        })

    # Statutory wage base: spendable_after_tax vs gross_aww
    spendable = [r for r in states if r["wage_base_type"] == "spendable_after_tax"]
    gross = [r for r in states if r["wage_base_type"] == "gross_aww"]
    wage_base_test = welch_t_test(
        [float(r["ttd_to_saww_2025_annual_pct"]) for r in spendable],
        [float(r["ttd_to_saww_2025_annual_pct"]) for r in gross],
    )
    wage_base_test["spendable_states"] = sorted(r["state_code"] for r in spendable)

    # Q1 bonus/seasonal distortion: (saww_2026_q1 - saww_2025_annual) / saww_2025_annual
    q1_spikes = []
    for r in cross:
        s25 = float(r["saww_2025_annual_usd"])
        s26 = float(r["saww_2026_q1_usd"])
        pct_jump = round(((s26 - s25) / s25) * 100.0, 2)
        adeq_gap = (
            round(float(r["ttd_to_saww_2025_annual_pct"]) - float(r["ttd_to_saww_2026_q1_pct"]), 1)
            if r["state_code"] != "DC"
            else None
        )
        q1_spikes.append({
            "state_code": r["state_code"],
            "state_name": r["state_name"],
            "saww_2025_usd": int(s25),
            "saww_2026_q1_usd": int(s26),
            "q1_vs_2025_pct": pct_jump,
            "adeq_compression_pp": adeq_gap,
        })
    q1_spikes_sorted = sorted(q1_spikes, key=lambda x: x["q1_vs_2025_pct"], reverse=True)

    return {
        "module_a_soii_46": {
            "benchmark_2025": {
                "trc": float(benchmark_2025["trc_rate_per_100_fte"]),
                "dart": float(benchmark_2025["dart_rate_per_100_fte"]),
                "dafw": float(benchmark_2025["dafw_rate_per_100_fte"]),
                "severity_share_pct": float(benchmark_2025["severity_share_dart_of_trc_pct"]),
                "pct_2021_to_2025": float(benchmark_2025["trc_2021_to_2025_pct_change"]),
            },
            "industries_improved_count": sum(1 for r in soii_2025_ind if float(r["trc_2021_to_2025_pct_change"]) < 0),
            "industries_flat_count": sum(1 for r in soii_2025_ind if float(r["trc_2021_to_2025_pct_change"]) == 0),
            "industries_worsened_count": len(worsened),
            "top10_trc_2025": [
                {
                    "naics": r["naics_code"],
                    "industry": r["industry_name"],
                    "trc": float(r["trc_rate_per_100_fte"]),
                    "dart": float(r["dart_rate_per_100_fte"]),
                    "dafw": float(r["dafw_rate_per_100_fte"]),
                    "sev_share_pct": float(r["severity_share_dart_of_trc_pct"]),
                    "chg_21_25_pct": float(r["trc_2021_to_2025_pct_change"]),
                }
                for r in top10_trc
            ],
            "bot5_trc_2025": [
                {
                    "naics": r["naics_code"],
                    "industry": r["industry_name"],
                    "trc": float(r["trc_rate_per_100_fte"]),
                    "dart": float(r["dart_rate_per_100_fte"]),
                    "sev_share_pct": float(r["severity_share_dart_of_trc_pct"]),
                }
                for r in bot5_trc
            ],
            "top5_severity_share_2025": [
                {
                    "naics": r["naics_code"],
                    "industry": r["industry_name"],
                    "trc": float(r["trc_rate_per_100_fte"]),
                    "dart": float(r["dart_rate_per_100_fte"]),
                    "sev_share_pct": float(r["severity_share_dart_of_trc_pct"]),
                }
                for r in top5_sev
            ],
            "bot5_severity_share_2025": [
                {
                    "naics": r["naics_code"],
                    "industry": r["industry_name"],
                    "trc": float(r["trc_rate_per_100_fte"]),
                    "dart": float(r["dart_rate_per_100_fte"]),
                    "sev_share_pct": float(r["severity_share_dart_of_trc_pct"]),
                }
                for r in bot5_sev
            ],
            "top5_improved_2021_2025": [
                {
                    "naics": r["naics_code"],
                    "industry": r["industry_name"],
                    "trc_2025": float(r["trc_rate_per_100_fte"]),
                    "chg_21_25_pct": float(r["trc_2021_to_2025_pct_change"]),
                }
                for r in improved
            ],
            "all_worsened_2021_2025": [
                {
                    "naics": r["naics_code"],
                    "industry": r["industry_name"],
                    "trc_2025": float(r["trc_rate_per_100_fte"]),
                    "chg_21_25_pct": float(r["trc_2021_to_2025_pct_change"]),
                }
                for r in worsened
            ],
            "supersector_summary": supersector_summary,
            "freq_vs_severity_share_corr": freq_vs_sev,
        },
        "module_b_wage_inflation_51": {
            "mean_saww_2019": round(statistics.mean(saww19), 1),
            "mean_saww_2025": round(statistics.mean(saww25), 1),
            "mean_saww_2026_q1": round(statistics.mean(saww26q1), 1),
            "mean_saww_2026_q2": round(statistics.mean(saww26q2), 1),
            "median_saww_2025": round(statistics.median(saww25), 1),
            "mean_6yr_cum_growth_pct": round(statistics.mean(cum_g), 2),
            "median_6yr_cum_growth_pct": round(statistics.median(cum_g), 2),
            "mean_6yr_cagr_pct": round(statistics.mean(cagrs), 2),
            "beta_convergence_ln_saww19_vs_6yr_growth": beta_convergence,
            "region_summary": region_summary,
            "top5_wage_growth": [
                {
                    "state_code": r["state_code"],
                    "state_name": r["state_name"],
                    "saww_2019": int(r["saww_2019_annual_usd"]),
                    "saww_2025": int(r["saww_2025_annual_usd"]),
                    "cum_growth_pct": float(r["saww_6yr_cum_growth_pct"]),
                    "cagr_pct": float(r["saww_6yr_cagr_pct"]),
                }
                for r in top5_wage_growth
            ],
            "bot5_wage_growth": [
                {
                    "state_code": r["state_code"],
                    "state_name": r["state_name"],
                    "saww_2019": int(r["saww_2019_annual_usd"]),
                    "saww_2025": int(r["saww_2025_annual_usd"]),
                    "cum_growth_pct": float(r["saww_6yr_cum_growth_pct"]),
                    "cagr_pct": float(r["saww_6yr_cagr_pct"]),
                }
                for r in bot5_wage_growth
            ],
        },
        "module_c_construction_premium_51": {
            "min_ratio": round(min(prem), 3),
            "median_ratio": round(statistics.median(prem), 3),
            "mean_ratio": round(statistics.mean(prem), 3),
            "max_ratio": round(max(prem), 3),
            "jurisdictions_above_1": sum(1 for x in prem if x > 1.0),
            "jurisdictions_equal_1": sum(1 for x in prem if x == 1.0),
            "jurisdictions_below_1": sum(1 for x in prem if x < 1.0),
            "premium_vs_all_industry_saww": prem_vs_saww,
            "top5_premium": [
                {
                    "state_code": r["state_code"],
                    "state_name": r["state_name"],
                    "ratio": float(r["construction_wage_premium_ratio_2024"]),
                    "con_saww_24": int(r["construction_saww_2024_usd"]),
                }
                for r in top5_prem
            ],
            "bot5_premium": [
                {
                    "state_code": r["state_code"],
                    "state_name": r["state_name"],
                    "ratio": float(r["construction_wage_premium_ratio_2024"]),
                    "con_saww_24": int(r["construction_saww_2024_usd"]),
                }
                for r in bot5_prem
            ],
        },
        "module_d_wc_adequacy_50": {
            "ttd_adeq_2025_min": min(
                ((r["state_code"], float(r["ttd_to_saww_2025_annual_pct"])) for r in states),
                key=lambda kv: kv[1],
            ),
            "ttd_adeq_2025_median": round(statistics.median(float(r["ttd_to_saww_2025_annual_pct"]) for r in states), 1),
            "ttd_adeq_2025_mean": round(statistics.mean(float(r["ttd_to_saww_2025_annual_pct"]) for r in states), 1),
            "ttd_adeq_2025_max": max(
                ((r["state_code"], float(r["ttd_to_saww_2025_annual_pct"])) for r in states),
                key=lambda kv: kv[1],
            ),
            "external_validity_compbond_vs_dcbs": ext_validity,
            "h1_wage_inflation_vs_adeq_2025": h1_inflation_vs_adeq25,
            "h1_wage_inflation_vs_adeq_2026_q1": h1_inflation_vs_adeq26,
            "h2_saww_level_vs_adeq_2025": h2_saww_level_vs_adeq25,
            "h3_dcbs_cost_vs_adeq_2025": h3_dcbs_cost_vs_adeq25,
            "h4_bureau_regime_summary": bureau_summary,
            "h5_spendable_vs_gross_welch_t": wage_base_test,
            "h6_q1_bonus_distortion_top5": q1_spikes_sorted[:5],
            "h6_q1_bonus_distortion_median_pct": round(statistics.median(x["q1_vs_2025_pct"] for x in q1_spikes), 2),
        },
        "module_e_peer_review_robustness": {
            "soii_leaves_43_freq_vs_sev_hc3": hc3_bivariate(
                [float(r["trc_rate_per_100_fte"]) for r in soii_2025_ind if r["is_leaf_industry"] == "true"],
                [float(r["severity_share_dart_of_trc_pct"]) for r in soii_2025_ind if r["is_leaf_industry"] == "true"],
            ),
            "soii_leave3out_40_freq_vs_sev_hc3": hc3_bivariate(
                [float(r["trc_rate_per_100_fte"]) for r in soii_2025_ind if r["is_leaf_industry"] == "true" and r["naics_code"] not in ("492", "481", "6221")],
                [float(r["severity_share_dart_of_trc_pct"]) for r in soii_2025_ind if r["is_leaf_industry"] == "true" and r["naics_code"] not in ("492", "481", "6221")],
            ),
            "panel_fe_43_leaves_trc_trend": (lambda by_c: (lambda slopes: (lambda b, se: {
                "n_obs": len(slopes) * 5, "n_clusters": len(slopes),
                "beta_per_year": round(b, 4), "cluster_se": round(se, 4),
                "t_stat": round(b / se, 3), "p_value": student_t_two_tailed_p(b / se, float(len(slopes) - 1)),
            })(sum(slopes) / len(slopes), math.sqrt(statistics.variance(slopes) / len(slopes))))(
                [sum((yr - 2023.0) * (val - sum(v for _, v in pts) / 5.0) for yr, val in pts) / 10.0 for pts in by_c.values()]
            ))({code: [(int(r["year"]), float(r["trc_rate_per_100_fte"])) for r in soii if r["naics_code"] == code] for code in sorted({r["naics_code"] for r in soii if r["is_leaf_industry"] == "true"})}),
            "panel_fe_43_leaves_dart_trend": (lambda by_c: (lambda slopes: (lambda b, se: {
                "n_obs": len(slopes) * 5, "n_clusters": len(slopes),
                "beta_per_year": round(b, 4), "cluster_se": round(se, 4),
                "t_stat": round(b / se, 3), "p_value": student_t_two_tailed_p(b / se, float(len(slopes) - 1)),
            })(sum(slopes) / len(slopes), math.sqrt(statistics.variance(slopes) / len(slopes))))(
                [sum((yr - 2023.0) * (val - sum(v for _, v in pts) / 5.0) for yr, val in pts) / 10.0 for pts in by_c.values()]
            ))({code: [(int(r["year"]), float(r["dart_rate_per_100_fte"])) for r in soii if r["naics_code"] == code] for code in sorted({r["naics_code"] for r in soii if r["is_leaf_industry"] == "true"})}),
            "construction_premium_50_states_excl_dc_hc3": hc3_bivariate(
                [float(r["saww_2025_annual_usd"]) for r in states],
                [float(r["construction_wage_premium_ratio_2024"]) for r in states],
            ),
            "spendable_vs_gross_mwu": mann_whitney_u(
                [float(r["ttd_to_saww_2025_annual_pct"]) for r in spendable],
                [float(r["ttd_to_saww_2025_annual_pct"]) for r in gross],
            ),
            "spendable_vs_gross_excl_ia_welch": welch_t_test(
                [float(r["ttd_to_saww_2025_annual_pct"]) for r in spendable if r["state_code"] != "IA"],
                [float(r["ttd_to_saww_2025_annual_pct"]) for r in gross],
            ),
            "bureau_regimes_kruskal_wallis": kruskal_wallis_3([
                [float(r["ttd_to_saww_2025_annual_pct"]) for r in by_bureau["Monopolistic State Fund"]],
                [float(r["ttd_to_saww_2025_annual_pct"]) for r in by_bureau["NCCI"]],
                [float(r["ttd_to_saww_2025_annual_pct"]) for r in by_bureau["Independent Bureau"]],
            ]),
        },
    }


def print_report(qa: dict, econ: dict) -> None:
    print("=" * 78)
    print("COMPBOND VERTICAL #2 — ACADEMIC QA & ECONOMETRIC REPRODUCTION REPORT")
    print("=" * 78)
    print(f"QA Status           : {'PASS (7/7 checks)' if qa['passed'] else 'FAIL'}")
    print(f"SHA-256 Verified    : {qa['sha256_verified']} CSVs")
    print(f"Panel Dimensions    : {qa['total_rows']} rows x {qa['total_columns']} documented columns (4 tables)")
    print(f"BLS SOII Suppressed : {len(qa['soii_bls_suppressed_cells'])} cell(s) -> {qa['soii_bls_suppressed_cells']}")
    print(f"BLS QCEW CIPSEA 'N' : {qa['qcew_cipsea_suppressed_rows']} row(s) coded null cleanly")
    print(f"Text/Encoding Issues: {qa['text_hygiene_issues']}")
    if qa["errors"]:
        for e in qa["errors"]:
            print(f"  [ERROR] {e}")
        return

    ma = econ["module_a_soii_46"]
    print("\n--- MODULE A: 46-NAICS OSHA INJURY FREQUENCY vs. SEVERITY (2021-2025) ---")
    b = ma["benchmark_2025"]
    print(f"U.S. All Private Benchmark (2025): TRC={b['trc']}, DART={b['dart']}, DAFW={b['dafw']} "
          f"(DART/TRC={b['severity_share_pct']}%, 2021->2025={b['pct_2021_to_2025']:+.1f}%)")
    print(f"5-Yr Direction across 45 NAICS   : {ma['industries_improved_count']} improved | "
          f"{ma['industries_flat_count']} flat | {ma['industries_worsened_count']} worsened")
    print("Top 10 Highest TRC (2025):")
    for x in ma["top10_trc_2025"]:
        print(f"  NAICS {x['naics']:<6} | TRC {x['trc']:>4.1f} | DART {x['dart']:>4.1f} | "
              f"DART/TRC {x['sev_share_pct']:>5.1f}% | 21-25 {x['chg_21_25_pct']:>+6.1f}% | {x['industry']}")
    print("Top 5 Highest Disabling Severity Share (DART / TRC, 2025):")
    for x in ma["top5_severity_share_2025"]:
        print(f"  NAICS {x['naics']:<6} | DART/TRC {x['sev_share_pct']:>5.1f}% (TRC {x['trc']:.1f}, DART {x['dart']:.1f}) | {x['industry']}")
    print("Top 5 Safety Improvers (2021 -> 2025 TRC % change):")
    for x in ma["top5_improved_2021_2025"]:
        print(f"  NAICS {x['naics']:<6} | {x['chg_21_25_pct']:>+6.1f}% (2025 TRC {x['trc_2025']:.1f}) | {x['industry']}")
    print("All Industries with Rising TRC (2021 -> 2025):")
    for x in ma["all_worsened_2021_2025"]:
        print(f"  NAICS {x['naics']:<6} | {x['chg_21_25_pct']:>+6.1f}% (2025 TRC {x['trc_2025']:.1f}) | {x['industry']}")
    c = ma["freq_vs_severity_share_corr"]
    print(f"Frequency vs Severity Share (n={c['n']}): r={c['pearson_r']}, rho={c['spearman_rho']}, "
          f"t={c['t_stat']}, p={fmt_p(c['p_value'])}")
    print("Supersector Averages (2025):")
    for s in ma["supersector_summary"]:
        print(f"  {s['supersector']:<38} (n={s['n_industries']:>2}): TRC={s['mean_trc_2025']:>4.2f}, "
              f"DART={s['mean_dart_2025']:>4.2f}, Sev={s['mean_severity_share_pct']:>5.1f}%, 5yr={s['mean_5yr_trc_chg_pct']:>+5.1f}%")

    mb = econ["module_b_wage_inflation_51"]
    print("\n--- MODULE B: 51-JURISDICTION WAGE INFLATION & BETA-CONVERGENCE (2019-2025) ---")
    print(f"Mean SAWW: ${mb['mean_saww_2019']:.1f} (2019) -> ${mb['mean_saww_2025']:.1f} (2025) -> "
          f"${mb['mean_saww_2026_q1']:.1f} (2026 Q1) -> ${mb['mean_saww_2026_q2']:.1f} (2026 Q2) | "
          f"Mean 6yr={mb['mean_6yr_cum_growth_pct']}% (CAGR {mb['mean_6yr_cagr_pct']}%)")
    bc = mb["beta_convergence_ln_saww19_vs_6yr_growth"]
    print(f"Beta-Convergence [ln(SAWW_2019) -> 6yr growth %] (n={bc['n']}): "
          f"r={bc['pearson_r']}, rho={bc['spearman_rho']}, slope={bc['ols_slope']:.2f}, t={bc['t_stat']}, p={fmt_p(bc['p_value'])}")
    print("Regional Summary:")
    for r in mb["region_summary"]:
        print(f"  {r['census_region']:<10} (n={r['n_jurisdictions']:>2}): 2019=${r['mean_saww_2019_usd']:>6.1f} -> "
              f"2025=${r['mean_saww_2025_usd']:>6.1f} (+{r['mean_6yr_growth_pct']:.2f}%, CAGR {r['mean_cagr_pct']:.2f}%) | "
              f"DCBS=${r['mean_oregon_dcbs_2024_usd']:.2f} | TTD Adeq={r['mean_ttd_adeq_2025_pct']:.1f}%")
    print("Top 5 Fastest Wage Growth (2019-2025):", [(x["state_code"], f"+{x['cum_growth_pct']}%") for x in mb["top5_wage_growth"]])
    print("Bottom 5 Slowest Wage Growth (2019-2025):", [(x["state_code"], f"+{x['cum_growth_pct']}%") for x in mb["bot5_wage_growth"]])

    mc = econ["module_c_construction_premium_51"]
    print("\n--- MODULE C: 2024 CONSTRUCTION WAGE PREMIUM (n=51) ---")
    print(f"Ratio (Construction SAWW / All-Industry SAWW): min={mc['min_ratio']}x, median={mc['median_ratio']}x, "
          f"mean={mc['mean_ratio']}x, max={mc['max_ratio']}x ({mc['jurisdictions_above_1']} >1.0x, "
          f"{mc['jurisdictions_equal_1']} =1.0x, {mc['jurisdictions_below_1']} <1.0x)")
    cp = mc["premium_vs_all_industry_saww"]
    print(f"Premium vs All-Industry SAWW (n={cp['n']}): r={cp['pearson_r']}, rho={cp['spearman_rho']}, "
          f"t={cp['t_stat']}, p={fmt_p(cp['p_value'])}")
    print("Top 5 Premium:", [(x["state_code"], f"{x['ratio']}x (${x['con_saww_24']}/wk)") for x in mc["top5_premium"]])
    print("Bottom 5 Premium:", [(x["state_code"], f"{x['ratio']}x (${x['con_saww_24']}/wk)") for x in mc["bot5_premium"]])

    md = econ["module_d_wc_adequacy_50"]
    print("\n--- MODULE D: 50-STATE WC ADEQUACY, REGIMES & EXTERNAL VALIDITY (n=50) ---")
    print(f"TTD Adequacy vs 2025 Annual SAWW: min={md['ttd_adeq_2025_min']}, median={md['ttd_adeq_2025_median']}%, "
          f"mean={md['ttd_adeq_2025_mean']}%, max={md['ttd_adeq_2025_max']}")
    for label, key in [
        ("External Validity (CompBond vs Oregon DCBS)", "external_validity_compbond_vs_dcbs"),
        ("H1a: 6yr Wage Inflation -> 2025 Annual Adequacy", "h1_wage_inflation_vs_adeq_2025"),
        ("H1b: 6yr Wage Inflation -> 2026 Q1 Adequacy", "h1_wage_inflation_vs_adeq_2026_q1"),
        ("H2 : 2025 SAWW Level -> 2025 Annual Adequacy", "h2_saww_level_vs_adeq_2025"),
        ("H3 : Oregon DCBS Rate -> 2025 Annual Adequacy", "h3_dcbs_cost_vs_adeq_2025"),
    ]:
        s = md[key]
        print(f"  {label:<48}: r={s['pearson_r']:+.4f}, rho={s['spearman_rho']:+.4f}, "
              f"R^2={s['r_squared']:.4f}, t={s['t_stat']:+.3f}, p={fmt_p(s['p_value'])}")

    print("H4: Institutional Rating Regime (bureau_type):")
    for b in md["h4_bureau_regime_summary"]:
        print(f"  {b['bureau_type']:<24} (n={b['n_states']:>2}): DCBS=${b['mean_oregon_dcbs_2024_usd']:.2f}, "
              f"Mult={b['mean_compbond_mult']:.3f}, TTD=${b['mean_max_ttd_usd']:.2f}, "
              f"Adeq25={b['mean_ttd_adeq_2025_pct']:.1f}%, 6yrWage=+{b['mean_saww_6yr_growth_pct']:.2f}%")

    wb = md["h5_spendable_vs_gross_welch_t"]
    print(f"H5: Spendable ({wb['n_a']} states: {wb['spendable_states']}) vs Gross AWW ({wb['n_b']} states): "
          f"{wb['mean_a']}% vs {wb['mean_b']}% (diff={wb['diff_a_minus_b']:+.2f} pp, "
          f"Welch t={wb['welch_t']}, df={wb['df_approx']}, p={fmt_p(wb['p_value'])})")

    print(f"H6: Q1 Bonus/Seasonal Spike (median +{md['h6_q1_bonus_distortion_median_pct']}% vs 2025 annual):")
    for x in md["h6_q1_bonus_distortion_top5"]:
        print(f"  {x['state_code']} ({x['state_name']}): ${x['saww_2025_usd']} -> ${x['saww_2026_q1_usd']} "
              f"(+{x['q1_vs_2025_pct']}%, TTD adeq shift={x['adeq_compression_pp']} pp)")

    me = econ["module_e_peer_review_robustness"]
    print("\n--- MODULE E: PEER-REVIEW ROBUSTNESS, PANEL FE & SENSITIVITY SUITE ---")
    l43 = me["soii_leaves_43_freq_vs_sev_hc3"]
    l40 = me["soii_leave3out_40_freq_vs_sev_hc3"]
    print(f"  Non-overlapping 43 NAICS leaves (excl. 238, 2381): r={l43['pearson_r']:+.4f}, HC3 t={l43['hc3_t']:+.3f} (p={fmt_p(l43['hc3_p'])})")
    print(f"  Leave-3-Out 40 NAICS (excl. 492, 481, 6221)      : r={l40['pearson_r']:+.4f}, HC3 t={l40['hc3_t']:+.3f} (p={fmt_p(l40['hc3_p'])})")
    fet = me["panel_fe_43_leaves_trc_trend"]
    fed = me["panel_fe_43_leaves_dart_trend"]
    print(f"  Within-Industry Panel FE Trend (TRC, N={fet['n_obs']}, G={fet['n_clusters']}): beta={fet['beta_per_year']:+.4f}/yr (cluster SE={fet['cluster_se']}, t={fet['t_stat']:+.3f}, p={fmt_p(fet['p_value'])})")
    print(f"  Within-Industry Panel FE Trend (DART, N={fed['n_obs']}, G={fed['n_clusters']}): beta={fed['beta_per_year']:+.4f}/yr (cluster SE={fed['cluster_se']}, t={fed['t_stat']:+.3f}, p={fmt_p(fed['p_value'])})")
    c50 = me["construction_premium_50_states_excl_dc_hc3"]
    print(f"  Construction Wage Premium (50 states excl. DC)   : r={c50['pearson_r']:+.4f}, HC3 t={c50['hc3_t']:+.3f} (p={fmt_p(c50['hc3_p'])})")
    mwu = me["spendable_vs_gross_mwu"]
    wia = me["spendable_vs_gross_excl_ia_welch"]
    kw = me["bureau_regimes_kruskal_wallis"]
    print(f"  Spendable vs Gross (Mann-Whitney U, n=50)        : U={mwu['u_stat']}, z={mwu['z_stat']:+.3f}, p={fmt_p(mwu['p_value'])}")
    print(f"  Spendable vs Gross (excl. IA 199.1%, n=49 Welch) : {wia['mean_a']}% vs {wia['mean_b']}% (diff={wia['diff_a_minus_b']:+.2f} pp, t={wia['welch_t']}, df={wia['df_approx']}, p={fmt_p(wia['p_value'])})")
    print(f"  Rating Regimes (Kruskal-Wallis H, n=50)          : H={kw['h_stat']}, df={kw['df']}, p={fmt_p(kw['p_value'])}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify QA and reproduce econometric findings for CompBond Vertical #2.")
    parser.add_argument("--json", action="store_true", help="Emit full QA + econometric results as JSON.")
    args = parser.parse_args()

    qa = run_qa_audit()
    if not qa["passed"]:
        if args.json:
            out = {k: v for k, v in qa.items() if k != "tables"}
            print(json.dumps(out, indent=2))
        else:
            print_report(qa, {})
        return 1

    econ = run_econometrics(qa["tables"])
    if args.json:
        out = {
            "qa": {k: v for k, v in qa.items() if k != "tables"},
            "econometrics": econ,
        }
        print(json.dumps(out, indent=2))
    else:
        print_report(qa, econ)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
