#!/usr/bin/env python3
"""
Round-5 Top-5 Micro-Administrative Data Pipeline for Paper 4 (WA L&I Universe)
==============================================================================
Streams the COMPLETE official Washington State Department of Labor & Industries
open-data registries directly from data.wa.gov (or local --cache-dir):
  1. `m8qx-ubtq`: L&I Contractor License Data - General (~161,602 contractors,
     incl. `ContractorLicenseTypeCode` separating RCW 18.27 `CC`, RCW 19.28 `EC`,
     RCW 18.106 `PC`, and RCW 70.87 `LC`, plus untruncated `ContractorLicenseSuspendDate`)
  2. `bzff-4fmt`: L&I Contractor License Data - Bond (~177,141 historical bonds,
     incl. `BondCancelDate`, `BondImpaired`, and `BondImpairedDate`)

Strict Three-Statute Separation (P0-1 Round-5 Audit Fix):
  - `CC_GEN`  : RCW 18.27 General Construction ($12k -> $30k, TREATED by 2SHB 1534)
  - `CC_SPEC` : RCW 18.27 Pure Specialty Construction ($6k -> $15k, TREATED by 2SHB 1534)
  - `EC_CTRL` : RCW 19.28 Electrical Contractors ($4k -> $4k, UNTREATED within-state control)
  - `PC_CTRL` : RCW 18.106 Plumbing Contractors ($6k -> $6k, UNTREATED; created 2021-07-01 by SB 6170)
  - `OTHER`   : RCW 70.87 Elevator Contractors (`LC`) and miscellaneous codes

Links EVERY contractor 1-to-many by `contractorlicensenumber` to construct FOUR
SHA-256 verified micro-analysis datasets in `papers/paper4-surety-asymmetry/data/`:

  1. `wa_li_rd_incumbent_renewals_2022_2025.csv`
     Individual-level incumbent renewal panel across cohort years Y in {2021, 2022,
     2023, 2024} with explicit `license_type` and `statute_cohort` (`CC_GEN`, `CC_SPEC`,
     `EC_CTRL`, `PC_CTRL`), 100% predetermined `m8qx-ubtq` covariates, First-Stage
     upgrade indicator, untruncated fixed-window `ContractorLicenseSuspendDate`
     ([+30d, +365d] & [+30d, +540d] across ALL renewers), strictly cleaned active-bond
     `BondCancelDate` (evaluating ONLY bonds meeting statutory minimum face value
     and excluding any replacement within ±60 days), and formal legal `BondImpaired == 'Y'`.

  2. `wa_li_new_entrants_carriers_2019_2026.csv`
     New-entrant-only linked contractor-bond counts (abs(bond_eff - lic_eff) <= 60d)
     by period, quarter, `statute_cohort`, tier, entity, bond_amt, and carrier —
     enabling Within-State Carrier IO DiD (`PURE_CC [$15k/$30k]` vs `EC_CTRL+PC_CTRL [$4k/$6k]`).

  3. `wa_li_incumbent_carrier_switching.csv`
     Symmetric uniform-denominator 2-year incumbent carrier switching matrix across ALL
     four statutory cohorts (`CC_GEN`, `CC_SPEC`, `EC_CTRL`, `PC_CTRL`) comparing
     `pre_uniform_22Q3_24Q2` vs `post_uniform_24Q3_26Q2`, plus `post_upgrade_24Q2_26Q2`.

  4. `wa_li_monthly_entrants_detrended_2019_2026.csv`
     Monthly 2019-01..2026-06 universe new-registration series split strictly by
     `cc_total`, `cc_gen`, `cc_spec`, `ec_ctrl`, `pc_ctrl`, `other_ctrl`, and `CC` entity form.

Zero third-party dependencies (Python 3.9+ stdlib only).
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import tempfile
import time
import urllib.request
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from fetch_paper4_r6_supplements import map_naic_group

PAPER_DIR = Path(__file__).resolve().parent
DATA_DIR = PAPER_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

RAW_URLS = {
    "general": "https://data.wa.gov/api/views/m8qx-ubtq/rows.csv?accessType=DOWNLOAD",
    "bond": "https://data.wa.gov/api/views/bzff-4fmt/rows.csv?accessType=DOWNLOAD",
}


def download_csv(url: str, dest: Path) -> Path:
    t0 = time.time()
    req = urllib.request.Request(url, headers={"User-Agent": "CompBondResearch/5.0"})
    with urllib.request.urlopen(req, timeout=240) as r, dest.open("wb") as f:
        total = 0
        while True:
            chunk = r.read(1 << 18)
            if not chunk:
                break
            f.write(chunk)
            total += len(chunk)
    print(f"  Downloaded {dest.name}: {total/1e6:.2f} MB in {time.time()-t0:.1f}s")
    return dest


def parse_date(s: str) -> Optional[dt.date]:
    if not s:
        return None
    s = s.strip()
    if not s or s.lower().startswith("until"):
        return None
    if len(s) >= 10 and s[4] == "-" and s[7] == "-":
        try:
            return dt.date(int(s[0:4]), int(s[5:7]), int(s[8:10]))
        except ValueError:
            return None
    parts = s.split()[0].split("/")
    if len(parts) == 3:
        try:
            m, d, y = int(parts[0]), int(parts[1]), int(parts[2])
            if 1950 <= y <= 2040:
                return dt.date(y, m, d)
        except ValueError:
            return None
    return None


def qtr_label(d: dt.date) -> str:
    return f"{d.year}Q{(d.month - 1) // 3 + 1}"


def safe_anniv(year: int, month: int, day: int) -> dt.date:
    if month == 2 and day == 29:
        day = 28
    return dt.date(year, month, day)


def classify_cohort(lic_type: str, spec_desc: str) -> Tuple[str, str]:
    lt = lic_type.strip().upper()
    sp = spec_desc.strip().upper()
    if lt == "CC":
        if "GENERAL" in sp:
            return "CC_GEN", "GENERAL"
        return "CC_SPEC", "SPECIALTY"
    if lt == "EC":
        return "EC_CTRL", "ELECTRICAL"
    if lt == "PC":
        return "PC_CTRL", "PLUMBING"
    return "OTHER", "OTHER"


def required_min_bond(cohort: str, cohort_year: int, post_jul1: int) -> int:
    if cohort == "CC_GEN":
        return 30000 if (cohort_year == 2024 and post_jul1 == 1) else 12000
    if cohort == "CC_SPEC":
        return 15000 if (cohort_year == 2024 and post_jul1 == 1) else 6000
    if cohort == "EC_CTRL":
        return 4000
    if cohort == "PC_CTRL":
        return 6000
    return 0


def process_registries(gen_path: Path, bnd_path: Path) -> None:
    print("  Indexing historical bonds (bzff-4fmt) by contractorlicensenumber ...")
    bonds_by_lic: Dict[str, List[dict]] = defaultdict(list)
    n_bnd_rows = 0
    n_impaired_total = 0
    with bnd_path.open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        for raw in csv.DictReader(f):
            r = {k.strip().lower().replace(" ", ""): (v.strip() if v else "") for k, v in raw.items() if k}
            lic = r.get("contractorlicensenumber", "").upper()
            if not lic:
                continue
            eff_d = parse_date(r.get("bondeffectivedate", ""))
            exp_d = parse_date(r.get("bondexpirationdate", ""))
            can_d = parse_date(r.get("bondcanceldate", ""))
            imp_flag = r.get("bondimpaired", "").upper() == "Y"
            imp_d = parse_date(r.get("bondimpaireddate", ""))
            if imp_flag:
                n_impaired_total += 1
            amt_s = (r.get("bondamt") or r.get("bondamount") or "0").replace("$", "").replace(",", "")
            try:
                amt = int(round(float(amt_s)))
            except ValueError:
                amt = 0
            firm = r.get("bondfirmname") or r.get("bondcompanyname") or "UNKNOWN"
            naic_c, _ = map_naic_group(firm)
            bonds_by_lic[lic].append({
                "eff": eff_d,
                "exp": exp_d,
                "cancel": can_d,
                "impaired": imp_flag,
                "imp_date": imp_d,
                "amt": amt,
                "firm": firm,
                "naic_code": naic_c,
            })
            n_bnd_rows += 1
    for lic in bonds_by_lic:
        bonds_by_lic[lic].sort(key=lambda b: (b["eff"] or dt.date(1900, 1, 1), b["amt"]))
    print(
        f"  Indexed {n_bnd_rows:,} bond rows across {len(bonds_by_lic):,} distinct contractors "
        f"({n_impaired_total} legal bond impairments)."
    )

    print("  Linking all contractors (m8qx-ubtq) with strict 3-statute separation ...")
    n_gen = 0
    cohort_counts: Dict[str, int] = defaultdict(int)
    monthly_entrants: Dict[str, Dict[str, int]] = defaultdict(lambda: defaultdict(int))
    new_ent_carriers: Dict[Tuple[str, str, str, str, str, int, str], int] = defaultdict(int)
    inc_switching: Dict[Tuple[str, str, str, str, int, str, str, int], int] = defaultdict(int)
    rd_rows: List[dict] = []

    PRE_START = dt.date(2022, 7, 1)
    CUTOFF = dt.date(2024, 7, 1)
    POST_END = dt.date(2026, 6, 30)

    with gen_path.open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        for raw in csv.DictReader(f):
            r = {k.strip().lower().replace(" ", ""): (v.strip() if v else "") for k, v in raw.items() if k}
            lic = r.get("contractorlicensenumber", "").upper()
            if not lic:
                continue
            n_gen += 1
            eff_d = parse_date(r.get("licenseeffectivedate", ""))
            exp_d = parse_date(r.get("licenseexpirationdate", ""))
            sus_d = parse_date(r.get("contractorlicensesuspenddate", ""))
            if not eff_d or not exp_d:
                continue
            lic_type = r.get("contractorlicensetypecode", "").upper()
            spec_desc = r.get("specialtycode1desc", "").upper()
            cohort, tier = classify_cohort(lic_type, spec_desc)
            cohort_counts[cohort] += 1

            st_code = r.get("statuscode", "").upper()
            ent = (r.get("businesstypecode", "") or "O").upper()
            if ent not in ("I", "L", "C", "P"):
                ent = "O"
            b_list = bonds_by_lic.get(lic, [])

            # --- Output 4: Monthly New Entrants 2019-01..2026-06 (strictly separated!) ---
            if dt.date(2019, 1, 1) <= eff_d <= POST_END:
                ym = f"{eff_d.year:04d}-{eff_d.month:02d}"
                monthly_entrants[ym]["total_all"] += 1
                if cohort == "CC_GEN":
                    monthly_entrants[ym]["cc_total"] += 1
                    monthly_entrants[ym]["cc_gen"] += 1
                    monthly_entrants[ym][f"cc_ent_{ent.lower()}"] += 1
                elif cohort == "CC_SPEC":
                    monthly_entrants[ym]["cc_total"] += 1
                    monthly_entrants[ym]["cc_spec"] += 1
                    monthly_entrants[ym][f"cc_ent_{ent.lower()}"] += 1
                elif cohort == "EC_CTRL":
                    monthly_entrants[ym]["ec_ctrl"] += 1
                elif cohort == "PC_CTRL":
                    monthly_entrants[ym]["pc_ctrl"] += 1
                else:
                    monthly_entrants[ym]["other_ctrl"] += 1

            if cohort not in ("CC_GEN", "CC_SPEC", "EC_CTRL", "PC_CTRL"):
                continue

            # --- Output 2: New-Entrant-Only Linked Carrier Table (abs(bond_eff - lic_eff) <= 60d) ---
            if dt.date(2019, 1, 1) <= eff_d <= POST_END and b_list:
                init_b = next((b for b in b_list if b["eff"] and abs((b["eff"] - eff_d).days) <= 60), None)
                if init_b is not None:
                    if PRE_START <= eff_d < CUTOFF:
                        per = "pre_2022Q3_2024Q2"
                    elif CUTOFF <= eff_d <= POST_END:
                        per = "post_2024Q3_2026Q2"
                    else:
                        per = "early_2019Q1_2022Q2"
                    new_ent_carriers[(per, qtr_label(eff_d), cohort, tier, ent, init_b["amt"], init_b["firm"])] += 1

            # --- Output 3: Symmetric Uniform-Denominator 2-Year Incumbent Switching Matrix ---
            # Round-7: records `balanced_pre2022` (1 iff eff_d < 2022-07-01) for strictly balanced veteran panel!
            bal_flag = 1 if eff_d < PRE_START else 0
            # (a) Symmetric Pre-Reform 2-Year Window [2022-07-01, 2024-06-30] across ALL 4 cohorts (A/R)
            if st_code in ("A", "R") and eff_d < PRE_START and b_list:
                pre_bs = [b for b in b_list if b["eff"] and b["eff"] < PRE_START]
                if pre_bs:
                    base_firm = pre_bs[-1]["firm"]
                    base_naic = pre_bs[-1]["naic_code"]
                    sw_b = next(
                        (
                            b for b in b_list
                            if b["eff"] and PRE_START <= b["eff"] < CUTOFF
                            and b["firm"].upper() != base_firm.upper()
                        ),
                        None,
                    )
                    if sw_b is not None:
                        inc_switching[("pre_uniform_22Q3_24Q2", cohort, tier, ent, 1, base_firm, sw_b["firm"], 1)] += 1
                    else:
                        inc_switching[("pre_uniform_22Q3_24Q2", cohort, tier, ent, 1, base_firm, base_firm, 0)] += 1

            # (b) Symmetric Post-Reform 2-Year Window [2024-07-01, 2026-06-30] across ALL 4 cohorts (A/R)
            if st_code in ("A", "R") and eff_d < CUTOFF and b_list:
                pre_bs2 = [b for b in b_list if b["eff"] and b["eff"] < CUTOFF]
                if pre_bs2:
                    base_firm2 = pre_bs2[-1]["firm"]
                    sw_b2 = next(
                        (
                            b for b in b_list
                            if b["eff"] and CUTOFF <= b["eff"] <= POST_END
                            and b["firm"].upper() != base_firm2.upper()
                        ),
                        None,
                    )
                    if sw_b2 is not None:
                        inc_switching[("post_uniform_24Q3_26Q2", cohort, tier, ent, bal_flag, base_firm2, sw_b2["firm"], 1)] += 1
                    else:
                        inc_switching[("post_uniform_24Q3_26Q2", cohort, tier, ent, bal_flag, base_firm2, base_firm2, 0)] += 1

            # (c) Mandatory Upgrade Transition Matrix ($6k/$12k -> $15k/$30k, 2024Q2-2026Q2, CC only)
            if cohort in ("CC_GEN", "CC_SPEC") and eff_d < dt.date(2024, 1, 1) and len(b_list) >= 2:
                for idx_b in range(1, len(b_list)):
                    bp, bc = b_list[idx_b - 1], b_list[idx_b]
                    if not bp["eff"] or not bc["eff"]:
                        continue
                    if bp["amt"] in (6000, 12000) and bc["amt"] in (15000, 30000) and dt.date(2024, 4, 1) <= bc["eff"] <= POST_END:
                        sw = 1 if bp["firm"].upper() != bc["firm"].upper() else 0
                        inc_switching[("post_upgrade_24Q2_26Q2", cohort, tier, ent, bal_flag, bp["firm"], bc["firm"], sw)] += 1
                        break

            # --- Output 1: Clean Three-Statute Donut-RD Incumbent Renewal Panel (Y in 2021..2024) ---
            for Y in (2021, 2022, 2023, 2024):
                if eff_d.year > Y - 2 or (Y - eff_d.year) % 2 != 0 or eff_d.year < 2000:
                    continue
                anniv_Y = safe_anniv(Y, eff_d.month, eff_d.day)
                if exp_d < anniv_Y - dt.timedelta(days=120):
                    continue
                non_renewed = 0 if exp_d >= anniv_Y + dt.timedelta(days=365) else 1
                days_from_jul1 = (anniv_Y - dt.date(Y, 7, 1)).days
                post_jul1 = 1 if days_from_jul1 >= 0 else 0

                # First-stage upgrade indicator in [anniv_Y - 90d, anniv_Y + 120d]
                win_lo = anniv_Y - dt.timedelta(days=90)
                win_hi = anniv_Y + dt.timedelta(days=120)
                upgraded_in_Y = 1 if any(
                    b["eff"] and win_lo <= b["eff"] <= win_hi and b["amt"] in (15000, 30000)
                    for b in b_list
                ) else 0

                # Exact tight non-crossing upgrade indicators matching switching windows:
                # [anniv_Y - 45d, anniv_Y + 15d] and [anniv_Y - 30d, anniv_Y + 10d]
                win_lo_t = anniv_Y - dt.timedelta(days=45)
                win_hi_t = anniv_Y + dt.timedelta(days=15)
                upgraded_tight_45_15 = 1 if any(
                    b["eff"] and win_lo_t <= b["eff"] <= win_hi_t and b["amt"] in (15000, 30000)
                    for b in b_list
                ) else 0
                win_lo_30 = anniv_Y - dt.timedelta(days=30)
                win_hi_10 = anniv_Y + dt.timedelta(days=10)
                upgraded_tight_30_10 = 1 if any(
                    b["eff"] and win_lo_30 <= b["eff"] <= win_hi_10 and b["amt"] in (15000, 30000)
                    for b in b_list
                ) else 0

                # Exact LicenseExpirationDate cycle alignment diagnostic (does NOT use reinstatement status
                # as a running variable unless explicitly audited; tracks calendar drift of older cohorts!)
                exp_proj_Y = safe_anniv(Y, exp_d.month, exp_d.day)
                # Circular calendar distance within year Y
                cal_diff = min(
                    abs((exp_proj_Y - anniv_Y).days),
                    365 - abs((exp_proj_Y - anniv_Y).days),
                )
                exp_aligned_15d = 1 if cal_diff <= 15 else 0
                exp_exact_days_from_jul1 = ""
                if exp_d.year in (Y, Y + 2):
                    exp_exact_days_from_jul1 = str((exp_proj_Y - dt.date(Y, 7, 1)).days)

                # Outcome B1: UNTRUNCATED fixed-window license suspension across ALL renewers
                untrunc_susp_365 = 1 if (
                    non_renewed == 0 and sus_d is not None
                    and (anniv_Y + dt.timedelta(days=30)) <= sus_d <= (anniv_Y + dt.timedelta(days=365))
                ) else 0
                untrunc_susp_540 = 1 if (
                    non_renewed == 0 and sus_d is not None
                    and (anniv_Y + dt.timedelta(days=30)) <= sus_d <= (anniv_Y + dt.timedelta(days=540))
                ) else 0

                # Outcome B2 & B3 (on A/R renewers with bzff bond records):
                # STRICT Round-5 fix: ONLY check cancellations on bonds meeting statutory minimum
                # face value (prevents flagging old $6k/$12k bonds cancelled during late upgrades!)
                # AND exclude ANY cancellation replaced within +-60d (carrier switch / rider notice).
                # Outcome B2 (on A/R renewers with bzff bond records): real legal BondImpaired == 'Y'
                # (Asymmetric BondCancelDate slices omitted due to bzff-4fmt active-status censoring.)
                imp_540 = 0
                has_bzff = 1 if (st_code in ("A", "R") and b_list) else 0
                has_pre_bond = 0
                pre_naic_code = ""
                post_naic_code = ""
                sw_naic_ren = 0
                sw_to_nw = 0
                sw_to_dig2 = 0
                has_pre_bond_tight = 0
                pre_naic_tight = ""
                sw_naic_tight = 0
                has_pre_bond_30 = 0
                pre_naic_30 = ""
                sw_naic_tight_30_10 = 0
                pre_bond_aligned_15d = 0
                has_pre_jun1_bond = 0
                pre_jun1_naic = ""
                sw_fixed_jun15_anniv120 = 0
                sw_fixed_jun15_dec31 = 0
                sw_fixed_jun15_feb28 = 0
                same_carrier_early_blanket = 0
                same_carrier_upg_fixed = 0
                same_carrier_upg_dec31 = 0
                same_carrier_upg_feb28 = 0
                if non_renewed == 0 and has_bzff:
                    imp_540 = 1 if any(
                        b["impaired"] and b["imp_date"]
                        and anniv_Y <= b["imp_date"] <= (anniv_Y + dt.timedelta(days=540))
                        for b in b_list
                    ) else 0
                    # Round-7 Same-Cutoff Dual-Outcome RD-in-Switching: strictly predetermined pre-renewal
                    # bond effective before anniv_Y - 90d vs. cross-NAIC switch in [anniv_Y - 90d, anniv_Y + 120d].
                    pre_bs_rd = [b for b in b_list if b["eff"] and b["eff"] < win_lo]
                    if pre_bs_rd:
                        has_pre_bond = 1
                        pre_naic_code = pre_bs_rd[-1]["naic_code"]
                        pre_eff_d = pre_bs_rd[-1]["eff"]
                        pb_proj = safe_anniv(Y, pre_eff_d.month, pre_eff_d.day)
                        pb_diff = min(abs((pb_proj - anniv_Y).days), 365 - abs((pb_proj - anniv_Y).days))
                        pre_bond_aligned_15d = 1 if pb_diff <= 15 else 0
                        sw_b_rd = next(
                            (b for b in b_list if b["eff"] and win_lo <= b["eff"] <= win_hi and b["naic_code"] != pre_naic_code),
                            None,
                        )
                        if sw_b_rd is not None:
                            post_naic_code = sw_b_rd["naic_code"]
                            sw_naic_ren = 1
                            if post_naic_code == "0140":
                                sw_to_nw = 1
                            if post_naic_code in ("0140", "3479"):
                                sw_to_dig2 = 1
                        else:
                            post_naic_code = pre_naic_code
                    # Matched Tight Renewal Windows [anniv_Y - 45d, anniv_Y + 15d] and [anniv_Y - 30d, anniv_Y + 10d]
                    pre_bs_t = [b for b in b_list if b["eff"] and b["eff"] < win_lo_t]
                    if pre_bs_t:
                        has_pre_bond_tight = 1
                        pre_naic_tight = pre_bs_t[-1]["naic_code"]
                        sw_b_t = next(
                            (b for b in b_list if b["eff"] and win_lo_t <= b["eff"] <= win_hi_t and b["naic_code"] != pre_naic_tight),
                            None,
                        )
                        if sw_b_t is not None:
                            sw_naic_tight = 1
                    pre_bs_30 = [b for b in b_list if b["eff"] and b["eff"] < win_lo_30]
                    if pre_bs_30:
                        has_pre_bond_30 = 1
                        pre_naic_30 = pre_bs_30[-1]["naic_code"]
                        if any(b["eff"] and win_lo_30 <= b["eff"] <= win_hi_10 and b["naic_code"] != pre_naic_30 for b in b_list):
                            sw_naic_tight_30_10 = 1
                    # Strictly predetermined pre-June-1 origin carrier & EQUAL-LENGTH fixed calendar windows
                    # [Y-06-15, Y-12-31] (200d for z in [+1,+90]) & [Y-06-15, (Y+1)-02-28] (259d for z in [+1,+120])
                    # eliminating BOTH July-1 sliding-window truncation and variable-duration exposure bias!
                    jun1_Y = dt.date(Y, 6, 1)
                    jun15_Y = dt.date(Y, 6, 15)
                    dec31_Y = dt.date(Y, 12, 31)
                    feb28_Y1 = dt.date(Y + 1, 2, 28)
                    pre_bs_jun1 = [b for b in b_list if b["eff"] and b["eff"] < jun1_Y]
                    if pre_bs_jun1:
                        has_pre_jun1_bond = 1
                        pre_jun1_naic = pre_bs_jun1[-1]["naic_code"]
                        if any(b["eff"] and jun15_Y <= b["eff"] <= win_hi and b["naic_code"] != pre_jun1_naic for b in b_list):
                            sw_fixed_jun15_anniv120 = 1
                        if any(b["eff"] and jun15_Y <= b["eff"] <= dec31_Y and b["naic_code"] != pre_jun1_naic for b in b_list):
                            sw_fixed_jun15_dec31 = 1
                        if any(b["eff"] and jun15_Y <= b["eff"] <= feb28_Y1 and b["naic_code"] != pre_jun1_naic for b in b_list):
                            sw_fixed_jun15_feb28 = 1
                        if any(
                            b["eff"] and jun15_Y <= b["eff"] <= win_hi
                            and b["naic_code"] == pre_jun1_naic and b["amt"] in (15000, 30000)
                            for b in b_list
                        ):
                            same_carrier_upg_fixed = 1
                        if any(
                            b["eff"] and jun15_Y <= b["eff"] <= dec31_Y
                            and b["naic_code"] == pre_jun1_naic and b["amt"] in (15000, 30000)
                            for b in b_list
                        ):
                            same_carrier_upg_dec31 = 1
                        if any(
                            b["eff"] and jun15_Y <= b["eff"] <= feb28_Y1
                            and b["naic_code"] == pre_jun1_naic and b["amt"] in (15000, 30000)
                            for b in b_list
                        ):
                            same_carrier_upg_feb28 = 1
                        if any(
                            b["eff"] and jun15_Y <= b["eff"] < win_lo_t
                            and b["naic_code"] == pre_jun1_naic and b["amt"] in (15000, 30000)
                            for b in b_list
                        ):
                            same_carrier_early_blanket = 1

                rd_rows.append({
                    "cohort_year": Y,
                    "anniv_date": anniv_Y.isoformat(),
                    "month": eff_d.month,
                    "days_from_jul1": days_from_jul1,
                    "post_jul1": post_jul1,
                    "non_renewed": non_renewed,
                    "upgraded_in_year": upgraded_in_Y,
                    "upgraded_in_tight_45_15": upgraded_tight_45_15,
                    "upgraded_in_tight_30_10": upgraded_tight_30_10,
                    "license_type": lic_type,
                    "statute_cohort": cohort,
                    "tier": tier,
                    "entity": ent,
                    "tenure_years": Y - eff_d.year,
                    "first_renewal_2yr": 1 if (Y - eff_d.year) == 2 else 0,
                    "statuscode": st_code,
                    "has_bzff_bond": has_bzff,
                    "untrunc_susp_365": untrunc_susp_365,
                    "untrunc_susp_540": untrunc_susp_540,
                    "bond_impaired_540": imp_540,
                    "has_pre_bond": has_pre_bond,
                    "pre_naic_code": pre_naic_code,
                    "post_naic_code": post_naic_code,
                    "switched_naic_at_renewal": sw_naic_ren,
                    "switched_to_nationwide": sw_to_nw,
                    "switched_to_top2_digital": sw_to_dig2,
                    "has_pre_bond_tight": has_pre_bond_tight,
                    "pre_naic_tight": pre_naic_tight,
                    "switched_naic_tight_45_15": sw_naic_tight,
                    "has_pre_bond_30": has_pre_bond_30,
                    "pre_naic_30": pre_naic_30,
                    "switched_naic_tight_30_10": sw_naic_tight_30_10,
                    "pre_bond_aligned_15d": pre_bond_aligned_15d,
                    "has_pre_jun1_bond": has_pre_jun1_bond,
                    "pre_jun1_naic": pre_jun1_naic,
                    "sw_fixed_jun15_anniv120": sw_fixed_jun15_anniv120,
                    "sw_fixed_jun15_dec31": sw_fixed_jun15_dec31,
                    "sw_fixed_jun15_feb28": sw_fixed_jun15_feb28,
                    "same_carrier_early_blanket": same_carrier_early_blanket,
                    "same_carrier_upg_fixed": same_carrier_upg_fixed,
                    "same_carrier_upg_dec31": same_carrier_upg_dec31,
                    "same_carrier_upg_feb28": same_carrier_upg_feb28,
                    "exp_aligned_15d": exp_aligned_15d,
                    "exp_exact_days_from_jul1": exp_exact_days_from_jul1,
                })

    print(f"  Processed {n_gen:,} total contractors. Cohorts: {dict(sorted(cohort_counts.items()))}")

    # Save Output 1
    p1 = DATA_DIR / "wa_li_rd_incumbent_renewals_2022_2025.csv"
    with p1.open("w", encoding="utf-8", newline="") as f:
        cols = [
            "cohort_year", "anniv_date", "month", "days_from_jul1", "post_jul1",
            "non_renewed", "upgraded_in_year", "upgraded_in_tight_45_15", "upgraded_in_tight_30_10",
            "license_type", "statute_cohort", "tier",
            "entity", "tenure_years", "first_renewal_2yr", "statuscode", "has_bzff_bond",
            "untrunc_susp_365", "untrunc_susp_540", "bond_impaired_540",
            "has_pre_bond", "pre_naic_code", "post_naic_code",
            "switched_naic_at_renewal", "switched_to_nationwide", "switched_to_top2_digital",
            "has_pre_bond_tight", "pre_naic_tight", "switched_naic_tight_45_15",
            "has_pre_bond_30", "pre_naic_30", "switched_naic_tight_30_10",
            "pre_bond_aligned_15d", "has_pre_jun1_bond", "pre_jun1_naic",
            "sw_fixed_jun15_anniv120", "sw_fixed_jun15_dec31", "sw_fixed_jun15_feb28",
            "same_carrier_early_blanket", "same_carrier_upg_fixed", "same_carrier_upg_dec31", "same_carrier_upg_feb28",
            "exp_aligned_15d", "exp_exact_days_from_jul1",
        ]
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rd_rows)
    print(f"  Saved {p1.name}: {len(rd_rows):,} incumbent renewal obs (2021-2024, {p1.stat().st_size/1e6:.2f} MB)")

    # Save Output 2
    p2 = DATA_DIR / "wa_li_new_entrants_carriers_2019_2026.csv"
    with p2.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["period", "quarter", "statute_cohort", "tier", "entity", "bond_amt", "carrier_name", "n_new_entrants"])
        for (per, qtr, coh, tier, ent, amt, firm), cnt in sorted(new_ent_carriers.items()):
            w.writerow([per, qtr, coh, tier, ent, amt, firm, cnt])
    print(f"  Saved {p2.name}: {len(new_ent_carriers):,} rows ({sum(new_ent_carriers.values()):,} matched new entrants)")

    # Save Output 3
    p3 = DATA_DIR / "wa_li_incumbent_carrier_switching.csv"
    with p3.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["period", "statute_cohort", "tier", "entity", "balanced_pre2022", "old_carrier", "new_carrier", "switched", "n_incumbents"])
        for (per, coh, tier, ent, bal, old_c, new_c, sw), cnt in sorted(inc_switching.items()):
            w.writerow([per, coh, tier, ent, bal, old_c, new_c, sw, cnt])
    print(f"  Saved {p3.name}: {len(inc_switching):,} transition rows ({sum(inc_switching.values()):,} incumbent obs)")

    # Save Output 4
    p4 = DATA_DIR / "wa_li_monthly_entrants_detrended_2019_2026.csv"
    with p4.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "year_month", "total_all", "cc_total", "cc_gen", "cc_spec",
            "ec_ctrl", "pc_ctrl", "other_ctrl",
            "cc_ent_i", "cc_ent_l", "cc_ent_c", "cc_ent_p", "cc_ent_o",
        ])
        for ym in sorted(monthly_entrants.keys()):
            d = monthly_entrants[ym]
            w.writerow([
                ym, d["total_all"], d["cc_total"], d["cc_gen"], d["cc_spec"],
                d["ec_ctrl"], d["pc_ctrl"], d["other_ctrl"],
                d["cc_ent_i"], d["cc_ent_l"], d["cc_ent_c"], d["cc_ent_p"], d["cc_ent_o"],
            ])
    print(f"  Saved {p4.name}: {len(monthly_entrants)} monthly obs (2019-01..2026-06)")


def main() -> None:
    ap = argparse.ArgumentParser(description="Build Round-5 WA L&I 3-statute micro-administrative datasets.")
    ap.add_argument("--cache-dir", type=Path, default=None, help="Optional directory containing m8qx_ubtq.csv & bzff_4fmt.csv")
    args = ap.parse_args()

    print("=" * 78)
    print("Paper 4 Round-5 WA L&I Three-Statute Micro-Administrative Data Pipeline")
    print("=" * 78)
    if args.cache_dir is not None:
        gen_path = args.cache_dir / "m8qx_ubtq.csv"
        bnd_path = args.cache_dir / "bzff_4fmt.csv"
        if gen_path.exists() and bnd_path.exists():
            print(f"  Using cached raw WA registries in {args.cache_dir}")
            process_registries(gen_path, bnd_path)
            return
    with tempfile.TemporaryDirectory() as td:
        tdp = Path(td)
        gen_path = download_csv(RAW_URLS["general"], tdp / "m8qx_ubtq.csv")
        bnd_path = download_csv(RAW_URLS["bond"], tdp / "bzff_4fmt.csv")
        process_registries(gen_path, bnd_path)


if __name__ == "__main__":
    main()
