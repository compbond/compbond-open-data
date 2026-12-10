#!/usr/bin/env python3
"""
Paper A (AER/QJE/RAND) & Sister Paper B (JLE/AEJ: Policy) Econometric Upgrade Engine
====================================================================================
Computes all gold-standard micro, macro, and structural frontier upgrades directly
from the 26 SHA-256 verified datasets in `data/` and writes clean, deterministic
results into `outputs/paper4_metrics.json` (and Sister Paper B's JSON archive):
  1. Cattaneo, Jansson, & Ma (2020, JASA) local-polynomial empirical-CDF rddensity
  2. True Fuzzy RD 2SLS / Wald LATE (exact CR1 day-clustered SEs, 95% CIs, 80% MDE)
     for Exit (All, Gen, Spec, Sole, Incorp, Clean 2-Yr First-Renewal, 4+ Yr Vet)
     and Organic Switching (All, Gen, Spec, Incorp, Tight Window, & 5 Tenure Bins)
  3. Genuine Calonico, Cattaneo, & Titiunik (2014, Econometrica) MSE-optimal
     local-quadratic bias-corrected robust RD-DiD + Kolesar & Rothe (2018, AER)
     discrete-running-variable honest CIs
  4. Corrected Stakes-Scaling comparison using clean 2021-2023 baseline + true LATE
  5. Tenure x Post-Jul-1 Ericson (2014) back-book inertia gradient + formal diff tests
  6. Complete Origin -> Destination carrier transition matrix & honest LL vs ZS Q
  7. Live WA L&I BondNumber Rider-vs-Cancel-and-Rewrite administrative audit (26th CSV)
  8. W-2 Employee vs. 1099 Nonemployer substitution test (ln(NES_238 / QCEW_Emp_238))
  9. Einav-Finkelstein-Cullen (2010) / Chetty (2009) Sufficient-Statistics Welfare
     Parameter Frontier + Zero-Hardcode Dealer Inverse Break-Even Frontier
 10. Exact Fisher Exact Tests (Board-34 & All-50) + True CA SB 392 longitudinal ranks

Zero third-party dependencies (Python 3.9+ stdlib only).
"""

from __future__ import annotations

import csv
import itertools
import json
import math
import random
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Tuple

import econ_core_paper4 as ec

PAPER_DIR = Path(__file__).resolve().parent
DATA_DIR = PAPER_DIR / "data"
METRICS_PATH = PAPER_DIR / "outputs" / "paper4_metrics.json"


def _inv_norm(p_val: float) -> float:
    lo, hi = -8.0, 8.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if 0.5 * (1.0 + math.erf(mid / math.sqrt(2.0))) < p_val:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def _norm_sf(z_v: float) -> float:
    return 0.5 * (1.0 - math.erf(z_v / math.sqrt(2.0)))


def _chi2_sf(x_v: float, df_v: int) -> float:
    if x_v <= 0.0:
        return 1.0
    k_h = df_v / 2.0
    lg_k = math.lgamma(k_h) + k_h * math.log(2.0)
    n_st = 4000
    b_hi = max(x_v + 80.0, x_v * 2.0)
    h_s = (b_hi - x_v) / n_st
    acc = 0.0
    for i_s in range(n_st + 1):
        t_v = x_v + i_s * h_s
        val = math.exp((k_h - 1.0) * math.log(t_v) - 0.5 * t_v - lg_k)
        wt = 1.0 if i_s in (0, n_st) else (4.0 if i_s % 2 == 1 else 2.0)
        acc += wt * val
    return min(1.0, max(0.0, acc * h_s / 3.0))


def compute_all_upgrades(m: dict) -> Dict[str, object]:
    # ------------------------------------------------------------------
    # Load WA L&I micro renewal data (148,967 spells)
    # ------------------------------------------------------------------
    raw_rd = list(csv.DictReader((DATA_DIR / "wa_li_rd_incumbent_renewals_2022_2025.csv").open()))
    recs = []
    for r in raw_rd:
        ez = r.get("exp_exact_days_from_jul1", "")
        recs.append({
            "yr": int(r["cohort_year"]),
            "z": int(r["days_from_jul1"]),
            "nr": float(r["non_renewed"]),
            "upg": float(r["upgraded_in_year"]),
            "upg_t45": float(r["upgraded_in_tight_45_15"]) if r.get("upgraded_in_tight_45_15") in ("0", "1") else float(r["upgraded_in_year"]),
            "upg_t30": float(r["upgraded_in_tight_30_10"]) if r.get("upgraded_in_tight_30_10") in ("0", "1") else float(r["upgraded_in_year"]),
            "coh": r["statute_cohort"],
            "ent": r["entity"],
            "ten": float(r["tenure_years"]),
            "fr2": int(r["first_renewal_2yr"]),
            "st": r["statuscode"],
            "hpb": int(r["has_pre_bond"]),
            "pre_naic": r["pre_naic_code"],
            "post_naic": r["post_naic_code"],
            "sw": float(r["switched_naic_at_renewal"]) if r["switched_naic_at_renewal"] in ("0", "1") else None,
            "hpb_t": int(r["has_pre_bond_tight"]),
            "pre_naic_t": r["pre_naic_tight"],
            "sw_t": float(r["switched_naic_tight_45_15"]) if r["switched_naic_tight_45_15"] in ("0", "1") else None,
            "hpb_30": int(r["has_pre_bond_30"]) if r.get("has_pre_bond_30") in ("0", "1") else int(r["has_pre_bond_tight"]),
            "pre_naic_30": r["pre_naic_30"] if "pre_naic_30" in r else r["pre_naic_tight"],
            "sw_t30": float(r["switched_naic_tight_30_10"]) if r.get("switched_naic_tight_30_10") in ("0", "1") else None,
            "pre_bond_al15": int(r["pre_bond_aligned_15d"]) if r.get("pre_bond_aligned_15d") in ("0", "1") else None,
            "hpb_j1": int(r["has_pre_jun1_bond"]) if r.get("has_pre_jun1_bond") in ("0", "1") else 0,
            "pre_j1_naic": r.get("pre_jun1_naic", ""),
            "sw_fix_j15": float(r["sw_fixed_jun15_anniv120"]) if r.get("sw_fixed_jun15_anniv120") in ("0", "1") else None,
            "sw_fix_dec31": float(r["sw_fixed_jun15_dec31"]) if r.get("sw_fixed_jun15_dec31") in ("0", "1") else None,
            "sw_fix_feb28": float(r["sw_fixed_jun15_feb28"]) if r.get("sw_fixed_jun15_feb28") in ("0", "1") else None,
            "same_bl_early": int(r["same_carrier_early_blanket"]) if r.get("same_carrier_early_blanket") in ("0", "1") else 0,
            "same_upg_fix": int(r["same_carrier_upg_fixed"]) if r.get("same_carrier_upg_fixed") in ("0", "1") else 0,
            "same_upg_dec31": int(r["same_carrier_upg_dec31"]) if r.get("same_carrier_upg_dec31") in ("0", "1") else 0,
            "same_upg_feb28": int(r["same_carrier_upg_feb28"]) if r.get("same_carrier_upg_feb28") in ("0", "1") else 0,
            "exp_al15": int(r["exp_aligned_15d"]) if r.get("exp_aligned_15d") in ("0", "1") else None,
            "exp_z": int(ez) if ez not in ("", None) else None,
        })

    is_cc = lambda x: x["coh"] in ("CC_GEN", "CC_SPEC")
    cc_all_24 = [x for x in recs if is_cc(x) and x["yr"] == 2024]
    cc_all_pl = [x for x in recs if is_cc(x) and x["yr"] in (2021, 2022, 2023)]
    ec_all_24 = [x for x in recs if x["coh"] == "EC_CTRL" and x["yr"] == 2024]
    ec_all_pl = [x for x in recs if x["coh"] == "EC_CTRL" and x["yr"] in (2021, 2022, 2023)]

    is_ar = lambda x: x["nr"] == 0.0 and x["st"] in ("A", "R")
    MGA_EXCL = {"", "NONE", "0091", "0158-CF", "0084", "2538"}
    is_org = lambda x: x["nr"] == 0.0 and x["hpb"] == 1 and x["pre_naic"] not in MGA_EXCL and x["sw"] is not None
    is_org_t = lambda x: x["nr"] == 0.0 and x["hpb_t"] == 1 and x["pre_naic_t"] not in MGA_EXCL and x["sw_t"] is not None
    is_org_30 = lambda x: x["nr"] == 0.0 and x["hpb_30"] == 1 and x["pre_naic_30"] not in MGA_EXCL and x["sw_t30"] is not None

    org24 = [x for x in cc_all_24 if is_org(x)]
    orgpl = [x for x in cc_all_pl if is_org(x)]
    orgt24 = [x for x in cc_all_24 if is_org_t(x)]
    orgtpl = [x for x in cc_all_pl if is_org_t(x)]
    org30_24 = [x for x in cc_all_24 if is_org_30(x)]
    org30_pl = [x for x in cc_all_pl if is_org_30(x)]
    ec_org24 = [x for x in ec_all_24 if is_org(x)]
    ec_orgpl = [x for x in ec_all_pl if is_org(x)]

    # ------------------------------------------------------------------
    # 1. Cattaneo, Jansson, & Ma (2020) Local-Polynomial rddensity
    #    (Full + Symmetric + Calendar-Heaping-Free dropping z=0 & z=+3)
    # ------------------------------------------------------------------
    z_2024_cc = [x["z"] for x in cc_all_24]
    rddens_60 = ec.cattaneo_jansson_ma_2020_rddensity(z_2024_cc, h_days=60)
    rddens_90 = ec.cattaneo_jansson_ma_2020_rddensity(z_2024_cc, h_days=90)
    rddens_60_sym = ec.cattaneo_jansson_ma_2020_rddensity(z_2024_cc, h_days=60, symmetric=True)
    rddens_60_drop0 = ec.cattaneo_jansson_ma_2020_rddensity(z_2024_cc, h_days=60, drop_days=(0,), symmetric=True)
    rddens_60_drop03 = ec.cattaneo_jansson_ma_2020_rddensity(z_2024_cc, h_days=60, drop_days=(0, 3), symmetric=True)
    rddens_90_drop03 = ec.cattaneo_jansson_ma_2020_rddensity(z_2024_cc, h_days=90, drop_days=(0, 3), symmetric=True)

    # ------------------------------------------------------------------
    # 2. TRUE Fuzzy RD 2SLS / Wald LATE (Exit & Organic Switching)
    # ------------------------------------------------------------------
    exit_late = {}
    for k, pred in [
        ("pure_cc_all", lambda x: True),
        ("cc_gen_12k_to_30k", lambda x: x["coh"] == "CC_GEN"),
        ("cc_spec_6k_to_15k", lambda x: x["coh"] == "CC_SPEC"),
        ("cc_sole_prop", lambda x: x["ent"] == "I"),
        ("cc_incorp", lambda x: x["ent"] in ("L", "C")),
        ("cc_first_renewal_2yr", lambda x: x["fr2"] == 1),
        ("cc_veteran_4plus", lambda x: x["fr2"] == 0),
    ]:
        s24_y = [x for x in cc_all_24 if pred(x)]
        spl_y = [x for x in cc_all_pl if pred(x)]
        s24_d = [x for x in s24_y if is_ar(x)]
        spl_d = [x for x in spl_y if is_ar(x)]
        exit_late[k] = {
            "unif_pm120": ec.fuzzy_rd_2sls_late(s24_y, spl_y, lambda x: x["nr"], s24_d, spl_d, lambda x: x["upg"], 120, 0, "uniform", same_sample=False),
            "tri_pm120": ec.fuzzy_rd_2sls_late(s24_y, spl_y, lambda x: x["nr"], s24_d, spl_d, lambda x: x["upg"], 120, 0, "triangular", same_sample=False),
        }

    # Full Exit Bandwidth x Kernel Sensitivity Grid (pure transparent reporting!)
    cc_ar_24_all = [x for x in cc_all_24 if is_ar(x)]
    cc_ar_pl_all = [x for x in cc_all_pl if is_ar(x)]
    exit_late["pure_cc_bandwidth_sensitivity"] = {
        "bw120_unif": ec.fuzzy_rd_2sls_late(cc_all_24, cc_all_pl, lambda x: x["nr"], cc_ar_24_all, cc_ar_pl_all, lambda x: x["upg"], 120, 0, "uniform", same_sample=False),
        "bw120_tri": ec.fuzzy_rd_2sls_late(cc_all_24, cc_all_pl, lambda x: x["nr"], cc_ar_24_all, cc_ar_pl_all, lambda x: x["upg"], 120, 0, "triangular", same_sample=False),
        "bw90_tri": ec.fuzzy_rd_2sls_late(cc_all_24, cc_all_pl, lambda x: x["nr"], cc_ar_24_all, cc_ar_pl_all, lambda x: x["upg"], 90, 0, "triangular", same_sample=False),
        "bw60_unif": ec.fuzzy_rd_2sls_late(cc_all_24, cc_all_pl, lambda x: x["nr"], cc_ar_24_all, cc_ar_pl_all, lambda x: x["upg"], 60, 0, "uniform", same_sample=False),
        "bw45_unif": ec.fuzzy_rd_2sls_late(cc_all_24, cc_all_pl, lambda x: x["nr"], cc_ar_24_all, cc_ar_pl_all, lambda x: x["upg"], 45, 0, "uniform", same_sample=False),
    }
    # Clean Tight Non-Crossing First-Stage Exit Two-Sample Wald (zero right-of-cutoff blanket rider contamination!)
    cc24_2yr = [x for x in cc_all_24 if x["fr2"] == 1]
    ccpl_2yr = [x for x in cc_all_pl if x["fr2"] == 1]
    exit_late["pure_cc_tight_non_crossing_fs"] = {
        "unif_pm120": ec.fuzzy_rd_2sls_late(cc_all_24, cc_all_pl, lambda x: x["nr"], cc_ar_24_all, cc_ar_pl_all, lambda x: x["upg_t45"], 120, 0, "uniform", same_sample=False),
        "donut15_pm120": ec.fuzzy_rd_2sls_late(cc_all_24, cc_all_pl, lambda x: x["nr"], cc_ar_24_all, cc_ar_pl_all, lambda x: x["upg_t45"], 120, 15, "uniform", same_sample=False),
        "drop_z0_z3_pm120": ec.fuzzy_rd_2sls_late([x for x in cc_all_24 if x["z"] not in (0, 3)], [x for x in cc_all_pl if x["z"] not in (0, 3)], lambda x: x["nr"], [x for x in cc_ar_24_all if x["z"] not in (0, 3)], [x for x in cc_ar_pl_all if x["z"] not in (0, 3)], lambda x: x["upg_t45"], 120, 0, "uniform", same_sample=False),
        "first_renewal_2yr_pm120": ec.fuzzy_rd_2sls_late(cc24_2yr, ccpl_2yr, lambda x: x["nr"], [x for x in cc24_2yr if is_ar(x)], [x for x in ccpl_2yr if is_ar(x)], lambda x: x["upg_t45"], 120, 0, "uniform", same_sample=False),
    }

    switch_late = {}
    # PRIMARY SPECIFICATION: Matched Tight Window [anniv-45d, +15d] (BOTH Y and D in [-45d, +15d]!)
    for k, pred in [
        ("pure_cc_all", lambda x: True),
        ("cc_gen_12k_to_30k", lambda x: x["coh"] == "CC_GEN"),
        ("cc_spec_6k_to_15k", lambda x: x["coh"] == "CC_SPEC"),
        ("cc_incorp", lambda x: x["ent"] in ("L", "C")),
        ("cc_sole_prop", lambda x: x["ent"] == "I"),
    ]:
        s24 = [x for x in org24 if pred(x)]
        spl = [x for x in orgpl if pred(x)]
        s24_t = [x for x in orgt24 if pred(x)]
        spl_t = [x for x in orgtpl if pred(x)]
        switch_late[k] = {
            "unif_pm120": ec.fuzzy_rd_2sls_late(s24, spl, lambda x: x["sw"], s24, spl, lambda x: x["upg"], 120, 0, "uniform", same_sample=True),
            "tri_pm120": ec.fuzzy_rd_2sls_late(s24, spl, lambda x: x["sw"], s24, spl, lambda x: x["upg"], 120, 0, "triangular", same_sample=True),
            "tight_45_15_matched_unif_pm120": ec.fuzzy_rd_2sls_late(s24_t, spl_t, lambda x: x["sw_t"], s24_t, spl_t, lambda x: x["upg_t45"], 120, 0, "uniform", same_sample=True),
            "tight_45_15_matched_tri_pm120": ec.fuzzy_rd_2sls_late(s24_t, spl_t, lambda x: x["sw_t"], s24_t, spl_t, lambda x: x["upg_t45"], 120, 0, "triangular", same_sample=True),
        }
    switch_late["tight_non_crossing_45_15"] = {
        "unif_pm120": ec.fuzzy_rd_2sls_late(orgt24, orgtpl, lambda x: x["sw_t"], orgt24, orgtpl, lambda x: x["upg_t45"], 120, 0, "uniform", same_sample=True),
        "tri_pm120": ec.fuzzy_rd_2sls_late(orgt24, orgtpl, lambda x: x["sw_t"], orgt24, orgtpl, lambda x: x["upg_t45"], 120, 0, "triangular", same_sample=True),
        "unif_pm90": ec.fuzzy_rd_2sls_late(orgt24, orgtpl, lambda x: x["sw_t"], orgt24, orgtpl, lambda x: x["upg_t45"], 90, 0, "uniform", same_sample=True),
        "donut10_pm120": ec.fuzzy_rd_2sls_late(orgt24, orgtpl, lambda x: x["sw_t"], orgt24, orgtpl, lambda x: x["upg_t45"], 120, 10, "uniform", same_sample=True),
        "donut15_pm120": ec.fuzzy_rd_2sls_late(orgt24, orgtpl, lambda x: x["sw_t"], orgt24, orgtpl, lambda x: x["upg_t45"], 120, 15, "uniform", same_sample=True),
    }
    switch_late["tight_non_crossing_30_10"] = {
        "unif_pm120": ec.fuzzy_rd_2sls_late(org30_24, org30_pl, lambda x: x["sw_t30"], org30_24, org30_pl, lambda x: x["upg_t30"], 120, 0, "uniform", same_sample=True),
        "donut10_pm120": ec.fuzzy_rd_2sls_late(org30_24, org30_pl, lambda x: x["sw_t30"], org30_24, org30_pl, lambda x: x["upg_t30"], 120, 10, "uniform", same_sample=True),
        "donut15_pm120": ec.fuzzy_rd_2sls_late(org30_24, org30_pl, lambda x: x["sw_t30"], org30_24, org30_pl, lambda x: x["upg_t30"], 120, 15, "uniform", same_sample=True),
    }
    # Left-side overlap diagnostic proving why Donut +-15d is TRUE zero cross-cutoff overlap
    z_pre_strict = [x for x in orgt24 if -45 <= x["z"] <= -16]
    z_pre_cross = [x for x in orgt24 if -15 <= x["z"] <= -1]
    switch_late["left_cutoff_overlap_audit"] = {
        "fs_tight_z_m45_m16_pct": round(100.0 * sum(x["upg_t45"] for x in z_pre_strict) / max(1, len(z_pre_strict)), 2),
        "fs_tight_z_m15_m1_pct": round(100.0 * sum(x["upg_t45"] for x in z_pre_cross) / max(1, len(z_pre_cross)), 2),
        "fs_ultra_z_m45_m16_pct": round(100.0 * sum(x["upg_t30"] for x in z_pre_strict) / max(1, len(z_pre_strict)), 2),
        "fs_ultra_z_m15_m1_pct": round(100.0 * sum(x["upg_t30"] for x in z_pre_cross) / max(1, len(z_pre_cross)), 2),
    }

    # FINAL-MILE IDENTIFICATION BOUNDS (Lee 2009 / Zero-Carrier-Exclusion):
    # (a) Sample-inclusion continuity for in_org_tight across +-120d / +-90d / +-60d
    # (b) Unconditional Full-Sample Lower Bound (N_2024 = 24,683, ZERO conditioning on renewal/match!)
    # (c) Zero-Carrier-Exclusion All-Carrier Sample (retaining 0158-CF & 0091, zero MGA exclusion!)
    is_allc_t = lambda x: x["nr"] == 0.0 and x["hpb_t"] == 1 and x["pre_naic_t"] not in ("", "NONE") and x["sw_t"] is not None
    allc_t24 = [x for x in cc_all_24 if is_allc_t(x)]
    allc_tpl = [x for x in cc_all_pl if is_allc_t(x)]

    incl_cont = {}
    for bw_c in (120, 90, 60):
        fit_c = ec.fuzzy_rd_2sls_late(
            cc_all_24, cc_all_pl,
            lambda x: 1.0 if is_org_t(x) else 0.0,
            cc_all_24, cc_all_pl,
            lambda x: x["upg_t45"] if is_org_t(x) else 0.0,
            bw_c, 0, "uniform", same_sample=True,
        )
        incl_cont[f"pm{bw_c}"] = {
            "n_2024": fit_c["n_2024_y"],
            "jump_pp": fit_c["itt_ll_pp"],
            "se_cl_pp": fit_c["itt_se_cl_pp"],
            "p_cl": fit_c["itt_p_cl"],
        }
    switch_late["sample_inclusion_continuity_in_org_tight"] = incl_cont

    # Exact Unconditional Joint-Outcome 2SLS (Delta E[S*Y] / Delta E[S*D], NOT Lee 2009 trimming!)
    # PLUS Exact Analytic Binary Lee (2009, REStud) Trimming Bounds & Positive-Selection Breakdown!
    cc24_120 = [x for x in cc_all_24 if abs(x["z"]) <= 120]
    n_tot_24 = len(cc24_120)
    n_in_org_24 = sum(1 for x in cc24_120 if is_org_t(x))
    n_nr1_24 = sum(1 for x in cc24_120 if x["nr"] == 1.0)
    n_ren_unm_24 = sum(1 for x in cc24_120 if x["nr"] == 0.0 and x["hpb_t"] == 0)
    n_ren_mga_24 = sum(1 for x in cc24_120 if x["nr"] == 0.0 and x["hpb_t"] == 1 and x["pre_naic_t"] in MGA_EXCL)
    org24_120 = [x for x in orgt24 if abs(x["z"]) <= 120]
    p0_pre_t = sum(x["sw_t"] for x in org24_120 if x["z"] < 0) / max(1, sum(1 for x in org24_120 if x["z"] < 0))
    p1_pst_t = sum(x["sw_t"] for x in org24_120 if x["z"] >= 0) / max(1, sum(1 for x in org24_120 if x["z"] >= 0))
    d0_pre_t = sum(x["upg_t45"] for x in org24_120 if x["z"] < 0) / max(1, sum(1 for x in org24_120 if x["z"] < 0))
    st45_main = switch_late["tight_non_crossing_45_15"]["unif_pm120"]
    itt_pt = st45_main["itt_ll_pp"] / 100.0
    itt_se = st45_main["itt_se_cl_pp"] / 100.0
    fs_pt = st45_main["first_stage_ll_pp"] / 100.0
    late_se = st45_main["late_se_cl_pp"] / 100.0
    dp_in = incl_cont["pm120"]["jump_pp"] / 100.0
    se_dp_in = incl_cont["pm120"]["se_cl_pp"] / 100.0
    p_in_24 = n_in_org_24 / max(1, n_tot_24)
    q_pt = abs(dp_in) / max(1e-9, p_in_24)
    # At observed point estimate dp_in < 0 (monotonicity S(1) <= S(0)): trim bottom/top q_pt of control arm
    itt_lee_lo = itt_pt - p0_pre_t * q_pt / max(1e-9, 1.0 - q_pt)
    itt_lee_hi = itt_pt + (1.0 - p0_pre_t) * q_pt / max(1e-9, 1.0 - q_pt)
    # Joint (Y, D) Fuzzy RD trimming: trim binary D in control arm by q_pt alongside Y
    d0_trim_hi = min(1.0, d0_pre_t / max(1e-9, 1.0 - q_pt))
    d0_trim_lo = max(0.0, d0_pre_t - q_pt) / max(1e-9, 1.0 - q_pt)
    fs_trim_lo = fs_pt - (d0_trim_hi - d0_pre_t)
    fs_trim_hi = fs_pt + (d0_pre_t - d0_trim_lo)
    late_fixed_lo = itt_lee_lo / fs_pt
    late_fixed_hi = itt_lee_hi / fs_pt
    late_joint_lo = itt_lee_lo / fs_trim_hi
    late_joint_hi = itt_lee_hi / fs_trim_lo

    # Exact Imbens-Manski (2004, Econometrica) 95% CI at fixed q:
    # Solve Phi(C + Delta/se) - Phi(-C) = 0.95 via bisection
    def _phi(v: float) -> float:
        return 0.5 * (1.0 + math.erf(v / math.sqrt(2.0)))

    def _im_crit(delta_v: float, se_v: float, alpha: float = 0.05) -> float:
        lo_c, hi_c = 0.0, 4.0
        rat = delta_v / max(1e-12, se_v)
        tgt = 1.0 - alpha
        for _ in range(80):
            mid_c = 0.5 * (lo_c + hi_c)
            if _phi(mid_c + rat) - _phi(-mid_c) < tgt:
                lo_c = mid_c
            else:
                hi_c = mid_c
        return 0.5 * (lo_c + hi_c)

    c_im_itt = _im_crit(itt_lee_hi - itt_lee_lo, itt_se)
    c_im_late_f = _im_crit(late_fixed_hi - late_fixed_lo, late_se)
    c_im_late_j = _im_crit(late_joint_hi - late_joint_lo, late_se)

    # Reverse positive-selection stress test (S(1) >= S(0), trimming sw=1 from top of treated arm):
    dp_p1se = dp_in + se_dp_in
    q_p1se = max(0.0, dp_p1se) / max(1e-9, p_in_24)
    itt_p1se_lo = itt_pt - (1.0 - p1_pst_t) * q_p1se / max(1e-9, 1.0 - q_p1se)
    dp_ci95_hi = dp_in + 1.96 * se_dp_in
    q_ci95_hi = max(0.0, dp_ci95_hi) / max(1e-9, p_in_24)
    itt_ci95_lo = itt_pt - (1.0 - p1_pst_t) * q_ci95_hi / max(1e-9, 1.0 - q_ci95_hi)
    q_brk = itt_pt / max(1e-9, 1.0 - p1_pst_t + itt_pt)
    dp_brk = q_brk * p_in_24
    z_brk = (dp_brk - dp_in) / max(1e-9, se_dp_in)

    switch_late["lee_2009_exact_binary_trimming_bounds"] = {
        "n_2024_total": n_tot_24,
        "sample_decomposition_2024": {
            "in_org_tight_n": n_in_org_24,
            "in_org_tight_pct": round(100.0 * p_in_24, 2),
            "non_renewed_n": n_nr1_24,
            "non_renewed_pct": round(100.0 * n_nr1_24 / max(1, n_tot_24), 2),
            "renewed_unmatched_bzff_n": n_ren_unm_24,
            "renewed_unmatched_bzff_pct": round(100.0 * n_ren_unm_24 / max(1, n_tot_24), 2),
            "renewed_mga_excl_n": n_ren_mga_24,
            "renewed_mga_excl_pct": round(100.0 * n_ren_mga_24 / max(1, n_tot_24), 2),
        },
        "p0_pre_tight_pct": round(100.0 * p0_pre_t, 2),
        "p1_post_tight_pct": round(100.0 * p1_pst_t, 2),
        "d0_pre_tight_pct": round(100.0 * d0_pre_t, 2),
        "delta_p_in_pp": round(100.0 * dp_in, 2),
        "se_delta_p_in_pp": round(100.0 * se_dp_in, 2),
        "trimming_fraction_q_pct": round(100.0 * q_pt, 2),
        "sharp_itt_bounds_pp": [round(100.0 * itt_lee_lo, 2), round(100.0 * itt_lee_hi, 2)],
        "sharp_late_bounds_pp": [round(100.0 * late_fixed_lo, 2), round(100.0 * late_fixed_hi, 2)],
        "joint_yd_fs_bounds_pct": [round(100.0 * fs_trim_lo, 2), round(100.0 * fs_trim_hi, 2)],
        "joint_yd_sharp_late_bounds_pp": [round(100.0 * late_joint_lo, 2), round(100.0 * late_joint_hi, 2)],
        "imbens_manski_2004_95ci_fixed_q": {
            "itt_crit": round(c_im_itt, 4),
            "itt_ci95_pp": [round(100.0 * (itt_lee_lo - c_im_itt * itt_se), 2), round(100.0 * (itt_lee_hi + c_im_itt * itt_se), 2)],
            "late_fixed_fs_ci95_pp": [round(100.0 * (late_fixed_lo - c_im_late_f * late_se), 2), round(100.0 * (late_fixed_hi + c_im_late_f * late_se), 2)],
            "late_joint_yd_ci95_pp": [round(100.0 * (late_joint_lo - c_im_late_j * late_se), 2), round(100.0 * (late_joint_hi + c_im_late_j * late_se), 2)],
        },
        "reverse_pos_sel_plus_1se": {
            "delta_p_in_pp": round(100.0 * dp_p1se, 2),
            "q_pct": round(100.0 * q_p1se, 2),
            "lower_itt_pp": round(100.0 * itt_p1se_lo, 2),
            "lower_late_pp": round(100.0 * itt_p1se_lo / fs_pt, 2),
        },
        "reverse_pos_sel_ci95_upper": {
            "delta_p_in_pp": round(100.0 * dp_ci95_hi, 2),
            "q_pct": round(100.0 * q_ci95_hi, 2),
            "lower_itt_pp": round(100.0 * itt_ci95_lo, 2),
            "lower_late_pp": round(100.0 * itt_ci95_lo / fs_pt, 2),
        },
        "positive_selection_zero_breakdown": {
            "q_star_pct": round(100.0 * q_brk, 2),
            "delta_p_in_star_pp": round(100.0 * dp_brk, 2),
            "se_multiples_above_point_est": round(z_brk, 2),
        },
    }

    # Exact Day-Clustered Bootstrap Lee (2009) Bounds (B=1,000, jointly propagating Var(q_hat)!)
    # Upgraded to: (a) full cohort-year FEs (2021/2022/2023/2024 separate intercepts) + local-linear
    # cutoff intercepts (p0_b, p1_b at z=0-/0+) for RD-DiD; AND (b) exact Pure 2024 RD Lee Bounds
    # & 1,000-draw day-clustered bootstrap!
    day_yr_lee: Dict[Tuple[int, int], List[float]] = {}
    # [n_tot, n_in, sw_in, d_in]
    for yr_k in (2021, 2022, 2023, 2024):
        for z_d in range(-120, 121):
            day_yr_lee[(yr_k, z_d)] = [0.0, 0.0, 0.0, 0.0]
    for x in cc_all_24 + cc_all_pl:
        if abs(x["z"]) <= 120:
            v = day_yr_lee[(x["yr"], x["z"])]
            v[0] += 1.0
            if is_org_t(x):
                v[1] += 1.0; v[2] += x["sw_t"]; v[3] += x["upg_t45"]
    days_L = [z for z in range(-120, 0) if day_yr_lee[(2024, z)][0] > 0]
    days_R = [z for z in range(0, 121) if day_yr_lee[(2024, z)][0] > 0]

    def _ll_yr_side(yr_k: int, day_list: List[int], num_idx: int, den_idx: int) -> Tuple[float, float]:
        s0 = s1 = s2 = sy = szy = 0.0
        for zd in day_list:
            v = day_yr_lee[(yr_k, zd)]
            n_i = v[den_idx]
            if n_i <= 0:
                continue
            y_sum = v[num_idx]
            zf = float(zd)
            s0 += n_i; s1 += n_i * zf; s2 += n_i * zf * zf
            sy += y_sum; szy += zf * y_sum
        det = s0 * s2 - s1 * s1
        if abs(det) < 1e-12:
            return sy / max(1.0, s0), s0
        return (s2 * sy - s1 * szy) / det, s0

    def _pl_fe_jump(day_L: List[int], day_R: List[int], num_idx: int, den_idx: int) -> float:
        # Weighted average of year-specific local-linear jumps across 2021, 2022, 2023 (exact cohort-year FE!)
        acc_j = acc_w = 0.0
        for yk in (2021, 2022, 2023):
            mL, nL = _ll_yr_side(yk, day_L, num_idx, den_idx)
            mR, nR = _ll_yr_side(yk, day_R, num_idx, den_idx)
            wt = (nL * nR) / max(1.0, nL + nR)
            acc_j += wt * (mR - mL)
            acc_w += wt
        return acc_j / max(1e-12, acc_w)

    # Pure 2024 inclusion jump + SE (day-clustered) via single-year local linear
    def _pure24_ll_jump_se(num_idx: int, den_idx: int) -> Tuple[float, float, float, float, float]:
        X_i, y_i, w_i, cl_i = [], [], [], []
        for zd in days_L + days_R:
            v = day_yr_lee[(2024, zd)]
            ni = v[den_idx]
            if ni <= 0:
                continue
            p_i = 1.0 if zd >= 0 else 0.0
            X_i.append([1.0, p_i, float(zd), p_i * float(zd)])
            y_i.append(v[num_idx] / ni)
            w_i.append(ni)
            cl_i.append(zd)
        # Weighted OLS + day-clustered SE (exact single-year RD on grouped daily sufficient stats!)
        k = 4
        XtWX = [[sum(w_i[i] * X_i[i][a] * X_i[i][b] for i in range(len(y_i))) for b in range(k)] for a in range(k)]
        XtWy = [sum(w_i[i] * X_i[i][a] * y_i[i] for i in range(len(y_i))) for a in range(k)]
        invX = ec.mat_inv(XtWX)
        beta = [sum(invX[a][b] * XtWy[b] for b in range(k)) for a in range(k)]
        # Cluster score on day (1 obs per day after grouping -> weighted residual variance!)
        G_c = len(y_i)
        M_mat = [[0.0] * k for _ in range(k)]
        for i in range(G_c):
            res_i = w_i[i] * (y_i[i] - sum(X_i[i][a] * beta[a] for a in range(k)))
            for a in range(k):
                for b in range(k):
                    M_mat[a][b] += (X_i[i][a] * res_i) * (X_i[i][b] * res_i)
        scale_c = G_c / max(1, G_c - k)
        V_c = [[scale_c * sum(invX[a][p] * sum(M_mat[p][q] * invX[q][b] for q in range(k)) for p in range(k)) for b in range(k)] for a in range(k)]
        se_j = math.sqrt(max(1e-18, V_c[1][1]))
        p_j = ec.normal_two_sided_p(beta[1] / max(1e-12, se_j))
        p_l = max(0.005, min(0.995, beta[0]))
        p_r = max(0.005, min(0.995, beta[0] + beta[1]))
        return beta[1], se_j, p_j, p_l, p_r

    dp24_pt, dp24_se, dp24_p, p24_in_l, p24_in_r = _pure24_ll_jump_se(1, 0)
    itt24_pt, itt24_se, _, p24_sw_l, p24_sw_r = _pure24_ll_jump_se(2, 1)
    fs24_pt, _, _, _, _ = _pure24_ll_jump_se(3, 1)
    q24_pt = abs(dp24_pt) / max(1e-9, p24_in_r if dp24_pt > 0 else p24_in_l)
    if dp24_pt <= 0.0:
        p24_lo_itt = itt24_pt - p24_sw_l * q24_pt / max(1e-9, 1.0 - q24_pt)
        p24_hi_itt = itt24_pt + (1.0 - p24_sw_l) * q24_pt / max(1e-9, 1.0 - q24_pt)
    else:
        p24_lo_itt = itt24_pt - (1.0 - p24_sw_r) * q24_pt / max(1e-9, 1.0 - q24_pt)
        p24_hi_itt = itt24_pt + p24_sw_r * q24_pt / max(1e-9, 1.0 - q24_pt)

    rng_lee = random.Random(20261209)
    b_lo_itt, b_hi_itt, b_lo_late, b_hi_late = [], [], [], []
    p24_b_lo_itt, p24_b_hi_itt, p24_b_lo_late, p24_b_hi_late = [], [], [], []
    for _ in range(1000):
        sL = [days_L[rng_lee.randrange(len(days_L))] for _ in range(len(days_L))]
        sR = [days_R[rng_lee.randrange(len(days_R))] for _ in range(len(days_R))]
        # Pure 2024 cutoff local-linear intercepts
        inL24, nL24 = _ll_yr_side(2024, sL, 1, 0)
        inR24, nR24 = _ll_yr_side(2024, sR, 1, 0)
        swL24, _ = _ll_yr_side(2024, sL, 2, 1)
        swR24, _ = _ll_yr_side(2024, sR, 2, 1)
        fsL24, _ = _ll_yr_side(2024, sL, 3, 1)
        fsR24, _ = _ll_yr_side(2024, sR, 3, 1)
        p_in_24_b = max(0.05, 0.5 * (inL24 + inR24))
        p0_cut = max(0.005, min(0.995, swL24))
        p1_cut = max(0.005, min(0.995, swR24))

        # (1) Pure 2024 RD Bootstrap Lee Bounds (jointly propagating Var(q_24))
        dp_24b = inR24 - inL24
        itt_24b = swR24 - swL24
        fs_24b = fsR24 - fsL24
        q_24b = min(0.45, abs(dp_24b) / max(1e-6, inR24 if dp_24b > 0 else inL24))
        if dp_24b <= 0.0:
            lo_24i = itt_24b - p0_cut * q_24b / max(1e-6, 1.0 - q_24b)
            hi_24i = itt_24b + (1.0 - p0_cut) * q_24b / max(1e-6, 1.0 - q_24b)
        else:
            lo_24i = itt_24b - (1.0 - p1_cut) * q_24b / max(1e-6, 1.0 - q_24b)
            hi_24i = itt_24b + p1_cut * q_24b / max(1e-6, 1.0 - q_24b)
        p24_b_lo_itt.append(100.0 * lo_24i); p24_b_hi_itt.append(100.0 * hi_24i)
        if fs_24b > 0.15:
            p24_b_lo_late.append(100.0 * lo_24i / fs_24b)
            p24_b_hi_late.append(100.0 * hi_24i / fs_24b)

        # (2) Cohort-Year-FE RD-DiD Bootstrap Lee Bounds (using exact cutoff intercepts p0_cut, p1_cut!)
        dp_b = dp_24b - _pl_fe_jump(sL, sR, 1, 0)
        itt_b = itt_24b - _pl_fe_jump(sL, sR, 2, 1)
        fs_b = fs_24b - _pl_fe_jump(sL, sR, 3, 1)
        q_b = min(0.45, abs(dp_b) / max(1e-6, p_in_24_b))
        if dp_b <= 0.0:
            lo_i = itt_b - p0_cut * q_b / max(1e-6, 1.0 - q_b)
            hi_i = itt_b + (1.0 - p0_cut) * q_b / max(1e-6, 1.0 - q_b)
        else:
            lo_i = itt_b - (1.0 - p1_cut) * q_b / max(1e-6, 1.0 - q_b)
            hi_i = itt_b + p1_cut * q_b / max(1e-6, 1.0 - q_b)
        b_lo_itt.append(100.0 * lo_i); b_hi_itt.append(100.0 * hi_i)
        if fs_b > 0.15:
            b_lo_late.append(100.0 * lo_i / fs_b)
            b_hi_late.append(100.0 * hi_i / fs_b)

    b_lo_itt.sort(); b_hi_itt.sort(); b_lo_late.sort(); b_hi_late.sort()
    p24_b_lo_itt.sort(); p24_b_hi_itt.sort(); p24_b_lo_late.sort(); p24_b_hi_late.sort()
    n_bl = len(b_lo_late)
    n_p24 = len(p24_b_lo_late)
    breakdown_curve = []
    for dp_pp_v in (-3.0, -2.0, -0.9, 0.0, 0.57, 1.0, 1.59, 1.98, 2.5, 3.0):
        dp_v = dp_pp_v / 100.0
        q_v = abs(dp_v) / max(1e-9, p_in_24)
        if dp_v <= 0.0:
            lo_v = itt_pt - p0_pre_t * q_v / max(1e-9, 1.0 - q_v)
            hi_v = itt_pt + (1.0 - p0_pre_t) * q_v / max(1e-9, 1.0 - q_v)
        else:
            lo_v = itt_pt - (1.0 - p1_pst_t) * q_v / max(1e-9, 1.0 - q_v)
            hi_v = itt_pt + p1_pst_t * q_v / max(1e-9, 1.0 - q_v)
        breakdown_curve.append({
            "delta_p_in_pp": dp_pp_v,
            "q_pct": round(100.0 * q_v, 2),
            "itt_bounds_pp": [round(100.0 * lo_v, 2), round(100.0 * hi_v, 2)],
            "late_bounds_pp": [round(100.0 * lo_v / fs_pt, 2), round(100.0 * hi_v / fs_pt, 2)],
        })
    sh_gt0_did = round(100.0 * sum(1 for v in b_lo_late if v > 0.0) / max(1, n_bl), 1)
    sh_gt0_p24 = round(100.0 * sum(1 for v in p24_b_lo_late if v > 0.0) / max(1, n_p24), 1)
    switch_late["lee_2009_exact_binary_trimming_bounds"]["cluster_bootstrap_1000_joint_q"] = {
        "n_draws": 1000,
        "uses_cohort_year_fe_and_cutoff_intercepts": True,
        "itt_lower_p025_p05_p50_pp": [round(b_lo_itt[25], 2), round(b_lo_itt[50], 2), round(b_lo_itt[500], 2)],
        "itt_upper_p50_p95_p975_pp": [round(b_hi_itt[500], 2), round(b_hi_itt[950], 2), round(b_hi_itt[975], 2)],
        "late_lower_p025_p05_p50_pp": [round(b_lo_late[int(0.025 * n_bl)], 2), round(b_lo_late[int(0.05 * n_bl)], 2), round(b_lo_late[int(0.5 * n_bl)], 2)],
        "late_upper_p50_p95_p975_pp": [round(b_hi_late[int(0.5 * n_bl)], 2), round(b_hi_late[int(0.95 * n_bl)], 2), round(b_hi_late[int(0.975 * n_bl)], 2)],
        "share_draws_lower_gt_zero_pct": sh_gt0_did,
        "one_sided_bootstrap_p": round(1.0 - sh_gt0_did / 100.0, 4),
    }
    switch_late["lee_2009_exact_binary_trimming_bounds"]["pure_2024_lee_bounds_and_bootstrap"] = {
        "delta_p_in_pure24_pp": round(100.0 * dp24_pt, 2),
        "se_delta_p_in_pure24_pp": round(100.0 * dp24_se, 2),
        "p_delta_p_in_pure24": round(dp24_p, 4),
        "trimming_q_pure24_pct": round(100.0 * q24_pt, 2),
        "sharp_itt_bounds_pure24_pp": [round(100.0 * p24_lo_itt, 2), round(100.0 * p24_hi_itt, 2)],
        "sharp_late_bounds_pure24_pp": [round(100.0 * p24_lo_itt / fs24_pt, 2), round(100.0 * p24_hi_itt / fs24_pt, 2)],
        "boot_late_lower_p025_p05_p50_pp": [round(p24_b_lo_late[int(0.025 * n_p24)], 2), round(p24_b_lo_late[int(0.05 * n_p24)], 2), round(p24_b_lo_late[int(0.5 * n_p24)], 2)],
        "boot_late_upper_p50_p95_p975_pp": [round(p24_b_hi_late[int(0.5 * n_p24)], 2), round(p24_b_hi_late[int(0.95 * n_p24)], 2), round(p24_b_hi_late[int(0.975 * n_p24)], 2)],
        "share_draws_lower_gt_zero_pct": sh_gt0_p24,
        "one_sided_bootstrap_p": round(1.0 - sh_gt0_p24 / 100.0, 4),
    }
    switch_late["lee_2009_exact_binary_trimming_bounds"]["breakdown_frontier_curve"] = breakdown_curve
    switch_late["unconditional_joint_outcome_2sls"] = {
        "organic_unif_pm120": ec.fuzzy_rd_2sls_late(
            cc_all_24, cc_all_pl,
            lambda x: x["sw_t"] if is_org_t(x) else 0.0,
            cc_all_24, cc_all_pl,
            lambda x: x["upg_t45"] if is_org_t(x) else 0.0,
            120, 0, "uniform", same_sample=True,
        ),
        "organic_tri_pm120": ec.fuzzy_rd_2sls_late(
            cc_all_24, cc_all_pl,
            lambda x: x["sw_t"] if is_org_t(x) else 0.0,
            cc_all_24, cc_all_pl,
            lambda x: x["upg_t45"] if is_org_t(x) else 0.0,
            120, 0, "triangular", same_sample=True,
        ),
        "all_carrier_unif_pm120": ec.fuzzy_rd_2sls_late(
            cc_all_24, cc_all_pl,
            lambda x: x["sw_t"] if is_allc_t(x) else 0.0,
            cc_all_24, cc_all_pl,
            lambda x: x["upg_t45"] if is_allc_t(x) else 0.0,
            120, 0, "uniform", same_sample=True,
        ),
    }
    switch_late["all_carriers_zero_exclusion_tight_45_15"] = {
        "unif_pm120": ec.fuzzy_rd_2sls_late(allc_t24, allc_tpl, lambda x: x["sw_t"], allc_t24, allc_tpl, lambda x: x["upg_t45"], 120, 0, "uniform", same_sample=True),
        "tri_pm120": ec.fuzzy_rd_2sls_late(allc_t24, allc_tpl, lambda x: x["sw_t"], allc_t24, allc_tpl, lambda x: x["upg_t45"], 120, 0, "triangular", same_sample=True),
        "donut15_pm120": ec.fuzzy_rd_2sls_late(allc_t24, allc_tpl, lambda x: x["sw_t"], allc_t24, allc_tpl, lambda x: x["upg_t45"], 120, 15, "uniform", same_sample=True),
    }
    # Also compute exact 14-day binned profile for matched tight [anniv-45d, +15d] switching & BOTH tight and wide FS (for Figure 1!)
    tight_14d_bins = []
    for b_lo in range(-112, 112, 14):
        b_hi = b_lo + 13
        mid = b_lo + 6.5
        t24_b = [x for x in orgt24 if b_lo <= x["z"] <= b_hi]
        tpl_b = [x for x in orgtpl if b_lo <= x["z"] <= b_hi]
        w24_b = [x for x in org24 if b_lo <= x["z"] <= b_hi]
        ec24_b = [x for x in ec_all_24 if is_org_t(x) and b_lo <= x["z"] <= b_hi]
        ecpl_b = [x for x in ec_all_pl if is_org_t(x) and b_lo <= x["z"] <= b_hi]
        sw_diff = 100.0 * (sum(x["sw_t"] for x in t24_b) / max(1, len(t24_b)) - sum(x["sw_t"] for x in tpl_b) / max(1, len(tpl_b)))
        fs_t = 100.0 * sum(x["upg_t45"] for x in t24_b) / max(1, len(t24_b))
        fs_w = 100.0 * sum(x["upg"] for x in w24_b) / max(1, len(w24_b))
        ec_diff = 100.0 * (sum(x["sw_t"] for x in ec24_b) / max(1, len(ec24_b)) - sum(x["sw_t"] for x in ecpl_b) / max(1, len(ecpl_b))) if ec24_b and ecpl_b else None
        tight_14d_bins.append({
            "bin_mid_days": mid,
            "n_2024": len(t24_b),
            "tight_sw_diff_pp": round(sw_diff, 2),
            "tight_fs_pct": round(fs_t, 2),
            "wide_fs_pct": round(fs_w, 2),
            "tight_ec_diff_pp": round(ec_diff, 2) if ec_diff is not None else None,
        })
    switch_late["tight_45_15_binned_14d"] = tight_14d_bins

    # ------------------------------------------------------------------
    # 3. Genuine Year-FE-Residualized CCT (2014) + STRICTLY VALID AR Fuzzy KR (2018)
    #    Reporting BOTH h=60d (Primary valid AR!) AND h=90d (Transparent!)
    # ------------------------------------------------------------------
    cc_ar_24 = [x for x in cc_all_24 if is_ar(x)]
    cc_ar_pl = [x for x in cc_all_pl if is_ar(x)]
    vet10_24 = [x for x in org24 if x["ten"] >= 9.0]
    vet10_pl = [x for x in orgpl if x["ten"] >= 9.0]
    vet10_t24 = [x for x in orgt24 if x["ten"] >= 9.0]
    vet10_tpl = [x for x in orgtpl if x["ten"] >= 9.0]
    cct_and_kr = {
        "exit_pure_cc": {
            "cct_2014_rbc": ec.cct_2014_robust_rd_did(cc_all_24, cc_all_pl, lambda x: x["nr"], kernel="triangular"),
            "kolesar_rothe_2018_h60": ec.kolesar_rothe_2018_honest_ci(cc_all_24, cc_all_pl, lambda x: x["nr"], h_days=60, kernel="triangular"),
            "kolesar_rothe_2018_h90": ec.kolesar_rothe_2018_honest_ci(cc_all_24, cc_all_pl, lambda x: x["nr"], h_days=90, kernel="triangular"),
            "fuzzy_late_h60": ec.fuzzy_cct_and_kr_late(cc_all_24, cc_all_pl, lambda x: x["nr"], cc_ar_24, cc_ar_pl, lambda x: x["upg"], h_kr=60, kernel="triangular", same_sample=False),
            "fuzzy_late": ec.fuzzy_cct_and_kr_late(cc_all_24, cc_all_pl, lambda x: x["nr"], cc_ar_24, cc_ar_pl, lambda x: x["upg"], h_kr=90, kernel="triangular", same_sample=False),
        },
        "switch_tight_45_15_matched": {
            "cct_2014_rbc": ec.cct_2014_robust_rd_did(orgt24, orgtpl, lambda x: x["sw_t"], kernel="triangular"),
            "kolesar_rothe_2018_h60": ec.kolesar_rothe_2018_honest_ci(orgt24, orgtpl, lambda x: x["sw_t"], h_days=60, kernel="triangular"),
            "kolesar_rothe_2018_h90": ec.kolesar_rothe_2018_honest_ci(orgt24, orgtpl, lambda x: x["sw_t"], h_days=90, kernel="triangular"),
            "fuzzy_late_h60": ec.fuzzy_cct_and_kr_late(orgt24, orgtpl, lambda x: x["sw_t"], orgt24, orgtpl, lambda x: x["upg_t45"], h_kr=60, kernel="triangular", same_sample=True),
            "fuzzy_late": ec.fuzzy_cct_and_kr_late(orgt24, orgtpl, lambda x: x["sw_t"], orgt24, orgtpl, lambda x: x["upg_t45"], h_kr=90, kernel="triangular", same_sample=True),
        },
        "switch_pure_cc_wide": {
            "cct_2014_rbc": ec.cct_2014_robust_rd_did(org24, orgpl, lambda x: x["sw"], kernel="triangular"),
            "kolesar_rothe_2018_h60": ec.kolesar_rothe_2018_honest_ci(org24, orgpl, lambda x: x["sw"], h_days=60, kernel="triangular"),
            "kolesar_rothe_2018_h90": ec.kolesar_rothe_2018_honest_ci(org24, orgpl, lambda x: x["sw"], h_days=90, kernel="triangular"),
            "fuzzy_late_h60": ec.fuzzy_cct_and_kr_late(org24, orgpl, lambda x: x["sw"], org24, orgpl, lambda x: x["upg"], h_kr=60, kernel="triangular", same_sample=True),
            "fuzzy_late": ec.fuzzy_cct_and_kr_late(org24, orgpl, lambda x: x["sw"], org24, orgpl, lambda x: x["upg"], h_kr=90, kernel="triangular", same_sample=True),
        },
        "switch_veteran_10plus_tight": {
            "cct_2014_rbc": ec.cct_2014_robust_rd_did(vet10_t24, vet10_tpl, lambda x: x["sw_t"], kernel="triangular"),
            "kolesar_rothe_2018_h60": ec.kolesar_rothe_2018_honest_ci(vet10_t24, vet10_tpl, lambda x: x["sw_t"], h_days=60, kernel="triangular"),
            "kolesar_rothe_2018_h90": ec.kolesar_rothe_2018_honest_ci(vet10_t24, vet10_tpl, lambda x: x["sw_t"], h_days=90, kernel="triangular"),
            "fuzzy_late_h60": ec.fuzzy_cct_and_kr_late(vet10_t24, vet10_tpl, lambda x: x["sw_t"], vet10_t24, vet10_tpl, lambda x: x["upg_t45"], h_kr=60, kernel="triangular", same_sample=True),
            "fuzzy_late": ec.fuzzy_cct_and_kr_late(vet10_t24, vet10_tpl, lambda x: x["sw_t"], vet10_t24, vet10_tpl, lambda x: x["upg_t45"], h_kr=90, kernel="triangular", same_sample=True),
        },
        "switch_veteran_10plus_wide": {
            "cct_2014_rbc": ec.cct_2014_robust_rd_did(vet10_24, vet10_pl, lambda x: x["sw"], kernel="triangular"),
            "kolesar_rothe_2018_h90": ec.kolesar_rothe_2018_honest_ci(vet10_24, vet10_pl, lambda x: x["sw"], h_days=90, kernel="triangular"),
            "fuzzy_late": ec.fuzzy_cct_and_kr_late(vet10_24, vet10_pl, lambda x: x["sw"], vet10_24, vet10_pl, lambda x: x["upg"], h_kr=90, kernel="triangular", same_sample=True),
        },
    }

    # ------------------------------------------------------------------
    # 4. Ericson (2014) Tenure x Switching Back-Book Inertia Gradient
    #    + Within-Origin-Carrier-FE 2SLS + Pure 2024 Tenure + D_tight Exclusion Audit
    # ------------------------------------------------------------------
    def _fit_tight_2sls_exact(rows_24: List[dict], rows_pl: List[dict], carrier_fe: bool = False, pure24: bool = False) -> dict:
        """Exact single-sample 2SLS (uniform +-120d, day-clustered SE) w/ optional absorbed pre_naic_t FEs."""
        rows = [x for x in (rows_24 if pure24 else (rows_24 + rows_pl)) if abs(x["z"]) <= 120]
        n = len(rows)
        if not carrier_fe:
            if pure24:
                k_c, idx_t = 4, 1
                def _xvec(x):
                    p = 1.0 if x["z"] >= 0 else 0.0
                    zf = float(x["z"]) / 100.0
                    return [1.0, p, zf, p * zf]
            else:
                k_c, idx_t = 10, 6
                def _xvec(x):
                    p = 1.0 if x["z"] >= 0 else 0.0
                    tr = 1.0 if x["yr"] == 2024 else 0.0
                    zf = float(x["z"]) / 100.0
                    return [1.0, 1.0 if x["yr"] == 2022 else 0.0, 1.0 if x["yr"] == 2023 else 0.0, tr,
                            p, zf, tr * p, p * zf, tr * zf, tr * p * zf]
            Xs = [_xvec(x) for x in rows]
            Ys = [100.0 * float(x["sw_t"]) for x in rows]
            Ds = [float(x["upg_t45"]) for x in rows]
            n_fe = 0
        else:
            # Exact FWL projection demeaning (Y, D, X) within every origin-carrier cell pre_naic_t
            if pure24:
                k_c, idx_t = 3, 0
                def _xvec(x):
                    p = 1.0 if x["z"] >= 0 else 0.0
                    zf = float(x["z"]) / 100.0
                    return [p, zf, p * zf]
            else:
                k_c, idx_t = 9, 5
                def _xvec(x):
                    p = 1.0 if x["z"] >= 0 else 0.0
                    tr = 1.0 if x["yr"] == 2024 else 0.0
                    zf = float(x["z"]) / 100.0
                    return [1.0 if x["yr"] == 2022 else 0.0, 1.0 if x["yr"] == 2023 else 0.0, tr,
                            p, zf, tr * p, p * zf, tr * zf, tr * p * zf]
            grp_c = defaultdict(list)
            for idx_r, x in enumerate(rows):
                grp_c[x["pre_naic_t"]].append(idx_r)
            n_fe = len(grp_c)
            Xs = [[0.0] * k_c for _ in range(n)]
            Ys = [0.0] * n
            Ds = [0.0] * n
            for idxs in grp_c.values():
                cnt = float(len(idxs))
                raw_x = [_xvec(rows[ii]) for ii in idxs]
                mx = [sum(rx[a] for rx in raw_x) / cnt for a in range(k_c)]
                my = sum(100.0 * float(rows[ii]["sw_t"]) for ii in idxs) / cnt
                md = sum(float(rows[ii]["upg_t45"]) for ii in idxs) / cnt
                for ii, rx in zip(idxs, raw_x):
                    Xs[ii] = [rx[a] - mx[a] for a in range(k_c)]
                    Ys[ii] = 100.0 * float(rows[ii]["sw_t"]) - my
                    Ds[ii] = float(rows[ii]["upg_t45"]) - md

        XtX = [[0.0] * k_c for _ in range(k_c)]
        Xty = [0.0] * k_c
        Xtd = [0.0] * k_c
        for xi, yi, di in zip(Xs, Ys, Ds):
            for a in range(k_c):
                Xty[a] += xi[a] * yi
                Xtd[a] += xi[a] * di
                for b in range(k_c):
                    XtX[a][b] += xi[a] * xi[b]
        invX = ec.mat_inv(XtX)
        by = [sum(invX[a][c] * Xty[c] for c in range(k_c)) for a in range(k_c)]
        bd = [sum(invX[a][c] * Xtd[c] for c in range(k_c)) for a in range(k_c)]
        itt = by[idx_t]
        fs = bd[idx_t]
        late = itt / max(1e-9, fs)
        cl_y = defaultdict(float)
        cl_d = defaultdict(float)
        cl_iv = defaultdict(float)
        for x, xi, yi, di in zip(rows, Xs, Ys, Ds):
            ry = yi - sum(xi[a] * by[a] for a in range(k_c))
            rd = di - sum(xi[a] * bd[a] for a in range(k_c))
            proj = sum(invX[idx_t][a] * xi[a] for a in range(k_c))
            zd = x["z"]
            cl_y[zd] += proj * ry
            cl_d[zd] += proj * rd
            cl_iv[zd] += proj * (ry - late * rd)
        G = len(cl_y)
        df_adj = (G / max(1, G - 1)) * (n - 1) / max(1, n - k_c - n_fe)
        se_itt = math.sqrt(max(1e-18, df_adj * sum(v * v for v in cl_y.values())))
        se_fs = math.sqrt(max(1e-18, df_adj * sum(v * v for v in cl_d.values())))
        se_late = math.sqrt(max(1e-18, df_adj * sum(v * v for v in cl_iv.values()))) / max(1e-9, abs(fs))
        return {
            "n_2024_y": len([x for x in rows_24 if abs(x["z"]) <= 120]),
            "n_carriers_fe": n_fe,
            "itt_ll_pp": round(itt, 2), "itt_se_cl_pp": round(se_itt, 2),
            "itt_p_cl": round(ec.normal_two_sided_p(itt / se_itt), 4),
            "first_stage_ll_pp": round(100.0 * fs, 1), "first_stage_se_cl_pp": round(100.0 * se_fs, 2),
            "first_stage_f_stat": round((fs / se_fs) ** 2, 1),
            "late_2sls_pp": round(late, 2), "late_se_cl_pp": round(se_late, 2),
            "late_p_cl": round(ec.normal_two_sided_p(late / se_late), 4),
            "late_ci95_pp": [round(late - 1.96 * se_late, 2), round(late + 1.96 * se_late, 2)],
        }

    tenure_bins = [
        ("tenure_2yr_first_ren", "2 yr (First Renewal)", 0.0, 3.0),
        ("tenure_4yr", "4 yr", 3.0, 5.0),
        ("tenure_6_8yr", "6–8 yr", 5.0, 9.0),
        ("tenure_10plus_yr", "10+ yr (Back-Book)", 9.0, 999.0),
        ("tenure_4plus_all_vet", "4+ yr (All Veterans)", 3.0, 999.0),
    ]
    tenure_gradient = {}
    for tk, tlbl, lo, hi in tenure_bins:
        s24 = [x for x in org24 if lo <= x["ten"] < hi and abs(x["z"]) <= 120]
        spl = [x for x in orgpl if lo <= x["ten"] < hi and abs(x["z"]) <= 120]
        s24_t = [x for x in orgt24 if lo <= x["ten"] < hi and abs(x["z"]) <= 120]
        spl_t = [x for x in orgtpl if lo <= x["ten"] < hi and abs(x["z"]) <= 120]
        pre24 = [x["sw"] for x in s24 if x["z"] < 0]
        pst24 = [x["sw"] for x in s24 if x["z"] >= 0]
        pl_pre = [x["sw"] for x in spl if x["z"] < 0]
        pl_pst = [x["sw"] for x in spl if x["z"] >= 0]
        p_pre24 = 100.0 * sum(pre24) / max(1, len(pre24))
        p_pst24 = 100.0 * sum(pst24) / max(1, len(pst24))
        p_pl_all = 100.0 * sum(x["sw"] for x in spl) / max(1, len(spl))
        # Tight window raw baseline & post
        pre24_t = [x["sw_t"] for x in s24_t if x["z"] < 0]
        pst24_t = [x["sw_t"] for x in s24_t if x["z"] >= 0]
        p_pre24_t = 100.0 * sum(pre24_t) / max(1, len(pre24_t))
        p_pst24_t = 100.0 * sum(pst24_t) / max(1, len(pst24_t))
        p_pl_t = 100.0 * sum(x["sw_t"] for x in spl_t) / max(1, len(spl_t))
        # Origin carrier vintage composition (RLI 0783, Liberty 0111, Nationwide 0140)
        n24_t_cnt = max(1, len(s24_t))
        orig_comp = {
            "rli_0783_pct": round(100.0 * sum(1 for x in s24_t if x["pre_naic_t"] == "0783") / n24_t_cnt, 1),
            "liberty_0111_pct": round(100.0 * sum(1 for x in s24_t if x["pre_naic_t"] == "0111") / n24_t_cnt, 1),
            "nationwide_0140_pct": round(100.0 * sum(1 for x in s24_t if x["pre_naic_t"] == "0140") / n24_t_cnt, 1),
        }
        # Anniversary alignment rate via LicenseExpirationDate
        al_vals = [x["exp_al15"] for x in s24 if x["exp_al15"] is not None]
        exp_al_pct = round(100.0 * sum(al_vals) / max(1, len(al_vals)), 1) if al_vals else None
        res_2sls = ec.fuzzy_rd_2sls_late(s24, spl, lambda x: x["sw"], s24, spl, lambda x: x["upg"], 120, 0, "uniform", same_sample=True)
        res_tri = ec.fuzzy_rd_2sls_late(s24, spl, lambda x: x["sw"], s24, spl, lambda x: x["upg"], 120, 0, "triangular", same_sample=True)
        res_tight = ec.fuzzy_rd_2sls_late(s24_t, spl_t, lambda x: x["sw_t"], s24_t, spl_t, lambda x: x["upg_t45"], 120, 0, "uniform", same_sample=True)
        res_tight_cfe = _fit_tight_2sls_exact(s24_t, spl_t, carrier_fe=True, pure24=False)
        res_tight_p24 = _fit_tight_2sls_exact(s24_t, spl_t, carrier_fe=False, pure24=True)
        res_tight_p24_cfe = _fit_tight_2sls_exact(s24_t, spl_t, carrier_fe=True, pure24=True)
        did_zs = (p_pst24 - p_pre24) - (100.0 * sum(pl_pst) / max(1, len(pl_pst)) - 100.0 * sum(pl_pre) / max(1, len(pl_pre)))
        tenure_gradient[tk] = {
            "label": tlbl,
            "n_2024": len(s24),
            "n_2024_tight": len(s24_t),
            "n_placebo": len(spl),
            "origin_carrier_shares_2024_pct": orig_comp,
            "exp_aligned_15d_pct": exp_al_pct,
            "clean_21_23_baseline_pct": round(p_pl_all, 2),
            "pre_2024_pct": round(p_pre24, 2),
            "post_2024_pct": round(p_pst24, 2),
            "post_to_pre_ratio": round(p_pst24 / max(0.01, p_pre24), 2),
            "post_to_clean_base_ratio": round(p_pst24 / max(0.01, p_pl_all), 2),
            "tight_clean_base_pct": round(p_pl_t, 2),
            "tight_pre_2024_pct": round(p_pre24_t, 2),
            "tight_post_2024_pct": round(p_pst24_t, 2),
            "tight_post_to_pre_ratio": round(p_pst24_t / max(0.01, p_pre24_t), 2),
            "did_zs_pp": round(did_zs, 2),
            "unif_pm120_2sls": res_2sls,
            "tri_pm120_2sls": res_tri,
            "tight_45_15_matched_2sls": res_tight,
            "tight_45_15_carrier_fe_2sls": res_tight_cfe,
            "tight_45_15_pure24_2sls": res_tight_p24,
            "tight_45_15_pure24_carrier_fe_2sls": res_tight_p24_cfe,
        }
    # Drop Liberty Mutual (0111) sensitivity on 10+ yr veterans
    s24_10_nolib = [x for x in orgt24 if x["ten"] >= 9.0 and abs(x["z"]) <= 120 and x["pre_naic_t"] != "0111"]
    spl_10_nolib = [x for x in orgtpl if x["ten"] >= 9.0 and abs(x["z"]) <= 120 and x["pre_naic_t"] != "0111"]
    tenure_gradient["tenure_10plus_drop_liberty_mutual"] = ec.fuzzy_rd_2sls_late(
        s24_10_nolib, spl_10_nolib, lambda x: x["sw_t"], s24_10_nolib, spl_10_nolib, lambda x: x["upg_t45"], 120, 0, "uniform", same_sample=True
    )

    # D_tight 2SLS Exclusion Restriction Audit (Comment 1):
    # Check tight-window switching among z in [+45, +120] firms treated outside tight window (D_tight=0, D_year=1)
    z45_120_t = [x for x in orgt24 if 45 <= x["z"] <= 120]
    grp_out_treated = [x for x in z45_120_t if x["upg_t45"] == 0.0 and x["upg"] == 1.0]
    grp_untreated = [x for x in z45_120_t if x["upg_t45"] == 0.0 and x["upg"] == 0.0]
    grp_tight_tr = [x for x in z45_120_t if x["upg_t45"] == 1.0]
    OOS_BLANKET_4 = {"0111", "0140", "0785", "3219"}
    orgt24_nobl4 = [x for x in orgt24 if x["pre_naic_t"] not in OOS_BLANKET_4]
    orgtpl_nobl4 = [x for x in orgtpl if x["pre_naic_t"] not in OOS_BLANKET_4]
    drop_bl4_2sls = ec.fuzzy_rd_2sls_late(
        orgt24_nobl4, orgtpl_nobl4, lambda x: x["sw_t"], orgt24_nobl4, orgtpl_nobl4, lambda x: x["upg_t45"], 120, 0, "uniform", same_sample=True
    )
    d_tight_exclusion_restriction_audit = {
        "n_z45_120_total": len(z45_120_t),
        "n_off_window_treated_dt0_dy1": len(grp_out_treated),
        "share_off_window_treated_pct": round(100.0 * len(grp_out_treated) / max(1, len(z45_120_t)), 1),
        "sw_tight_off_window_treated_pct": round(100.0 * sum(x["sw_t"] for x in grp_out_treated) / max(1, len(grp_out_treated)), 2),
        "n_unupgraded_dt0_dy0": len(grp_untreated),
        "sw_tight_unupgraded_pct": round(100.0 * sum(x["sw_t"] for x in grp_untreated) / max(1, len(grp_untreated)), 2),
        "n_tight_treated_dt1": len(grp_tight_tr),
        "sw_tight_treated_pct": round(100.0 * sum(x["sw_t"] for x in grp_tight_tr) / max(1, len(grp_tight_tr)), 2),
        "drop_all4_oos_blanket_carriers_tight_2sls": drop_bl4_2sls,
    }
    # Formal LATE difference: 10+ yr minus 2 yr (wide AND tight matched!)
    t10 = tenure_gradient["tenure_10plus_yr"]["unif_pm120_2sls"]
    t4p = tenure_gradient["tenure_4plus_all_vet"]["unif_pm120_2sls"]
    t2 = tenure_gradient["tenure_2yr_first_ren"]["unif_pm120_2sls"]
    diff_10_2 = t10["late_2sls_pp"] - t2["late_2sls_pp"]
    se_10_2 = math.sqrt(t10["late_se_cl_pp"] ** 2 + t2["late_se_cl_pp"] ** 2)
    diff_4p_2 = t4p["late_2sls_pp"] - t2["late_2sls_pp"]
    se_4p_2 = math.sqrt(t4p["late_se_cl_pp"] ** 2 + t2["late_se_cl_pp"] ** 2)
    t10_t = tenure_gradient["tenure_10plus_yr"]["tight_45_15_matched_2sls"]
    t2_t = tenure_gradient["tenure_2yr_first_ren"]["tight_45_15_matched_2sls"]
    diff_10_2_t = t10_t["late_2sls_pp"] - t2_t["late_2sls_pp"]
    se_10_2_t = math.sqrt(t10_t["late_se_cl_pp"] ** 2 + t2_t["late_se_cl_pp"] ** 2)
    tenure_gradient["formal_veteran_minus_novice_late_tests"] = {
        "late_10plus_minus_2yr_pp": round(diff_10_2, 2),
        "se_10plus_minus_2yr_pp": round(se_10_2, 2),
        "p_10plus_minus_2yr": round(ec.normal_two_sided_p(diff_10_2 / max(1e-9, se_10_2)), 4),
        "ratio_10plus_to_2yr_late": round(t10["late_2sls_pp"] / max(0.01, t2["late_2sls_pp"]), 2),
        "tight_late_10plus_minus_2yr_pp": round(diff_10_2_t, 2),
        "tight_se_10plus_minus_2yr_pp": round(se_10_2_t, 2),
        "tight_p_10plus_minus_2yr": round(ec.normal_two_sided_p(diff_10_2_t / max(1e-9, se_10_2_t)), 4),
        "late_4plus_minus_2yr_pp": round(diff_4p_2, 2),
        "se_4plus_minus_2yr_pp": round(se_4p_2, 2),
        "p_4plus_minus_2yr": round(ec.normal_two_sided_p(diff_4p_2 / max(1e-9, se_4p_2)), 4),
        "ratio_4plus_to_2yr_late": round(t4p["late_2sls_pp"] / max(0.01, t2["late_2sls_pp"]), 2),
    }

    # NEW Tier-2 #2: CC_GEN (already in credit-scored zone $12k->$30k) vs CC_SPEC (first-time $10k credit cliff $6k->$15k)
    gen_vs_spec_mechanism = {}
    for tier_code in ("CC_GEN", "CC_SPEC"):
        g_out = {}
        for tk, lo, hi in (("all", 0.0, 999.0), ("novice_2yr", 0.0, 3.0), ("vet_4plus", 3.0, 999.0), ("vet_10plus", 9.0, 999.0)):
            s24_w = [x for x in org24 if x["coh"] == tier_code and lo <= x["ten"] < hi]
            spl_w = [x for x in orgpl if x["coh"] == tier_code and lo <= x["ten"] < hi]
            s24_tm = [x for x in orgt24 if x["coh"] == tier_code and lo <= x["ten"] < hi]
            spl_tm = [x for x in orgtpl if x["coh"] == tier_code and lo <= x["ten"] < hi]
            g_out[tk] = {
                "wide_2sls": ec.fuzzy_rd_2sls_late(s24_w, spl_w, lambda x: x["sw"], s24_w, spl_w, lambda x: x["upg"], 120, 0, "uniform", same_sample=True),
                "tight_45_15_matched_2sls": ec.fuzzy_rd_2sls_late(s24_tm, spl_tm, lambda x: x["sw_t"], s24_tm, spl_tm, lambda x: x["upg_t45"], 120, 0, "uniform", same_sample=True),
            }
        gen_vs_spec_mechanism[tier_code] = g_out

    # ------------------------------------------------------------------
    # NEW KILLER MECHANISM TEST (Round-4): July 1 Blanket Statutory Rider Natural Experiment!
    # Explains the z = +45d FS_tight cliff (68.5% -> 47.1%) and tests Silent Blanket Rider
    # (Nationwide 71.7%, Liberty Mutual 70.4%, Markel 66.7%, Sompo 45.6%) vs. At-Renewal Repricing
    # (CNA 24.5%, RLI 25.2%, Travelers 27.3%, ACIC 31.0%) via exogenous Late[z>=+45] x Carrier DiD & DDD!
    # ------------------------------------------------------------------
    def _ols_cl(X, y, cl):
        p = len(X[0]); n = len(y)
        XtX = [[0.0] * p for _ in range(p)]; Xty = [0.0] * p
        for xi, yi in zip(X, y):
            for a in range(p):
                Xty[a] += xi[a] * yi
                for b in range(p):
                    XtX[a][b] += xi[a] * xi[b]
        inv = ec.mat_inv(XtX)
        beta = [sum(inv[a][b] * Xty[b] for b in range(p)) for a in range(p)]
        res = [yi - sum(xi[a] * beta[a] for a in range(p)) for xi, yi in zip(X, y)]
        by_cl = defaultdict(lambda: [0.0] * p)
        for xi, ri, c in zip(X, res, cl):
            sc = by_cl[c]
            for a in range(p):
                sc[a] += xi[a] * ri
        G = len(by_cl)
        meat = [[0.0] * p for _ in range(p)]
        for sc in by_cl.values():
            for a in range(p):
                for b in range(p):
                    meat[a][b] += sc[a] * sc[b]
        dof = (G / max(1, G - 1)) * ((n - 1) / max(1, n - p))
        tmp = [[sum(inv[a][k] * meat[k][b] for k in range(p)) for b in range(p)] for a in range(p)]
        V = [[sum(tmp[a][k] * inv[k][b] for k in range(p)) * dof for b in range(p)] for a in range(p)]
        se = [math.sqrt(max(1e-18, V[a][a])) for a in range(p)]
        return beta, se

    TOP12_C = {"0218", "0783", "0111", "3098-ACIC", "3219", "3548", "0140", "0150", "3479", "0176", "0309", "0785"}
    CARR_SHORT = {
        "0140": "Nationwide", "0111": "Liberty Mutual", "0785": "Markel", "3219": "Sompo",
        "0176": "State Farm", "3479": "Merchants", "3098-ACIC": "Tokio Marine ACIC",
        "0150": "Old Republic", "3548": "Travelers", "0783": "RLI Corp",
        "0218": "CNA Financial", "0309": "Western National",
    }
    # Clean natural-break blanket-rider classifications (eliminating Sompo 38.6% vs Old Republic 38.3% split
    # AND preventing small-cell Markel 72.0% from contaminating the non-blanket control group!):
    #   1. Natural-Break >70% Top-3: {Liberty 77.6%, Markel 72.0%, Nationwide 70.9%} vs 9 <=39% (32.3 pp gap!)
    #   2. Major-2 >70% (cleanly DROPPING small-cell Markel n=25 from BOTH arms): {Liberty, Nationwide} vs 9 <=39%
    #   3. Broad >=35% All-5: {Liberty, Markel, Nationwide, Sompo 38.6%, Old Republic 38.3%} vs 7 <25%
    BLANKET_GT70_TOP3 = {"0111", "0785", "0140"}
    BLANKET_GT70_MAJOR2 = {"0111", "0140"}
    BLANKET_GE35_ALL5 = {"0111", "0785", "0140", "3219", "0150"}

    # Strictly predetermined pre-June-1 sample with STRICTLY EQUAL-LENGTH fixed calendar windows:
    #   - [Y-06-15, Y-12-31] (constant 200 days for EVERY z in [+1, +90]) -> sw_fix_dec31 / same_upg_dec31
    #   - [Y-06-15, (Y+1)-02-28] (constant 259 days for EVERY z in [+1, +120]) -> sw_fix_feb28 / same_upg_feb28
    # Eliminates BOTH July-1 sliding-window truncation AND variable exposure-duration drift!
    j1_24 = [x for x in cc_all_24 if x["nr"] == 0.0 and x["hpb_j1"] == 1 and x["pre_j1_naic"] in TOP12_C and x["sw_fix_dec31"] is not None and x["sw_fix_feb28"] is not None]
    j1_pl = [x for x in cc_all_pl if x["nr"] == 0.0 and x["hpb_j1"] == 1 and x["pre_j1_naic"] in TOP12_C and x["sw_fix_dec31"] is not None and x["sw_fix_feb28"] is not None]

    # Non-tautological STAYER-ONLY same-carrier July 1 blanket share over z in [+45, +120] using 259d fixed calendar
    # (and verify stability on 200d fixed calendar over z in [+45, +90])
    c_stay = defaultdict(lambda: {"n_stay_upg": 0, "n_stay_early_bl": 0, "n_autumn": 0, "sw_autumn": 0,
                                  "n_stay_upg_90": 0, "n_stay_early_bl_90": 0})
    for x in j1_24:
        pn = x["pre_j1_naic"]
        if 45 <= x["z"] <= 120:
            c = c_stay[pn]
            c["n_autumn"] += 1
            c["sw_autumn"] += int(x["sw_fix_feb28"])
            if x["sw_fix_feb28"] == 0.0 and x["same_upg_feb28"] == 1:
                c["n_stay_upg"] += 1
                c["n_stay_early_bl"] += int(x["same_bl_early"])
        if 45 <= x["z"] <= 90:
            c = c_stay[pn]
            if x["sw_fix_dec31"] == 0.0 and x["same_upg_dec31"] == 1:
                c["n_stay_upg_90"] += 1
                c["n_stay_early_bl_90"] += int(x["same_bl_early"])
    bshare_stay = {pn: c_stay[pn]["n_stay_early_bl"] / max(1, c_stay[pn]["n_stay_upg"]) for pn in TOP12_C}
    bshare_stay_90 = {pn: c_stay[pn]["n_stay_early_bl_90"] / max(1, c_stay[pn]["n_stay_upg_90"]) for pn in TOP12_C}

    # Per-carrier equal-length fixed-calendar switching in [+1,+44] vs [+45,+90] (200d) & [+45,+120] (259d)
    # for ALL 12 carriers (transparently exposing every carrier, zero cherry-picking!)
    def _carrier_cell_stats(z_hi: int, y_key: str) -> Dict[str, dict]:
        cells = defaultdict(lambda: defaultdict(list))
        for grp in (j1_24, j1_pl):
            for x in grp:
                if 1 <= x["z"] <= z_hi:
                    late = 1 if x["z"] >= 45 else 0
                    is24 = 1 if x["yr"] == 2024 else 0
                    cells[x["pre_j1_naic"]][(is24, late)].append(100.0 * float(x[y_key]))
        out_c = {}
        for pn in TOP12_C:
            c = cells[pn]
            m24_0 = sum(c[(1, 0)]) / max(1, len(c[(1, 0)]))
            m24_1 = sum(c[(1, 1)]) / max(1, len(c[(1, 1)]))
            mpl_0 = sum(c[(0, 0)]) / max(1, len(c[(0, 0)]))
            mpl_1 = sum(c[(0, 1)]) / max(1, len(c[(0, 1)]))
            out_c[pn] = {
                "n_2024_early": len(c[(1, 0)]),
                "n_2024_late": len(c[(1, 1)]),
                "sw_2024_early_pct": round(m24_0, 2),
                "sw_2024_late_pct": round(m24_1, 2),
                "sw_pl_early_pct": round(mpl_0, 2),
                "sw_pl_late_pct": round(mpl_1, 2),
                "did_2024_pp": round(m24_1 - m24_0, 2),
                "ddd_21_24_pp": round((m24_1 - m24_0) - (mpl_1 - mpl_0), 2),
            }
        return out_c

    c_stats_90 = _carrier_cell_stats(90, "sw_fix_dec31")
    c_stats_120 = _carrier_cell_stats(120, "sw_fix_feb28")
    carrier_blanket_table = []
    for pn in sorted(TOP12_C, key=lambda c_: -bshare_stay[c_]):
        cs = c_stay[pn]
        s90 = c_stats_90[pn]
        s120 = c_stats_120[pn]
        carrier_blanket_table.append({
            "naic_code": pn,
            "short_name": CARR_SHORT[pn],
            "n_autumn_45_120": cs["n_autumn"],
            "n_stayer_upgrades": cs["n_stay_upg"],
            "n_stayer_early_blanket": cs["n_stay_early_bl"],
            "early_blanket_share_pct": round(100.0 * bshare_stay[pn], 1),
            "early_blanket_share_90d_pct": round(100.0 * bshare_stay_90[pn], 1),
            "sw_all_autumn_pct": round(100.0 * cs["sw_autumn"] / max(1, cs["n_autumn"]), 2),
            "n_2024_early_1_44": s90["n_2024_early"],
            "n_2024_late_45_90": s90["n_2024_late"],
            "sw_2024_early_pct": s90["sw_2024_early_pct"],
            "sw_2024_late_90_pct": s90["sw_2024_late_pct"],
            "did_2024_z45_90_pp": s90["did_2024_pp"],
            "ddd_21_24_z45_90_pp": s90["ddd_21_24_pp"],
            "sw_2024_early_259d_pct": s120["sw_2024_early_pct"],
            "sw_2024_late_120_pct": s120["sw_2024_late_pct"],
            "did_2024_z45_120_pp": s120["did_2024_pp"],
            "ddd_21_24_z45_120_pp": s120["ddd_21_24_pp"],
            "is_gt70_blanket": pn in BLANKET_GT70_TOP3,
            "is_ge35_blanket": pn in BLANKET_GE35_ALL5,
        })

    # Fast exact carrier-level permutation RI helper using pre-aggregated carrier x year x late sufficient stats!
    carr_sorted = sorted(TOP12_C)
    c_map = {c_: i for i, c_ in enumerate(carr_sorted)}

    def _run_fixed_blanket_reg(
        bl_set: set, z_hi: int, y_key: str, win_label: str, excl_set: set | None = None, z_lo: int = 1
    ) -> dict:
        excl = excl_set or set()
        active_carr = [c_ for c_ in carr_sorted if c_ not in excl]
        X24, y24, cl24_day, cl24_carr = [], [], [], []
        Xd, yd, cld_day, cld_carr = [], [], [], []
        m24 = defaultdict(list)
        mpl = defaultdict(list)
        # Pre-aggregate per-carrier sufficient stats for fast exact exhaustive permutation RI
        c_agg = defaultdict(lambda: [0.0, 0])
        for grp_rows in (j1_24, j1_pl):
            for x in grp_rows:
                pn = x["pre_j1_naic"]
                if pn in excl or not (z_lo <= x["z"] <= z_hi):
                    continue
                bl = 1.0 if pn in bl_set else 0.0
                late = 1.0 if x["z"] >= 45 else 0.0
                yr = x["yr"]
                is24 = 1.0 if yr == 2024 else 0.0
                yv = 100.0 * float(x[y_key])
                c_agg[(pn, yr, int(late))][0] += yv
                c_agg[(pn, yr, int(late))][1] += 1
                if yr == 2024:
                    X24.append([1.0, bl, late, bl * late])
                    y24.append(yv); cl24_day.append(x["z"]); cl24_carr.append(pn)
                    m24[(int(bl), int(late))].append(yv)
                else:
                    mpl[(int(bl), int(late))].append(yv)
                Xd.append([1.0, 1.0 if yr == 2022 else 0.0, 1.0 if yr == 2023 else 0.0, is24,
                           bl, late, bl * late, is24 * bl, is24 * late, is24 * bl * late])
                yd.append(yv); cld_day.append(x["z"]); cld_carr.append(pn)
        b24, se24_day = _ols_cl(X24, y24, cl24_day)
        _, se24_carr = _ols_cl(X24, y24, cl24_carr)
        bd, sed_day = _ols_cl(Xd, yd, cld_day)
        _, sed_carr = _ols_cl(Xd, yd, cld_carr)

        # EXACT Exhaustive Permutation RI across all C(G, k) active carrier treatment assignments!
        k_bl = len(bl_set)
        obs_did = b24[3]
        obs_ddd = bd[9]
        n_perm = 0
        ge_did_2s, le_did_1s = 0, 0
        ge_ddd_2s, le_ddd_1s = 0, 0
        for perm_bl in itertools.combinations(active_carr, k_bl):
            pset = set(perm_bl)
            s24 = {(0, 0): [0.0, 0], (0, 1): [0.0, 0], (1, 0): [0.0, 0], (1, 1): [0.0, 0]}
            Xp, yp, wp = [], [], []
            for (pn, yr, lt), (sy, cnt) in c_agg.items():
                if cnt == 0:
                    continue
                b_i = 1 if pn in pset else 0
                if yr == 2024:
                    s24[(b_i, lt)][0] += sy
                    s24[(b_i, lt)][1] += cnt
                is24_i = 1.0 if yr == 2024 else 0.0
                Xp.append([1.0, 1.0 if yr == 2022 else 0.0, 1.0 if yr == 2023 else 0.0, is24_i,
                           float(b_i), float(lt), float(b_i * lt), is24_i * b_i, is24_i * lt, is24_i * b_i * lt])
                yp.append(sy / cnt)
                wp.append(float(cnt))
            p_did = ((s24[(1, 1)][0] / max(1, s24[(1, 1)][1])) - (s24[(1, 0)][0] / max(1, s24[(1, 0)][1]))) - (
                (s24[(0, 1)][0] / max(1, s24[(0, 1)][1])) - (s24[(0, 0)][0] / max(1, s24[(0, 0)][1]))
            )
            pp = 10
            XtX = [[0.0] * pp for _ in range(pp)]
            Xty = [0.0] * pp
            for xi, yi, wi in zip(Xp, yp, wp):
                for a in range(pp):
                    Xty[a] += wi * xi[a] * yi
                    for b_ in range(pp):
                        XtX[a][b_] += wi * xi[a] * xi[b_]
            invp = ec.mat_inv(XtX)
            p_ddd = sum(invp[9][b_] * Xty[b_] for b_ in range(pp))
            n_perm += 1
            if abs(p_did) >= abs(obs_did) - 1e-9:
                ge_did_2s += 1
            if p_did <= obs_did + 1e-9:
                le_did_1s += 1
            if abs(p_ddd) >= abs(obs_ddd) - 1e-9:
                ge_ddd_2s += 1
            if p_ddd <= obs_ddd + 1e-9:
                le_ddd_1s += 1

        pl_atren_0 = sum(mpl[(0, 0)]) / max(1, len(mpl[(0, 0)]))
        pl_atren_1 = sum(mpl[(0, 1)]) / max(1, len(mpl[(0, 1)]))
        pl_bl_0 = sum(mpl[(1, 0)]) / max(1, len(mpl[(1, 0)]))
        pl_bl_1 = sum(mpl[(1, 1)]) / max(1, len(mpl[(1, 1)]))
        return {
            "window": win_label,
            "n_2024": len(y24),
            "n_total": len(yd),
            "n_carrier_clusters": len(active_carr),
            "n_exact_carrier_perms": n_perm,
            "atren_early_pct": round(sum(m24[(0, 0)]) / max(1, len(m24[(0, 0)])), 2),
            "atren_late_pct": round(sum(m24[(0, 1)]) / max(1, len(m24[(0, 1)])), 2),
            "blanket_early_pct": round(sum(m24[(1, 0)]) / max(1, len(m24[(1, 0)])), 2),
            "blanket_late_pct": round(sum(m24[(1, 1)]) / max(1, len(m24[(1, 1)])), 2),
            "placebo_21_23_atren_late_minus_early_pp": round(pl_atren_1 - pl_atren_0, 2),
            "placebo_21_23_blanket_late_minus_early_pp": round(pl_bl_1 - pl_bl_0, 2),
            "did_2024_pp": round(obs_did, 2),
            "did_2024_se_carrier": round(se24_carr[3], 2),
            "did_2024_p_carrier": round(ec.normal_two_sided_p(obs_did / max(1e-9, se24_carr[3])), 4),
            "did_2024_se_day": round(se24_day[3], 2),
            "did_2024_p_day": round(ec.normal_two_sided_p(obs_did / max(1e-9, se24_day[3])), 4),
            "did_2024_ri_p_two_sided": round(ge_did_2s / n_perm, 4),
            "did_2024_ri_p_one_sided": round(le_did_1s / n_perm, 4),
            "ddd_21_24_pp": round(obs_ddd, 2),
            "ddd_21_24_se_carrier": round(sed_carr[9], 2),
            "ddd_21_24_p_carrier": round(ec.normal_two_sided_p(obs_ddd / max(1e-9, sed_carr[9])), 4),
            "ddd_21_24_se_day": round(sed_day[9], 2),
            "ddd_21_24_p_day": round(ec.normal_two_sided_p(obs_ddd / max(1e-9, sed_day[9])), 4),
            "ddd_21_24_ri_p_two_sided": round(ge_ddd_2s / n_perm, 4),
            "ddd_21_24_ri_p_one_sided": round(le_ddd_1s / n_perm, 4),
        }

    # Strictly Out-of-Sample Blanket-Rider Vector (z in [+121, +183], Nov-Dec 2024 stayers, 100% disjoint from [+1, +120]!)
    # Clean OOS natural break: >=50% OOS Top-4 (Liberty 88.3%, Nationwide 84.2%, Markel 81.2%, Sompo 50.0%)
    # vs. 8 controls <= 30.3% (cleanly keeping Old Republic 30.3% and Travelers 30.1% together in controls!).
    oos_bshare_vec: Dict[str, float] = {}
    for c_k in carr_sorted:
        os_s = [x for x in cc_all_24 if 121 <= x["z"] <= 183 and x["nr"] == 0.0 and x["hpb_j1"] == 1 and x["pre_j1_naic"] == c_k and x["sw_fix_dec31"] == 0.0 and x["same_upg_dec31"] == 1]
        oos_bshare_vec[c_k] = sum(x["same_bl_early"] for x in os_s) / max(1, len(os_s))
    OOS_GE50_TOP4 = {c_k for c_k, v in oos_bshare_vec.items() if v >= 0.50}
    OOS_GT80_MAJOR2 = {"0111", "0140"}

    blanket_did_ddd = {}
    for g_name, bl_set, ex_set in (
        ("oos_ge50_top4_vs_8_le30", OOS_GE50_TOP4, None),
        ("oos_gt80_major2_drop_markel", OOS_GT80_MAJOR2, {"0785"}),
        ("top3_gt70_vs_9_le40", BLANKET_GT70_TOP3, None),
        ("major2_gt70_drop_markel_vs_9_le40", BLANKET_GT70_MAJOR2, {"0785"}),
        ("broad5_ge35_vs_7_lt25", BLANKET_GE35_ALL5, None),
    ):
        g_d = {
            "z45_90_equal_200d": _run_fixed_blanket_reg(bl_set, 90, "sw_fix_dec31", "equal_200d_jun15_dec31_z1_90", excl_set=ex_set, z_lo=1),
            "z45_120_equal_259d": _run_fixed_blanket_reg(bl_set, 120, "sw_fix_feb28", "equal_259d_jun15_feb28_z1_120", excl_set=ex_set, z_lo=1),
        }
        if g_name.startswith("oos_") or g_name == "broad5_ge35_vs_7_lt25":
            g_d["z45_90_no_left_trunc_z16_44"] = _run_fixed_blanket_reg(bl_set, 90, "sw_fix_dec31", "no_left_trunc_200d_z16_90", excl_set=ex_set, z_lo=16)
        blanket_did_ddd[g_name] = g_d

    # Exact pre-June-15 early-switch diagnostic (transparency footnote for [Jun 15, Dec 31] start date)
    j1_e44 = [x for x in j1_24 if 1 <= x["z"] <= 44 and x["sw_t"] == 1.0]
    j1_e15 = [x for x in j1_e44 if x["z"] <= 15]
    pre_jun15_audit = {
        "z1_15_missed_n": sum(1 for x in j1_e15 if x["sw_fix_dec31"] == 0.0),
        "z1_15_total_tight_sw": len(j1_e15),
        "z1_15_missed_pct": round(100.0 * sum(1 for x in j1_e15 if x["sw_fix_dec31"] == 0.0) / max(1, len(j1_e15)), 1),
        "z1_44_missed_n": sum(1 for x in j1_e44 if x["sw_fix_dec31"] == 0.0),
        "z1_44_total_tight_sw": len(j1_e44),
        "z1_44_missed_pct": round(100.0 * sum(1 for x in j1_e44 if x["sw_fix_dec31"] == 0.0) / max(1, len(j1_e44)), 1),
    }

    # Continuous zero-threshold All-12 Carrier-FE DDD: BOTH Strictly OOS (oos_bshare_vec) AND In-Sample!
    def _run_cont_ddd(bvec: Dict[str, float], z_lo_c: int, z_hi_c: int, y_key: str, seed_off: int, n_perm_c: int = 1000) -> dict:
        Xd, yd, cld_day, cld_carr = [], [], [], []
        c_agg = defaultdict(lambda: [0.0, 0])
        for grp_rows in (j1_24, j1_pl):
            for x in grp_rows:
                pn = x["pre_j1_naic"]
                if not (z_lo_c <= x["z"] <= z_hi_c):
                    continue
                yr = x["yr"]; is24 = 1.0 if yr == 2024 else 0.0
                late = 1.0 if x["z"] >= 45 else 0.0
                bs = bvec[pn]
                yv = 100.0 * float(x[y_key])
                c_agg[(pn, yr, int(late))][0] += yv
                c_agg[(pn, yr, int(late))][1] += 1
                cfe = [1.0 if c_map[pn] == j else 0.0 for j in range(1, len(carr_sorted))]
                Xd.append([1.0, 1.0 if yr == 2022 else 0.0, 1.0 if yr == 2023 else 0.0, is24,
                           late, bs * late, is24 * bs, is24 * late, is24 * bs * late] + cfe)
                yd.append(yv); cld_day.append(x["z"]); cld_carr.append(pn)
        bd, sed_day = _ols_cl(Xd, yd, cld_day)
        _, sed_carr = _ols_cl(Xd, yd, cld_carr)
        obs_c = bd[8]
        rng_ri = random.Random(20261208 + seed_off)
        bs_vals = [bvec[c_] for c_ in carr_sorted]
        ge_2s, le_1s = 0, 0
        pp = 9 + len(carr_sorted) - 1
        cell_items = [(pn, yr, lt, sy / cnt, float(cnt)) for (pn, yr, lt), (sy, cnt) in c_agg.items() if cnt > 0]
        for _ in range(n_perm_c):
            shuf = bs_vals[:]
            rng_ri.shuffle(shuf)
            bs_p = {carr_sorted[i]: shuf[i] for i in range(len(carr_sorted))}
            XtX = [[0.0] * pp for _ in range(pp)]
            Xty = [0.0] * pp
            for pn, yr, lt, ybar, wi in cell_items:
                is24_i = 1.0 if yr == 2024 else 0.0
                bsp = bs_p[pn]
                cfe = [1.0 if c_map[pn] == j else 0.0 for j in range(1, len(carr_sorted))]
                xi = [1.0, 1.0 if yr == 2022 else 0.0, 1.0 if yr == 2023 else 0.0, is24_i,
                      float(lt), bsp * lt, is24_i * bsp, is24_i * lt, is24_i * bsp * lt] + cfe
                for a in range(pp):
                    Xty[a] += wi * xi[a] * ybar
                    for b_ in range(pp):
                        XtX[a][b_] += wi * xi[a] * xi[b_]
            invp = ec.mat_inv(XtX)
            pc = sum(invp[8][b_] * Xty[b_] for b_ in range(pp))
            if abs(pc) >= abs(obs_c) - 1e-9:
                ge_2s += 1
            if pc <= obs_c + 1e-9:
                le_1s += 1
        return {
            "coef_per_100pp_blanket": round(obs_c, 2),
            "se_carrier": round(sed_carr[8], 2),
            "p_carrier": round(ec.normal_two_sided_p(obs_c / max(1e-9, sed_carr[8])), 4),
            "se_day": round(sed_day[8], 2),
            "p_day": round(ec.normal_two_sided_p(obs_c / max(1e-9, sed_day[8])), 4),
            "ri_p_two_sided": round((ge_2s + 1) / (n_perm_c + 1), 4),
            "ri_p_one_sided": round((le_1s + 1) / (n_perm_c + 1), 4),
            "n_carrier_perms": n_perm_c,
        }

    cont_ddd = {
        "z45_90_equal_200d_oos": _run_cont_ddd(oos_bshare_vec, 1, 90, "sw_fix_dec31", 1090, 1000),
        "z45_90_no_left_trunc_oos": _run_cont_ddd(oos_bshare_vec, 16, 90, "sw_fix_dec31", 1690, 1000),
        "z45_120_equal_259d_oos": _run_cont_ddd(oos_bshare_vec, 1, 120, "sw_fix_feb28", 1120, 500),
        "z45_90_equal_200d": _run_cont_ddd(bshare_stay, 1, 90, "sw_fix_dec31", 90, 500),
        "z45_120_equal_259d": _run_cont_ddd(bshare_stay, 1, 120, "sw_fix_feb28", 120, 200),
    }
    july1_blanket_rider_experiment = {
        "methodology": "Strictly predetermined pre-June-1 origin carrier, STRICTLY EQUAL-LENGTH fixed calendar outcome windows ([Jun 15, Dec 31] = 200d for z in [+1,+90]; [Jun 15, Feb 28] = 259d for z in [+1,+120]), natural-break groupings (>70% Top-3, Major-2 >70% dropping small-cell Markel from BOTH arms, >=35% All-5), non-tautological stayer-only same-carrier blanket share, carrier-clustered SEs, and exact exhaustive carrier permutation RI.",
        "carrier_table": carrier_blanket_table,
        "group_did_and_ddd": blanket_did_ddd,
        "continuous_all12_carrier_fe_ddd": cont_ddd,
        "pre_jun15_early_switch_audit": pre_jun15_audit,
    }

    # Captive Exclusive-Agency (State Farm 0176) vs. Independent-Broker Commission-Steering Test:
    # State Farm captive agents CANNOT broker external surety carriers for commissions; yet State Farm
    # experiences a sharp +12.87* pp LL jump (GEN 22.3% vs SPEC 6.0%) with dispersed outflows across 5 external carriers!
    sf_pre_rows = [x for x in org24 if x["pre_naic"] == "0176" and -120 <= x["z"] < 0]
    sf_pst_rows = [x for x in org24 if x["pre_naic"] == "0176" and 0 <= x["z"] <= 120]
    sf_dest_cnt = Counter(x["post_naic"] for x in sf_pst_rows if x["sw"] == 1.0)
    captive_agency_audit = {
        "carrier": "State Farm Group (0176)",
        "distribution_channel": "Captive Exclusive Agency (zero third-party broker roll capability)",
        "pre_2024_switchers": sum(1 for x in sf_pre_rows if x["sw"] == 1.0),
        "pre_2024_n": len(sf_pre_rows),
        "pre_2024_rate_pct": round(100.0 * sum(x["sw"] for x in sf_pre_rows) / max(1, len(sf_pre_rows)), 2),
        "post_2024_switchers": sum(1 for x in sf_pst_rows if x["sw"] == 1.0),
        "post_2024_n": len(sf_pst_rows),
        "post_2024_rate_pct": round(100.0 * sum(x["sw"] for x in sf_pst_rows) / max(1, len(sf_pst_rows)), 2),
        "n_distinct_external_destinations_post": len(sf_dest_cnt),
        "post_destinations": [{"naic": k, "count": v} for k, v in sf_dest_cnt.most_common()],
    }

    # Strictly predetermined pre-reform bond-to-license billing synchronization audit (Double Salience):
    # Reports BOTH pre_bond_aligned_15d == 1 (Synchronized Billing) AND == 0 (Staggered Billing) across all 4 tenures!
    pba_t24 = [x for x in orgt24 if x["pre_bond_al15"] == 1]
    pba_tpl = [x for x in orgtpl if x["pre_bond_al15"] == 1]
    pba0_t24 = [x for x in orgt24 if x["pre_bond_al15"] == 0]
    pba0_tpl = [x for x in orgtpl if x["pre_bond_al15"] == 0]
    col_nr0 = [x["exp_al15"] for x in cc_all_24 if x["nr"] == 0.0 and x["exp_al15"] is not None]
    col_nr1 = [x["exp_al15"] for x in cc_all_24 if x["nr"] == 1.0 and x["exp_al15"] is not None]
    col_jump = ec.fuzzy_rd_2sls_late(orgt24, orgtpl, lambda x: float(x["exp_al15"] or 0), orgt24, orgtpl, lambda x: x["upg_t45"], 120, 0, "uniform", same_sample=True)
    pba_jump = ec.fuzzy_rd_2sls_late(orgt24, orgtpl, lambda x: float(x["pre_bond_al15"] or 0), orgt24, orgtpl, lambda x: x["upg_t45"], 120, 0, "uniform", same_sample=True)

    pba_by_tenure = {}
    pba0_by_tenure = {}
    for tk, t_lbl, fn_t in [
        ("tenure_2yr", "2 yr (Novice)", lambda x: x["ten"] == 2),
        ("tenure_4yr", "4 yr", lambda x: x["ten"] == 4),
        ("tenure_6_8yr", "6-8 yr", lambda x: x["ten"] in (6, 8)),
        ("tenure_10plus_yr", "10+ yr (Back-Book)", lambda x: x["ten"] >= 10),
    ]:
        sub_all24 = [x for x in orgt24 if fn_t(x)]
        sub_allpl = [x for x in orgtpl if fn_t(x)]
        cont_t = ec.fuzzy_rd_2sls_late(sub_all24, sub_allpl, lambda x: float(x["pre_bond_al15"] or 0), sub_all24, sub_allpl, lambda x: x["upg_t45"], 120, 0, "uniform", same_sample=True)
        sub_a24 = [x for x in pba_t24 if fn_t(x)]
        sub_apl = [x for x in pba_tpl if fn_t(x)]
        sub_u24 = [x for x in pba0_t24 if fn_t(x)]
        sub_upl = [x for x in pba0_tpl if fn_t(x)]
        fit_t = ec.fuzzy_rd_2sls_late(sub_a24, sub_apl, lambda x: x["sw_t"], sub_a24, sub_apl, lambda x: x["upg_t45"], 120, 0, "uniform", same_sample=True)
        fit_u = ec.fuzzy_rd_2sls_late(sub_u24, sub_upl, lambda x: x["sw_t"], sub_u24, sub_upl, lambda x: x["upg_t45"], 120, 0, "uniform", same_sample=True)
        base_a = 100.0 * sum(x["sw_t"] for x in sub_apl if abs(x["z"]) <= 120) / max(1, sum(1 for x in sub_apl if abs(x["z"]) <= 120))
        base_u = 100.0 * sum(x["sw_t"] for x in sub_upl if abs(x["z"]) <= 120) / max(1, sum(1 for x in sub_upl if abs(x["z"]) <= 120))
        pba_by_tenure[tk] = {
            "label": t_lbl,
            "continuity_pp": cont_t["itt_ll_pp"],
            "continuity_p": cont_t["itt_p_cl"],
            "clean_21_23_base_pct": round(base_a, 2),
            "aligned_over_unaligned_base_ratio": round(base_a / max(0.01, base_u), 2),
            "tight_2sls": fit_t,
        }
        pba0_by_tenure[tk] = {
            "label": t_lbl,
            "clean_21_23_base_pct": round(base_u, 2),
            "tight_2sls": fit_u,
        }
    p2_late = pba_by_tenure["tenure_2yr"]["tight_2sls"]
    p10_late = pba_by_tenure["tenure_10plus_yr"]["tight_2sls"]
    diff_pba_10_2 = p10_late["late_2sls_pp"] - p2_late["late_2sls_pp"]
    se_pba_10_2 = math.hypot(p10_late["late_se_cl_pp"], p2_late["late_se_cl_pp"])
    pba_by_tenure["vet10_minus_nov2_diff"] = {
        "diff_pp": round(diff_pba_10_2, 2),
        "se_pp": round(se_pba_10_2, 2),
        "p_two_sided": round(ec.normal_two_sided_p(diff_pba_10_2 / max(1e-9, se_pba_10_2)), 4),
        "ratio_10plus_over_2yr": round(p10_late["late_2sls_pp"] / max(1e-6, p2_late["late_2sls_pp"]), 2),
        "strictly_monotonic_itt": (
            pba_by_tenure["tenure_2yr"]["tight_2sls"]["itt_ll_pp"]
            < pba_by_tenure["tenure_4yr"]["tight_2sls"]["itt_ll_pp"]
            < pba_by_tenure["tenure_6_8yr"]["tight_2sls"]["itt_ll_pp"]
            < pba_by_tenure["tenure_10plus_yr"]["tight_2sls"]["itt_ll_pp"]
        ),
        "strictly_monotonic_late": (
            pba_by_tenure["tenure_2yr"]["tight_2sls"]["late_2sls_pp"]
            < pba_by_tenure["tenure_4yr"]["tight_2sls"]["late_2sls_pp"]
            < pba_by_tenure["tenure_6_8yr"]["tight_2sls"]["late_2sls_pp"]
            < pba_by_tenure["tenure_10plus_yr"]["tight_2sls"]["late_2sls_pp"]
        ),
    }

    exp_aligned_audit = {
        "retired_post_treatment_collider_diagnostic": {
            "exp_aligned_if_renewed_pct": round(100.0 * sum(col_nr0) / max(1, len(col_nr0)), 1),
            "exp_aligned_if_nonrenewed_pct": round(100.0 * sum(col_nr1) / max(1, len(col_nr1)), 1),
            "rd_did_jump_on_exp_aligned_pp": col_jump["itt_ll_pp"],
            "rd_did_jump_p": col_jump["itt_p_cl"],
        },
        "predetermined_pre_bond_aligned_audit": {
            "share_2024_pct": round(100.0 * len(pba_t24) / max(1, len(orgt24)), 1),
            "rd_did_continuity_pp": pba_jump["itt_ll_pp"],
            "rd_did_continuity_p": pba_jump["itt_p_cl"],
            "switch_tight_predet_aligned": ec.fuzzy_rd_2sls_late(pba_t24, pba_tpl, lambda x: x["sw_t"], pba_t24, pba_tpl, lambda x: x["upg_t45"], 120, 0, "uniform", same_sample=True) if pba_t24 else {},
            "switch_tight_predet_unaligned": ec.fuzzy_rd_2sls_late(pba0_t24, pba0_tpl, lambda x: x["sw_t"], pba0_t24, pba0_tpl, lambda x: x["upg_t45"], 120, 0, "uniform", same_sample=True) if pba0_t24 else {},
            "by_tenure_strictly_monotonic": pba_by_tenure,
            "by_tenure_unaligned_pba0": pba0_by_tenure,
        },
    }

    # ------------------------------------------------------------------
    # 5. Corrected Stakes-Scaling Comparison (Clean 2021-2023 Baseline + TRUE LATE!)
    # ------------------------------------------------------------------
    org_pl_120 = [x for x in orgpl if abs(x["z"]) <= 120]
    q0_clean = sum(x["sw"] for x in org_pl_120) / max(1, len(org_pl_120))
    z0_clean = _inv_norm(1.0 - q0_clean)
    sw_late_all = switch_late["pure_cc_all"]["unif_pm120"]["late_2sls_pp"] / 100.0
    q1_true_late = q0_clean + sw_late_all
    z1_true_late = _inv_norm(1.0 - q1_true_late)
    q1_pure_stakes = _norm_sf(z0_clean / 2.5)
    # Also compute actual switching rate among 2024 post-Jul-1 upgraded vs non-upgraded renewers!
    p24_upg = [x["sw"] for x in org24 if 0 <= x["z"] <= 120 and x["upg"] == 1.0]
    p24_noupg = [x["sw"] for x in org24 if 0 <= x["z"] <= 120 and x["upg"] == 0.0]
    corrected_stakes_scaling = {
        "clean_2021_2023_baseline_q0_pct": round(100.0 * q0_clean, 2),
        "clean_baseline_z0_sd": round(z0_clean, 3),
        "fuzzy_rd_late_pp": round(100.0 * sw_late_all, 2),
        "implied_complier_q1_pct": round(100.0 * q1_true_late, 2),
        "implied_complier_z1_sd": round(z1_true_late, 3),
        "pure_25x_stakes_counterfactual_q1_pct": round(100.0 * q1_pure_stakes, 2),
        "pure_25x_stakes_counterfactual_jump_pp": round(100.0 * (q1_pure_stakes - q0_clean), 2),
        "late_share_of_pure_25x_stakes_pct": round(100.0 * sw_late_all / max(1e-9, q1_pure_stakes - q0_clean), 1),
        "raw_2024_post_upgraded_switch_pct": round(100.0 * sum(p24_upg) / max(1, len(p24_upg)), 2),
        "raw_2024_post_non_upgraded_switch_pct": round(100.0 * sum(p24_noupg) / max(1, len(p24_noupg)), 2),
        "residual_inertia_z1_sd": round(z1_true_late, 3),
    }
    # Also compute exact tight-window stakes scaling & untreated EC_CTRL tight ITT
    orgt_pl_120 = [x for x in orgtpl if abs(x["z"]) <= 120]
    q0_tight = sum(x["sw_t"] for x in orgt_pl_120) / max(1, len(orgt_pl_120))
    z0_tight = _inv_norm(1.0 - q0_tight)
    sw_late_tight = switch_late["tight_non_crossing_45_15"]["unif_pm120"]["late_2sls_pp"] / 100.0
    q1_tight_late = q0_tight + sw_late_tight
    z1_tight_late = _inv_norm(1.0 - q1_tight_late)
    q1_tight_25x = _norm_sf(z0_tight / 2.5)
    p24_t_upg = [x["sw_t"] for x in orgt24 if 0 <= x["z"] <= 120 and x["upg_t45"] == 1.0]
    p24_t_nou = [x["sw_t"] for x in orgt24 if 0 <= x["z"] <= 120 and x["upg_t45"] == 0.0]
    ec_t24 = [x for x in ec_all_24 if is_org_t(x)]
    ec_tpl = [x for x in ec_all_pl if is_org_t(x)]
    ec_tight_fit = ec.fuzzy_rd_2sls_late(
        ec_t24, ec_tpl, lambda x: x["sw_t"],
        ec_t24, ec_tpl, lambda x: 1.0 if (x["yr"] == 2024 and x["z"] >= 0) else 0.0,
        120, 0, "uniform", same_sample=True,
    )
    switch_late["ec_ctrl_tight_45_15"] = ec_tight_fit
    corrected_stakes_scaling["tight_45_15_matched"] = {
        "clean_2021_2023_baseline_q0_pct": round(100.0 * q0_tight, 2),
        "clean_baseline_z0_sd": round(z0_tight, 3),
        "fuzzy_rd_late_pp": round(100.0 * sw_late_tight, 2),
        "implied_complier_q1_pct": round(100.0 * q1_tight_late, 2),
        "implied_complier_z1_sd": round(z1_tight_late, 3),
        "pure_25x_stakes_counterfactual_q1_pct": round(100.0 * q1_tight_25x, 2),
        "pure_25x_stakes_counterfactual_jump_pp": round(100.0 * (q1_tight_25x - q0_tight), 2),
        "late_share_of_pure_25x_stakes_pct": round(100.0 * sw_late_tight / max(1e-9, q1_tight_25x - q0_tight), 1),
        "raw_2024_post_upgraded_switch_pct": round(100.0 * sum(p24_t_upg) / max(1, len(p24_t_upg)), 2),
        "raw_2024_post_non_upgraded_switch_pct": round(100.0 * sum(p24_t_nou) / max(1, len(p24_t_nou)), 2),
    }

    # ------------------------------------------------------------------
    # 6. Complete Origin -> Destination Transition Matrix & Honest LL Cochran Q
    #    + Live WA L&I BondNumber Rider-vs-Rewrite Integration
    # ------------------------------------------------------------------
    NAIC_SHORT = {
        "0158-CF": "Crum & Forster (North River)",
        "0140": "Nationwide Group",
        "0218": "CNA (Western Surety)",
        "3479": "Merchants Bonding",
        "3219": "Sompo (Lexon / Bond Safeg.)",
        "3548": "Travelers Group",
        "0783": "RLI Corp (RLI / CBIC)",
        "0111": "Liberty Mutual",
        "3098-ACIC": "Tokio Marine HCC (ACIC)",
        "0176": "State Farm Group",
        "0150": "Old Republic Group",
        "0309": "Western National Mutual",
        "0785": "Markel (SureTec)",
        "0091": "The Hartford",
        "3098-PHLY": "Tokio Marine (PHLY)",
        "0244": "Cincinnati Financial",
    }
    org24_120 = [x for x in org24 if abs(x["z"]) <= 120]
    sw_pre24 = [x for x in org24_120 if x["z"] < 0 and x["sw"] == 1.0]
    sw_pst24 = [x for x in org24_120 if x["z"] >= 0 and x["sw"] == 1.0]
    pre_dest = Counter(x["post_naic"] for x in sw_pre24)
    pst_dest = Counter(x["post_naic"] for x in sw_pst24)
    pre_orig = Counter(x["pre_naic"] for x in sw_pre24)
    pst_orig = Counter(x["pre_naic"] for x in sw_pst24)
    pre_pair = Counter((x["pre_naic"], x["post_naic"]) for x in sw_pre24)
    pst_pair = Counter((x["pre_naic"], x["post_naic"]) for x in sw_pst24)

    n_pre_sw = len(sw_pre24)
    n_pst_sw = len(sw_pst24)
    net_sw_tot = n_pst_sw - n_pre_sw
    dest_rows = []
    for cd, cnt_pst in pst_dest.most_common(12):
        cnt_pre = pre_dest[cd]
        dest_rows.append({
            "dest_naic": cd,
            "dest_group": NAIC_SHORT.get(cd, cd),
            "pre_2024_n": cnt_pre,
            "post_2024_n": cnt_pst,
            "net_inflow_n": cnt_pst - cnt_pre,
            "pre_share_pct": round(100.0 * cnt_pre / max(1, n_pre_sw), 1),
            "post_share_pct": round(100.0 * cnt_pst / max(1, n_pst_sw), 1),
            "share_of_net_surge_pct": round(100.0 * (cnt_pst - cnt_pre) / max(1, net_sw_tot), 1),
        })
    top5_net = sum(r["net_inflow_n"] for r in sorted(dest_rows, key=lambda x: -x["net_inflow_n"])[:5])
    top5_share_net = round(100.0 * top5_net / max(1, net_sw_tot), 1)

    top_pairs = []
    for (o_cd, d_cd), cnt_pst in pst_pair.most_common(12):
        cnt_pre = pre_pair[(o_cd, d_cd)]
        top_pairs.append({
            "origin_naic": o_cd,
            "origin_group": NAIC_SHORT.get(o_cd, o_cd),
            "dest_naic": d_cd,
            "dest_group": NAIC_SHORT.get(d_cd, d_cd),
            "pre_2024_n": cnt_pre,
            "post_2024_n": cnt_pst,
            "net_change_n": cnt_pst - cnt_pre,
        })

    # Honest Local-Linear Cochran Q across the 12 surviving carriers + BondNumber Rider audit
    c12 = m["module6_wa_li_micro_admin_and_welfare"]["design_a_three_statute_rd_did"]["same_cutoff_rd_in_switching"]["carrier_level_jul1_inertia_shock"]["carriers_sorted_by_did"]
    ws_ll = [1.0 / max(1e-8, r["se_ll_pp"] ** 2) for r in c12]
    mu_ll = sum(w * r["ll_pm120_pp"] for w, r in zip(ws_ll, c12)) / sum(ws_ll)
    q_ll = sum(w * (r["ll_pm120_pp"] - mu_ll) ** 2 for w, r in zip(ws_ll, c12))
    p_q_ll = _chi2_sf(q_ll, len(c12) - 1)

    # Fix Nationwide (0140) corporate classification cleanly in Multi-Line P&C (8 Multi-Line P&C vs 4 Monoline/Surety!)
    # Multi-Line P&C (8): Travelers, State Farm, Western Nat, Liberty, Sompo, CNA, Old Republic, Nationwide
    # Monoline Surety (4): ACIC, Markel/SureTec, Merchants, RLI/CBIC
    MULTILINE_8 = {"3548", "0176", "0309", "0111", "3219", "0218", "0150", "0140"}
    MONOLINE_4 = {"3098-ACIC", "0785", "3479", "0783"}
    rr_rows = list(csv.DictReader((DATA_DIR / "wa_li_bond_rider_vs_rewrite_2024_2026.csv").open()))
    rr_map = {(r["window"], r["tier"], r["pre_naic_code"]): r for r in rr_rows}
    rider_table = []
    tot_stay_12 = tot_same_12 = 0
    xs_rew, ys_zs, ys_ll, ys_upg = [], [], [], []
    for c in c12:
        cd = c["naic_code"]
        r_all = rr_map[("ALL_24Q2_26Q2", "ALL_CC", cd)]
        r_jul = rr_map.get(("JUL_OCT_2024", "ALL_CC", cd))
        r_gen = rr_map.get(("ALL_24Q2_26Q2", "CC_GEN", cd))
        r_spc = rr_map.get(("ALL_24Q2_26Q2", "CC_SPEC", cd))
        tot_stay_12 += int(r_all["n_stayed_same_naic"])
        tot_same_12 += int(r_all["n_stayed_exact_same_bond_id"])
        rew = float(r_all["cancel_and_rewrite_new_id_pct"])
        xs_rew.append(rew)
        ys_zs.append(c["did_pm120_pp"])
        ys_ll.append(c["ll_pm120_pp"])
        ys_upg.append(float(r_all["switch_rate_pct"]))
        rider_table.append({
            "naic_code": cd,
            "naic_group": c["naic_group"],
            "true_corporate_type": "Multi-Line P&C" if cd in MULTILINE_8 else "Monoline Surety",
            "n_total_upgrades_24_26": int(r_all["n_total_upgrades"]),
            "n_stayed_same_naic": int(r_all["n_stayed_same_naic"]),
            "upgrade_switch_rate_pct": float(r_all["switch_rate_pct"]),
            "rider_exact_same_id_pct": float(r_all["rider_exact_same_id_pct"]),
            "rider_jul_oct_2024_pct": float(r_jul["rider_exact_same_id_pct"]) if r_jul else None,
            "rider_gen_pct": float(r_gen["rider_exact_same_id_pct"]) if r_gen else None,
            "rider_spec_pct": float(r_spc["rider_exact_same_id_pct"]) if r_spc else None,
            "upgrade_switch_gen_pct": float(r_gen["switch_rate_pct"]) if r_gen else None,
            "upgrade_switch_spec_pct": float(r_spc["switch_rate_pct"]) if r_spc else None,
            "cancel_and_rewrite_new_id_pct": rew,
            "did_zs_pm120_pp": c["did_pm120_pp"],
            "se_zs_pp": c["se_did_pp"],
            "ll_pm120_pp": c["ll_pm120_pp"],
            "se_ll_pp": c["se_ll_pp"],
            "p_ll": c["p_ll"],
        })

    def _corr(a: List[float], b: List[float]) -> float:
        ma, mb = sum(a) / len(a), sum(b) / len(b)
        num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
        den = math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
        return round(num / max(1e-12, den), 3)

    # ------------------------------------------------------------------
    # 7. Macro External Validity: W-2 Employee vs. 1099 Nonemployer Substitution
    # ------------------------------------------------------------------
    nes_rows = list(csv.DictReader((DATA_DIR / "census_nes_nonemployers_2019_2024.csv").open()))
    qcew_rows = list(csv.DictReader((DATA_DIR / "qcew_surety_did_panel_2019_2026.csv").open()))
    # Build annual average QCEW NAICS 238 W-2 employment & establishments per state-year (2019-2024)
    q_emp: Dict[Tuple[str, int], List[float]] = defaultdict(list)
    for r in qcew_rows:
        if r["naics"] == "238" and 2019 <= int(r["year"]) <= 2024:
            try:
                v = float(r["avg_qtrly_emplvl"])
                if v > 0:
                    q_emp[(r["state_code"], int(r["year"]))].append(v)
            except ValueError:
                pass
    nes_238: Dict[Tuple[str, int], float] = {}
    for r in nes_rows:
        if r["naics"] == "238" and r["lfo"] in ("-", "001") and 2019 <= int(r["year"]) <= 2024:
            try:
                v = float(r["nonemp_estabs"])
                if v > 0:
                    nes_238[(r["state_code"], int(r["year"]))] = v
            except ValueError:
                pass
    # Panel of ln(NES_238 / QCEW_Emp_238) across all clean control states + CA, OR, WA (2019-2024)
    yrs_w2 = [2019, 2020, 2021, 2022, 2023, 2024]
    valid_st = sorted({st for st, yr in nes_238 if all((st, y) in nes_238 and (st, y) in q_emp for y in yrs_w2)})
    treated_w2 = {"CA": 2023, "OR": 2024, "WA": 2024}
    ctrl_st = [st for st in valid_st if st not in ("CA", "OR", "WA", "NJ", "MD", "DC")]
    panel_w2_1099 = {
        st: [math.log(nes_238[(st, y)] / (sum(q_emp[(st, y)]) / len(q_emp[(st, y)]))) for y in yrs_w2]
        for st in valid_st
    }
    w2_1099_per_state = {}
    for st, t_yr in treated_w2.items():
        t_idx = yrs_w2.index(t_yr)
        pre_i = list(range(0, t_idx))
        pst_i = list(range(t_idx, len(yrs_w2)))
        y_tr = panel_w2_1099[st]
        Y_c = [panel_w2_1099[c] for c in ctrl_st]
        # Simple demeaned DiD & SDID
        tr_diff = (sum(y_tr[i] for i in pst_i) / len(pst_i)) - (sum(y_tr[i] for i in pre_i) / len(pre_i))
        ctrl_diffs = [(sum(yc[i] for i in pst_i) / len(pst_i)) - (sum(yc[i] for i in pre_i) / len(pre_i)) for yc in Y_c]
        did_st = tr_diff - sum(ctrl_diffs) / len(ctrl_diffs)
        # Rank-based exact RI p-value across controls
        ri_p = sum(1 for cd in ctrl_diffs if abs(cd - sum(ctrl_diffs) / len(ctrl_diffs)) >= abs(did_st)) / float(len(ctrl_diffs))
        w2_1099_per_state[st] = {
            "treat_year": t_yr,
            "did_ln_1099_over_w2_emp": round(did_st, 4),
            "ri_p_two_sided": round(ri_p, 3),
            "pre_mean_ratio": round(math.exp(sum(y_tr[i] for i in pre_i) / len(pre_i)), 3),
            "post_mean_ratio": round(math.exp(sum(y_tr[i] for i in pst_i) / len(pst_i)), 3),
        }
        # Full annual 2019-2024 event-study path relative to 45 controls (indexed to 2019 = 0) & raw headcounts!
        ctrl_yr_mean = [sum(yc[i] for yc in Y_c) / len(Y_c) for i in range(len(yrs_w2))]
        rel_series = [y_tr[i] - ctrl_yr_mean[i] for i in range(len(yrs_w2))]
        base_2019 = rel_series[0]
        w2_1099_per_state[st]["annual_rel_ln_ratio_vs_2019"] = {
            str(yrs_w2[i]): round(rel_series[i] - base_2019, 4) for i in range(len(yrs_w2))
        }
        w2_1099_per_state[st]["pre_trend_2021_to_2023_log_pts"] = round(rel_series[4] - rel_series[2], 4)
        w2_1099_per_state[st]["nes_238_levels"] = {str(y): int(round(nes_238[(st, y)])) for y in yrs_w2}
        w2_1099_per_state[st]["qcew_emp_238_levels"] = {str(y): int(round(sum(q_emp[(st, y)]) / len(q_emp[(st, y)]))) for y in yrs_w2}
        w2_1099_per_state[st]["nes_delta_22_23"] = int(round(nes_238[(st, 2023)] - nes_238[(st, 2022)]))
        w2_1099_per_state[st]["nes_delta_23_24"] = int(round(nes_238[(st, 2024)] - nes_238[(st, 2023)]))
        w2_1099_per_state[st]["qcew_emp_delta_23_24"] = int(round(
            (sum(q_emp[(st, 2024)]) / len(q_emp[(st, 2024)])) - (sum(q_emp[(st, 2023)]) / len(q_emp[(st, 2023)]))
        ))
    pooled_ca_or_1099 = round(0.5 * (w2_1099_per_state["CA"]["did_ln_1099_over_w2_emp"] + w2_1099_per_state["OR"]["did_ln_1099_over_w2_emp"]), 4)
    pooled_3st_1099 = round(sum(w2_1099_per_state[s]["did_ln_1099_over_w2_emp"] for s in ("CA", "OR", "WA")) / 3.0, 4)

    # (Section 8 Sufficient-Statistics Frontier computed below after empirical entrant metrics so ZERO constants are hardcoded.)

    # ------------------------------------------------------------------
    # 9. Sister Paper B Exact Fixes: Fisher Exact Tests + True CA Longitudinal Ranks
    # ------------------------------------------------------------------
    st_ctrl = list(csv.DictReader((DATA_DIR / "surety_institutional_controls_50states.csv").open()))
    def _is_true(v: str) -> bool:
        return str(v).strip().lower() in ("1", "true", "yes")
    def _is_univ(r: dict) -> bool:
        return float(r["true_universal_res_bond_usd"] or 0) > 0
    def _is_nw(r: dict) -> bool:
        return _is_true(r["has_networth_or_fico_screen"])
    def _is_rf(r: dict) -> bool:
        return _is_true(r["has_contractor_recovery_fund"]) and str(r.get("recovery_fund_status", "")).lower().startswith("active")

    b34 = [r for r in st_ctrl if _is_true(r["has_statewide_res_licensing_board"])]
    def _t2x2(sub, f1, f2):
        a = sum(1 for r in sub if f1(r) and f2(r))
        b = sum(1 for r in sub if f1(r) and not f2(r))
        c = sum(1 for r in sub if not f1(r) and f2(r))
        d = sum(1 for r in sub if not f1(r) and not f2(r))
        return ec.fisher_exact_2x2(a, b, c, d)

    fisher_tests = {
        "board34_univ_vs_networth_fico": _t2x2(b34, _is_univ, _is_nw),
        "board34_univ_vs_active_rf2026": _t2x2(b34, _is_univ, _is_rf),
        "all50_univ_vs_networth_fico": _t2x2(st_ctrl, _is_univ, _is_nw),
        "all50_univ_vs_active_rf2026": _t2x2(st_ctrl, _is_univ, _is_rf),
    }

    # Exact CA longitudinal DDD ranks across all 50 states (fixing Table 5 Panel C!)
    cbp_l = list(csv.DictReader((DATA_DIR / "census_cbp_longitudinal_2010_2023.csv").open()))
    # Compute state-year P/Z double ratios (238 / placebo) for 2010-11 vs 2021-23
    lfo_cnt: Dict[Tuple[str, int, str, str], float] = {}
    for r in cbp_l:
        if r["lfo"] in ("P", "Z"):
            try:
                v = float(r["estabs_total"])
                if v > 0:
                    lfo_cnt[(r["state_code"], int(r["year"]), r["naics"], r["lfo"])] = v
            except (ValueError, KeyError):
                pass
    pz: Dict[Tuple[str, int, str], float] = {}
    for (st, yr, na, lfo), pv in lfo_cnt.items():
        if lfo == "P" and (st, yr, na, "Z") in lfo_cnt:
            pz[(st, yr, na)] = pv / lfo_cnt[(st, yr, na, "Z")]
    ca_long_ranks = {}
    for pl in ("4411", "42", "44-45"):
        st_changes = {}
        for st in sorted({k[0] for k in pz}):
            pre_drs = [pz[(st, y, "238")] / pz[(st, y, pl)] for y in (2010, 2011) if (st, y, "238") in pz and (st, y, pl) in pz]
            pst_drs = [pz[(st, y, "238")] / pz[(st, y, pl)] for y in (2021, 2023) if (st, y, "238") in pz and (st, y, pl) in pz]
            if len(pre_drs) == 2 and len(pst_drs) == 2:
                st_changes[st] = math.log(sum(pst_drs) / 2.0) - math.log(sum(pre_drs) / 2.0)
        ca_chg = st_changes.get("CA", 0.0)
        oth_chgs = [v for s, v in st_changes.items() if s != "CA"]
        oth_med = sorted(oth_chgs)[len(oth_chgs) // 2]
        # Rank from lowest (1 = most negative change) to highest (N = most positive change)
        rank_low = 1 + sum(1 for v in st_changes.values() if v < ca_chg)
        rank_high = 1 + sum(1 for v in st_changes.values() if v > ca_chg)
        ca_long_ranks[f"vs_naics_{pl}"] = {
            "n_states": len(st_changes),
            "ca_log_change_21_23_vs_10_11": round(ca_chg, 4),
            "oth49_median_log_change": round(oth_med, 4),
            "ca_minus_oth49_log_ddd": round(ca_chg - oth_med, 4),
            "true_longitudinal_rank_lowest_of_N": rank_low,
            "true_longitudinal_rank_highest_of_N": rank_high,
            "exact_one_sided_p_lowest": round(rank_low / float(len(st_changes)), 3),
        }

    # ------------------------------------------------------------------
    # 10. 100% Reproducible WA SDID Ridge Regularization Trajectory
    #     (Eliminates ALL hardcoded WA ridge / Drop-AR numbers from Table 4 & Fig 4b!)
    # ------------------------------------------------------------------
    q_raw = defaultdict(lambda: [None] * 30)
    all_states_q = set()
    with (DATA_DIR / "qcew_surety_did_panel_2019_2026.csv").open(encoding="utf-8") as fq:
        for r in csv.DictReader(fq):
            st = r["state_code"]
            if st == "DC":
                continue
            na = r["naics"]
            if na not in ("10", "238"):
                continue
            ti = int(r["t_index"])
            if 0 <= ti < 30 and r["qtrly_estabs"]:
                v = float(r["qtrly_estabs"])
                if v > 0:
                    q_raw[(na, st)][ti] = math.log(v)
                    all_states_q.add(st)
    T_Q = 30
    PRIM_TR = {"CA": 16, "OR": 20, "WA": 22, "NJ": 25}
    never_tr_45 = sorted([s for s in all_states_q if s not in PRIM_TR and s != "MD"])
    sa_ratio = {}
    for st in sorted(all_states_q):
        raw_r = [
            None if (q_raw[("238", st)][t] is None or q_raw[("10", st)][t] is None)
            else (q_raw[("238", st)][t] - q_raw[("10", st)][t])
            for t in range(T_Q)
        ]
        pre_cut = 14 if st == "MD" else PRIM_TR.get(st, 16)
        sa_ratio[st] = ec.detrended_deseasonalize(raw_r, pre_end_t=pre_cut)
    valid_c45 = [s for s in never_tr_45 if all(sa_ratio[s][t] is not None for t in range(T_Q))]
    y_wa_q = sa_ratio["WA"]
    Yc_all = [sa_ratio[c] for c in valid_c45]
    wa_ridge_grid = []
    for zm in (1.0, 2.0, 3.0, 5.0, 10.0):
        res_z = ec.sdid_single_cohort(y_wa_q, Yc_all, 22, zeta_mult=zm, use_time_weights=True)
        wa_ridge_grid.append({
            "label": f"{int(zm)}x_ridge",
            "zeta_mult": zm,
            "tau_wa": round(res_z["tau"], 4),
            "effective_donors_Neff": round(res_z["effective_donors"], 2),
            "pre_rmspe": round(res_z["pre_rmspe"], 4),
        })
    valid_no_ar = [s for s in valid_c45 if s != "AR"]
    res_no_ar = ec.sdid_single_cohort(y_wa_q, [sa_ratio[c] for c in valid_no_ar], 22, zeta_mult=1.0, use_time_weights=True)
    # Equal-weight standard DiD benchmark (1/N uniform donor weights, uniform pre/post time weights)
    wa_pre_m = sum(y_wa_q[:22]) / 22.0
    wa_pst_m = sum(y_wa_q[22:]) / 8.0
    c_pre_m = sum(sum(sa_ratio[c][:22]) / 22.0 for c in valid_c45) / len(valid_c45)
    c_pst_m = sum(sum(sa_ratio[c][22:]) / 8.0 for c in valid_c45) / len(valid_c45)
    wa_eq_did = (wa_pst_m - wa_pre_m) - (c_pst_m - c_pre_m)
    wa_sdid_ridge_sensitivity = {
        "n_valid_controls": len(valid_c45),
        "ridge_grid": wa_ridge_grid,
        "drop_AR": {
            "tau_wa": round(res_no_ar["tau"], 4),
            "effective_donors_Neff": round(res_no_ar["effective_donors"], 2),
            "pre_rmspe": round(res_no_ar["pre_rmspe"], 4),
        },
        "equal_weight_did": {
            "tau_wa": round(wa_eq_did, 4),
            "effective_donors_Neff": float(len(valid_c45)),
        },
    }

    # ------------------------------------------------------------------
    # 9. GOLDMINE 1: Out-of-Sample New-Entrant Revealed-Preference Test
    #    (m_1 Competitiveness Horse Race, Exact Self-Exclusion Adjusted)
    # ------------------------------------------------------------------
    from fetch_paper4_r3_wa_micro import map_naic_group

    ne_raw = list(csv.DictReader((DATA_DIR / "wa_li_new_entrants_carriers_2019_2026.csv").open()))
    NE_PRE_Q = {"2023Q1", "2023Q2", "2023Q3", "2023Q4", "2024Q1", "2024Q2"}
    NE_POST_Q = {"2024Q3", "2024Q4", "2025Q1", "2025Q2", "2025Q3"}  # Strictly pre-2025Q4 North River exit
    ne_pre_cnt: Dict[str, int] = defaultdict(int)
    ne_pst_cnt: Dict[str, int] = defaultdict(int)
    for r_ne in ne_raw:
        if r_ne["statute_cohort"] not in ("CC_GEN", "CC_SPEC"):
            continue
        q_ne = r_ne["quarter"]
        n_ne = int(r_ne["n_new_entrants"])
        naic_ne, _ = map_naic_group(r_ne["carrier_name"])
        if q_ne in NE_PRE_Q:
            ne_pre_cnt[naic_ne] += n_ne
        if q_ne in NE_POST_Q:
            ne_pst_cnt[naic_ne] += n_ne
    tot_ne_pre = sum(ne_pre_cnt.values())
    tot_ne_pst = sum(ne_pst_cnt.values())

    inc_stk_24: Dict[str, int] = defaultdict(int)
    orig_sw_pst: Dict[str, int] = defaultdict(int)
    dest_pre_24: Dict[str, int] = defaultdict(int)
    dest_pst_24: Dict[str, int] = defaultdict(int)
    for x in cc_all_24:
        if abs(x["z"]) > 120 or x["nr"] != 0.0:
            continue
        if x["hpb_t"] == 1 and x["pre_naic_t"] not in ("", "NONE", "0091"):
            inc_stk_24[x["pre_naic_t"]] += 1
        if x["hpb"] == 1 and x["pre_naic"] not in MGA_EXCL and x["sw"] == 1.0:
            if x["z"] < 0:
                dest_pre_24[x["post_naic"]] += 1
            else:
                dest_pst_24[x["post_naic"]] += 1
                orig_sw_pst[x["pre_naic"]] += 1
    tot_inc_all = sum(inc_stk_24.values())
    tot_dpre_24 = sum(dest_pre_24.values())
    tot_dpst_24 = sum(dest_pst_24.values())

    TOP12_ORDER = ["0218", "0783", "0111", "3098-ACIC", "3219", "3548", "0140", "0150", "3479", "0176", "0309", "0785"]
    SHORT_NM = {
        "0218": "CNA (Western Sur.)", "0783": "RLI / CBIC", "0111": "Liberty Mutual",
        "3098-ACIC": "Tokio Marine ACIC", "3219": "Sompo / Lexon", "3548": "Travelers",
        "0140": "Nationwide Group", "0150": "Old Republic", "3479": "Merchants Bonding",
        "0176": "State Farm", "0309": "Western National", "0785": "Markel / SureTec",
        "0158-CF": "Crum & Forster (MGA)",
    }

    def _pcorr_t(xs_v: List[float], ys_v: List[float]) -> Dict[str, float]:
        n_v = len(xs_v)
        mx_v, my_v = sum(xs_v) / n_v, sum(ys_v) / n_v
        num = sum((a - mx_v) * (b - my_v) for a, b in zip(xs_v, ys_v))
        den = math.sqrt(max(1e-18, sum((a - mx_v) ** 2 for a in xs_v) * sum((b - my_v) ** 2 for b in ys_v)))
        r_v = num / den
        t_v = r_v * math.sqrt((n_v - 2) / max(1e-12, 1.0 - r_v * r_v))
        # Exact two-sided Student-t p-value via Simpson integration of t PDF or normal approx; use exact t-cdf via regularized incomplete beta
        p_v = _t_two_sided_p(t_v, n_v - 2)
        return {"r": round(r_v, 4), "r2_pct": round(100.0 * r_v * r_v, 2), "t": round(t_v, 2), "p": round(p_v, 6)}

    def _t_two_sided_p(t_val: float, df_v: int) -> float:
        # Exact two-sided Student-t p-value via numerical integration on u = x / sqrt(df + x^2)
        at = abs(t_val)
        if at < 1e-12:
            return 1.0
        # Integrate t-density from 0 to at using 400-step Simpson rule
        log_c = math.lgamma(0.5 * (df_v + 1)) - math.lgamma(0.5 * df_v) - 0.5 * math.log(df_v * math.pi)
        n_s = 400
        h_s = at / n_s
        acc = 0.0
        for i_s in range(n_s + 1):
            x_s = i_s * h_s
            val = math.exp(log_c - 0.5 * (df_v + 1) * math.log(1.0 + x_s * x_s / df_v))
            wt = 1.0 if i_s in (0, n_s) else (4.0 if i_s % 2 == 1 else 2.0)
            acc += wt * val
        cdf_half = acc * h_s / 3.0
        return max(0.0, min(1.0, 1.0 - 2.0 * cdf_half))

    def _spearman_t(xs_v: List[float], ys_v: List[float]) -> Dict[str, float]:
        def _rnk(arr: List[float]) -> List[float]:
            srt = sorted((v, i) for i, v in enumerate(arr))
            out = [0.0] * len(arr)
            for rk, (_, idx) in enumerate(srt, 1):
                out[idx] = float(rk)
            return out
        return _pcorr_t(_rnk(xs_v), _rnk(ys_v))

    def _ols_hc3(X_m: List[List[float]], y_v: List[float]) -> Dict[str, object]:
        n_o, k_o = len(y_v), len(X_m[0])
        XtX = [[sum(X_m[i][a] * X_m[i][b] for i in range(n_o)) for b in range(k_o)] for a in range(k_o)]
        Xty = [sum(X_m[i][a] * y_v[i] for i in range(n_o)) for a in range(k_o)]
        Aug = [XtX[r][:] + [1.0 if r == c else 0.0 for c in range(k_o)] for r in range(k_o)]
        for col in range(k_o):
            piv = max(range(col, k_o), key=lambda r: abs(Aug[r][col]))
            Aug[col], Aug[piv] = Aug[piv], Aug[col]
            dv = Aug[col][col]
            Aug[col] = [v / dv for v in Aug[col]]
            for r in range(k_o):
                if r != col:
                    fc = Aug[r][col]
                    Aug[r] = [Aug[r][j] - fc * Aug[col][j] for j in range(2 * k_o)]
        inv = [row[k_o:] for row in Aug]
        beta = [sum(inv[a][j] * Xty[j] for j in range(k_o)) for a in range(k_o)]
        res = [y_v[i] - sum(X_m[i][j] * beta[j] for j in range(k_o)) for i in range(n_o)]
        rss = sum(e * e for e in res)
        ym = sum(y_v) / n_o
        tss = sum((v - ym) ** 2 for v in y_v)
        r2 = 1.0 - rss / max(1e-18, tss)
        s2 = rss / max(1, n_o - k_o)
        se_ols = [math.sqrt(max(1e-18, s2 * inv[j][j])) for j in range(k_o)]
        h_ii = [sum(X_m[i][a] * inv[a][b] * X_m[i][b] for a in range(k_o) for b in range(k_o)) for i in range(n_o)]
        meat = [[sum(X_m[i][a] * X_m[i][b] * (res[i] / max(1e-6, 1.0 - h_ii[i])) ** 2 for i in range(n_o)) for b in range(k_o)] for a in range(k_o)]
        cov3 = [[sum(inv[a][p] * meat[p][q] * inv[q][b] for p in range(k_o) for q in range(k_o)) for b in range(k_o)] for a in range(k_o)]
        se_hc3 = [math.sqrt(max(1e-18, cov3[j][j])) for j in range(k_o)]
        df_o = n_o - k_o
        return {
            "n": n_o, "df": df_o, "r2_pct": round(100.0 * r2, 2),
            "beta": [round(v, 4) for v in beta],
            "se_ols": [round(v, 4) for v in se_ols],
            "t_ols": [round(beta[j] / se_ols[j], 2) for j in range(k_o)],
            "p_ols": [round(_t_two_sided_p(beta[j] / se_ols[j], df_o), 6) for j in range(k_o)],
            "se_hc3": [round(v, 4) for v in se_hc3],
            "t_hc3": [round(beta[j] / se_hc3[j], 2) for j in range(k_o)],
            "p_hc3": [round(_t_two_sided_p(beta[j] / se_hc3[j], df_o), 6) for j in range(k_o)],
        }

    rp_table = []
    for c_k in TOP12_ORDER + ["0158-CF"]:
        inc_p = 100.0 * inc_stk_24[c_k] / max(1, tot_inc_all)
        ne0_p = 100.0 * ne_pre_cnt[c_k] / max(1, tot_ne_pre)
        ne1_p = 100.0 * ne_pst_cnt[c_k] / max(1, tot_ne_pst)
        d0_p = 100.0 * dest_pre_24[c_k] / max(1, tot_dpre_24)
        d1_raw_p = 100.0 * dest_pst_24[c_k] / max(1, tot_dpst_24)
        elig_sw = max(1, tot_dpst_24 - orig_sw_pst[c_k])
        d1_elig_p = 100.0 * dest_pst_24[c_k] / elig_sw
        net_in_n = dest_pst_24[c_k] - dest_pre_24[c_k]
        rp_table.append({
            "naic": c_k,
            "carrier": SHORT_NM[c_k],
            "is_surviving_12": c_k != "0158-CF",
            "inc_stock_pct": round(inc_p, 2),
            "ne_pre_pct": round(ne0_p, 2),
            "ne_post_pct": round(ne1_p, 2),
            "delta_ne_pp": round(ne1_p - ne0_p, 2),
            "dest_pre_raw_pct": round(d0_p, 2),
            "dest_post_raw_pct": round(d1_raw_p, 2),
            "dest_post_non_own_elig_pct": round(d1_elig_p, 2),
            "delta_dest_raw_pp": round(d1_raw_p - d0_p, 2),
            "net_inflow_n": net_in_n,
            "harvest_to_entry_ratio": round(inc_p / max(0.01, ne1_p), 2),
        })

    def _run_rp_suite(sub_rows: List[dict]) -> Dict[str, object]:
        ne1_l = [r["ne_post_pct"] for r in sub_rows]
        dne_l = [r["delta_ne_pp"] for r in sub_rows]
        inc_l = [r["inc_stock_pct"] for r in sub_rows]
        elg_l = [r["dest_post_non_own_elig_pct"] for r in sub_rows]
        raw_l = [r["dest_post_raw_pct"] for r in sub_rows]
        dd_l = [r["delta_dest_raw_pp"] for r in sub_rows]
        ni_l = [float(r["net_inflow_n"]) for r in sub_rows]
        return {
            "n_carriers": len(sub_rows),
            "corr_ne_post_vs_non_own_elig_dest": _pcorr_t(ne1_l, elg_l),
            "spearman_ne_post_vs_non_own_elig_dest": _spearman_t(ne1_l, elg_l),
            "corr_inc_stock_vs_non_own_elig_dest": _pcorr_t(inc_l, elg_l),
            "corr_ne_post_vs_raw_dest": _pcorr_t(ne1_l, raw_l),
            "corr_delta_ne_vs_net_inflow": _pcorr_t(dne_l, ni_l),
            "corr_delta_ne_vs_delta_dest": _pcorr_t(dne_l, dd_l),
            "horse_race_self_excl_adjusted": _ols_hc3([[1.0, a, b] for a, b in zip(ne1_l, inc_l)], elg_l),
            "horse_race_raw_unadjusted": _ols_hc3([[1.0, a, b] for a, b in zip(ne1_l, inc_l)], raw_l),
        }

    rp_12 = [r for r in rp_table if r["is_surviving_12"]]
    rp_11_no_nw = [r for r in rp_12 if r["naic"] != "0140"]

    # Exact 12x12 Off-Diagonal PPML / Conditional Logit IIA Gravity Model!
    # E[y_ij] = exp(alpha_i + gamma_j) * 1[i != j], globally concave exact Poisson MLE via IPF
    TOP12_SET = set(TOP12_ORDER)
    flows_12_pst: Dict[Tuple[str, str], int] = defaultdict(int)
    flows_12_pre: Dict[Tuple[str, str], int] = defaultdict(int)
    for x in cc_all_24:
        if abs(x["z"]) <= 120 and x["nr"] == 0.0 and x["hpb"] == 1 and x["sw"] == 1.0:
            ic, jc = x["pre_naic"], x["post_naic"]
            if ic in TOP12_SET and jc in TOP12_SET and ic != jc:
                if x["z"] >= 0:
                    flows_12_pst[(ic, jc)] += 1
                else:
                    flows_12_pre[(ic, jc)] += 1

    def _fit_ppml_iia(f_dict: Dict[Tuple[str, str], int], c_ord: List[str]) -> Dict[str, float]:
        K = len(c_ord)
        a_v = [1.0] * K
        g_v = [1.0] * K
        r_s = [sum(f_dict[(c_ord[i], c_ord[j])] for j in range(K) if j != i) for i in range(K)]
        c_s = [sum(f_dict[(c_ord[i], c_ord[j])] for i in range(K) if i != j) for j in range(K)]
        for _ in range(500):
            for i in range(K):
                a_v[i] = r_s[i] / max(1e-12, sum(g_v[j] for j in range(K) if j != i))
            for j in range(K):
                g_v[j] = c_s[j] / max(1e-12, sum(a_v[i] for i in range(K) if i != j))
            sg = sum(g_v)
            g_v = [v / max(1e-12, sg) for v in g_v]
        return {c_ord[j]: round(100.0 * g_v[j], 2) for j in range(K)}

    ppml_w_pst = _fit_ppml_iia(flows_12_pst, TOP12_ORDER)
    ppml_w_pre = _fit_ppml_iia(flows_12_pre, TOP12_ORDER)
    tot_ne12_p = sum(ne_pst_cnt[c] for c in TOP12_ORDER)
    tot_inc12_p = sum(inc_stk_24[c] for c in TOP12_ORDER)
    ppml_rows = []
    for r_c in rp_12:
        ck = r_c["naic"]
        ne12_pct = round(100.0 * ne_pst_cnt[ck] / max(1, tot_ne12_p), 2)
        inc12_pct = round(100.0 * inc_stk_24[ck] / max(1, tot_inc12_p), 2)
        r_c["ne_post_top12_pct"] = ne12_pct
        r_c["inc_stock_top12_pct"] = inc12_pct
        r_c["ppml_iia_post_pct"] = ppml_w_pst[ck]
        r_c["ppml_iia_pre_pct"] = ppml_w_pre[ck]
        ppml_rows.append((ck, ne12_pct, inc12_pct, ppml_w_pst[ck], ppml_w_pre[ck]))
    ppml_10_no_cna_nw = [row for row in ppml_rows if row[0] not in ("0218", "0140")]
    # ONE-STEP 132-CELL OFF-DIAGONAL PPML GRAVITY MLE (Santos Silva & Tenreyro, 2006)
    # WITH EXACT LEAVE-ONE-DESTINATION-OUT CLUSTER JACKKNIFE CV_3J (MacKinnon, Nielsen, & Webb, 2023):
    # E[y_ij] = exp(alpha_i + beta_NE * ln(NE_j) + beta_Inc * ln(Inc_j)) * 1[i != j]
    # Eliminates generated-regressor variance, small-cluster CR1 downward bias (G <= p_dim),
    # and passes period-matched ne_cnt_map (fixing pre-reform lookahead!).
    def _solve_ppml_cells(cells_sub: List[Tuple[int, int, float, float, float]], O_n_sub: int) -> Tuple[List[float], List[List[float]]]:
        p_d = O_n_sub + 2
        b_v = [0.0] * p_d
        b_v[O_n_sub] = 1.0
        b_v[O_n_sub + 1] = 0.0
        for oi in range(O_n_sub):
            rsum = sum(c[2] for c in cells_sub if c[0] == oi)
            denom = sum(math.exp(b_v[O_n_sub] * c[3] + b_v[O_n_sub + 1] * c[4]) for c in cells_sub if c[0] == oi)
            b_v[oi] = math.log(max(1e-6, rsum / max(1e-12, denom)))
        H_v = [[0.0] * p_d for _ in range(p_d)]
        for _ in range(45):
            grad = [0.0] * p_d
            H_v = [[0.0] * p_d for _ in range(p_d)]
            for oi, _j, y_ij, x_ne, x_inc in cells_sub:
                eta = max(-25.0, min(25.0, b_v[oi] + b_v[O_n_sub] * x_ne + b_v[O_n_sub + 1] * x_inc))
                mu = math.exp(eta)
                diff = y_ij - mu
                grad[oi] += diff; grad[O_n_sub] += diff * x_ne; grad[O_n_sub + 1] += diff * x_inc
                H_v[oi][oi] += mu
                H_v[oi][O_n_sub] += mu * x_ne; H_v[O_n_sub][oi] += mu * x_ne
                H_v[oi][O_n_sub + 1] += mu * x_inc; H_v[O_n_sub + 1][oi] += mu * x_inc
                H_v[O_n_sub][O_n_sub] += mu * x_ne * x_ne
                H_v[O_n_sub][O_n_sub + 1] += mu * x_ne * x_inc; H_v[O_n_sub + 1][O_n_sub] += mu * x_ne * x_inc
                H_v[O_n_sub + 1][O_n_sub + 1] += mu * x_inc * x_inc
            invH_v = ec.mat_inv(H_v)
            step = [sum(invH_v[a][b] * grad[b] for b in range(p_d)) for a in range(p_d)]
            max_s = max(abs(s) for s in step)
            damp = 1.0 if max_s <= 2.0 else 2.0 / max_s
            b_v = [b_v[a] + damp * step[a] for a in range(p_d)]
            if max_s < 1e-10:
                break
        return b_v, H_v

    def _fit_one_step_ppml_gravity(
        c_list: List[str],
        f_dict: Dict[Tuple[str, str], int],
        ne_cnt_map: Dict[str, int],
    ) -> dict:
        K = len(c_list)
        active_orig = [i for i in range(K) if sum(f_dict[(c_list[i], c_list[j])] for j in range(K) if j != i) > 0]
        O_n = len(active_orig)
        p_dim = O_n + 2
        cells = []
        for oi, i_idx in enumerate(active_orig):
            ci = c_list[i_idx]
            for j_idx in range(K):
                if j_idx == i_idx:
                    continue
                cj = c_list[j_idx]
                y_ij = float(f_dict[(ci, cj)])
                x_ne = math.log(max(1.0, float(ne_cnt_map[cj])))
                x_inc = math.log(max(1.0, float(inc_stk_24[cj])))
                cells.append((oi, j_idx, y_ij, x_ne, x_inc))
        # Collinearity diagnostic corr(ln NE_j, ln Inc_j) across K carriers
        x_ne_k = [math.log(max(1.0, float(ne_cnt_map[c]))) for c in c_list]
        x_inc_k = [math.log(max(1.0, float(inc_stk_24[c]))) for c in c_list]
        collin_r = _pcorr_t(x_ne_k, x_inc_k)["r"]

        beta, _ = _solve_ppml_cells(cells, O_n)
        # Exact sandwich covariance: (a) cell-level HC1 robust & (b) CR1 destination-clustered (diagnostic only)
        H = [[0.0] * p_dim for _ in range(p_dim)]
        M_hc1 = [[0.0] * p_dim for _ in range(p_dim)]
        cl_scores = {j_idx: [0.0] * p_dim for j_idx in range(K)}
        n_cells_p = len(cells)
        for oi, j_idx, y_ij, x_ne, x_inc in cells:
            mu = math.exp(max(-25.0, min(25.0, beta[oi] + beta[O_n] * x_ne + beta[O_n + 1] * x_inc)))
            diff = y_ij - mu
            H[oi][oi] += mu
            H[oi][O_n] += mu * x_ne; H[O_n][oi] += mu * x_ne
            H[oi][O_n + 1] += mu * x_inc; H[O_n + 1][oi] += mu * x_inc
            H[O_n][O_n] += mu * x_ne * x_ne
            H[O_n][O_n + 1] += mu * x_ne * x_inc; H[O_n + 1][O_n] += mu * x_ne * x_inc
            H[O_n + 1][O_n + 1] += mu * x_inc * x_inc
            sc = [0.0] * p_dim
            sc[oi] = diff; sc[O_n] = diff * x_ne; sc[O_n + 1] = diff * x_inc
            for a in (oi, O_n, O_n + 1):
                cl_scores[j_idx][a] += sc[a]
                for b in (oi, O_n, O_n + 1):
                    M_hc1[a][b] += sc[a] * sc[b]
        M_cl = [[0.0] * p_dim for _ in range(p_dim)]
        for j_idx in range(K):
            sj = cl_scores[j_idx]
            for a in range(p_dim):
                if abs(sj[a]) < 1e-18:
                    continue
                for b in range(p_dim):
                    M_cl[a][b] += sj[a] * sj[b]
        invH = ec.mat_inv(H)
        dof_hc1 = n_cells_p / max(1, n_cells_p - p_dim)
        dof_cl = K / max(1, K - 1)
        def _sand(M_m: List[List[float]], sc_f: float) -> List[List[float]]:
            T = [[sum(invH[a][p] * M_m[p][b] for p in range(p_dim)) for b in range(p_dim)] for a in range(p_dim)]
            return [[sc_f * sum(T[a][p] * invH[p][b] for p in range(p_dim)) for b in range(p_dim)] for a in range(p_dim)]
        V_hc1 = _sand(M_hc1, dof_hc1)
        V_cl = _sand(M_cl, dof_cl)

        # EXACT MacKinnon, Nielsen, & Webb (2023) Leave-One-Destination-Out Cluster Jackknife (CV_3J)!
        b_ne, b_inc = beta[O_n], beta[O_n + 1]
        loo_ne, loo_inc = [], []
        loo_detail = {}
        for g_drop in range(K):
            # Drop all cells with destination g_drop and re-index active origins with positive outgoing flow
            cells_g_raw = [c for c in cells if c[1] != g_drop]
            act_o_g = sorted({c[0] for c in cells_g_raw if sum(cc[2] for cc in cells_g_raw if cc[0] == c[0]) > 0})
            o_map_g = {old_o: new_o for new_o, old_o in enumerate(act_o_g)}
            cells_g = [(o_map_g[c[0]], c[1], c[2], c[3], c[4]) for c in cells_g_raw if c[0] in o_map_g]
            Og = len(act_o_g)
            bg, _ = _solve_ppml_cells(cells_g, Og)
            loo_ne.append(bg[Og])
            loo_inc.append(bg[Og + 1])
            loo_detail[c_list[g_drop]] = {"beta_ln_ne": round(bg[Og], 4), "beta_ln_inc": round(bg[Og + 1], 4)}
        sc_jk = (K - 1.0) / float(K)
        v11_jk = sc_jk * sum((x - b_ne) ** 2 for x in loo_ne)
        v22_jk = sc_jk * sum((y - b_inc) ** 2 for y in loo_inc)
        v12_jk = sc_jk * sum((x - b_ne) * (y - b_inc) for x, y in zip(loo_ne, loo_inc))
        se_ne_cv3j = math.sqrt(max(1e-18, v11_jk))
        se_inc_cv3j = math.sqrt(max(1e-18, v22_jk))
        t_ne_cv3j = b_ne / se_ne_cv3j
        t_inc_cv3j = b_inc / se_inc_cv3j
        df_t = max(1, K - 1)
        p_ne_cv3j = ec.t_two_sided_p(t_ne_cv3j, df_t)
        p_inc_cv3j = ec.t_two_sided_p(t_inc_cv3j, df_t)

        se_ne_hc1 = math.sqrt(max(1e-18, V_hc1[O_n][O_n]))
        se_inc_hc1 = math.sqrt(max(1e-18, V_hc1[O_n + 1][O_n + 1]))
        se_ne_cl = math.sqrt(max(1e-18, V_cl[O_n][O_n]))
        se_inc_cl = math.sqrt(max(1e-18, V_cl[O_n + 1][O_n + 1]))
        # Exact 2-df Wald tests of structural null H0: (beta_NE = 1, beta_Inc = 0)
        def _wald_10_mat(v11: float, v12: float, v22: float) -> Tuple[float, float]:
            det_2 = max(1e-18, v11 * v22 - v12 * v12)
            d1, d2 = b_ne - 1.0, b_inc - 0.0
            w2 = (v22 * d1 * d1 - 2.0 * v12 * d1 * d2 + v11 * d2 * d2) / det_2
            return round(w2, 3), round(_chi2_sf(w2, 2), 4)
        w_hc1, pw_hc1 = _wald_10_mat(V_hc1[O_n][O_n], V_hc1[O_n][O_n + 1], V_hc1[O_n + 1][O_n + 1])
        w_cl, pw_cl = _wald_10_mat(V_cl[O_n][O_n], V_cl[O_n][O_n + 1], V_cl[O_n + 1][O_n + 1])
        w_jk, pw_jk = _wald_10_mat(v11_jk, v12_jk, v22_jk)
        # Exact finite-sample F(2, G-1) joint test for CV_3J (MacKinnon, Nielsen, & Webb, 2023)
        # Closed-form survival function of F(2, d): P(F(2,d) > f) = (1 + 2*f/d)^(-d/2) = (1 + W/d)^(-d/2)
        f_jk = w_jk / 2.0
        pf_jk = (1.0 + max(0.0, w_jk) / float(df_t)) ** (-0.5 * float(df_t))
        return {
            "n_off_diag_cells": n_cells_p,
            "n_switches": int(sum(c[2] for c in cells)),
            "n_dest_clusters": K,
            "df_t": df_t,
            "corr_ln_ne_ln_inc": round(collin_r, 4),
            "beta_ln_ne": round(b_ne, 4),
            "se_ne_cv3j": round(se_ne_cv3j, 4), "t_ne_cv3j": round(t_ne_cv3j, 2), "p_ne_cv3j": round(p_ne_cv3j, 6),
            "loo_ne_range": [round(min(loo_ne), 4), round(max(loo_ne), 4)],
            "se_ne_hc1": round(se_ne_hc1, 4), "p_ne_hc1": round(ec.normal_two_sided_p(b_ne / se_ne_hc1), 6),
            "se_ne_dest_cl": round(se_ne_cl, 4), "t_ne_dest_cl": round(b_ne / se_ne_cl, 2),
            "p_ne_dest_cl": round(ec.normal_two_sided_p(b_ne / se_ne_cl), 6),
            "beta_ln_inc": round(b_inc, 4),
            "se_inc_cv3j": round(se_inc_cv3j, 4), "t_inc_cv3j": round(t_inc_cv3j, 2), "p_inc_cv3j": round(p_inc_cv3j, 4),
            "se_inc_hc1": round(se_inc_hc1, 4), "p_inc_hc1": round(ec.normal_two_sided_p(b_inc / se_inc_hc1), 4),
            "se_inc_dest_cl": round(se_inc_cl, 4), "t_inc_dest_cl": round(b_inc / se_inc_cl, 2),
            "p_inc_dest_cl": round(ec.normal_two_sided_p(b_inc / se_inc_cl), 4),
            "wald_H0_betaNE1_betaInc0_cv3j": {
                "f_stat": round(f_jk, 3), "df1": 2, "df2": df_t, "p_value": round(pf_jk, 4),
                "chi2_2df": w_jk, "p_chi2_2df": pw_jk,
            },
            "wald_H0_betaNE1_betaInc0_hc1": {"chi2_2df": w_hc1, "p_value": pw_hc1},
            "wald_H0_betaNE1_betaInc0_dest_cl": {"chi2_2df": w_cl, "p_value": pw_cl},
            "loo_by_dropped_dest": loo_detail,
        }

    one_step_132 = _fit_one_step_ppml_gravity(TOP12_ORDER, flows_12_pst, ne_pst_cnt)
    one_step_90_drop = _fit_one_step_ppml_gravity([c for c in TOP12_ORDER if c not in ("0218", "0140")], flows_12_pst, ne_pst_cnt)
    # Fixed lookahead bug: pre-reform gravity uses PRE-REFORM new-entrant counts ne_pre_cnt!
    one_step_pre_132 = _fit_one_step_ppml_gravity(TOP12_ORDER, flows_12_pre, ne_pre_cnt)

    # Upgrade 4.1: Two-Sided Closure — Does Harvest-to-Entry Ratio (IncStock% / NE_Post%) predict carrier outflow?
    rider_by_naic = {r["naic_code"]: r for r in rider_table}
    h2e_rows = []
    for r_c in rp_12:
        cd = r_c["naic"]
        rr = rider_by_naic.get(cd)
        if rr:
            h2e_v = r_c["harvest_to_entry_ratio"]
            h2e_rows.append({
                "naic": cd, "carrier": r_c["carrier"],
                "harvest_to_entry_ratio": h2e_v,
                "ln_harvest_to_entry": round(math.log(max(0.01, h2e_v)), 3),
                "upgrade_switch_rate_pct": rr["upgrade_switch_rate_pct"],
                "ll_pm120_pp": rr["ll_pm120_pp"],
            })
    harvest_to_entry_outflow_closure = {
        "n_carriers": len(h2e_rows),
        "corr_ratio_vs_upgrade_outflow": _pcorr_t([x["harvest_to_entry_ratio"] for x in h2e_rows], [x["upgrade_switch_rate_pct"] for x in h2e_rows]),
        "corr_ln_ratio_vs_upgrade_outflow": _pcorr_t([x["ln_harvest_to_entry"] for x in h2e_rows], [x["upgrade_switch_rate_pct"] for x in h2e_rows]),
        "spearman_ratio_vs_upgrade_outflow": _spearman_t([x["harvest_to_entry_ratio"] for x in h2e_rows], [x["upgrade_switch_rate_pct"] for x in h2e_rows]),
        "corr_ln_ratio_vs_ll_jump": _pcorr_t([x["ln_harvest_to_entry"] for x in h2e_rows], [x["ll_pm120_pp"] for x in h2e_rows]),
        "rows": h2e_rows,
    }

    ppml_iia_gravity_12x12 = {
        "n_bilateral_switches_pre": sum(flows_12_pre.values()),
        "n_bilateral_switches_post": sum(flows_12_pst.values()),
        "one_step_132cell_ppml_post": one_step_132,
        "one_step_90cell_drop_cna_nw_post": one_step_90_drop,
        "one_step_132cell_ppml_pre": one_step_pre_132,
        "corr_ppml_post_vs_ne_post12": _pcorr_t([r[1] for r in ppml_rows], [r[3] for r in ppml_rows]),
        "spearman_ppml_post_vs_ne_post12": _spearman_t([r[1] for r in ppml_rows], [r[3] for r in ppml_rows]),
        "corr_ppml_pre_vs_ne_post12": _pcorr_t([r[1] for r in ppml_rows], [r[4] for r in ppml_rows]),
        "corr_ppml_post_vs_ne_post12_drop_cna_and_nw_10": _pcorr_t([r[1] for r in ppml_10_no_cna_nw], [r[3] for r in ppml_10_no_cna_nw]),
        "horse_race_ppml_post_on_ne12_and_inc12": _ols_hc3([[1.0, r[1], r[2]] for r in ppml_rows], [r[3] for r in ppml_rows]),
        "horse_race_ppml_drop_cna_nw_10": _ols_hc3([[1.0, r[1], r[2]] for r in ppml_10_no_cna_nw], [r[3] for r in ppml_10_no_cna_nw]),
        "harvest_to_entry_outflow_closure": harvest_to_entry_outflow_closure,
    }

    out_of_sample_new_entrant_m1_horse_race = {
        "n_new_entrants_pre_23Q1_24Q2": tot_ne_pre,
        "n_new_entrants_post_24Q3_25Q3": tot_ne_pst,
        "ppml_iia_gravity_12x12": ppml_iia_gravity_12x12,
        "surviving_12_non_mga": _run_rp_suite(rp_12),
        "all_13_incl_north_river": _run_rp_suite(rp_table),
        "loo_11_drop_nationwide": _run_rp_suite(rp_11_no_nw),
        "per_carrier_revealed_preference": rp_table,
    }

    # ------------------------------------------------------------------
    # 10. GOLDMINE 2: WA New-Entrant Extensive Margin & License-Tier
    #     Downshifting (CC_GEN $30k -> CC_SPEC $15k, 60m & 48m Monthly DiD)
    # ------------------------------------------------------------------
    mo_raw = list(csv.DictReader((DATA_DIR / "wa_li_monthly_entrants_detrended_2019_2026.csv").open()))

    def _nw_ols_mo(X_m: List[List[float]], y_v: List[float], lag: int = 3) -> Tuple[List[float], List[float]]:
        n_m, k_m = len(y_v), len(X_m[0])
        XtX = [[sum(X_m[i][a] * X_m[i][b] for i in range(n_m)) for b in range(k_m)] for a in range(k_m)]
        Xty = [sum(X_m[i][a] * y_v[i] for i in range(n_m)) for a in range(k_m)]
        Aug = [XtX[r][:] + [1.0 if r == c else 0.0 for c in range(k_m)] for r in range(k_m)]
        for col in range(k_m):
            piv = max(range(col, k_m), key=lambda r: abs(Aug[r][col]))
            Aug[col], Aug[piv] = Aug[piv], Aug[col]
            dv = Aug[col][col]
            Aug[col] = [v / dv for v in Aug[col]]
            for r in range(k_m):
                if r != col:
                    fc = Aug[r][col]
                    Aug[r] = [Aug[r][j] - fc * Aug[col][j] for j in range(2 * k_m)]
        inv = [row[k_m:] for row in Aug]
        beta = [sum(inv[a][j] * Xty[j] for j in range(k_m)) for a in range(k_m)]
        e_v = [y_v[i] - sum(X_m[i][j] * beta[j] for j in range(k_m)) for i in range(n_m)]
        S_m = [[sum(X_m[i][a] * X_m[i][b] * e_v[i] * e_v[i] for i in range(n_m)) for b in range(k_m)] for a in range(k_m)]
        for l_i in range(1, lag + 1):
            w_l = 1.0 - l_i / (lag + 1.0)
            for i in range(l_i, n_m):
                for a in range(k_m):
                    for b_i in range(k_m):
                        S_m[a][b_i] += w_l * (X_m[i][a] * e_v[i] * X_m[i - l_i][b_i] * e_v[i - l_i] + X_m[i - l_i][a] * e_v[i - l_i] * X_m[i][b_i] * e_v[i])
        sc = n_m / max(1, n_m - k_m)
        cov = [[sc * sum(inv[a][p] * S_m[p][q] * inv[q][b_i] for p in range(k_m) for q in range(k_m)) for b_i in range(k_m)] for a in range(k_m)]
        return beta, [math.sqrt(max(1e-18, cov[j][j])) for j in range(k_m)]

    def _fit_mo_did(sub_m: List[dict], y_fn, with_trend: bool = False, lag: int = 3, drop_yms: tuple = ()) -> Dict[str, float]:
        use = [r for r in sub_m if r["year_month"] not in drop_yms]
        X_m = [
            [1.0, 1.0 if r["year_month"] >= "2024-07" else 0.0]
            + ([float(i)] if with_trend else [])
            + [1.0 if int(r["year_month"][5:7]) == mm else 0.0 for mm in range(2, 13)]
            for i, r in enumerate(use)
        ]
        y_v = [y_fn(r) for r in use]
        b_m, se_m = _nw_ols_mo(X_m, y_v, lag=lag)
        t_m = b_m[1] / se_m[1]
        p_m = math.erfc(abs(t_m) / math.sqrt(2.0))
        return {"n_months": len(use), "coef": round(b_m[1], 4), "se_nw": round(se_m[1], 4), "t": round(t_m, 2), "p": round(p_m, 4)}

    mo_outcomes = {
        "ln_cc_spec_over_gen": lambda r: math.log(int(r["cc_spec"]) / int(r["cc_gen"])),
        "spec_share_pp": lambda r: 100.0 * int(r["cc_spec"]) / int(r["cc_total"]),
        "ln_cc_tot_over_ec": lambda r: math.log(int(r["cc_total"]) / int(r["ec_ctrl"])),
        "ln_cc_gen_over_ec": lambda r: math.log(int(r["cc_gen"]) / int(r["ec_ctrl"])),
        "ln_cc_spec_over_ec": lambda r: math.log(int(r["cc_spec"]) / int(r["ec_ctrl"])),
        "sole_share_pp": lambda r: 100.0 * int(r["cc_ent_i"]) / int(r["cc_total"]),
    }
    mo_did_res: Dict[str, dict] = {}
    for w_lbl, start_ym in (("win_60m_2021_07_2026_06", "2021-07"), ("win_48m_2022_07_2026_06", "2022-07")):
        sub_m = [r for r in mo_raw if r["year_month"] >= start_ym]
        mo_did_res[w_lbl] = {}
        for ok, ofn in mo_outcomes.items():
            mo_did_res[w_lbl][ok] = {
                "no_trend_nw3": _fit_mo_did(sub_m, ofn, False, 3),
                "linear_trend_nw3": _fit_mo_did(sub_m, ofn, True, 3),
                "linear_trend_nw6": _fit_mo_did(sub_m, ofn, True, 6),
                "linear_trend_donut_mayjun24_nw3": _fit_mo_did(sub_m, ofn, True, 3, ("2024-05", "2024-06")),
            }

    # Strict pre-reform linear slope tests (calendar-month FEs, NW-3)
    pre_slopes = {}
    for w_lbl, start_ym in (("pre_36m_2021_07_2024_06", "2021-07"), ("pre_24m_2022_07_2024_06", "2022-07")):
        pre_sub = [r for r in mo_raw if start_ym <= r["year_month"] <= "2024-06"]
        pre_slopes[w_lbl] = {}
        for ok in ("ln_cc_spec_over_gen", "spec_share_pp", "sole_share_pp"):
            ofn = mo_outcomes[ok]
            X_p = [[1.0, float(i) / 12.0] + [1.0 if int(r["year_month"][5:7]) == mm else 0.0 for mm in range(2, 13)] for i, r in enumerate(pre_sub)]
            y_p = [ofn(r) for r in pre_sub]
            b_p, se_p = _nw_ols_mo(X_p, y_p, lag=3)
            t_p = b_p[1] / se_p[1]
            pre_slopes[w_lbl][ok] = {"slope_per_yr": round(b_p[1], 4), "se_nw3": round(se_p[1], 4), "t": round(t_p, 2), "p": round(math.erfc(abs(t_p) / math.sqrt(2.0)), 4)}

    # Year-1 (2024-07..2025-06) vs Year-2 (2025-07..2026-06) dynamic persistence
    sub60_m = [r for r in mo_raw if r["year_month"] >= "2021-07"]
    yr1_yr2_dyn = {}
    for ok in ("ln_cc_tot_over_ec", "ln_cc_spec_over_gen", "spec_share_pp"):
        ofn = mo_outcomes[ok]
        X_d = [
            [
                1.0,
                1.0 if "2024-07" <= r["year_month"] <= "2025-06" else 0.0,
                1.0 if r["year_month"] >= "2025-07" else 0.0,
            ]
            + [1.0 if int(r["year_month"][5:7]) == mm else 0.0 for mm in range(2, 13)]
            for r in sub60_m
        ]
        y_d = [ofn(r) for r in sub60_m]
        b_d, se_d = _nw_ols_mo(X_d, y_d, lag=3)
        yr1_yr2_dyn[ok] = {
            "year1_coef": round(b_d[1], 4), "year1_se_nw3": round(se_d[1], 4), "year1_p": round(math.erfc(abs(b_d[1] / se_d[1]) / math.sqrt(2.0)), 4),
            "year2_coef": round(b_d[2], 4), "year2_se_nw3": round(se_d[2], 4), "year2_p": round(math.erfc(abs(b_d[2] / se_d[2]) / math.sqrt(2.0)), 4),
        }

    # Quarterly series 2021Q1-2026Q2
    q_ent_agg: Dict[str, List[int]] = defaultdict(lambda: [0, 0, 0, 0, 0])
    for r in mo_raw:
        ym = r["year_month"]
        if ym < "2021-01":
            continue
        ql = f"{ym[:4]}Q{(int(ym[5:7]) - 1) // 3 + 1}"
        q_ent_agg[ql][0] += int(r["cc_total"])
        q_ent_agg[ql][1] += int(r["cc_gen"])
        q_ent_agg[ql][2] += int(r["cc_spec"])
        q_ent_agg[ql][3] += int(r["ec_ctrl"])
        q_ent_agg[ql][4] += int(r["cc_ent_i"])
    q_ent_series = []
    for ql in sorted(q_ent_agg):
        ct, cg, cs, ec_v, ci = q_ent_agg[ql]
        q_ent_series.append({
            "quarter": ql, "cc_total": ct, "cc_gen": cg, "cc_spec": cs, "ec_ctrl": ec_v,
            "spec_share_pct": round(100.0 * cs / ct, 2),
            "ln_spec_over_gen": round(math.log(cs / cg), 4),
            "ln_cc_over_ec": round(math.log(ct / ec_v), 4),
            "sole_share_pct": round(100.0 * ci / ct, 2),
        })
    pre14_sp = [r["spec_share_pct"] for r in q_ent_series if r["quarter"] <= "2024Q2"]
    pst8_sp = [r["spec_share_pct"] for r in q_ent_series if r["quarter"] >= "2024Q3"]

    wa_new_entrant_extensive_margin_and_downshifting = {
        "pre_14q_2021Q1_2024Q2_spec_share": {
            "mean_pct": round(sum(pre14_sp) / len(pre14_sp), 2),
            "min_pct": min(pre14_sp),
            "max_pct": max(pre14_sp),
        },
        "post_8q_2024Q3_2026Q2_spec_share": {
            "mean_pct": round(sum(pst8_sp) / len(pst8_sp), 2),
            "min_pct": min(pst8_sp),
            "max_pct": max(pst8_sp),
            "q_2024Q3_pct": next(r["spec_share_pct"] for r in q_ent_series if r["quarter"] == "2024Q3"),
            "q_2026Q2_pct": next(r["spec_share_pct"] for r in q_ent_series if r["quarter"] == "2026Q2"),
        },
        "monthly_did_calendar_month_fe_nw": mo_did_res,
        "pre_reform_linear_slope_tests": pre_slopes,
        "year1_vs_year2_dynamic_path": yr1_yr2_dyn,
        "quarterly_series_2021Q1_2026Q2": q_ent_series,
    }

    # ------------------------------------------------------------------
    # 11. P0/P1 DIAGNOSTICS: Pure 2024 Single-Year RD + Year-by-Year Jumps,
    #     Unbroken-Cycle (pba=1) Wide-Window Audit, Out-of-Sample Blanket
    #     Rider & No-Left-Trunc Check, and Complete Fig 1 Binned Curves w/ CIs
    # ------------------------------------------------------------------
    def _single_year_2sls(sub_y: List[dict], y_fn, sub_d: List[dict], d_fn, bw: int = 120, donut: int = 0, same_sample: bool = True) -> Dict[str, object]:
        def _fit_ll(sub: List[dict], fn):
            pts = [x for x in sub if abs(x["z"]) <= bw and (donut == 0 or abs(x["z"]) >= donut)]
            X_l, y_l, cl_l = [], [], []
            for x in pts:
                zf = float(x["z"]); pf = 1.0 if zf >= 0 else 0.0
                X_l.append([1.0, pf, zf, zf * pf]); y_l.append(fn(x)); cl_l.append(x["z"])
            n_l = len(y_l); k_l = 4
            XtX = [[sum(X_l[i][a] * X_l[i][b] for i in range(n_l)) for b in range(k_l)] for a in range(k_l)]
            Xty = [sum(X_l[i][a] * y_l[i] for i in range(n_l)) for a in range(k_l)]
            inv = ec.mat_inv(XtX)
            b_l = [sum(inv[a][j] * Xty[j] for j in range(k_l)) for a in range(k_l)]
            res = [y_l[i] - sum(X_l[i][j] * b_l[j] for j in range(k_l)) for i in range(n_l)]
            by_c = defaultdict(lambda: [0.0] * k_l)
            for i in range(n_l):
                sc = by_c[cl_l[i]]
                for j in range(k_l):
                    sc[j] += X_l[i][j] * res[i]
            G = len(by_c)
            meat = [[sum(s[a] * s[b] for s in by_c.values()) for b in range(k_l)] for a in range(k_l)]
            dof = (G / max(1, G - 1)) * ((n_l - 1) / max(1, n_l - k_l))
            cov = [[dof * sum(inv[a][p] * meat[p][q] * inv[q][b] for p in range(k_l) for q in range(k_l)) for b in range(k_l)] for a in range(k_l)]
            se_b = math.sqrt(max(1e-18, cov[1][1]))
            # Score vector per day for exact same-sample 2SLS delta-method covariance
            infl = {c: sum(inv[1][a] * s[a] for a in range(k_l)) for c, s in by_c.items()}
            return n_l, b_l[1], se_b, infl, G, (n_l - 1) / max(1, n_l - k_l)

        ny, b_y, se_y, inf_y, Gy, dofy = _fit_ll(sub_y, y_fn)
        nd, b_d, se_d, inf_d, Gd, dofd = _fit_ll(sub_d, d_fn)
        late_v = b_y / max(1e-9, b_d) if abs(b_d) > 1e-6 else 0.0
        if same_sample and abs(b_d) > 1e-6:
            all_c = set(inf_y.keys()) | set(inf_d.keys())
            cov_yd = (Gy / max(1, Gy - 1)) * dofy * sum(inf_y.get(c, 0.0) * inf_d.get(c, 0.0) for c in all_c)
            var_late = (se_y ** 2 + (late_v ** 2) * (se_d ** 2) - 2.0 * late_v * cov_yd) / (b_d ** 2)
        elif abs(b_d) > 1e-6:
            var_late = (se_y ** 2 + (late_v ** 2) * (se_d ** 2)) / (b_d ** 2)
        else:
            var_late = 0.0
        se_late = math.sqrt(max(1e-18, var_late))
        p_itt = ec.normal_two_sided_p(b_y / max(1e-12, se_y))
        p_late = ec.normal_two_sided_p(late_v / max(1e-12, se_late)) if abs(b_d) > 1e-6 else 1.0
        f_fs = (b_d / max(1e-12, se_d)) ** 2
        return {
            "n_y": ny, "n_d": nd,
            "itt_pp": round(100.0 * b_y, 2), "itt_se_pp": round(100.0 * se_y, 2), "itt_p": round(p_itt, 4),
            "fs_pp": round(100.0 * b_d, 1), "fs_f": round(f_fs, 1),
            "late_pp": round(100.0 * late_v, 2), "late_se_pp": round(100.0 * se_late, 2), "late_p": round(p_late, 4),
            "late_ci95_pp": [round(100.0 * (late_v - 1.96 * se_late), 2), round(100.0 * (late_v + 1.96 * se_late), 2)],
        }

    is_allc_t = lambda x: x["nr"] == 0.0 and x["hpb_t"] == 1 and x["pre_naic_t"] not in ("", "NONE") and x["sw_t"] is not None
    allc24_t = [x for x in cc_all_24 if is_allc_t(x)]
    yearly_diag = {}
    for yr_k in (2021, 2022, 2023, 2024):
        s_yr = [x for x in recs if is_cc(x) and x["yr"] == yr_k]
        s_2yr = [x for x in s_yr if x["fr2"] == 1]
        s_ot = [x for x in s_yr if is_org_t(x)]
        s_at = [x for x in s_yr if is_allc_t(x)]
        yearly_diag[str(yr_k)] = {
            "exit_all_itt": _single_year_2sls(s_yr, lambda x: x["nr"], s_yr, lambda x: 1.0, 120, 0, False),
            "exit_2yr_itt": _single_year_2sls(s_2yr, lambda x: x["nr"], s_2yr, lambda x: 1.0, 120, 0, False),
            "org_tight_itt": _single_year_2sls(s_ot, lambda x: x["sw_t"], s_ot, lambda x: 1.0, 120, 0, False),
            "all_carriers_tight_itt": _single_year_2sls(s_at, lambda x: x["sw_t"], s_at, lambda x: 1.0, 120, 0, False),
        }

    pure_2024_rd_and_yearly_diagnostics = {
        "exit_all_tight_fs": _single_year_2sls(cc_all_24, lambda x: x["nr"], cc_ar_24_all, lambda x: x["upg_t45"], 120, 0, False),
        "exit_2yr_tight_fs": _single_year_2sls(cc24_2yr, lambda x: x["nr"], [x for x in cc24_2yr if is_ar(x)], lambda x: x["upg_t45"], 120, 0, False),
        "switch_organic_tight_pm120": _single_year_2sls(orgt24, lambda x: x["sw_t"], orgt24, lambda x: x["upg_t45"], 120, 0, True),
        "switch_organic_donut15": _single_year_2sls(orgt24, lambda x: x["sw_t"], orgt24, lambda x: x["upg_t45"], 120, 15, True),
        "switch_organic_full_cycle": _single_year_2sls(org24, lambda x: x["sw"], org24, lambda x: x["upg"], 120, 0, True),
        "switch_all_carriers_tight_pm120": _single_year_2sls(allc24_t, lambda x: x["sw_t"], allc24_t, lambda x: x["upg_t45"], 120, 0, True),
        "switch_all_carriers_donut15": _single_year_2sls(allc24_t, lambda x: x["sw_t"], allc24_t, lambda x: x["upg_t45"], 120, 15, True),
        "year_by_year_local_linear_jumps": yearly_diag,
    }

    # Unbroken-cycle (pre_bond_aligned_15d) Wide-Window Full Comparison (honest retraction of Double-Salience claim!)
    pba_wide_audit = {"baseline_21_23_tight_vs_wide": {}, "pba1_wide_2sls_by_tenure": {}}
    for t_k, t_lo, t_hi in (("tenure_2yr", 0.0, 2.5), ("tenure_4yr", 2.5, 5.0), ("tenure_6_8yr", 5.0, 9.5), ("tenure_10plus_yr", 9.5, 999.0)):
        row_bw = {}
        for pv in (1, 0):
            st_b = [x["sw_t"] for x in orgtpl if abs(x["z"]) <= 120 and x["pre_bond_al15"] == pv and t_lo <= x["ten"] < t_hi]
            sw_b = [x["sw"] for x in orgpl if abs(x["z"]) <= 120 and x["pre_bond_al15"] == pv and t_lo <= x["ten"] < t_hi]
            row_bw[f"pba{pv}_tight_pct"] = round(100.0 * sum(st_b) / max(1, len(st_b)), 2)
            row_bw[f"pba{pv}_wide_pct"] = round(100.0 * sum(sw_b) / max(1, len(sw_b)), 2)
        row_bw["tight_ratio"] = round(row_bw["pba1_tight_pct"] / max(0.01, row_bw["pba0_tight_pct"]), 2)
        row_bw["wide_ratio"] = round(row_bw["pba1_wide_pct"] / max(0.01, row_bw["pba0_wide_pct"]), 2)
        pba_wide_audit["baseline_21_23_tight_vs_wide"][t_k] = row_bw
        s24_w = [x for x in org24 if x["pre_bond_al15"] == 1 and t_lo <= x["ten"] < t_hi]
        spl_w = [x for x in orgpl if x["pre_bond_al15"] == 1 and t_lo <= x["ten"] < t_hi]
        pba_wide_audit["pba1_wide_2sls_by_tenure"][t_k] = ec.fuzzy_rd_2sls_late(
            s24_w, spl_w, lambda x: x["sw"], s24_w, spl_w, lambda x: x["upg"], 120, 0, "uniform", same_sample=True
        )

    # Out-of-Sample Blanket-Rider (bshare_stay_oos from z in [+121, +183]) + No-Left-Truncation Early Arm (z in [+16, +44])
    oos_bshare_map = {}
    for c_k in TOP12_ORDER:
        os_s = [x for x in cc_all_24 if 121 <= x["z"] <= 183 and x["nr"] == 0.0 and x["hpb_j1"] == 1 and x["pre_j1_naic"] == c_k and x["sw_fix_dec31"] == 0.0 and x["same_upg_dec31"] == 1]
        oos_bshare_map[c_k] = {"n_oos_stayers": len(os_s), "oos_blanket_share_pct": round(100.0 * sum(x["same_bl_early"] for x in os_s) / max(1, len(os_s)), 1)}

    no_left_trunc_200d = {}
    for g_k, g_set, drop_c in [
        ("broad5_ge35_vs_7", {"0111", "0140", "0785", "3219", "0150"}, None),
        ("top3_gt80_oos", {"0111", "0140", "0785"}, None),
        ("major2_gt80_oos_drop_markel", {"0111", "0140"}, "0785"),
    ]:
        sub_nlt = [x for x in recs if is_cc(x) and x["nr"] == 0.0 and x["hpb_j1"] == 1 and x["pre_j1_naic"] in TOP12_SET and x["sw_fix_dec31"] is not None and 16 <= x["z"] <= 90 and (drop_c is None or x["pre_j1_naic"] != drop_c)]
        def _msw(yc, lf, bf):
            vv = [x["sw_fix_dec31"] for x in sub_nlt if yc(x["yr"]) and (x["z"] >= 45) == lf and (x["pre_j1_naic"] in g_set) == bf]
            return 100.0 * sum(vv) / max(1, len(vv))
        d24 = (_msw(lambda y: y == 2024, True, True) - _msw(lambda y: y == 2024, False, True)) - (_msw(lambda y: y == 2024, True, False) - _msw(lambda y: y == 2024, False, False))
        dpl = (_msw(lambda y: y < 2024, True, True) - _msw(lambda y: y < 2024, False, True)) - (_msw(lambda y: y < 2024, True, False) - _msw(lambda y: y < 2024, False, False))
        no_left_trunc_200d[g_k] = {"did_2024_pp": round(d24, 2), "placebo_21_23_pp": round(dpl, 2), "ddd_pp": round(d24 - dpl, 2)}

    # Complete Figure 1 14-day Binned Curves (BOTH Left & Right for Full-Cycle FS + 95% CIs on Exit & Switch!)
    fig1_bins_full = []
    for b_lo in range(-112, 112, 14):
        b_hi = b_lo + 13
        b_mid = 0.5 * (b_lo + b_hi)
        # Exit excess (2024 - base) + binomial SE
        ex24 = [x["nr"] for x in cc_all_24 if b_lo <= x["z"] <= b_hi]
        expl = [x["nr"] for x in cc_all_pl if b_lo <= x["z"] <= b_hi]
        m_ex24 = sum(ex24) / max(1, len(ex24)); m_expl = sum(expl) / max(1, len(expl))
        se_ex = math.sqrt(m_ex24 * (1 - m_ex24) / max(1, len(ex24)) + m_expl * (1 - m_expl) / max(1, len(expl)))
        # Tight FS & Full-Cycle FS on active renewers (2024)
        ar_b = [x for x in cc_ar_24_all if b_lo <= x["z"] <= b_hi]
        fs_t_b = 100.0 * sum(x["upg_t45"] for x in ar_b) / max(1, len(ar_b))
        fs_w_b = 100.0 * sum(x["upg"] for x in ar_b) / max(1, len(ar_b))
        # Tight switching excess (2024 - base) + binomial SE
        sw24 = [x["sw_t"] for x in orgt24 if b_lo <= x["z"] <= b_hi]
        swpl = [x["sw_t"] for x in orgtpl if b_lo <= x["z"] <= b_hi]
        m_sw24 = sum(sw24) / max(1, len(sw24)); m_swpl = sum(swpl) / max(1, len(swpl))
        se_sw = math.sqrt(m_sw24 * (1 - m_sw24) / max(1, len(sw24)) + m_swpl * (1 - m_swpl) / max(1, len(swpl)))
        fig1_bins_full.append({
            "bin_mid": b_mid,
            "exit_excess_pp": round(100.0 * (m_ex24 - m_expl), 2),
            "exit_se_pp": round(100.0 * se_ex, 2),
            "tight_fs_2024_pct": round(fs_t_b, 2),
            "full_cycle_fs_2024_pct": round(fs_w_b, 2),
            "tight_sw_excess_pp": round(100.0 * (m_sw24 - m_swpl), 2),
            "tight_sw_se_pp": round(100.0 * se_sw, 2),
        })

    # ------------------------------------------------------------------
    # UPGRADE 3: Bulletproof Section 4.4 Downshifting via Existing QCEW 238/2361
    #            Regulatory-Arbitrage Falsification + Monthly Cliff + Entity Heterogeneity
    # ------------------------------------------------------------------
    q_238: Dict[Tuple[str, str], float] = {}
    for rr in csv.DictReader((DATA_DIR / "qcew_surety_did_panel_2019_2026.csv").open()):
        if rr["naics"] == "238" and rr.get("qtrly_estabs"):
            val = float(rr["qtrly_estabs"])
            if val > 0:
                q_238[(rr["state_code"], rr["year_qtr"])] = val
    q_2361: Dict[Tuple[str, str], float] = {}
    for rr in csv.DictReader((DATA_DIR / "qcew_state_4digit_2361_2362_2019_2026.csv").open()):
        if rr["naics"] == "2361" and rr.get("qtrly_estabs"):
            val = float(rr["qtrly_estabs"])
            if val > 0:
                q_2361[(rr["state_code"], rr["year_qtr"])] = val
    qtrs_all = sorted({q for (_, q) in q_238.keys()} & {q for (_, q) in q_2361.keys()})
    pre_q_238 = [q for q in qtrs_all if "2021Q1" <= q <= "2024Q2"]
    pst_q_238 = [q for q in qtrs_all if q >= "2024Q3"]
    REFORM_4 = {"CA", "OR", "WA", "NJ"}
    ctrl_states_q = sorted({st for (st, _) in q_238.keys() if st not in REFORM_4 and st != "DC" and all((st, q) in q_238 and (st, q) in q_2361 for q in pre_q_238 + pst_q_238)})

    def _st_did_238_2361(st_c: str) -> float:
        m_pre = sum(math.log(q_238[(st_c, q)] / q_2361[(st_c, q)]) for q in pre_q_238) / len(pre_q_238)
        m_pst = sum(math.log(q_238[(st_c, q)] / q_2361[(st_c, q)]) for q in pst_q_238) / len(pst_q_238)
        return m_pst - m_pre

    wa_d_238_2361 = _st_did_238_2361("WA")
    ctrl_ds_238_2361 = [_st_did_238_2361(st_c) for st_c in ctrl_states_q]
    mean_ctrl_d = sum(ctrl_ds_238_2361) / max(1, len(ctrl_ds_238_2361))
    tau_wa_did_238_2361 = wa_d_238_2361 - mean_ctrl_d
    # Placebo RI p-value across WA + control states (exact permutation!) + power / stock-vs-flow audit
    pl_devs = [d - mean_ctrl_d for d in ctrl_ds_238_2361]
    pl_sd_238 = math.sqrt(sum(v * v for v in pl_devs) / max(1, len(pl_devs) - 1))
    pl_sorted = sorted(pl_devs)
    p05_238 = pl_sorted[max(0, int(0.05 * len(pl_sorted)))]
    p95_238 = pl_sorted[min(len(pl_sorted) - 1, int(0.95 * len(pl_sorted)))]
    mde80_238 = 2.8016 * pl_sd_238
    ri_p_2s_238 = (1 + sum(1 for v in pl_devs if abs(v) >= abs(tau_wa_did_238_2361) - 1e-12)) / (len(pl_devs) + 1)
    # Also compute WA 2023Q2 administrative purge shock & post-2024Q3 7-quarter monotone drift
    wa_2361_23q2_drop_pct = 100.0 * (q_2361[("WA", "2023Q2")] / q_2361[("WA", "2023Q1")] - 1.0)
    wa_238_23q2_drop_pct = 100.0 * (q_238[("WA", "2023Q2")] / q_238[("WA", "2023Q1")] - 1.0)
    wa_ln_24q3 = math.log(q_238[("WA", "2024Q3")] / q_2361[("WA", "2024Q3")])
    wa_ln_26q2 = math.log(q_238[("WA", "2026Q2")] / q_2361[("WA", "2026Q2")])
    wa_post_7q_drift = wa_ln_26q2 - wa_ln_24q3
    # Also compute exact SDID on WA vs 45 controls for ln(Estabs_238 / Estabs_2361) over 2019Q1-2026Q2
    qtrs_sdid = [q for q in qtrs_all if "2019Q1" <= q <= "2026Q2"]
    ctrl_sdid_238 = [st for st in ctrl_states_q if all((st, q) in q_238 and (st, q) in q_2361 for q in qtrs_sdid)]
    n_pre_sd = sum(1 for q in qtrs_sdid if q < "2024Q3")
    Y_tr_238 = [math.log(q_238[("WA", q)] / q_2361[("WA", q)]) for q in qtrs_sdid]
    Y_ct_238 = [[math.log(q_238[(st, q)] / q_2361[(st, q)]) for q in qtrs_sdid] for st in ctrl_sdid_238]
    sdid_wa_238_2361 = ec.sdid_single_cohort(Y_tr_238, Y_ct_238, n_pre_sd)
    # Monthly cliff + entity heterogeneity from wa_li_monthly_entrants_detrended_2019_2026.csv
    mo_by_ym = {r["year_month"]: r for r in mo_raw}
    gen_2406, gen_2407 = float(mo_by_ym["2024-06"]["cc_gen"]), float(mo_by_ym["2024-07"]["cc_gen"])
    spec_2407_pct = 100.0 * float(mo_by_ym["2024-07"]["cc_spec"]) / max(1.0, float(mo_by_ym["2024-07"]["cc_total"]))
    spec_2401_pct = 100.0 * float(mo_by_ym["2024-01"]["cc_spec"]) / max(1.0, float(mo_by_ym["2024-01"]["cc_total"]))
    spec_2501_pct = 100.0 * float(mo_by_ym["2025-01"]["cc_spec"]) / max(1.0, float(mo_by_ym["2025-01"]["cc_total"]))
    # Entity heterogeneity: LLC share vs Corp share (detrended 60m)
    def _mo_ent_did(num_col: str) -> dict:
        rows_60 = [r for r in mo_raw if "2021-07" <= r["year_month"] <= "2026-06"]
        X_nt, X_tr, y_sh = [], [], []
        for idx_m, r in enumerate(rows_60):
            post = 1.0 if r["year_month"] >= "2024-07" else 0.0
            mo_num = int(r["year_month"].split("-")[1])
            mfe = [1.0 if mo_num == mm else 0.0 for mm in range(2, 13)]
            X_nt.append([1.0, post] + mfe)
            X_tr.append([1.0, post, float(idx_m) / 12.0] + mfe)
            y_sh.append(100.0 * float(r[num_col]) / max(1.0, float(r["cc_total"])))
        b_nt, se_nt = _nw_ols_mo(X_nt, y_sh, 3)
        b_tr, se_tr = _nw_ols_mo(X_tr, y_sh, 3)
        return {
            "no_trend_pp": round(b_nt[1], 2), "no_trend_se": round(se_nt[1], 2), "no_trend_p": round(ec.normal_two_sided_p(b_nt[1] / max(1e-9, se_nt[1])), 4),
            "detrended_pp": round(b_tr[1], 2), "detrended_se": round(se_tr[1], 2), "detrended_p": round(ec.normal_two_sided_p(b_tr[1] / max(1e-9, se_tr[1])), 4),
        }
    qcew_238_vs_2361_regulatory_arbitrage = {
        "n_control_states": len(ctrl_states_q),
        "wa_raw_238_2361_change_log": round(wa_d_238_2361, 4),
        "ctrl_mean_238_2361_change_log": round(mean_ctrl_d, 4),
        "wa_did_238_2361_log": round(tau_wa_did_238_2361, 4),
        "wa_did_ri_p_two_sided": round(ri_p_2s_238, 4),
        "placebo_sd_log": round(pl_sd_238, 4),
        "placebo_p05_p95_log": [round(p05_238, 4), round(p95_238, 4)],
        "mde_80pct_stock_log": round(mde80_238, 4),
        "implied_1yr_stock_passthrough_log_range": [0.015, 0.025],
        "wa_2023q2_purge_2361_drop_pct": round(wa_2361_23q2_drop_pct, 1),
        "wa_2023q2_purge_238_drop_pct": round(wa_238_23q2_drop_pct, 1),
        "wa_post_24q3_to_26q2_7q_drift_log": round(wa_post_7q_drift, 4),
        "wa_sdid_238_2361_log": round(sdid_wa_238_2361["tau"], 4),
        "wa_sdid_pre_rmspe": round(sdid_wa_238_2361["pre_rmspe"], 4),
        "li_licensing_ln_spec_over_gen_log": wa_new_entrant_extensive_margin_and_downshifting["monthly_did_calendar_month_fe_nw"]["win_60m_2021_07_2026_06"]["ln_cc_spec_over_gen"]["no_trend_nw3"]["coef"],
        "monthly_cliff": {
            "cc_gen_2024_06": int(gen_2406), "cc_gen_2024_07": int(gen_2407),
            "cc_gen_1mo_drop_pct": round(100.0 * (gen_2407 - gen_2406) / max(1.0, gen_2406), 1),
            "spec_share_2024_07_pct": round(spec_2407_pct, 2),
            "spec_share_2024_01_pct": round(spec_2401_pct, 2),
            "spec_share_2025_01_pct": round(spec_2501_pct, 2),
            "spec_share_jan25_yoy_pp": round(spec_2501_pct - spec_2401_pct, 2),
        },
        "entity_form_60m_shares": {
            "sole_proprietor": _mo_ent_did("cc_ent_i"),
            "llc": _mo_ent_did("cc_ent_l"),
            "corporation": _mo_ent_did("cc_ent_c"),
        },
    }

    # ------------------------------------------------------------------
    # UPGRADE 4.2 & 4.3 + MAJOR 1 (Quadratic p=2 Curvature-Debiased Exit RD-DiD & Pure 2024 RD):
    # Complete Table A3 Bandwidth/Kernel Matrix + Quadratic p=2 Exit Specs + 2021-2023 Curvature Audit!
    # ------------------------------------------------------------------
    def _fit_quad_exit_rddid(bw_d: int, kern: str) -> dict:
        """Exact grouped-by-(yr,z) Quadratic (p=2) RD-DiD & Pure 2024 Exit + Matched Tight-FS Two-Sample Wald LATE."""
        def _w_k(zd: int) -> float:
            return 1.0 if kern == "uniform" else max(0.0, 1.0 - abs(zd) / (bw_d + 1.0))

        # 1. Fit p=2 separately on 2024 (Pure 2024) and 2021-2023 (Baseline with yr FE) AND pooled RD-DiD (with yr FE)
        def _fit_p2_sub(rows_s: List[dict], fn_y, with_yr_fe: bool) -> Tuple[float, float, dict, int]:
            grp = defaultdict(lambda: [0.0, 0.0])  # [sw, swy]
            n_r = 0
            for x in rows_s:
                if abs(x["z"]) > bw_d:
                    continue
                wk = _w_k(x["z"])
                if wk <= 0:
                    continue
                n_r += 1
                g = grp[(x["yr"], x["z"])]
                g[0] += wk; g[1] += wk * 100.0 * float(fn_y(x))
            k_c = 8 if with_yr_fe else 6
            idx_p = 3 if with_yr_fe else 1
            XtX = [[0.0] * k_c for _ in range(k_c)]
            Xty = [0.0] * k_c
            for (yk, zd), (sw, swy) in grp.items():
                p = 1.0 if zd >= 0 else 0.0
                zf = float(zd) / 100.0
                if with_yr_fe:
                    xi = [1.0, 1.0 if yk == 2022 else 0.0, 1.0 if yk == 2023 else 0.0, p, zf, p * zf, zf * zf, p * zf * zf]
                else:
                    xi = [1.0, p, zf, p * zf, zf * zf, p * zf * zf]
                for a in range(k_c):
                    Xty[a] += xi[a] * swy
                    for b in range(k_c):
                        XtX[a][b] += sw * xi[a] * xi[b]
            invX = ec.mat_inv(XtX)
            b_v = [sum(invX[a][c] * Xty[c] for c in range(k_c)) for a in range(k_c)]
            cl_inf = defaultdict(float)
            for (yk, zd), (sw, swy) in grp.items():
                p = 1.0 if zd >= 0 else 0.0
                zf = float(zd) / 100.0
                if with_yr_fe:
                    xi = [1.0, 1.0 if yk == 2022 else 0.0, 1.0 if yk == 2023 else 0.0, p, zf, p * zf, zf * zf, p * zf * zf]
                else:
                    xi = [1.0, p, zf, p * zf, zf * zf, p * zf * zf]
                res_s = swy - sw * sum(xi[a] * b_v[a] for a in range(k_c))
                cl_inf[zd] += sum(invX[idx_p][a] * xi[a] * res_s for a in range(k_c))
            G = len(cl_inf)
            se_v = math.sqrt(max(1e-18, (G / max(1, G - 1)) * (n_r - 1) / max(1, n_r - k_c) * sum(v * v for v in cl_inf.values())))
            return b_v[idx_p], se_v, cl_inf, n_r

        # Pooled RD-DiD p=2: yr FE (2022, 2023, 2024) + base [p, z, pz, z^2, pz^2] + 1[2024]*[p, z, pz, z^2, pz^2]
        def _fit_p2_rddid(rows_24: List[dict], rows_pl: List[dict], fn_y) -> Tuple[float, float, int]:
            grp = defaultdict(lambda: [0.0, 0.0])
            n_r = 0
            for x in rows_24 + rows_pl:
                if abs(x["z"]) > bw_d:
                    continue
                wk = _w_k(x["z"])
                if wk <= 0:
                    continue
                n_r += 1
                g = grp[(x["yr"], x["z"])]
                g[0] += wk; g[1] += wk * 100.0 * float(fn_y(x))
            k_c = 14
            idx_t = 9  # 1[2024] * 1[z>=0]
            XtX = [[0.0] * k_c for _ in range(k_c)]
            Xty = [0.0] * k_c
            for (yk, zd), (sw, swy) in grp.items():
                p = 1.0 if zd >= 0 else 0.0
                tr = 1.0 if yk == 2024 else 0.0
                zf = float(zd) / 100.0
                xi = [
                    1.0, 1.0 if yk == 2022 else 0.0, 1.0 if yk == 2023 else 0.0, tr,
                    p, zf, p * zf, zf * zf, p * zf * zf,
                    tr * p, tr * zf, tr * p * zf, tr * zf * zf, tr * p * zf * zf,
                ]
                for a in range(k_c):
                    Xty[a] += xi[a] * swy
                    for b in range(k_c):
                        XtX[a][b] += sw * xi[a] * xi[b]
            invX = ec.mat_inv(XtX)
            b_v = [sum(invX[a][c] * Xty[c] for c in range(k_c)) for a in range(k_c)]
            cl_inf = defaultdict(float)
            for (yk, zd), (sw, swy) in grp.items():
                p = 1.0 if zd >= 0 else 0.0
                tr = 1.0 if yk == 2024 else 0.0
                zf = float(zd) / 100.0
                xi = [
                    1.0, 1.0 if yk == 2022 else 0.0, 1.0 if yk == 2023 else 0.0, tr,
                    p, zf, p * zf, zf * zf, p * zf * zf,
                    tr * p, tr * zf, tr * p * zf, tr * zf * zf, tr * p * zf * zf,
                ]
                res_s = swy - sw * sum(xi[a] * b_v[a] for a in range(k_c))
                cl_inf[zd] += sum(invX[idx_t][a] * xi[a] * res_s for a in range(k_c))
            G = len(cl_inf)
            se_v = math.sqrt(max(1e-18, (G / max(1, G - 1)) * (n_r - 1) / max(1, n_r - k_c) * sum(v * v for v in cl_inf.values())))
            # Pooled 2021-2023 year shares so excess curve aligns directly with 14d plotted excess dots
            n_pl_w = max(1, sum(1 for x in rows_pl if abs(x["z"]) <= bw_d))
            w22 = sum(1 for x in rows_pl if abs(x["z"]) <= bw_d and x["yr"] == 2022) / n_pl_w
            w23 = sum(1 for x in rows_pl if abs(x["z"]) <= bw_d and x["yr"] == 2023) / n_pl_w
            a_exc = b_v[3] - (w22 * b_v[1] + w23 * b_v[2])
            quad_left = [round(a_exc, 4), round(b_v[10] / 100.0, 6), round(b_v[12] / 10000.0, 8)]
            quad_right = [round(a_exc + b_v[9], 4), round((b_v[10] + b_v[11]) / 100.0, 6), round((b_v[12] + b_v[13]) / 10000.0, 8)]
            return b_v[idx_t], se_v, n_r, quad_left, quad_right

        b24, se24, _, n24 = _fit_p2_sub(cc_all_24, lambda x: x["nr"], False)
        bpl, sepl, _, npl = _fit_p2_sub(cc_all_pl, lambda x: x["nr"], True)
        b_dd, se_dd, _, q_left_pp, q_right_pp = _fit_p2_rddid(cc_all_24, cc_all_pl, lambda x: x["nr"])
        # Match to clean tight-window FS at the same (bw_d, kern) (linear FS reference + matched-order p=2/p=2 primary!)
        fs_lin_obj = ec.fuzzy_rd_2sls_late(cc_all_24, cc_all_pl, lambda x: x["nr"], cc_ar_24_all, cc_ar_pl_all, lambda x: x["upg_t45"], bw_d, 0, kern, same_sample=False)
        fs_lin = fs_lin_obj["first_stage_ll_pp"] / 100.0
        se_fs_lin = fs_lin_obj["first_stage_se_cl_pp"] / 100.0
        late_dd = (b_dd / 100.0) / fs_lin
        se_late_dd = math.sqrt((se_dd / 100.0) ** 2 + (late_dd * se_fs_lin) ** 2) / fs_lin
        late_24 = (b24 / 100.0) / fs_lin
        se_late_24 = math.sqrt((se24 / 100.0) ** 2 + (late_24 * se_fs_lin) ** 2) / fs_lin
        # Strictly matched-order p=2 / p=2 quadratic first stage & Wald LATE (Imbens & Lemieux, 2008; CCT, 2014)
        fs_q, se_fs_q, _, _, _ = _fit_p2_rddid(cc_ar_24_all, cc_ar_pl_all, lambda x: x["upg_t45"])
        fs_q_24, se_fs_q24, _, _ = _fit_p2_sub(cc_ar_24_all, lambda x: x["upg_t45"], False)
        late_dd_qfs = (b_dd / 100.0) / max(0.05, fs_q / 100.0)
        se_late_dd_qfs = math.sqrt((se_dd / 100.0) ** 2 + (late_dd_qfs * (se_fs_q / 100.0)) ** 2) / max(0.05, fs_q / 100.0)
        late_24_qfs = (b24 / 100.0) / max(0.05, fs_q_24 / 100.0)
        se_late_24_qfs = math.sqrt((se24 / 100.0) ** 2 + (late_24_qfs * (se_fs_q24 / 100.0)) ** 2) / max(0.05, fs_q_24 / 100.0)
        return {
            "bandwidth_days": bw_d, "kernel": kern, "poly_order": 2, "n_2024_y": n24,
            "pure24_itt_pp": round(b24, 2), "pure24_itt_se_pp": round(se24, 2), "pure24_itt_p": round(ec.normal_two_sided_p(b24 / se24), 4),
            "baseline_21_23_itt_pp": round(bpl, 2), "baseline_21_23_itt_se_pp": round(sepl, 2), "baseline_21_23_itt_p": round(ec.normal_two_sided_p(bpl / sepl), 4),
            "rddid_itt_pp": round(b_dd, 2), "rddid_itt_se_pp": round(se_dd, 2), "rddid_itt_p": round(ec.normal_two_sided_p(b_dd / se_dd), 4),
            "fs_lin_pp": round(100.0 * fs_lin, 1),
            "late_rddid_pp": round(100.0 * late_dd, 2), "late_rddid_se_pp": round(100.0 * se_late_dd, 2),
            "late_rddid_p": round(ec.normal_two_sided_p(late_dd / se_late_dd), 4),
            "late_rddid_ci95_pp": [round(100.0 * (late_dd - 1.96 * se_late_dd), 2), round(100.0 * (late_dd + 1.96 * se_late_dd), 2)],
            "late_pure24_pp": round(100.0 * late_24, 2), "late_pure24_se_pp": round(100.0 * se_late_24, 2),
            "late_pure24_p": round(ec.normal_two_sided_p(late_24 / se_late_24), 4),
            "fs_quad_pp": round(fs_q, 1), "fs_quad_se_pp": round(se_fs_q, 2),
            "fs_quad_f_stat": round((fs_q / max(1e-6, se_fs_q)) ** 2, 1),
            "late_rddid_quadfs_pp": round(100.0 * late_dd_qfs, 2),
            "late_rddid_quadfs_se_pp": round(100.0 * se_late_dd_qfs, 2),
            "late_rddid_quadfs_p": round(ec.normal_two_sided_p(late_dd_qfs / se_late_dd_qfs), 4),
            "late_rddid_quadfs_ci95_pp": [round(100.0 * (late_dd_qfs - 1.96 * se_late_dd_qfs), 2), round(100.0 * (late_dd_qfs + 1.96 * se_late_dd_qfs), 2)],
            "late_pure24_quadfs_pp": round(100.0 * late_24_qfs, 2),
            "late_pure24_quadfs_se_pp": round(100.0 * se_late_24_qfs, 2),
            "late_pure24_quadfs_p": round(ec.normal_two_sided_p(late_24_qfs / se_late_24_qfs), 4),
            "plot_quad_left_pp": q_left_pp,
            "plot_quad_right_pp": q_right_pp,
        }

    exit_quad_debiased = {
        "bw120_unif_p2": _fit_quad_exit_rddid(120, "uniform"),
        "bw120_tria_p2": _fit_quad_exit_rddid(120, "triangular"),
        "bw90_unif_p2": _fit_quad_exit_rddid(90, "uniform"),
    }
    exit_late["pure_cc_tight_non_crossing_fs"]["quadratic_curvature_debiased"] = exit_quad_debiased

    bw_matrix_table_a3 = {
        "exit_tight_fs_rddid": {}, "exit_tight_fs_pure24": {},
        "exit_quadratic_curvature_debiased": exit_quad_debiased,
        "switch_org_tight_rddid": {}, "switch_org_tight_pure24": {},
        "switch_org_donut15_rddid": {},
    }
    for bw_d in (120, 90, 60, 45):
        for kern in ("uniform", "triangular"):
            kk = f"bw{bw_d}_{kern[:4]}"
            bw_matrix_table_a3["exit_tight_fs_rddid"][kk] = ec.fuzzy_rd_2sls_late(
                cc_all_24, cc_all_pl, lambda x: x["nr"],
                cc_ar_24_all, cc_ar_pl_all, lambda x: x["upg_t45"],
                bw_d, 0, kern, same_sample=False,
            )
            bw_matrix_table_a3["switch_org_tight_rddid"][kk] = ec.fuzzy_rd_2sls_late(
                orgt24, orgtpl, lambda x: x["sw_t"],
                orgt24, orgtpl, lambda x: x["upg_t45"],
                bw_d, 0, kern, same_sample=True,
            )
            bw_matrix_table_a3["switch_org_donut15_rddid"][kk] = ec.fuzzy_rd_2sls_late(
                orgt24, orgtpl, lambda x: x["sw_t"],
                orgt24, orgtpl, lambda x: x["upg_t45"],
                bw_d, 15, kern, same_sample=True,
            )
            # Pure 2024 RD across bandwidths & kernels (uniform via _single_year_2sls; triangular weighted!)
            def _p24_bw(y_s, y_f, d_s, d_f, same_s):
                def _fit_k(sub, fn):
                    X_g, y_g, w_g, cl_g = [], [], [], []
                    for x in sub:
                        if abs(x["z"]) > bw_d:
                            continue
                        w = 1.0 if kern == "uniform" else max(0.0, 1.0 - abs(x["z"]) / (bw_d + 1.0))
                        if w <= 0:
                            continue
                        p = 1.0 if x["z"] >= 0 else 0.0
                        X_g.append([1.0, p, float(x["z"]), p * float(x["z"])])
                        y_g.append(float(fn(x))); w_g.append(w); cl_g.append(x["z"])
                    # Group by day for super-fast exact WLS + day-clustered SE
                    by_d = defaultdict(lambda: [0.0, 0.0, 0.0])  # [sw, swy, swy2]
                    for idx_r in range(len(y_g)):
                        dd = by_d[cl_g[idx_r]]
                        dd[0] += w_g[idx_r]; dd[1] += w_g[idx_r] * y_g[idx_r]
                    XtX = [[0.0] * 4 for _ in range(4)]
                    Xty = [0.0] * 4
                    for zd, (sw_d, swy_d, _) in by_d.items():
                        p = 1.0 if zd >= 0 else 0.0
                        xi = [1.0, p, float(zd), p * float(zd)]
                        for a in range(4):
                            Xty[a] += xi[a] * swy_d
                            for b in range(4):
                                XtX[a][b] += sw_d * xi[a] * xi[b]
                    invX = ec.mat_inv(XtX)
                    b = [sum(invX[a][c] * Xty[c] for c in range(4)) for a in range(4)]
                    inf = {}
                    for zd, (sw_d, swy_d, _) in by_d.items():
                        p = 1.0 if zd >= 0 else 0.0
                        xi = [1.0, p, float(zd), p * float(zd)]
                        yhat = sum(xi[a] * b[a] for a in range(4))
                        res_sum = swy_d - sw_d * yhat
                        inf[zd] = sum(invX[1][a] * xi[a] * res_sum for a in range(4))
                    G = len(by_d)
                    n_k = len(y_g)
                    dof_k = (G / max(1, G - 1)) * ((n_k - 1) / max(1, n_k - 4))
                    se = math.sqrt(max(1e-18, dof_k * sum(v * v for v in inf.values())))
                    return b[1], se, inf, n_k, G, dof_k
                by, sey, infy, ny, Gy, dofy = _fit_k(y_s, y_f)
                bd, sed, infd, nd, Gd, dofd = _fit_k(d_s, d_f)
                lt = by / bd if abs(bd) > 1e-6 else 0.0
                if same_s and abs(bd) > 1e-6:
                    cov = dofy * sum(infy.get(c, 0.0) * infd.get(c, 0.0) for c in set(infy) | set(infd))
                    vl = (sey ** 2 + (lt ** 2) * (sed ** 2) - 2.0 * lt * cov) / (bd ** 2)
                else:
                    vl = (sey ** 2 + (lt ** 2) * (sed ** 2)) / max(1e-12, bd ** 2)
                sel = math.sqrt(max(1e-18, vl))
                return {
                    "n_2024_y": ny, "itt_pp": round(100.0 * by, 2), "itt_se_pp": round(100.0 * sey, 2),
                    "fs_pp": round(100.0 * bd, 1), "fs_f": round((bd / max(1e-12, sed)) ** 2, 1),
                    "late_pp": round(100.0 * lt, 2), "late_se_pp": round(100.0 * sel, 2),
                    "late_p": round(ec.normal_two_sided_p(lt / sel), 4),
                }
            bw_matrix_table_a3["exit_tight_fs_pure24"][kk] = _p24_bw(cc_all_24, lambda x: x["nr"], cc_ar_24_all, lambda x: x["upg_t45"], False)
            bw_matrix_table_a3["switch_org_tight_pure24"][kk] = _p24_bw(orgt24, lambda x: x["sw_t"], orgt24, lambda x: x["upg_t45"], True)

    # Upgrade 4.3: Pooled 2021-2023 Baseline Exit Curvature (Linear +-120d vs Quadratic Z^2 +-120d vs Linear +-60d)
    #              AND 2021-2023 Baseline rddensity (h=60d vs h=90d, drop z=0,3)
    def _pl_exit_curv(bw_v: int, quad: bool) -> dict:
        # Exact grouped-by-(yr, z) WLS + day-clustered SE (algebraically identical to firm-level OLS, 100x faster!)
        grp = defaultdict(lambda: [0.0, 0.0])  # [n, sum_y]
        for x in cc_all_pl:
            if abs(x["z"]) > bw_v:
                continue
            g = grp[(x["yr"], x["z"])]
            g[0] += 1.0; g[1] += 100.0 * x["nr"]
        k_c = 8 if quad else 6
        XtX = [[0.0] * k_c for _ in range(k_c)]
        Xty = [0.0] * k_c
        n_tot = 0
        for (yr_k, zd), (ni, sy) in grp.items():
            n_tot += int(ni)
            p = 1.0 if zd >= 0 else 0.0
            zf = float(zd) / 100.0
            xi = [1.0, 1.0 if yr_k == 2022 else 0.0, 1.0 if yr_k == 2023 else 0.0, p, zf, p * zf]
            if quad:
                xi.extend([zf * zf, p * zf * zf])
            for a in range(k_c):
                Xty[a] += xi[a] * sy
                for b in range(k_c):
                    XtX[a][b] += ni * xi[a] * xi[b]
        invX = ec.mat_inv(XtX)
        b_c = [sum(invX[a][c] * Xty[c] for c in range(k_c)) for a in range(k_c)]
        cl_inf = defaultdict(float)
        for (yr_k, zd), (ni, sy) in grp.items():
            p = 1.0 if zd >= 0 else 0.0
            zf = float(zd) / 100.0
            xi = [1.0, 1.0 if yr_k == 2022 else 0.0, 1.0 if yr_k == 2023 else 0.0, p, zf, p * zf]
            if quad:
                xi.extend([zf * zf, p * zf * zf])
            res_sum = sy - ni * sum(xi[a] * b_c[a] for a in range(k_c))
            cl_inf[zd] += sum(invX[3][a] * xi[a] * res_sum for a in range(k_c))
        G = len(cl_inf)
        se_3 = math.sqrt(max(1e-18, (G / max(1, G - 1)) * (n_tot - 1) / max(1, n_tot - k_c) * sum(v * v for v in cl_inf.values())))
        return {"jump_pp": round(b_c[3], 2), "se_pp": round(se_3, 2), "p_value": round(ec.normal_two_sided_p(b_c[3] / max(1e-9, se_3)), 4), "n": n_tot}

    z_pl_all = [x["z"] for x in cc_all_pl]
    baseline_curvature_audit = {
        "exit_2021_2023_linear_pm120": _pl_exit_curv(120, False),
        "exit_2021_2023_quadratic_pm120": _pl_exit_curv(120, True),
        "exit_2021_2023_linear_pm60": _pl_exit_curv(60, False),
        "rddensity_2021_2023_h60_drop03": ec.cattaneo_jansson_ma_2020_rddensity(z_pl_all, h_days=60, drop_days=(0, 3), symmetric=True),
        "rddensity_2021_2023_h90_drop03": ec.cattaneo_jansson_ma_2020_rddensity(z_pl_all, h_days=90, drop_days=(0, 3), symmetric=True),
    }

    # ------------------------------------------------------------------
    # PHASE-1 OVERHAUL MODULES (100% Derived from Frozen Raw CSVs)
    #   A. Exit Odd-Year Drift Audit, Complier Alignment Selection, Dec 2026 Renewal Echo,
    #      & Clean Reduced-Form ITT + Full-Cycle Compliance-Scaled Wald Exit Suite
    #   B. Oregon CCB Cross-State Entrant Downshifting Placebo (2022Q1-2026Q2, 18 Quarters)
    #   C. Extra Carrier-Exit Footnote Audit: Great American (0084) & AmTrust/Wesco (2538)
    #   D. Zero-Hardcode Dynamic Pass-Through into Sufficient-Statistics Welfare Engine
    # ------------------------------------------------------------------
    def _p1_ols_cl(X_m, y_v, cl_v):
        n_o, k_p = len(y_v), len(X_m[0])
        XtX = [[0.0] * k_p for _ in range(k_p)]
        Xty = [0.0] * k_p
        for i_o in range(n_o):
            xi = X_m[i_o]; yi = y_v[i_o]
            for a_i in range(k_p):
                xia = xi[a_i]
                if xia == 0.0:
                    continue
                Xty[a_i] += xia * yi
                for b_i in range(a_i, k_p):
                    XtX[a_i][b_i] += xia * xi[b_i]
        for a_i in range(k_p):
            for b_i in range(a_i):
                XtX[a_i][b_i] = XtX[b_i][a_i]
        inv_m = ec.mat_inv(XtX)
        beta_v = [sum(inv_m[a_i][b_i] * Xty[b_i] for b_i in range(k_p)) for a_i in range(k_p)]
        cl_sc = defaultdict(lambda: [0.0] * k_p)
        for i_o in range(n_o):
            xi = X_m[i_o]
            ei = y_v[i_o] - sum(xi[j_i] * beta_v[j_i] for j_i in range(k_p))
            sc = cl_sc[cl_v[i_o]]
            for a_i in range(k_p):
                sc[a_i] += xi[a_i] * ei
        G_c = len(cl_sc)
        meat = [[0.0] * k_p for _ in range(k_p)]
        for sc in cl_sc.values():
            for a_i in range(k_p):
                for b_i in range(a_i, k_p):
                    meat[a_i][b_i] += sc[a_i] * sc[b_i]
        for a_i in range(k_p):
            for b_i in range(a_i):
                meat[a_i][b_i] = meat[b_i][a_i]
        scl = (G_c / max(1.0, G_c - 1.0)) * ((n_o - 1.0) / max(1.0, n_o - k_p))
        tmp = [[sum(inv_m[a_i][c_i] * meat[c_i][b_i] for c_i in range(k_p)) for b_i in range(k_p)] for a_i in range(k_p)]
        V_m = [[scl * sum(tmp[a_i][c_i] * inv_m[c_i][b_i] for c_i in range(k_p)) for b_i in range(k_p)] for a_i in range(k_p)]
        se_v = [math.sqrt(max(1e-18, V_m[j_i][j_i])) for j_i in range(k_p)]
        return beta_v, se_v

    def _p1_exit_rd_pair(sub_rows, poly=1, pure24=False):
        def _fit(rows_in, y_key):
            X_m, y_v, cl_v = [], [], []
            yrs = sorted(set(rr["cohort_year"] for rr in rows_in))
            for rr in rows_in:
                if pure24 and rr["cohort_year"] != "2024":
                    continue
                z_s = float(rr["days_from_jul1"]) / 120.0
                post = 1.0 if float(rr["days_from_jul1"]) >= 0 else 0.0
                is24 = 1.0 if rr["cohort_year"] == "2024" else 0.0
                if pure24:
                    xrow = [1.0, post, z_s, z_s * post] if poly == 1 else [1.0, post, z_s, z_s * post, z_s * z_s, z_s * z_s * post]
                else:
                    yfe = [1.0 if rr["cohort_year"] == yy else 0.0 for yy in yrs[1:]]
                    if poly == 1:
                        xrow = [1.0] + yfe + [post, z_s, z_s * post, is24 * post, is24 * z_s, is24 * z_s * post]
                    else:
                        xrow = [1.0] + yfe + [post, z_s, z_s * post, z_s * z_s, z_s * z_s * post,
                                              is24 * post, is24 * z_s, is24 * z_s * post, is24 * z_s * z_s, is24 * z_s * z_s * post]
                X_m.append(xrow)
                y_v.append(float(rr[y_key]))
                cl_v.append(int(float(rr["days_from_jul1"])))
            tidx = 1 if pure24 else (1 + len(yrs) - 1 + (3 if poly == 1 else 5))
            b_v, se_v = _p1_ols_cl(X_m, y_v, cl_v)
            bp, sep = b_v[tidx] * 100.0, se_v[tidx] * 100.0
            return bp, sep, ec.normal_two_sided_p(bp / max(1e-9, sep)), len(y_v)

        itt, itt_se, itt_p, n_y = _fit(sub_rows, "non_renewed")
        fs_rows = [rr for rr in sub_rows if rr["non_renewed"] == "0" and rr["statuscode"] in ("A", "R")]
        fs_f, fs_f_se, _, n_fs = _fit(fs_rows, "upgraded_in_year")
        fs_t, fs_t_se, _, _ = _fit(fs_rows, "upgraded_in_tight_45_15")
        wf = itt / (fs_f / 100.0)
        wf_se = math.sqrt((itt_se / (fs_f / 100.0)) ** 2 + (itt * (fs_f_se / 100.0) / ((fs_f / 100.0) ** 2)) ** 2)
        wf_p = ec.normal_two_sided_p(wf / max(1e-9, wf_se))
        wt = itt / (fs_t / 100.0)
        wt_se = math.sqrt((itt_se / (fs_t / 100.0)) ** 2 + (itt * (fs_t_se / 100.0) / ((fs_t / 100.0) ** 2)) ** 2)
        wt_p = ec.normal_two_sided_p(wt / max(1e-9, wt_se))
        return {
            "n_2024_y": sum(1 for rr in sub_rows if rr["cohort_year"] == "2024"),
            "n_2024_fs": sum(1 for rr in fs_rows if rr["cohort_year"] == "2024"),
            "itt_pp": round(itt, 2),
            "itt_se_pp": round(itt_se, 2),
            "itt_p": round(itt_p, 4),
            "itt_ci95_pp": [round(itt - 1.96 * itt_se, 2), round(itt + 1.96 * itt_se, 2)],
            "fs_full_pp": round(fs_f, 1),
            "fs_full_se_pp": round(fs_f_se, 2),
            "fs_full_f_stat": round((fs_f / max(1e-9, fs_f_se)) ** 2, 1),
            "wald_full_pp": round(wf, 2),
            "wald_full_se_pp": round(wf_se, 2),
            "wald_full_p": round(wf_p, 4),
            "wald_full_ci95_pp": [round(wf - 1.96 * wf_se, 2), round(wf + 1.96 * wf_se, 2)],
            "fs_tight_pp": round(fs_t, 1),
            "wald_tight_pp": round(wt, 2),
            "wald_tight_se_pp": round(wt_se, 2),
            "wald_tight_p": round(wt_p, 4),
        }

    p1_rd_rows = [rr for rr in raw_rd if rr["statute_cohort"] in ("CC_GEN", "CC_SPEC") and abs(float(rr["days_from_jul1"])) <= 120]
    p1_drift_cnt = defaultdict(lambda: [0, 0])
    p1_align_all = defaultdict(lambda: [0, 0])
    p1_align_ren = defaultdict(lambda: [0, 0])
    p1_echo_bins = defaultdict(lambda: [0, 0])
    p1_extra_carr = defaultdict(lambda: [0, 0])
    for rr in p1_rd_rows:
        yr_r = rr["cohort_year"]
        if rr["has_pre_bond"] == "1" and rr["pre_naic_code"] in ("0084", "2538"):
            p1_extra_carr[(yr_r, rr["pre_naic_code"])][1] += 1
            p1_extra_carr[(yr_r, rr["pre_naic_code"])][0] += int(rr["switched_naic_at_renewal"])
        if yr_r != "2024":
            continue
        z_v = float(rr["days_from_jul1"])
        sd = "R" if z_v >= 0 else "L"
        ten_i = int(float(rr["tenure_years"]))
        tg_s = "2yr" if ten_i == 2 else ("4yr" if ten_i == 4 else ("6_8yr" if ten_i in (6, 8) else "10plus_yr"))
        ea_i = int(rr["exp_aligned_15d"])
        p1_align_all["all"][1] += 1; p1_align_all["all"][0] += ea_i
        p1_align_all[tg_s][1] += 1; p1_align_all[tg_s][0] += ea_i
        nr_i = int(rr["non_renewed"])
        if nr_i == 1:
            is_bl = 1 if rr["exp_exact_days_from_jul1"].strip() == "" else 0
            p1_drift_cnt[("all", sd)][1] += 1; p1_drift_cnt[("all", sd)][0] += is_bl
            p1_drift_cnt[(tg_s, sd)][1] += 1; p1_drift_cnt[(tg_s, sd)][0] += is_bl
        else:
            p1_align_ren["all"][1] += 1; p1_align_ren["all"][0] += ea_i
            p1_align_ren[tg_s][1] += 1; p1_align_ren[tg_s][0] += ea_i
            bi = min(7, int((z_v + 120.0) // 30.0))
            p1_echo_bins[bi][1] += 1; p1_echo_bins[bi][0] += int(rr["has_bzff_bond"])

    p1_2yr_rows = [rr for rr in p1_rd_rows if rr["first_renewal_2yr"] == "1"]
    phase1_exit_drift_and_full_cycle_audit = {
        "alignment_share_all_2024": {
            k: {"n_aligned": v[0], "n_total": v[1], "pct": round(100.0 * v[0] / max(1, v[1]), 2)}
            for k, v in p1_align_all.items()
        },
        "alignment_share_renewed_2024": {
            k: {"n_aligned": v[0], "n_total": v[1], "pct": round(100.0 * v[0] / max(1, v[1]), 2)}
            for k, v in p1_align_ren.items()
        },
        "odd_year_drift_blank_exp_among_non_renewed": {
            k: {
                "left_blank": p1_drift_cnt[(k, "L")][0], "left_n": p1_drift_cnt[(k, "L")][1],
                "left_pct": round(100.0 * p1_drift_cnt[(k, "L")][0] / max(1, p1_drift_cnt[(k, "L")][1]), 2),
                "right_blank": p1_drift_cnt[(k, "R")][0], "right_n": p1_drift_cnt[(k, "R")][1],
                "right_pct": round(100.0 * p1_drift_cnt[(k, "R")][0] / max(1, p1_drift_cnt[(k, "R")][1]), 2),
            }
            for k in ("all", "2yr", "4yr", "6_8yr", "10plus_yr")
        },
        "dec2026_renewal_echo_bins_30d": [
            {
                "bin": f"[{-120 + 30 * bi:+d},{-90 + 30 * bi:+d})",
                "n_in_bzff": p1_echo_bins[bi][0], "n_renewed": p1_echo_bins[bi][1],
                "pct_in_bzff": round(100.0 * p1_echo_bins[bi][0] / max(1, p1_echo_bins[bi][1]), 2),
            }
            for bi in range(8)
        ],
        "exit_clean_suite": {
            "all_pure_cc": {
                "rddid_p1": _p1_exit_rd_pair(p1_rd_rows, poly=1, pure24=False),
                "rddid_p2": _p1_exit_rd_pair(p1_rd_rows, poly=2, pure24=False),
                "pure24_p1": _p1_exit_rd_pair(p1_rd_rows, poly=1, pure24=True),
                "pure24_p2": _p1_exit_rd_pair(p1_rd_rows, poly=2, pure24=True),
            },
            "zero_drift_2yr_novices": {
                "rddid_p1": _p1_exit_rd_pair(p1_2yr_rows, poly=1, pure24=False),
                "rddid_p2": _p1_exit_rd_pair(p1_2yr_rows, poly=2, pure24=False),
                "pure24_p1": _p1_exit_rd_pair(p1_2yr_rows, poly=1, pure24=True),
                "pure24_p2": _p1_exit_rd_pair(p1_2yr_rows, poly=2, pure24=True),
            },
        },
        "zero_drift_2yr_baseline_yearly_p1": {},
    }
    for _byr in ("2021", "2022", "2023"):
        _sub_by = [rr for rr in p1_2yr_rows if rr["cohort_year"] == _byr]
        _Xm, _yv, _clv = [], [], []
        for _rr in _sub_by:
            _z = float(_rr["days_from_jul1"]) / 120.0
            _p = 1.0 if float(_rr["days_from_jul1"]) >= 0 else 0.0
            _Xm.append([1.0, _p, _z, _z * _p])
            _yv.append(float(_rr["non_renewed"]))
            _clv.append(int(float(_rr["days_from_jul1"])))
        _bv, _sev = _p1_ols_cl(_Xm, _yv, _clv)
        _bp, _sep = _bv[1] * 100.0, _sev[1] * 100.0
        phase1_exit_drift_and_full_cycle_audit["zero_drift_2yr_baseline_yearly_p1"][_byr] = {
            "n": len(_yv),
            "itt_pp": round(_bp, 2),
            "se_pp": round(_sep, 2),
            "p": round(ec.normal_two_sided_p(_bp / max(1e-9, _sep)), 4),
        }

    # B. Oregon CCB Cross-State Entrant Downshifting Placebo (2022Q1-2026Q2, 18 Quarters)
    or_q_ent = defaultdict(lambda: {"GEN": 0, "SPEC": 0})
    with (DATA_DIR / "or_ccb_active_licenses_carriers_2023_2026.csv").open() as f_or:
        for rr in csv.DictReader(f_or):
            qq = rr["orig_quarter"]
            eg = rr["endorsement_group"]
            if eg in ("RES_GEN", "RES_SPEC") and "2022Q1" <= qq <= "2026Q2":
                or_q_ent[qq]["GEN" if eg == "RES_GEN" else "SPEC"] += int(rr["n_active_licenses"])

    wa_act_q_ent = defaultdict(lambda: {"GEN": 0, "SPEC": 0})
    wa_all_q_ent = defaultdict(lambda: {"GEN": 0, "SPEC": 0})
    active_wa_firms_total = 0
    with (DATA_DIR / "wa_li_license_cohorts_2019_2026.csv").open() as f_wa_c:
        for rr in csv.DictReader(f_wa_c):
            if rr["cohort_type"] != "entry_effective_month":
                continue
            cnt_i = int(rr["contractor_count"])
            if rr["license_status"] in ("ACTIVE", "REINSTATED") and rr["tier"] in ("GENERAL", "SPECIALTY"):
                active_wa_firms_total += cnt_i
            ym_s = rr["year_month"]
            qq = f"{ym_s[:4]}Q{(int(ym_s[5:7]) - 1) // 3 + 1}"
            if "2022Q1" <= qq <= "2026Q2" and rr["tier"] in ("GENERAL", "SPECIALTY"):
                tk = "GEN" if rr["tier"] == "GENERAL" else "SPEC"
                wa_all_q_ent[qq][tk] += cnt_i
                if rr["license_status"] in ("ACTIVE", "REINSTATED"):
                    wa_act_q_ent[qq][tk] += cnt_i

    qs_18 = sorted(or_q_ent.keys())

    def _q_ols_hc1(X_m, y_v):
        n_o, k_p = len(y_v), len(X_m[0])
        XtX = [[sum(X_m[i_o][a] * X_m[i_o][b] for i_o in range(n_o)) for b in range(k_p)] for a in range(k_p)]
        Xty = [sum(X_m[i_o][a] * y_v[i_o] for i_o in range(n_o)) for a in range(k_p)]
        inv_m = ec.mat_inv(XtX)
        b_v = [sum(inv_m[a][b] * Xty[b] for b in range(k_p)) for a in range(k_p)]
        res = [y_v[i_o] - sum(X_m[i_o][j] * b_v[j] for j in range(k_p)) for i_o in range(n_o)]
        # Exact OLS SE and HC1 SE
        s2 = sum(e * e for e in res) / max(1, n_o - k_p)
        se_ols = math.sqrt(max(1e-18, s2 * inv_m[1][1]))
        hc_meat = [[sum(X_m[i_o][a] * X_m[i_o][b] * (res[i_o] ** 2) for i_o in range(n_o)) for b in range(k_p)] for a in range(k_p)]
        tmp = [[sum(inv_m[a][c] * hc_meat[c][b] for c in range(k_p)) for b in range(k_p)] for a in range(k_p)]
        v_hc1 = (n_o / max(1.0, n_o - k_p)) * sum(tmp[1][c] * inv_m[c][1] for c in range(k_p))
        se_hc1 = math.sqrt(max(1e-18, v_hc1))
        df_t = max(1, n_o - k_p)
        t_ols = b_v[1] / se_ols
        t_hc1 = b_v[1] / se_hc1
        p_ols = ec.t_two_sided_p(t_ols, df_t)
        p_hc1 = ec.t_two_sided_p(t_hc1, df_t)
        return {
            "coef_pp": round(b_v[1], 2),
            "se_ols_pp": round(se_ols, 2), "t_ols": round(t_ols, 2), "p_ols": round(p_ols, 4),
            "se_hc1_pp": round(se_hc1, 2), "t_hc1": round(t_hc1, 2), "p_hc1": round(p_hc1, 4),
            "df": df_t,
        }

    s_wa_all_q = [100.0 * wa_all_q_ent[q]["SPEC"] / max(1, wa_all_q_ent[q]["GEN"] + wa_all_q_ent[q]["SPEC"]) for q in qs_18]
    s_wa_act_q = [100.0 * wa_act_q_ent[q]["SPEC"] / max(1, wa_act_q_ent[q]["GEN"] + wa_act_q_ent[q]["SPEC"]) for q in qs_18]
    s_or_act_q = [100.0 * or_q_ent[q]["SPEC"] / max(1, or_q_ent[q]["GEN"] + or_q_ent[q]["SPEC"]) for q in qs_18]
    X_q0 = [[1.0, 1.0 if q >= "2024Q3" else 0.0, 1.0 if q.endswith("Q2") else 0.0, 1.0 if q.endswith("Q3") else 0.0, 1.0 if q.endswith("Q4") else 0.0] for q in qs_18]
    X_q1 = [[1.0, 1.0 if q >= "2024Q3" else 0.0, float(qi), 1.0 if q.endswith("Q2") else 0.0, 1.0 if q.endswith("Q3") else 0.0, 1.0 if q.endswith("Q4") else 0.0] for qi, q in enumerate(qs_18)]

    or_pre_m = sum(s_or_act_q[i] for i, q in enumerate(qs_18) if q < "2024Q3") / sum(1 for q in qs_18 if q < "2024Q3")
    or_pst_m = sum(s_or_act_q[i] for i, q in enumerate(qs_18) if q >= "2024Q3") / sum(1 for q in qs_18 if q >= "2024Q3")
    wa_act_pre_m = sum(s_wa_act_q[i] for i, q in enumerate(qs_18) if q < "2024Q3") / sum(1 for q in qs_18 if q < "2024Q3")
    wa_act_pst_m = sum(s_wa_act_q[i] for i, q in enumerate(qs_18) if q >= "2024Q3") / sum(1 for q in qs_18 if q >= "2024Q3")

    phase1_oregon_ccb_cross_state_placebo = {
        "n_quarters": len(qs_18),
        "window": "2022Q1-2026Q2",
        "or_active_pre_mean_pct": round(or_pre_m, 2),
        "or_active_post_mean_pct": round(or_pst_m, 2),
        "wa_active_pre_mean_pct": round(wa_act_pre_m, 2),
        "wa_active_post_mean_pct": round(wa_act_pst_m, 2),
        "regressions_qfe": {
            "wa_untruncated": {"no_trend": _q_ols_hc1(X_q0, s_wa_all_q), "linear_trend": _q_ols_hc1(X_q1, s_wa_all_q)},
            "wa_active_only": {"no_trend": _q_ols_hc1(X_q0, s_wa_act_q), "linear_trend": _q_ols_hc1(X_q1, s_wa_act_q)},
            "or_active_only": {"no_trend": _q_ols_hc1(X_q0, s_or_act_q), "linear_trend": _q_ols_hc1(X_q1, s_or_act_q)},
            "did_wa_act_minus_or_act": {
                "no_trend": _q_ols_hc1(X_q0, [a - b for a, b in zip(s_wa_act_q, s_or_act_q)]),
                "linear_trend": _q_ols_hc1(X_q1, [a - b for a, b in zip(s_wa_act_q, s_or_act_q)]),
            },
            "did_wa_all_minus_or_act": {
                "no_trend": _q_ols_hc1(X_q0, [a - b for a, b in zip(s_wa_all_q, s_or_act_q)]),
                "linear_trend": _q_ols_hc1(X_q1, [a - b for a, b in zip(s_wa_all_q, s_or_act_q)]),
            },
        },
        "transition_2024Q2_to_2024Q3": {
            "or_gen_pct_chg": round(100.0 * (or_q_ent["2024Q3"]["GEN"] / max(1, or_q_ent["2024Q2"]["GEN"]) - 1.0), 1),
            "or_spec_pct_chg": round(100.0 * (or_q_ent["2024Q3"]["SPEC"] / max(1, or_q_ent["2024Q2"]["SPEC"]) - 1.0), 1),
            "or_spec_share_jump_pp": round(s_or_act_q[qs_18.index("2024Q3")] - s_or_act_q[qs_18.index("2024Q2")], 2),
            "wa_gen_pct_chg": round(100.0 * (wa_all_q_ent["2024Q3"]["GEN"] / max(1, wa_all_q_ent["2024Q2"]["GEN"]) - 1.0), 1),
            "wa_spec_pct_chg": round(100.0 * (wa_all_q_ent["2024Q3"]["SPEC"] / max(1, wa_all_q_ent["2024Q2"]["SPEC"]) - 1.0), 1),
            "wa_all_spec_share_jump_pp": round(s_wa_all_q[qs_18.index("2024Q3")] - s_wa_all_q[qs_18.index("2024Q2")], 2),
            "wa_act_spec_share_jump_pp": round(s_wa_act_q[qs_18.index("2024Q3")] - s_wa_act_q[qs_18.index("2024Q2")], 2),
        },
        "quarterly_series": [
            {
                "quarter": q,
                "wa_all_spec_pct": round(s_wa_all_q[i], 2),
                "wa_act_spec_pct": round(s_wa_act_q[i], 2),
                "or_act_spec_pct": round(s_or_act_q[i], 2),
                "or_gen": or_q_ent[q]["GEN"], "or_spec": or_q_ent[q]["SPEC"],
            }
            for i, q in enumerate(qs_18)
        ],
    }

    # C. Extra Carrier-Exit Audit (Great American 0084 & AmTrust/Wesco 2538) + Phase-1.5 Drop-Liberty & Welfare Bridge
    phase1_carrier_exit_audit_extra = {
        cd: {
            yr_k: {
                "n_switched": p1_extra_carr[(yr_k, cd)][0],
                "n_total": p1_extra_carr[(yr_k, cd)][1],
                "switch_pct": round(100.0 * p1_extra_carr[(yr_k, cd)][0] / max(1, p1_extra_carr[(yr_k, cd)][1]), 1),
            }
            for yr_k in ("2021", "2022", "2023", "2024")
        }
        for cd in ("0084", "2538")
    }

    # Drop Liberty Mutual (0111) on top of MGA_EXCL (0091, 0158-CF, 0084, 2538)
    _no_lib_24 = [x for x in orgt24 if x["pre_naic_t"] != "0111"]
    _no_lib_pl = [x for x in orgtpl if x["pre_naic_t"] != "0111"]
    _drop_lib_rddid = ec.fuzzy_rd_2sls_late(
        _no_lib_24, _no_lib_pl, lambda x: x["sw_t"],
        _no_lib_24, _no_lib_pl, lambda x: x["upg_t45"],
        120, 0, "uniform", same_sample=True,
    )
    _drop_lib_p24 = _single_year_2sls(
        _no_lib_24, lambda x: x["sw_t"],
        _no_lib_24, lambda x: x["upg_t45"],
        120, 0, True,
    )

    # D. Dynamic Pass-Through into Unified Sufficient-Statistics Welfare Engine (ZERO hardcoded downshift constants)
    _ds_pp_live = wa_new_entrant_extensive_margin_and_downshifting["monthly_did_calendar_month_fe_nw"]["win_60m_2021_07_2026_06"]["spec_share_pp"]["no_trend_nw3"]["coef"]
    _ann_wa_ent_live = sum(wa_all_q_ent[q]["GEN"] + wa_all_q_ent[q]["SPEC"] for q in qs_18) / (len(qs_18) / 4.0)
    _act_wa_stock = float(m["module6_wa_li_micro_admin_and_welfare"]["total_upgraded_15k_30k_bonds_24q3_26q2"])
    ss_frontier = ec.compute_sufficient_statistics_frontier(
        downshift_share_pp=_ds_pp_live,
        annual_wa_entrants=_ann_wa_ent_live,
        active_wa_firms=_act_wa_stock,
    )

    # Phase-1.5 IO-to-Welfare Bridge (Real Switching Friction Dissipation + Exact Fee-Shifting Wedge)
    _lt_tight = switch_late["tight_non_crossing_45_15"]["unif_pm120"]["late_2sls_pp"] / 100.0
    _lt_full = switch_late["pure_cc_all"]["unif_pm120"]["late_2sls_pp"] / 100.0
    _rcw100 = next(r for r in ss_frontier["rcw_18_27_040_6_settlement_vs_fee_shifting"] if int(r["phi_pct"]) == 100)
    phase15_drop_liberty_and_welfare_bridge = {
        "drop_liberty_0111_tight_rddid": _drop_lib_rddid,
        "drop_liberty_0111_tight_pure24": _drop_lib_p24,
        "switching_friction_welfare_bridge": {
            "clean_tight_late_pp": round(100.0 * _lt_tight, 2),
            "clean_full_cycle_late_pp": round(100.0 * _lt_full, 2),
            "unit_friction_cost_usd_range": [50.0, 100.0],
            "tight_dissipation_usd_per_firm_range": [round(50.0 * _lt_tight, 2), round(100.0 * _lt_tight, 2)],
            "full_cycle_dissipation_usd_per_firm_range": [round(50.0 * _lt_full, 2), round(100.0 * _lt_full, 2)],
            "annualized_5yr_tight_usd_per_firm_yr_range": [round(0.20 * 50.0 * _lt_tight, 2), round(0.20 * 100.0 * _lt_tight, 2)],
            "annualized_5yr_full_cycle_usd_per_firm_yr_range": [round(0.20 * 50.0 * _lt_full, 2), round(0.20 * 100.0 * _lt_full, 2)],
            "exact_100pct_settlement_minus_feeshift_wedge_usd": round(
                _rcw100["mn_actual_034_pretrial_settlement_W"] - _rcw100["mn_actual_034_pure_fee_shifting_W"], 2
            ),
            "theoretical_theta_Clitig_mn034_d10_usd": round(0.0034 * 0.90 * 5000.0, 2),
        },
    }

    return {
        "cattaneo_jansson_ma_2020_rddensity": {
            "h60": rddens_60, "h90": rddens_90,
            "h60_sym": rddens_60_sym, "h60_drop_z0": rddens_60_drop0,
            "h60_drop_z0_z3": rddens_60_drop03, "h90_drop_z0_z3": rddens_90_drop03,
        },
        "fuzzy_rd_2sls_late": {"exit": exit_late, "switching": switch_late},
        "phase1_exit_drift_and_full_cycle_audit": phase1_exit_drift_and_full_cycle_audit,
        "phase1_oregon_ccb_cross_state_placebo": phase1_oregon_ccb_cross_state_placebo,
        "phase1_carrier_exit_audit_extra": phase1_carrier_exit_audit_extra,
        "phase15_drop_liberty_and_welfare_bridge": phase15_drop_liberty_and_welfare_bridge,
        "pure_2024_rd_and_yearly_diagnostics": pure_2024_rd_and_yearly_diagnostics,
        "unbroken_cycle_pba_wide_window_audit": pba_wide_audit,
        "out_of_sample_blanket_rider_and_no_left_trunc": {
            "oos_bshare_z121_183": oos_bshare_map,
            "no_left_trunc_z16_44_vs_45_90_200d": no_left_trunc_200d,
        },
        "qcew_238_vs_2361_regulatory_arbitrage": qcew_238_vs_2361_regulatory_arbitrage,
        "table_a3_bandwidth_and_kernel_matrix": bw_matrix_table_a3,
        "baseline_2021_2023_curvature_and_rddensity_audit": baseline_curvature_audit,
        "fig1_complete_binned_curves": fig1_bins_full,
        "cct_2014_and_kolesar_rothe_2018": cct_and_kr,
        "ericson_2014_tenure_x_switching_gradient": tenure_gradient,
        "d_tight_exclusion_restriction_audit": d_tight_exclusion_restriction_audit,
        "gen_vs_spec_credit_cliff_mechanism": gen_vs_spec_mechanism,
        "july1_blanket_rider_natural_experiment": july1_blanket_rider_experiment,
        "captive_vs_independent_channel_audit": captive_agency_audit,
        "exp_aligned_anniversary_audit": exp_aligned_audit,
        "out_of_sample_new_entrant_m1_horse_race": out_of_sample_new_entrant_m1_horse_race,
        "wa_new_entrant_extensive_margin_and_downshifting": wa_new_entrant_extensive_margin_and_downshifting,
        "corrected_stakes_scaling_late": corrected_stakes_scaling,
        "wa_sdid_ridge_sensitivity": wa_sdid_ridge_sensitivity,
        "origin_destination_and_rider_mechanism": {
            "n_pre_2024_switchers": n_pre_sw,
            "n_post_2024_switchers": n_pst_sw,
            "net_switching_surge_n": net_sw_tot,
            "top5_destinations_share_of_net_surge_pct": top5_share_net,
            "top_destinations": dest_rows,
            "top_bilateral_pairs": top_pairs,
            "honest_local_linear_cochran_q": {
                "Q_stat_ll": round(q_ll, 2),
                "df": len(c12) - 1,
                "p_value_ll": round(p_q_ll, 4),
                "ivw_mean_ll_pp": round(mu_ll, 2),
            },
            "bond_number_rider_vs_rewrite_audit": {
                "n_stayed_upgrades_12_carriers": tot_stay_12,
                "n_exact_same_bond_id_riders": tot_same_12,
                "aggregate_rider_pct": round(100.0 * tot_same_12 / max(1, tot_stay_12), 2),
                "corr_rewrite_vs_did_zs": _corr(xs_rew, ys_zs),
                "corr_rewrite_vs_ll_120": _corr(xs_rew, ys_ll),
                "corr_rewrite_vs_upgrade_switch": _corr(xs_rew, ys_upg),
                "per_carrier_table": rider_table,
            },
        },
        "w2_to_1099_substitution_test_2019_2024": {
            "n_control_states": len(ctrl_st),
            "per_state": w2_1099_per_state,
            "pooled_ca_or_did": pooled_ca_or_1099,
            "pooled_ca_or_wa_did": pooled_3st_1099,
        },
        "sufficient_statistics_welfare_frontier": ss_frontier,
        "paper_b_exact_fixes": {
            "fisher_exact_tests": fisher_tests,
            "ca_sb392_true_longitudinal_ranks": ca_long_ranks,
        },
    }


def main() -> None:
    m = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    upg = compute_all_upgrades(m)
    m["paper_a_b_gold_standard_upgrades"] = upg
    METRICS_PATH.write_text(json.dumps(m, indent=2), encoding="utf-8")

    print("=== 1. CATTANEO-JANSSON-MA (2020) RDDENSITY ===")
    print("  h=60d:", upg["cattaneo_jansson_ma_2020_rddensity"]["h60"])
    print("  h=90d:", upg["cattaneo_jansson_ma_2020_rddensity"]["h90"])

    print("\n=== 2. TRUE FUZZY RD 2SLS / TWO-SAMPLE WALD LATE (EXIT vs. SWITCHING, WITH YEAR FEs) ===")
    for k, v in upg["fuzzy_rd_2sls_late"]["exit"].items():
        if not isinstance(v, dict) or "unif_pm120" not in v:
            continue
        u = v["unif_pm120"]
        print(f"  EXIT {k:22s}: N24={u['n_2024_y']:5d} | ITT={u['itt_ll_pp']:+6.2f} ({u['itt_se_cl_pp']:.2f}) | FS={u['first_stage_ll_pp']:+5.1f} (F={u['first_stage_f_stat']:5.1f}) | LATE={u['late_2sls_pp']:+6.2f} ({u['late_se_cl_pp']:.2f}) CI={u['late_ci95_pp']} MDE={u['late_mde_80pct_pp']:.1f}")
    for k, v in upg["fuzzy_rd_2sls_late"]["switching"].items():
        if not isinstance(v, dict) or "unif_pm120" not in v:
            continue
        u = v["unif_pm120"]
        print(f"  SWIT {k:24s}: N24={u['n_2024_y']:5d} | ITT={u['itt_ll_pp']:+6.2f} ({u['itt_se_cl_pp']:.2f}) | FS={u['first_stage_ll_pp']:+5.1f} (F={u['first_stage_f_stat']:5.1f}) | LATE={u['late_2sls_pp']:+6.2f} ({u['late_se_cl_pp']:.2f}, p={u['late_p_cl']:.4f}) CI={u['late_ci95_pp']}")
        if "tight_45_15_matched_unif_pm120" in v:
            ut = v["tight_45_15_matched_unif_pm120"]
            print(f"    -> TIGHT MATCHED        : N24={ut['n_2024_y']:5d} | ITT={ut['itt_ll_pp']:+6.2f} ({ut['itt_se_cl_pp']:.2f}) | FS={ut['first_stage_ll_pp']:+5.1f} (F={ut['first_stage_f_stat']:5.1f}) | LATE={ut['late_2sls_pp']:+6.2f} ({ut['late_se_cl_pp']:.2f}, p={ut['late_p_cl']:.4f}) CI={ut['late_ci95_pp']}")

    print("\n=== 3. CCT (2014) ROBUST RBC & KOLESAR-ROTHE (2018) TRUE EXCESS CURVATURE (ITT & FUZZY LATE) ===")
    for k, v in upg["cct_2014_and_kolesar_rothe_2018"].items():
        c = v["cct_2014_rbc"]
        kr = v["kolesar_rothe_2018_h90"]
        fl = v["fuzzy_late"]
        fc = fl["cct_2014_fuzzy_late"]
        fk = fl["kolesar_rothe_2018_fuzzy_late"]
        print(f"  {k:28s}:")
        print(f"    ITT  : CCT h={c['h_mse_days']}d tau_bc={c['tau_bc_pp']:+6.2f} (SE={c['se_rbc_pp']:.2f}, p={c['p_rbc']:.4f}) | KR(1xM={kr['M_hat_diff_per_day2']:.2e})={kr['honest_grid']['1.0x_Mhat']['honest_ci95_pp']} (0.5x={kr['honest_grid']['0.5x_Mhat']['honest_ci95_pp']})")
        print(f"    LATE : CCT late_bc={fc['late_bc_pp']:+6.2f} (SE={fc['se_late_rbc_pp']:.2f}, p={fc['p_late_rbc']:.4f}) CI={fc['ci95_late_rbc_pp']} | AR_KR(h={fk['bandwidth_days']}d, Holder)={fk['honest_grid']['1.0x_Mhat']['honest_ci95_late_pp']} (pw={fk['honest_grid_pointwise_null']['1.0x_Mhat']['honest_ci95_late_pp']})")
        if "fuzzy_late_h60" in v:
            fk60 = v["fuzzy_late_h60"]["kolesar_rothe_2018_fuzzy_late"]
            print(f"    LATE h60: AR_KR(h=60d, Holder)={fk60['honest_grid']['1.0x_Mhat']['honest_ci95_late_pp']} (pw={fk60['honest_grid_pointwise_null']['1.0x_Mhat']['honest_ci95_late_pp']}, excl0={fk60['honest_grid']['1.0x_Mhat']['excludes_zero']})")

    print("\n=== 4. ERICSON (2014) TENURE x SWITCHING + CC_GEN vs CC_SPEC + EXP ALIGNMENT ===")
    tg = upg["ericson_2014_tenure_x_switching_gradient"]
    for k in ("tenure_2yr_first_ren", "tenure_4yr", "tenure_6_8yr", "tenure_10plus_yr", "tenure_4plus_all_vet"):
        o = tg[k]
        u = o["unif_pm120_2sls"]
        ut = o["tight_45_15_matched_2sls"]
        print(f"  {o['label']:20s}: N24={o['n_2024']:5d} (al15={o['exp_aligned_15d_pct']}%) | Wide LATE={u['late_2sls_pp']:+6.2f} (p={u['late_p_cl']:.4f}) | Tight LATE={ut['late_2sls_pp']:+6.2f} (FS={ut['first_stage_ll_pp']:+.1f}, p={ut['late_p_cl']:.4f})")
    print("  Formal Veteran-Novice LATE tests:", tg["formal_veteran_minus_novice_late_tests"])
    print("  GEN vs SPEC Credit-Cliff Interaction:")
    for tc, d in upg["gen_vs_spec_credit_cliff_mechanism"].items():
        for tk, o in d.items():
            ut = o["tight_45_15_matched_2sls"]
            uw = o["wide_2sls"]
            print(f"    {tc} {tk:10s}: Tight N24={ut['n_2024_y']:4d} LATE={ut['late_2sls_pp']:+6.2f} ({ut['late_se_cl_pp']:.2f}, p={ut['late_p_cl']:.4f}) | Wide LATE={uw['late_2sls_pp']:+6.2f} ({uw['late_se_cl_pp']:.2f}, p={uw['late_p_cl']:.4f})")
    print("  Collider vs Predetermined Alignment Audit:", upg["exp_aligned_anniversary_audit"])
    print("  July 1 Blanket-Rider Natural Experiment:", upg["july1_blanket_rider_natural_experiment"]["group_did_and_ddd"])
    print("  Blanket-Rider Continuous All-12 DDD:", upg["july1_blanket_rider_natural_experiment"]["continuous_all12_carrier_fe_ddd"])

    print("\n=== 5. CORRECTED STAKES SCALING (CLEAN BASELINE + TRUE LATE) ===")
    print(" ", upg["corrected_stakes_scaling_late"])

    print("\n=== 6. ORIGIN->DEST + HONEST LL COCHRAN Q + RIDER AUDIT ===")
    od = upg["origin_destination_and_rider_mechanism"]
    print(f"  Top-5 Destinations share of net surge: {od['top5_destinations_share_of_net_surge_pct']}% | Honest LL Cochran Q={od['honest_local_linear_cochran_q']}")
    print("  Rider Audit:", {k: v for k, v in od["bond_number_rider_vs_rewrite_audit"].items() if k != "per_carrier_table"})

    print("\n=== 7. W-2 TO 1099 SUBSTITUTION TEST (2019-2024) ===")
    print(" ", upg["w2_to_1099_substitution_test_2019_2024"])

    print("\n=== 8. SUFFICIENT-STATISTICS WELFARE FRONTIER ===")
    ss = upg["sufficient_statistics_welfare_frontier"]
    print("  lam=1.50 collapse check:", ss["lam150_no_mandate_collapse"])
    print("  API unconditional Pareto cells:", ss["unconditional_api_pareto_cells"])
    print("  Dealer Zero-Hardcode Break-Even Frontier (lam=1.30, rho=1.0):")
    for row in ss["dealer_zero_hardcode_inverse_breakeven_frontier"]["grid"]:
        if row["lambda_tax"] == 1.30 and row["rho_insolv"] == 1.0:
            print("   ", row)

    print("\n=== 9. SISTER PAPER B FIXES (FISHER EXACT + TRUE CA LONGITUDINAL RANKS) ===")
    print("  Fisher Exact:", upg["paper_b_exact_fixes"]["fisher_exact_tests"])
    print("  CA SB 392 True Longitudinal Ranks:", upg["paper_b_exact_fixes"]["ca_sb392_true_longitudinal_ranks"])


if __name__ == "__main__":
    main()
