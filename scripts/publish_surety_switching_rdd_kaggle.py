#!/usr/bin/env python3
"""
CompBond Academic Vertical #4 — Kaggle Publisher & Metadata Synchronizer
========================================================================
Publishes and maintains the standalone causal-inference & insurance-churn Kaggle dataset:
  `compbond/us-surety-insurance-switching-rdd-panel`
  Title: "Insurance Churn & Switching: 149K Natural Exp RDD" (49 chars)

Features:
  1. Executes mandatory 8-point academic QA & empirical auditor
     (`analyze_surety_switching_panel.py --json`) before any upload.
  2. Verifies 100% column-description coverage (158/158 columns across 11 CSVs
     plus CHECKSUMS.sha256 = 12 resources).
  3. Keeps non-tabular files (.py / .md) outside the Kaggle staging payload
     so Kaggle computes 10.0/10.0 tabular Usability cleanly.
  4. Supports --dry-run, --create, --metadata-only, and version updates, pushing
     full schema metadata, provenance, quarterly cadence, and CAVS 2.0 cover PNG.

Usage:
  python3 scripts/publish_surety_switching_rdd_kaggle.py --dry-run
  python3 scripts/publish_surety_switching_rdd_kaggle.py --create
  python3 scripts/publish_surety_switching_rdd_kaggle.py --metadata-only
  python3 scripts/publish_surety_switching_rdd_kaggle.py -m "Q1 2027 refresh"
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PKG_DIR = ROOT / "kaggle-verticals" / "us-surety-insurance-switching-rdd-panel"

OWNER = "compbond"
SLUG = "us-surety-insurance-switching-rdd-panel"
DATASET_ID = f"{OWNER}/{SLUG}"
TITLE = "Insurance Churn & Switching: 149K Natural Exp RDD"
SUBTITLE = "149K contractor bond renewals, 411-carrier switching flows & WA 2024 RDD"

DATA_FILES = [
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
    "CHECKSUMS.sha256",
]

COVER_IMAGE = "dataset-cover.png"

# Complete 158/158 column-level metadata across all 11 clean CSV tables
COLUMN_SCHEMAS: dict[str, tuple[str, list[tuple[str, str, str]]]] = {
    "wa_li_rd_incumbent_renewals_2022_2025.csv": (
        "De-identified 148,967-row micro-panel of biennial Washington State contractor license renewals (2021-2024 cohorts) constructed from WA Dept. of Labor & Industries administrative registries (m8qx-ubtq and bzff-4fmt). Centers on Washington 2SHB 1534 (effective July 1, 2024), which increased mandatory contractor surety bonds 2.5x ($12k->$30k General, $6k->$15k Specialty) along predetermined renewal anniversaries. Supports both Fuzzy Regression Discontinuity / RD-DiD causal inference and binary ML churn & insurer-switching modeling.",
        [
            ("cohort_year", "integer", "Renewal cohort calendar year (2021-2024; 2024 is the 2SHB 1534 reform year, 2021-2023 are pre-reform placebo cohorts)."),
            ("anniv_date", "date", "Predetermined biennial contractor license anniversary date (YYYY-MM-DD) derived from initial license registration."),
            ("month", "integer", "Calendar month (1-12) of the predetermined renewal anniversary."),
            ("days_from_jul1", "integer", "Daily RDD running variable: signed calendar days from July 1 of cohort_year (-182 to +183; >=0 faces higher statutory bond in 2024)."),
            ("post_jul1", "integer", "Binary treatment-assignment indicator: 1 if days_from_jul1 >= 0 (July 1 or later), 0 otherwise."),
            ("non_renewed", "integer", "Primary binary churn/exit outcome: 1 if the contractor failed to renew its license in that biennial cycle (24.30% overall), 0 if renewed."),
            ("upgraded_in_year", "integer", "First-stage statutory compliance indicator: 1 if the firm filed an upgraded post-reform bond amount ($30k GC / $15k Specialty) during the renewal cycle."),
            ("upgraded_in_tight_45_15", "integer", "Tight-window compliance indicator: 1 if bond upgrade effective date falls within [-45, +15] days of anniv_date."),
            ("upgraded_in_tight_30_10", "integer", "Narrow-window compliance indicator: 1 if bond upgrade effective date falls within [-30, +10] days of anniv_date."),
            ("license_type", "string", "WA L&I statutory license prefix: 'CC' (Construction Contractor, treated in 2024), 'EC' (Electrical Contractor placebo), 'PC' (Plumbing Contractor placebo)."),
            ("statute_cohort", "string", "Four-group statutory assignment: 'CC_GEN' ($12k->$30k), 'CC_SPEC' ($6k->$15k), 'EC_CTRL' ($4k unshocked), 'PC_CTRL' ($6k unshocked)."),
            ("tier", "string", "Human-readable contractor tier: 'GENERAL', 'SPECIALTY', 'ELECTRICAL', or 'PLUMBING'."),
            ("entity", "string", "Legal entity structure code: 'L' (LLC), 'C' (Corporation), 'I' (Individual/Sole Proprietor), 'P' (Partnership), 'O' (Other/Joint Venture)."),
            ("tenure_years", "integer", "Completed firm tenure in years at the renewal anniversary (even integers from 2 to 24)."),
            ("first_renewal_2yr", "integer", "Binary indicator: 1 for first-time biennial renewals (tenure_years == 2, zero expiration-drift cohort), 0 for veteran firms (4+ yrs)."),
            ("statuscode", "string", "WA L&I registry status code at snapshot (e.g., 'A' Active, 'E' Expired, 'R' Reinstated/Re-licensed, 'S' Suspended, 'O' Out of Business, 'I' Inactive)."),
            ("has_bzff_bond", "integer", "Binary indicator: 1 if the contractor links to an active/recent bond record in the WA L&I bzff-4fmt bond registry."),
            ("untrunc_susp_365", "integer", "Binary conduct outcome: 1 if license experienced an untruncated administrative suspension within 365 days post-anniversary."),
            ("untrunc_susp_540", "integer", "Binary conduct outcome: 1 if license experienced an untruncated administrative suspension within 540 days post-anniversary."),
            ("bond_impaired_540", "integer", "Binary surety impairment/cancellation conduct outcome within 540 days post-anniversary (1 = bond impaired/cancelled, 0 = unimpaired)."),
            ("has_pre_bond", "integer", "Binary indicator: 1 if an observable pre-renewal surety carrier (pre_naic_code) is matched prior to the renewal window (75,603 rows)."),
            ("pre_naic_code", "string", "NAIC carrier group code of the incumbent's pre-renewal surety insurer (152 unique codes; blank/null when has_pre_bond == 0)."),
            ("post_naic_code", "string", "NAIC carrier group code of the incumbent's post-renewal surety insurer (150 unique codes; blank/null when has_pre_bond == 0)."),
            ("switched_naic_at_renewal", "integer", "Primary binary insurer-switching outcome: 1 if post_naic_code != pre_naic_code across the renewal cycle (5.52% overall), 0 otherwise."),
            ("switched_to_nationwide", "integer", "Binary indicator: 1 if the switching contractor moved to Nationwide Mutual / Allied (NAIC 0140)."),
            ("switched_to_top2_digital", "integer", "Binary indicator: 1 if the switching contractor moved to the top-2 digital/high-growth surety carriers (Merchants Bonding 3479 or Old Republic 0150)."),
            ("has_pre_bond_tight", "integer", "Binary indicator: 1 if a pre-renewal bond is observed strictly prior to the [-45, +15]-day tight window."),
            ("pre_naic_tight", "string", "Pre-renewal NAIC carrier code measured under the [-45, +15]-day tight window (blank/null when has_pre_bond_tight == 0)."),
            ("switched_naic_tight_45_15", "integer", "Binary switching indicator evaluated strictly inside the [-45, +15]-day tight renewal window."),
            ("has_pre_bond_30", "integer", "Binary indicator: 1 if a pre-renewal bond is observed strictly prior to the [-30, +10]-day narrow window."),
            ("pre_naic_30", "string", "Pre-renewal NAIC carrier code measured under the [-30, +10]-day narrow window (blank/null when has_pre_bond_30 == 0)."),
            ("switched_naic_tight_30_10", "integer", "Binary switching indicator evaluated strictly inside the [-30, +10]-day narrow renewal window."),
            ("pre_bond_aligned_15d", "integer", "Binary indicator: 1 if the pre-renewal bond effective date aligns within ±15 days of the license anniversary."),
            ("has_pre_jun1_bond", "integer", "Binary indicator: 1 if a pre-reform bond existed strictly prior to June 1 of cohort_year (fixed-horizon specification)."),
            ("pre_jun1_naic", "string", "NAIC carrier code held prior to June 1 of cohort_year (blank/null when has_pre_jun1_bond == 0)."),
            ("sw_fixed_jun15_anniv120", "integer", "Fixed-horizon switching indicator from pre-June-15 baseline through anniversary + 120 days."),
            ("sw_fixed_jun15_dec31", "integer", "Fixed-horizon switching indicator from pre-June-15 baseline through December 31 of cohort_year."),
            ("sw_fixed_jun15_feb28", "integer", "Fixed-horizon switching indicator from pre-June-15 baseline through February 28 of cohort_year + 1."),
            ("same_carrier_early_blanket", "integer", "Binary indicator: 1 if the incumbent carrier filed an early July 1 blanket rider upgrade ahead of the contractor's anniversary."),
            ("same_carrier_upg_fixed", "integer", "Binary indicator: 1 if upgraded with the same incumbent NAIC carrier through anniversary + 120 days."),
            ("same_carrier_upg_dec31", "integer", "Binary indicator: 1 if upgraded with the same incumbent NAIC carrier by December 31 of cohort_year."),
            ("same_carrier_upg_feb28", "integer", "Binary indicator: 1 if upgraded with the same incumbent NAIC carrier by February 28 of cohort_year + 1."),
            ("exp_aligned_15d", "integer", "Binary indicator: 1 if the recorded license expiration date aligns within ±15 days of anniv_date (zero-drift audit flag)."),
            ("exp_exact_days_from_jul1", "integer", "Exact license expiration date distance in days from July 1 (-182 to +183; blank/null when exact expiration falls outside the focal year)."),
        ],
    ),
    "wa_li_incumbent_carrier_switching.csv": (
        "Directed origin-destination carrier transition matrix aggregating 157,563 incumbent Washington contractor renewal transitions across 411 origin surety insurers and 419 destination insurers across pre-reform and post-reform 2-year windows. Ideal for Markov transition analysis, market-share reallocation, and structural PPML gravity modeling.",
        [
            ("period", "string", "Transition window: 'pre_uniform_22Q3_24Q2' (pre-reform), 'post_uniform_24Q3_26Q2' (post-reform), or 'post_upgrade_24Q2_26Q2' (upgrade cohort)."),
            ("statute_cohort", "string", "Statutory cohort ('CC_GEN', 'CC_SPEC', 'EC_CTRL', or 'PC_CTRL')."),
            ("tier", "string", "Contractor tier ('GENERAL', 'SPECIALTY', 'ELECTRICAL', or 'PLUMBING')."),
            ("entity", "string", "Legal entity structure code ('L', 'C', 'I', 'P', or 'O')."),
            ("balanced_pre2022", "integer", "Binary indicator: 1 for the balanced veteran panel continuously licensed prior to 2022, 0 otherwise."),
            ("old_carrier", "string", "Exact WA L&I origin surety company name prior to renewal/upgrade (411 unique carriers)."),
            ("new_carrier", "string", "Exact WA L&I destination surety company name after renewal/upgrade (419 unique carriers)."),
            ("switched", "integer", "Binary transition indicator: 1 if new_carrier != old_carrier (cross-carrier switch), 0 if stayed with the same insurer."),
            ("n_incumbents", "integer", "Count of incumbent contractors in this period-cohort-entity cell moving from old_carrier to new_carrier."),
        ],
    ),
    "wa_li_new_entrants_carriers_2019_2026.csv": (
        "Quarterly carrier market-share counts for 37,879 disjoint newly licensed Washington contractors across 147 surety insurers (2019 Q1 through 2026 Q2). Used as an independent measure of active carrier underwriting attractiveness for gravity estimation and MGA exit isolation.",
        [
            ("period", "string", "Regime bucket: 'early_2019Q1_2022Q2', 'pre_2022Q3_2024Q2', or 'post_2024Q3_2026Q2'."),
            ("quarter", "string", "Calendar quarter of initial contractor licensing (e.g., '2019Q1' through '2026Q2')."),
            ("statute_cohort", "string", "Statutory cohort ('CC_GEN', 'CC_SPEC', 'EC_CTRL', or 'PC_CTRL')."),
            ("tier", "string", "Contractor tier ('GENERAL', 'SPECIALTY', 'ELECTRICAL', or 'PLUMBING')."),
            ("entity", "string", "Legal entity structure code ('L', 'C', 'I', 'P', or 'O')."),
            ("bond_amt", "integer", "Statutory bond penal sum filed at initial registration in USD ($4,000 to $50,000)."),
            ("carrier_name", "string", "Surety insurer issuing the new entrant's initial statutory bond (147 unique carriers)."),
            ("n_new_entrants", "integer", "Number of newly registered contractors in this quarter-cohort-bond-carrier cell."),
        ],
    ),
    "wa_li_license_cohorts_2019_2026.csv": (
        "Monthly Washington contractor license entry and scheduled expiration cohorts (2019-01 through 2028-11) disaggregated by contractor tier, entity type, and current status.",
        [
            ("cohort_type", "string", "Cohort aggregation axis: 'entry_effective_month' (initial licensing month) or 'expiration_month' (scheduled biennial expiration)."),
            ("year_month", "string", "Calendar year-month string (YYYY-MM)."),
            ("year", "integer", "Four-digit calendar year (2019-2028)."),
            ("month", "integer", "Calendar month number (1-12)."),
            ("tier", "string", "Construction contractor tier ('GENERAL' or 'SPECIALTY')."),
            ("entity_code", "string", "WA L&I legal entity code ('L', 'C', 'I', 'P', 'A', 'J', 'O', etc.)."),
            ("license_status", "string", "Current registry license status ('ACTIVE', 'EXPIRED', 'INACTIVE', 'OUT OF BUSINESS', etc.)."),
            ("contractor_count", "integer", "Number of contractors in this monthly cohort cell."),
        ],
    ),
    "or_ccb_active_licenses_carriers_2023_2026.csv": (
        "Neighboring Oregon Construction Contractors Board (CCB) active license registry aggregated across 56,605 contractors and 96 NAIC surety groups (2022 Q1 through 2026 Q4). Provides a clean cross-state placebo benchmark for specialty-share trends and Crum & Forster MGA exit.",
        [
            ("orig_quarter", "string", "Quarter of original Oregon CCB license issuance (or 'PRE_2022' for legacy licensees)."),
            ("endorsement_group", "string", "Oregon CCB license endorsement category: 'RES_GEN' (Residential General), 'RES_SPEC' (Residential Specialty), 'COMM' (Commercial), 'OTHER'."),
            ("exempt_status", "string", "Oregon CCB workers' compensation exemption status ('Exempt', 'Nonexempt', 'Nonexempt Non-Profit', 'Unknown')."),
            ("bond_amount_usd", "integer", "Active Oregon statutory surety bond penal sum in USD ($0 to $250,000; $25,000 residential general after HB 2922)."),
            ("naic_group_code", "string", "Harmonized NAIC surety group code matching Washington L&I carrier groupings (96 unique codes)."),
            ("naic_group_name", "string", "Human-readable NAIC surety carrier group name."),
            ("n_active_licenses", "integer", "Number of active Oregon CCB contractor licenses in this cell (sums to 56,605)."),
        ],
    ),
    "wa_li_bonds_monthly_2019_2026.csv": (
        "Monthly time series of Washington L&I surety bond filings (2019-01 to 2026-11) grouped by statutory bond penal sum and license status, documenting the sharp July 2024 regime shift from $12k/$6k to $30k/$15k.",
        [
            ("year_month", "string", "Filing year-month (YYYY-MM)."),
            ("year", "integer", "Four-digit calendar year (2019-2026)."),
            ("month", "integer", "Calendar month number (1-12)."),
            ("bond_amount_usd", "integer", "Filed surety bond penal sum in USD ($0 to $2,000,000)."),
            ("license_status", "string", "WA L&I license status associated with the bond filing ('ACTIVE', 'INACTIVE', 'RE-LICENSED', 'PASSED AWAY')."),
            ("bond_filings_count", "integer", "Total surety bond filings recorded in that month-amount-status cell."),
        ],
    ),
    "wa_li_bond_rider_vs_rewrite_2024_2026.csv": (
        "Carrier-level bondaccountid audit decomposing post-reform Washington bond upgrades across 36 NAIC surety groups into same-carrier staying upgrades (exact same bond-ID riders vs. suffix extensions vs. cancel-and-rewrite) and cross-carrier switches. Demonstrates that 95.2% of staying upgrades occur via frictionless same-ID bond riders.",
        [
            ("window", "string", "Upgrade audit window: 'ALL_24Q2_26Q2' (full 2-year phase-in) or 'JUL_OCT_2024' (immediate post-cutoff quarter)."),
            ("tier", "string", "Contractor tier scope: 'ALL_CC' (all construction), 'CC_GEN' ($12k->$30k), or 'CC_SPEC' ($6k->$15k)."),
            ("pre_naic_code", "string", "Origin NAIC surety group code (36 major carriers with >=20 upgrades)."),
            ("pre_naic_group", "string", "Human-readable origin NAIC surety group name."),
            ("n_total_upgrades", "integer", "Total post-reform bond upgrades originating from this carrier in the window/tier."),
            ("n_stayed_same_naic", "integer", "Number of upgrading contractors who stayed with the same NAIC carrier group."),
            ("n_switched_naic", "integer", "Number of upgrading contractors who switched to a different NAIC carrier group."),
            ("switch_rate_pct", "number", "Percentage of upgrades resulting in a cross-NAIC carrier switch (0-100%)."),
            ("n_stayed_exact_same_bond_id", "integer", "Count of staying upgrades keeping the exact normalized bondaccountid (pure rider)."),
            ("n_stayed_rider_or_suffix_id", "integer", "Count of staying upgrades keeping either the exact bondaccountid or base-ID plus rider suffix."),
            ("rider_exact_same_id_pct", "number", "Share (%) of staying upgrades executed on the exact same bondaccountid (0-100%)."),
            ("rider_ext_same_base_pct", "number", "Share (%) of staying upgrades executed via exact or base-ID rider extension (0-100%)."),
            ("cancel_and_rewrite_new_id_pct", "number", "Share (%) of staying upgrades requiring a brand-new bondaccountid (cancel-and-rewrite, 0-100%)."),
        ],
    ),
    "wa_li_monthly_entrants_detrended_2019_2026.csv": (
        "90-month time series (2019-01 through 2026-06) of newly registered Washington contractors across treated construction tiers (General, Specialty), legal entity forms, and unshocked Electrical/Plumbing placebo trades.",
        [
            ("year_month", "string", "Entry calendar year-month (YYYY-MM, 90 consecutive months)."),
            ("total_all", "integer", "Total new Washington contractor registrations across all tracked license types."),
            ("cc_total", "integer", "Total new Construction Contractor (CC) registrations (treated under 2SHB 1534)."),
            ("cc_gen", "integer", "New General Contractor registrations ($12k->$30k bond tier)."),
            ("cc_spec", "integer", "New Specialty Contractor registrations ($6k->$15k bond tier)."),
            ("ec_ctrl", "integer", "New Electrical Contractor registrations (unshocked $4k bond placebo control)."),
            ("pc_ctrl", "integer", "New Plumbing Contractor registrations (unshocked $6k bond placebo control)."),
            ("other_ctrl", "integer", "New registrations in remaining minor control license categories."),
            ("cc_ent_i", "integer", "New CC registrations organized as Individual / Sole Proprietorship."),
            ("cc_ent_l", "integer", "New CC registrations organized as Limited Liability Company (LLC)."),
            ("cc_ent_c", "integer", "New CC registrations organized as Corporation."),
            ("cc_ent_p", "integer", "New CC registrations organized as Partnership."),
            ("cc_ent_o", "integer", "New CC registrations organized under Other legal entity structures."),
        ],
    ),
    "surety_credit_tier_pricing_benchmarks.csv": (
        "Commercial surety underwriting rate schedules and incremental annual premium pass-through by FICO credit tier (Preferred 700+, Standard 620-699, Subprime <600) across WA 2SHB 1534, OR HB 2922, and California CSLB/DMV statutory bond reforms.",
        [
            ("state_code", "string", "Two-letter USPS state abbreviation ('WA', 'OR', or 'CA')."),
            ("statute_reform", "string", "Statutory reform citation (e.g., '2SHB 1534 (2024)', 'HB 2922 (2024)', 'SB 607 (2023)')."),
            ("bond_category", "string", "Bond classification (e.g., 'General Contractor', 'Specialty Contractor', 'LLC Worker Bond ($100k)')."),
            ("old_bond_usd", "integer", "Pre-reform statutory bond penal sum in USD."),
            ("new_bond_usd", "integer", "Post-reform statutory bond penal sum in USD."),
            ("fico_tier", "string", "Applicant credit underwriting tier: 'Preferred_700plus', 'Standard_620_699', or 'Subprime_lt600'."),
            ("annual_rate_low_pct", "number", "Lower-bound commercial annual surety premium rate as a percentage of bond penal sum."),
            ("annual_rate_high_pct", "number", "Upper-bound commercial annual surety premium rate as a percentage of bond penal sum."),
            ("old_prem_low_usd", "number", "Lower-bound pre-reform annual surety premium in USD."),
            ("old_prem_high_usd", "number", "Upper-bound pre-reform annual surety premium in USD."),
            ("new_prem_low_usd", "number", "Lower-bound post-reform annual surety premium in USD."),
            ("new_prem_high_usd", "number", "Upper-bound post-reform annual surety premium in USD."),
            ("incr_prem_low_usd", "number", "Lower-bound incremental annual cash outlay (new - old) in USD."),
            ("incr_prem_high_usd", "number", "Upper-bound incremental annual cash outlay (new - old) in USD."),
            ("incr_pct_of_350k_rev_low", "number", "Lower-bound incremental premium expressed as a percentage of a representative $350,000 small-contractor revenue base."),
            ("incr_pct_of_350k_rev_high", "number", "Upper-bound incremental premium expressed as a percentage of a representative $350,000 small-contractor revenue base."),
            ("collateral_underwriting_tier", "string", "Collateral requirement regime ('No_Collateral', 'Possible_partial', 'Full_Indemnity_Financials', 'Multi_Obligee_Tax_Floorplan')."),
            ("data_basis", "string", "Underwriting benchmark provenance tag."),
            ("notes", "string", "Analytical explanation of credit-cliff thresholds ($10k credit-pull cutoff) and revenue burden."),
        ],
    ),
    "gov_recovery_fund_severity_anchors.csv": (
        "Audited administrative claim frequency and payout severity anchors from state public contractor and motor-vehicle recovery funds (MN DLI, VA DPOR, MD MHIC, CA CMVRC, VA MVDB) used to calibrate the Paper 4 sufficient-statistics welfare frontier.",
        [
            ("fund_id", "string", "Unique state recovery-fund identifier slug."),
            ("state_code", "string", "Two-letter USPS state code ('MN', 'VA', 'MD', 'CA')."),
            ("fund_name", "string", "Official statutory state guaranty or consumer recovery fund name."),
            ("scope_label", "string", "Covered industry segment and statutory recovery scope."),
            ("historical_cap_usd", "integer", "Prior statutory per-claim or per-contractor recovery cap in USD."),
            ("current_2025_cap_usd", "integer", "Current statutory recovery cap in USD."),
            ("observed_mean_payout_usd", "number", "Audited mean paid claim severity in USD (null where agency publishes cap/count without dollar mean)."),
            ("reported_annual_claims", "number", "Audited annual claim count reported in official agency summaries (null where not reported on an annual basis)."),
            ("reported_active_licensees_scope", "string", "Published denominator of active licensed firms covered by the recovery fund."),
            ("implied_annual_fund_rate_pct", "number", "Audited annual paid-claim incidence rate per licensed firm in percent (e.g., 0.34% MN, 0.07% VA; null where denominator is transaction-based)."),
            ("sfaa_am_best_surety_loss_ratio_pct", "number", "SFAA / AM Best national commercial surety direct loss ratio benchmark (22.5%)."),
            ("primary_source_citation", "string", "Full bibliographic citation to the audited state agency report."),
            ("source_url", "string", "Official .gov or statutory recovery-corporation URL."),
        ],
    ),
    "surety_reform_events_2022_2025.csv": (
        "Event-study policy schedule cataloging the five major 2022-2025 U.S. state contractor surety bond reforms (WA 2SHB 1534, OR HB 2922, CA SB 607, MD SB 467, NJ P.L. 2023 c. 237), exact enactment/effective dates, phase-in windows, and concurrent confounders.",
        [
            ("state_code", "string", "Two-letter USPS state postal code ('WA', 'OR', 'CA', 'MD', 'NJ')."),
            ("state_name", "string", "Official U.S. state name."),
            ("reform_tier", "string", "Quasi-experimental tier: 'primary_mandatory_statewide' or 'secondary_threshold_comparator'."),
            ("bill_citation", "string", "Exact enacted bill number and statutory code citation."),
            ("enacted_date_iso", "date", "ISO-8601 legislative enactment date (YYYY-MM-DD)."),
            ("effective_date_iso", "date", "ISO-8601 statutory effective date (YYYY-MM-DD)."),
            ("treat_qtr", "string", "Calendar quarter when the reform first took effect (e.g., '2024Q3')."),
            ("treat_t_index", "integer", "Integer quarterly time index relative to 2019 Q1 = 1."),
            ("pre_bond_usd", "integer", "Pre-reform General Contractor statutory bond amount in USD."),
            ("post_bond_usd", "integer", "Post-reform General Contractor statutory bond amount in USD."),
            ("delta_bond_usd", "integer", "Absolute General Contractor bond increase in USD (post - pre)."),
            ("pct_increase", "number", "Percentage General Contractor bond increase (null for NJ new $0->$10k mandate)."),
            ("pre_specialty_bond_usd", "integer", "Pre-reform Specialty Contractor statutory bond amount in USD."),
            ("post_specialty_bond_usd", "integer", "Post-reform Specialty Contractor statutory bond amount in USD."),
            ("implementation_mode", "string", "Statutory rollout mechanism ('renewal_phased_2yr', 'universal_immediate', 'renewal_deadline_new_mandate', 'threshold_optional_alternative')."),
            ("phase_in_quarters", "integer", "Number of calendar quarters required for full statutory phase-in across incumbents (1 to 8)."),
            ("concurrent_policy_confounder", "string", "Documented concurrent statutory or regulatory policies affecting identification."),
            ("official_source_url", "string", "Official state licensing agency URL documenting the reform."),
        ],
    ),
}

COMPANION_FILE_DESCRIPTIONS: dict[str, str] = {
    "CHECKSUMS.sha256": (
        "Cryptographic SHA-256 verification digests covering all 11 CSV files in CompBond Academic Vertical #4. "
        "Verify locally via `shasum -a 256 -c CHECKSUMS.sha256`."
    ),
}


def find_kaggle_bin() -> str:
    for cand in [
        shutil.which("kaggle"),
        str(Path.home() / ".local" / "bin" / "kaggle"),
        "/usr/local/bin/kaggle",
    ]:
        if cand and Path(cand).exists():
            return cand
    raise FileNotFoundError("kaggle CLI not found in PATH or ~/.local/bin/kaggle")


def verify_column_coverage() -> None:
    total_cols = 0
    for fname in DATA_FILES:
        fpath = PKG_DIR / fname
        if not fpath.exists():
            raise FileNotFoundError(f"Missing data file: {fpath}")
        if fname.endswith(".csv"):
            with fpath.open("r", encoding="utf-8", newline="") as fh:
                actual_cols = next(csv.reader(fh))
            if fname not in COLUMN_SCHEMAS:
                raise ValueError(f"Missing COLUMN_SCHEMAS entry for {fname}")
            _, fields = COLUMN_SCHEMAS[fname]
            declared_cols = [c[0] for c in fields]
            if actual_cols != declared_cols:
                raise ValueError(
                    f"Schema mismatch in {fname}:\n  actual  ={actual_cols}\n  declared={declared_cols}"
                )
            total_cols += len(actual_cols)
        elif fname not in COMPANION_FILE_DESCRIPTIONS:
            raise ValueError(f"Missing COMPANION_FILE_DESCRIPTIONS entry for {fname}")
    print(f"  Verified 100% column coverage: {total_cols}/{total_cols} columns across {len(COLUMN_SCHEMAS)} CSVs.")


def build_resources_meta() -> list[dict]:
    resources: list[dict] = []
    for fname in DATA_FILES:
        if fname.endswith(".csv"):
            fdesc, fields = COLUMN_SCHEMAS[fname]
            resources.append(
                {
                    "path": fname,
                    "description": fdesc,
                    "schema": {
                        "fields": [
                            {"name": name, "type": ftype, "description": desc}
                            for name, ftype, desc in fields
                        ]
                    },
                }
            )
        else:
            resources.append(
                {
                    "path": fname,
                    "description": COMPANION_FILE_DESCRIPTIONS[fname],
                }
            )
    return resources


def build_description() -> str:
    return """# Insurance Churn & Carrier Switching: 149K Natural Experiment RDD Panel

- **Permanent Zenodo Archival Dataset DOI (DataCite)**: [`10.5281/zenodo.25090935`](https://doi.org/10.5281/zenodo.25090935) (Concept DOI [`10.5281/zenodo.25090934`](https://doi.org/10.5281/zenodo.25090934))
- **Flagship Working Paper (Full Econometric Proofs & Welfare Model)**: *Delegated Screening vs. Insurance Market Inertia: Evidence from Mandatory Commercial Surety Bonds* — **Zenodo DOI [`10.5281/zenodo.25044367`](https://doi.org/10.5281/zenodo.25044367)** · **SSRN [`#7807658`](https://ssrn.com/abstract=7807658)**
- **Executable Companion Notebook (Causal Fuzzy RDD + LightGBM Churn/Switching Baseline + Carrier Flows)**: [`compbond/insurance-churn-switching-rdd-and-ml-baseline`](https://www.kaggle.com/code/compbond/insurance-churn-switching-rdd-and-ml-baseline)
- **Complete 26-Table Replication Package (GitHub)**: [github.com/compbond/compbond-open-data/tree/main/papers/paper4-surety-asymmetry](https://github.com/compbond/compbond-open-data/tree/main/papers/paper4-surety-asymmetry)
- **Interactive Tools & Zero-Auth Public API / MCP Console**: [compbond.com/developers](https://compbond.com/developers) · [Washington Contractor Bond Guide](https://compbond.com/bonds/contractor-license/washington) · [CompBond Open Data Hub](https://compbond.com/open-data)
- **Companion CompBond Kaggle Datasets**: [US Construction, 1099 & Border-County Panel (113K)](https://www.kaggle.com/datasets/compbond/us-construction-labor-border-county-panel) · [50-State WC/Surety/BLS Flagship](https://www.kaggle.com/datasets/compbond/us-workers-comp-surety-bls-open-data) · [Workplace Safety & OSHA Panel](https://www.kaggle.com/datasets/compbond/us-workplace-safety-wages-osha-panel) · [50-State Surety & DMV Bond Rules](https://www.kaggle.com/datasets/compbond/us-commercial-surety-bond-dmv-rules-2026)
- **License**: Creative Commons Attribution-ShareAlike 4.0 (**CC BY-SA 4.0** on Kaggle; upstream tables archived under **CC BY 4.0** on Zenodo & GitHub)

---

## Abstract & Why This Dataset Is Unique

Most public insurance churn datasets are synthetic or lack an exogenous shock to prices and underwriting requirements. This **100% de-identified, zero-PII administrative dataset (`177,026` rows · `158` documented columns across `11` clean CSV tables · `19.85 MB`)** captures a real-world **2.5× statutory surety bond increase** enacted by Washington State (**2SHB 1534**, effective **July 1, 2024**), which raised mandatory contractor bonds from **`$12,000 → $30,000`** (General Contractors) and **`$6,000 → $15,000`** (Specialty Contractors) along **predetermined biennial renewal anniversaries**.

Because renewal dates were locked in years earlier at initial licensing, this panel simultaneously unlocks **three major Kaggle modeling & research workflows**:
1. **Causal Inference / Fuzzy RDD & RD-DiD**: Identify clean causal effects of a mandatory financial-responsibility shock on firm exit (`non_renewed`), insurer switching (`switched_naic_at_renewal`), and administrative compliance (`bond_impaired_540`) using `days_from_jul1` (`-182` to `+183`), 2021–2023 placebo years, unshocked Electrical (`EC`) & Plumbing (`PC`) trades, and **56,605 neighboring Oregon CCB contractors**.
2. **Tabular Machine Learning (Insurance Churn & Carrier Switching)**: Train gradient boosted trees (`LightGBM` / `XGBoost` / `CatBoost`) or calibrated classifiers on **148,967 renewal observations** with two natural binary targets:
   - **Customer Churn (`non_renewed`)**: `24.30%` positive class (`36,197` exits vs. `112,770` renewals)
   - **Cross-Carrier Switching (`switched_naic_at_renewal`)**: `5.52%` positive class (`8,221` switches across `152` NAIC carrier groups; `10.9%` conditional on matched pre-bonds)
3. **Market Structure, Directed Carrier Flows & Mechanism Audits**: Analyze `157,563` directed incumbent transitions across `411` surety carriers (`wa_li_incumbent_carrier_switching.csv`), `37,879` disjoint new-entrant carrier choices, and a `38,704`-bond ID audit proving that **`95.2%`** of staying upgrades happen via frictionless same-ID riders rather than cancel-and-rewrite.

---

## File Inventory (`11` Clean CSV Tables · `177,026` Rows · `158` Documented Columns)

| File | Rows | Cols | Primary Use |
| --- | --: | --: | --- |
| `wa_li_rd_incumbent_renewals_2022_2025.csv` | **148,967** | 44 | Core micro-panel: 2021–2024 renewals, `days_from_jul1`, churn (`non_renewed`), switching (`switched_naic_at_renewal`), conduct (`bond_impaired_540`), tenure, entity, and 152 NAIC codes |
| `wa_li_incumbent_carrier_switching.csv` | **12,011** | 9 | Directed `old_carrier → new_carrier` transition counts (`157,563` transitions across `411` carriers) for Markov / Sankey / PPML gravity models |
| `wa_li_new_entrants_carriers_2019_2026.csv` | **6,037** | 8 | Disjoint quarterly new-entrant carrier choices (`37,879` new firms across `147` carriers) |
| `wa_li_license_cohorts_2019_2026.csv` | **5,525** | 8 | Monthly license entry & expiration cohorts (`2019–2028`) by tier, entity, and status |
| `or_ccb_active_licenses_carriers_2023_2026.csv` | **3,628** | 7 | Neighboring Oregon CCB cross-state placebo registry (`56,605` active firms, `96` NAIC groups) |
| `wa_li_bonds_monthly_2019_2026.csv` | **573** | 6 | Monthly WA surety bond filings by statutory penal sum (`$12k/$6k → $30k/$15k` First-Stage jump) |
| `wa_li_bond_rider_vs_rewrite_2024_2026.csv` | **174** | 13 | Carrier-level bond-ID audit (`95.2%` exact same-ID rider upgrades vs. cancel-and-rewrite) |
| `wa_li_monthly_entrants_detrended_2019_2026.csv` | **90** | 13 | Monthly new entrants (`2019-01` to `2026-06`) + Electrical & Plumbing unshocked controls |
| `surety_credit_tier_pricing_benchmarks.csv` | **11** | 19 | Annual commercial surety underwriting rates by FICO credit tier (`Preferred` / `Standard` / `Subprime`) |
| `gov_recovery_fund_severity_anchors.csv` | **5** | 13 | Audited state recovery-fund claim incidence (`MN 0.34%`, `VA 0.07%`) and mean severity anchors |
| `surety_reform_events_2022_2025.csv` | **5** | 18 | Policy event metadata for WA, OR, CA, MD, and NJ contractor bond reforms |
| `CHECKSUMS.sha256` | — | — | Cryptographic SHA-256 verification digests for all 11 CSV files |

---

## Key Empirical Highlights (Reproducible Directly from These Tables)

1. **No Large Aggregate Exit Contraction**: Across `148,967` biennial renewals, crossing Washington's July 1, 2024 `2.5×` bond threshold triggers a massive first-stage bond-upgrade discontinuity (`17.6% → 43.1%` within `±60` days; full-cycle `>80%`), yet aggregate incumbent non-renewal remains flat (Paper A linear ITT `-0.20 pp`, zero-drift 2-year cohort `+0.32` to `+0.40 pp`), and Oregon CCB (`56,605` firms) mirrors Washington's specialty-share trend (`DiD +0.26 pp, p = 0.745`).
2. **Sharp Break in Insurance Market Inertia**: Despite `95.2%` of staying upgrades occurring via low-friction same-bond-ID riders (`38,704` staying upgrades audited), **organic cross-carrier switching jumps sharply at the cutoff** (`+5.21` to `+5.57 pp` local linear at renewal excluding all 4 run-off books `0091`, `0158-CF`, `0084`, `2538`; `+9.71 pp` full cycle; rising across all `8/8` surviving national NAIC groups, including captive-agency State Farm).
3. **Structured Carrier Reallocation & Welfare Calibration**: Switching outflows track disjoint post-reform new-entrant shares nearly unit-elastically (`PPML gravity β = +0.904`), while sufficient-statistics welfare calibration combining `gov_recovery_fund_severity_anchors.csv` and `surety_credit_tier_pricing_benchmarks.csv` shows judicial claim friction turns private surety welfare-negative (`-$19.15/firm-yr`) relative to administrative recovery funds (`+$25` to `+$30/firm-yr`).

---

## Data Hygiene, Privacy & Missing-Value Transparency

- **100% Zero-PII De-Identification**: No contractor names, license numbers, UBI numbers, street addresses, emails, phone numbers, or personal identifiers appear anywhere in any table.
- **Expected Structural Nulls in `wa_li_rd_incumbent_renewals_2022_2025.csv`**:
  - `pre_naic_code` / `post_naic_code` are blank (`null`) on the `73,364` rows where `has_pre_bond == 0` (primarily inactive/expired pre-2024 firms not present in WA L&I's active+recent `bzff-4fmt` bond table). Filter `has_pre_bond == 1` (`75,603` rows) for carrier-switching models, and exclude the four documented run-off books (`0091` Liberty Mutual, `0158-CF` Crum & Forster, `0084` Great American, `2538` AmTrust) when measuring organic switching.
  - `exp_exact_days_from_jul1` is populated (`52,744` rows) only when the recorded expiration falls inside the focal cohort year.
- **Clean Kaggle Formatting Notes**: Compared against the frozen Paper A Zenodo bundle (`10.5281/zenodo.25044367`), `gov_recovery_fund_severity_anchors.csv` converts literal `"NA"` tokens to RFC-4180 empty numeric nulls, `surety_credit_tier_pricing_benchmarks.csv` maps `"None"` in `collateral_underwriting_tier` to `"No_Collateral"` (preventing silent `pandas` `NaN` coercion), and `wa_li_bond_rider_vs_rewrite_2024_2026.csv` omits the constant-zero `mean_filing_lead_days_stayed` placeholder column. All other 8 tables are byte-for-byte identical.

---

## Quick Start (Python / Kaggle Notebook)

```python
from pathlib import Path
import pandas as pd

BASE = Path("/kaggle/input/datasets/compbond/us-surety-insurance-switching-rdd-panel")
if not BASE.exists():
    BASE = Path("/kaggle/input/us-surety-insurance-switching-rdd-panel")

rd = pd.read_csv(BASE / "wa_li_rd_incumbent_renewals_2022_2025.csv", dtype={"pre_naic_code": str, "post_naic_code": str})
runoff = {"0091", "0158-CF", "0084", "2538"}

# 2024 Construction Contractors within ±60 days of July 1 statutory bond jump
w24 = rd[(rd["cohort_year"] == 2024) & (rd["license_type"] == "CC") & (rd["days_from_jul1"].between(-60, 60))]
org = w24[(w24["has_pre_bond"] == 1) & (~w24["pre_naic_code"].isin(runoff))]
print("2024 ±60d First-Stage Upgrade Rate (Pre vs Post):", w24.groupby("post_jul1")["upgraded_in_year"].mean().round(4).to_dict())
print("2024 ±60d Organic Carrier Switch Rate (Pre vs Post):", org.groupby("post_jul1")["switched_naic_at_renewal"].mean().round(4).to_dict())
```

---

## Citation

> **Dataset**: Yang, S. (ORCID: [0009-0006-5709-4716](https://orcid.org/0009-0006-5709-4716)). (2026). *Insurance Churn & Carrier Switching: 149K Natural Experiment RDD Panel (Washington 2SHB 1534 & Oregon CCB Placebo)* [Data set]. Zenodo / Kaggle. https://doi.org/10.5281/zenodo.25090935
> **Working Paper**: Yang, S. (2026). *Delegated Screening vs. Insurance Market Inertia: Evidence from Mandatory Commercial Surety Bonds* [Working paper]. Zenodo / SSRN. https://doi.org/10.5281/zenodo.25044367
"""


def wait_until_ready(kaggle_bin: str, env: dict[str, str], max_polls: int = 45) -> bool:
    for attempt in range(1, max_polls + 1):
        st = subprocess.run(
            [kaggle_bin, "datasets", "status", DATASET_ID],
            env=env,
            capture_output=True,
            text=True,
        )
        out = (st.stdout + st.stderr).strip().lower()
        if st.returncode == 0 and out == "ready":
            print(f"  Kaggle dataset status = ready (poll #{attempt}).")
            return True
        if st.returncode == 0 and out == "error":
            print("  WARNING: Kaggle ingestion failed with status=error", file=sys.stderr)
            return False
        time.sleep(3)
    print("  WARNING: Timed out waiting for Kaggle status=ready.", file=sys.stderr)
    return False


def main() -> int:
    parser = argparse.ArgumentParser(description="Publish CompBond Vertical #4 to Kaggle.")
    parser.add_argument("--create", action="store_true", help="Create the brand-new public Kaggle dataset.")
    parser.add_argument("--metadata-only", action="store_true", help="Push metadata + cover image only.")
    parser.add_argument("--dry-run", action="store_true", help="Validate everything without uploading.")
    parser.add_argument("-m", "--message", default="", help="Version notes when updating an existing dataset.")
    args = parser.parse_args()

    assert 6 <= len(SLUG) <= 50, f"Slug length out of range: {len(SLUG)}"
    assert 6 <= len(TITLE) <= 50, f"Title length out of range: {len(TITLE)}"
    assert 20 <= len(SUBTITLE) <= 80, f"Subtitle length out of range: {len(SUBTITLE)}"

    print("[1/5] Running 8-point academic QA & empirical auditor...")
    qa_proc = subprocess.run(
        [sys.executable, str(PKG_DIR / "analyze_surety_switching_panel.py"), "--json"],
        capture_output=True,
        text=True,
    )
    if qa_proc.returncode != 0:
        print(qa_proc.stdout)
        print(qa_proc.stderr, file=sys.stderr)
        return qa_proc.returncode
    qa_payload = json.loads(qa_proc.stdout)
    assert qa_payload["qa"]["passed"] is True
    print(
        f"  QA PASS: {qa_payload['qa']['total_rows']:,} rows, "
        f"{qa_payload['qa']['total_columns']} cols, SHA-256 {qa_payload['qa']['sha256_verified']}."
    )

    print("[2/5] Verifying 158/158 column-level schema coverage & cover image...")
    verify_column_coverage()
    cover_path = PKG_DIR / COVER_IMAGE
    if not cover_path.exists():
        raise FileNotFoundError(f"Missing cover image: {cover_path}")
    print(f"  Cover image ready: {cover_path.name} ({cover_path.stat().st_size:,} bytes)")

    resources = build_resources_meta()
    description = build_description()

    base_metadata = {
        "title": TITLE,
        "subtitle": SUBTITLE,
        "id": DATASET_ID,
        "licenses": [{"name": "CC-BY-SA-4.0"}],
        "keywords": ["insurance", "economics", "business", "government", "tabular"],
        "description": description,
        "resources": resources,
    }

    rich_metadata = {
        **base_metadata,
        "expectedUpdateFrequency": "quarterly",
        "userSpecifiedSources": (
            "Washington State Department of Labor & Industries Open Data (Socrata m8qx-ubtq Contractors "
            "and bzff-4fmt Contractor Bonds & Insurance, frozen Dec 8, 2026); "
            "Oregon Construction Contractors Board Open Data (Socrata g77e-6bhs, 56,605 active licenses); "
            "Audited State Recovery Fund Reports (Minnesota DLI 2025, Virginia DPOR 2024, Maryland MHIC 2024, "
            "California CMVRC 2025, Virginia MVDB); "
            "CompBond Research Program — Flagship Paper A (Zenodo DOI: 10.5281/zenodo.25044367, "
            "SocArXiv: https://osf.io/preprints/socarxiv/udezb_v1, SSRN: https://ssrn.com/abstract=7807658, "
            "https://compbond.com/developers)"
        ),
        "image": COVER_IMAGE,
    }

    with tempfile.TemporaryDirectory(prefix="compbond-v4-kaggle-") as tmp:
        stage_data = Path(tmp) / "data_upload"
        stage_meta = Path(tmp) / "meta_upload"
        stage_data.mkdir()
        stage_meta.mkdir()

        for fname in DATA_FILES:
            shutil.copy2(PKG_DIR / fname, stage_data / fname)
        (stage_data / "dataset-metadata.json").write_text(
            json.dumps(base_metadata, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

        shutil.copy2(cover_path, stage_meta / COVER_IMAGE)
        (stage_meta / "dataset-metadata.json").write_text(
            json.dumps(rich_metadata, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

        print("[3/5] Staging summary:")
        print(f"  Dataset ID  : {DATASET_ID}")
        print(f"  Title       : {TITLE} ({len(TITLE)} chars)")
        print(f"  Subtitle    : {SUBTITLE} ({len(SUBTITLE)} chars)")
        print(f"  Data files  : {len(DATA_FILES)}")
        print(
            f"  Resources   : {len(resources)} files / "
            f"{sum(len(r.get('schema', {}).get('fields', [])) for r in resources)} documented columns"
        )
        print(f"  Keywords    : {base_metadata['keywords']}")
        print(f"  Provenance  : set (userSpecifiedSources + quarterly update frequency + {COVER_IMAGE})")

        if args.dry_run:
            print("[4/5] --dry-run active: skipping remote Kaggle upload.")
            print("[5/5] DRY RUN PASSED.")
            return 0

        kaggle_bin = find_kaggle_bin()
        env = os.environ.copy()
        env["PATH"] = f"{Path.home() / '.local' / 'bin'}:{env.get('PATH', '')}"

        if not args.metadata_only:
            if args.create:
                print(f"[4/5] Creating brand-new public Kaggle dataset {DATASET_ID}...")
                cmd = [kaggle_bin, "datasets", "create", "-p", str(stage_data), "-u"]
            else:
                msg = args.message or "CompBond Vertical #4 refresh: 149K WA 2024 surety bond RDD & carrier switching panel"
                print(f"[4/5] Uploading new version to {DATASET_ID}...")
                cmd = [kaggle_bin, "datasets", "version", "-p", str(stage_data), "-m", msg]
            proc = subprocess.run(cmd, env=env)
            if proc.returncode != 0:
                return proc.returncode
            print("  Waiting for Kaggle ingestion pipeline to finish...")
            if not wait_until_ready(kaggle_bin, env):
                return 1
        else:
            print("[4/5] --metadata-only: skipping file upload.")

        print(f"[5/5] Pushing full scholarly metadata (158 cols + provenance + quarterly + {COVER_IMAGE})...")
        meta_proc = subprocess.run(
            [kaggle_bin, "datasets", "metadata", "--update", "-p", str(stage_meta), DATASET_ID],
            env=env,
        )
        if meta_proc.returncode != 0:
            return meta_proc.returncode

        verify_dir = Path(tmp) / "verify"
        verify_dir.mkdir()
        time.sleep(2)
        subprocess.run([kaggle_bin, "datasets", "metadata", "-p", str(verify_dir), DATASET_ID], env=env, check=False)
        dl_meta = verify_dir / "dataset-metadata.json"
        if dl_meta.exists():
            info = json.loads(dl_meta.read_text(encoding="utf-8")).get("info", {})
            print("\nLIVE VERIFICATION:")
            print(f"  URL             : https://www.kaggle.com/datasets/{DATASET_ID}")
            print(f"  usabilityRating : {info.get('usabilityRating')}")
            print(f"  expectedUpdate  : {info.get('expectedUpdateFrequency')}")
            print(f"  keywords        : {info.get('keywords')}")
            print(f"  licenses        : {info.get('licenses')}")
            print(f"  sources_set     : {bool(info.get('userSpecifiedSources'))}")

        print("\nDONE: CompBond Academic Vertical #4 is live on Kaggle.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
