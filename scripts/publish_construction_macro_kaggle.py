#!/usr/bin/env python3
"""
CompBond Academic Vertical #5 — Kaggle Publisher & Metadata Synchronizer
========================================================================
Publishes and maintains the standalone macro/spatial-econometrics Kaggle dataset:
  `compbond/us-construction-labor-border-county-panel`
  Title: "US Construction, 1099 & Border-County Panel 2026" (48 chars)

Features:
  1. Executes mandatory 8-point academic QA & empirical auditor
     (`analyze_construction_macro_panel.py --json`) before any upload.
  2. Verifies 100% column-description coverage (186/186 columns across 15 CSVs
     plus CHECKSUMS.sha256 = 16 resources).
  3. Zero overlap with CompBond Kaggle Verticals #1-#4.
  4. Supports --dry-run, --create, --metadata-only, and version updates, pushing
     full schema metadata, provenance, quarterly cadence, and CAVS 2.0 cover PNG.

Usage:
  python3 scripts/publish_construction_macro_kaggle.py --dry-run
  python3 scripts/publish_construction_macro_kaggle.py --create
  python3 scripts/publish_construction_macro_kaggle.py --metadata-only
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
PKG_DIR = ROOT / "kaggle-verticals" / "us-construction-labor-border-county-panel"

OWNER = "compbond"
SLUG = "us-construction-labor-border-county-panel"
DATASET_ID = f"{OWNER}/{SLUG}"
TITLE = "US Construction, 1099 & Border-County Panel 2026"
SUBTITLE = "113K rows: 103 border-county pairs, 14-yr CBP LLCs, 1099 NES & FHFA HPI"

DATA_FILES = [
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
    "surety_institutional_controls_50states.csv",
    "CHECKSUMS.sha256",
]

COVER_IMAGE = "dataset-cover.png"

# Complete 186/186 column-level metadata across all 15 clean CSV tables
COLUMN_SCHEMAS: dict[str, tuple[str, list[tuple[str, str, str]]]] = {
    "bfs_state_quarterly_2019_2026.csv": (
        "Quarterly U.S. Census Bureau Business Formation Statistics (BFS) across all 50 states + DC (2019 Q1 through 2026 Q3, seasonally adjusted and unadjusted), capturing new business applications (BA), high-propensity applications (HBA), planned-wage applications (WBA), and corporate applications (CBA).",
        [
            ("year", "integer", "Four-digit calendar year (2019-2026)."),
            ("qtr", "integer", "Calendar quarter number (1-4)."),
            ("year_qtr", "string", "Formatted year-quarter key (e.g., '2019Q1' through '2026Q3')."),
            ("t_index", "integer", "Sequential quarterly time index (0 = 2019Q1 through 30 = 2026Q3)."),
            ("state_code", "string", "Two-letter USPS state/DC abbreviation (51 jurisdictions)."),
            ("naics_sector", "string", "BFS sector aggregate label ('TOTAL')."),
            ("sa", "string", "Seasonal adjustment flag: 'A' (seasonally adjusted) or 'U' (unadjusted)."),
            ("ba_ba", "number", "Total Business Applications (all EIN filings) in the quarter."),
            ("ba_hba", "number", "High-Propensity Business Applications likely to transition into employer firms."),
            ("ba_wba", "number", "Business Applications with Planned Wages (indicating intended W-2 hiring)."),
            ("ba_cba", "number", "Business Applications from Corporations."),
        ],
    ),
    "bls_bed_construction_flows_2019_2026.csv": (
        "Quarterly U.S. Bureau of Labor Statistics Business Employment Dynamics (BED) establishment opening, closing, birth, and death flows for Total Private (000000), Construction (100020), and Professional/Business Services (200070) across 51 jurisdictions (2019 Q1 - 2026 Q1).",
        [
            ("year", "integer", "Four-digit calendar year (2019-2026)."),
            ("qtr", "integer", "Calendar quarter number (1-4)."),
            ("year_qtr", "string", "Formatted year-quarter key ('2019Q1'-'2026Q1')."),
            ("t_index", "integer", "Sequential quarterly time index (0 = 2019Q1 through 28 = 2026Q1)."),
            ("state_code", "string", "Two-letter USPS state/DC abbreviation (51 jurisdictions)."),
            ("industry_code", "string", "BLS BED industry code: '000000' (Total Private), '100020' (Construction), or '200070' (Professional & Business Services)."),
            ("dataclass_code", "string", "BLS BED flow metric: '03' (Openings), '06' (Closings), '07' (Births), or '08' (Deaths)."),
            ("dataelement_code", "string", "BLS BED unit identifier ('02' = number/rate of establishments)."),
            ("ratelevel_code", "string", "Metric basis: 'L' (establishment count level) or 'R' (quarterly percentage rate)."),
            ("value", "number", "Observed BLS BED establishment flow count or percentage rate (null when suppressed/unreleased)."),
        ],
    ),
    "census_border_county_pairs.csv": (
        "Spatial-econometrics adjacency table of 103 contiguous cross-state border county pairs spanning 10 U.S. state borders (AZ-CA, CA-NV, CA-OR, DE-NJ, ID-OR, ID-WA, NJ-NY, NJ-PA, NV-OR, OR-WA) for Border-County Pair Fixed-Effects DiD estimation.",
        [
            ("pair_id", "string", "Canonical ordered border-pair identifier ('{county_a_fips}_{county_b_fips}')."),
            ("border_segment", "string", "Two-state border segment label (10 segments, e.g., 'OR-WA', 'CA-NV', 'NJ-PA')."),
            ("pair_type", "string", "Treatment contrast classification: 'treated_vs_never_treated' or 'treated_staggered_pair'."),
            ("county_a_fips", "string", "Zero-padded 5-digit Census County FIPS code for side A."),
            ("county_a_state", "string", "Two-letter USPS state code for county A."),
            ("county_a_name", "string", "Official county and state name for side A."),
            ("county_b_fips", "string", "Zero-padded 5-digit Census County FIPS code for side B."),
            ("county_b_state", "string", "Two-letter USPS state code for county B."),
            ("county_b_name", "string", "Official county and state name for side B."),
        ],
    ),
    "census_bps_state_annual_2019_2025.csv": (
        "Annual U.S. Census Bureau Building Permits Survey (BPS) residential housing units and permitted construction valuation by state and U.S. territory (2019-2025).",
        [
            ("year", "integer", "Permit reporting calendar year (2019-2025)."),
            ("state_fips", "string", "Zero-padded 2-digit Census FIPS / regional code."),
            ("state_name", "string", "State, territory, or Census region name as published in BPS."),
            ("units_1unit", "integer", "Permitted single-family (1-unit) residential building units."),
            ("value_1unit_kusd", "integer", "Estimated construction valuation of permitted 1-unit structures in thousands of USD."),
            ("avg_1unit_val_usd", "number", "Implied average valuation per single-family permitted unit in USD (null where units_1unit == 0)."),
            ("total_units", "integer", "Total residential building units permitted (1-unit through 5+-unit structures)."),
            ("total_value_kusd", "integer", "Total residential permitted construction valuation in thousands of USD."),
            ("source_url", "string", "Official U.S. Census BPS annual flat-file URL."),
        ],
    ),
    "census_cbp_longitudinal_2010_2023.csv": (
        "14-year U.S. Census County Business Patterns (CBP) longitudinal panel (2010-2023) disaggregated by Legal Form of Organization (LFO: C-Corp, S-Corp, Partnership/LLC, Sole Proprietorship) across Construction (23, 238), Auto Dealers (4411), Retail (44-45), Wholesale (42), Professional Services (541), and All Industries (00). Powers the Sister Paper B audit of California's $100,000 LLC contractor bond lock-in.",
        [
            ("year", "integer", "CBP reference calendar year (2010-2023)."),
            ("state_fips", "string", "Zero-padded 2-digit Census state FIPS code ('01'-'56')."),
            ("state_code", "string", "Two-letter USPS state/DC abbreviation (51 jurisdictions)."),
            ("naics", "string", "NAICS sector/industry code ('00', '23', '238', '42', '44-45', '4411', '541')."),
            ("lfo", "string", "Legal Form of Organization: '-' (All), 'C' (C-Corp), 'S' (S-Corp), 'P' (Partnership/Multi-Member LLC), 'Z' (Sole Proprietorship)."),
            ("estabs_total", "integer", "Total employer establishments with paid employees in March."),
            ("emp_total", "integer", "Mid-March paid employment headcount (null when Census noise/disclosure-suppressed)."),
            ("annual_payroll_1000usd", "integer", "Total annual W-2 payroll in thousands of USD (null when suppressed)."),
            ("estabs_1_4", "integer", "Employer establishments with 1 to 4 employees (null when suppressed)."),
            ("estabs_5_19", "integer", "Employer establishments with 5 to 19 employees (null when suppressed)."),
            ("estabs_20_49", "integer", "Employer establishments with 20 to 49 employees (null when suppressed)."),
            ("estabs_20plus", "integer", "Employer establishments with 20 or more employees (null when suppressed)."),
            ("estabs_50plus", "integer", "Employer establishments with 50 or more employees (null when suppressed)."),
        ],
    ),
    "census_cbp_size_and_payroll_2019_2023.csv": (
        "Five-year U.S. Census CBP establishment size-class and payroll panel (2019-2023) across 10 focal NAICS industries (including 4-digit construction subsectors 2361, 2362, 2381, 2382, 2383 and auto dealers 4411) by legal form.",
        [
            ("year", "integer", "CBP reference calendar year (2019-2023)."),
            ("state_fips", "string", "Zero-padded 2-digit Census state FIPS code."),
            ("state_code", "string", "Two-letter USPS state/DC abbreviation (51 jurisdictions)."),
            ("naics", "string", "Focal NAICS code ('00', '23', '2361', '2362', '238', '2381', '2382', '2383', '4411', '541')."),
            ("lfo", "string", "Legal Form of Organization ('-', 'C', 'S', 'P', 'Z')."),
            ("estabs_total", "integer", "Total employer establishments."),
            ("emp_total", "integer", "Total mid-March employment."),
            ("annual_payroll_1000usd", "integer", "Total annual payroll in thousands of USD."),
            ("estabs_lt5", "integer", "Micro employer establishments with fewer than 5 employees (null when suppressed)."),
            ("estabs_5_9", "integer", "Small employer establishments with 5 to 9 employees (null when suppressed)."),
            ("estabs_10_19", "integer", "Establishments with 10 to 19 employees (null when suppressed)."),
            ("estabs_20plus", "integer", "Establishments with 20 or more employees (null when suppressed)."),
        ],
    ),
    "census_nes_nonemployers_2019_2024.csv": (
        "Six-year U.S. Census Bureau Nonemployer Statistics (NES) panel (2019-2024, 18,198 rows) tracking solo 1099 independent contractors and nonemployer firms without paid W-2 employees across 12 NAICS industries and 5 legal forms.",
        [
            ("year", "integer", "NES tax-year reference calendar year (2019-2024)."),
            ("state_fips", "string", "Zero-padded 2-digit Census state FIPS code."),
            ("state_code", "string", "Two-letter USPS state/DC abbreviation (51 jurisdictions)."),
            ("naics", "string", "NAICS industry code ('00', '23', '236', '2361', '2362', '237', '238', '2381', '2382', '2383', '4411', '541')."),
            ("lfo", "string", "Legal Form of Organization: '-' (All), 'C' (Corporation), 'P' (Partnership/LLC), 'S' (S-Corp), 'Z' (Individual/Sole Prop)."),
            ("estab_flag", "string", "Census publication suppression flag for nonemp_estabs ('S' when suppressed; blank otherwise)."),
            ("nonemp_estabs", "integer", "Count of nonemployer (1099 / zero-W2) businesses filing IRS Schedule C/1065/1120 (null when suppressed)."),
            ("rcptot_flag", "string", "Census publication suppression flag for receipts ('S' when suppressed; blank otherwise)."),
            ("nonemp_receipts_1000usd", "integer", "Aggregate gross business receipts of nonemployer firms in thousands of USD (null when suppressed)."),
        ],
    ),
    "census_state_population_2020_2025.csv": (
        "Official U.S. Census Bureau Vintage 2025 annual resident population estimates (2020-2025) for all 50 states + DC, used for per-capita normalization of firm density and permit volumes.",
        [
            ("state_fips", "string", "Zero-padded 2-digit Census state FIPS code."),
            ("state_code", "string", "Two-letter USPS state/DC abbreviation (51 jurisdictions)."),
            ("state_name", "string", "Official U.S. state or district name."),
            ("census_vintage", "integer", "Census Population Estimates Program release vintage year (2025)."),
            ("source_url", "string", "Official U.S. Census NST-EST2025 CSV source URL."),
            ("popestimate2020", "integer", "July 1, 2020 estimated resident population."),
            ("popestimate2021", "integer", "July 1, 2021 estimated resident population."),
            ("popestimate2022", "integer", "July 1, 2022 estimated resident population."),
            ("popestimate2023", "integer", "July 1, 2023 estimated resident population."),
            ("popestimate2024", "integer", "July 1, 2024 estimated resident population."),
            ("popestimate2025", "integer", "July 1, 2025 estimated resident population."),
        ],
    ),
    "fhfa_state_hpi_quarterly_2000_2026.csv": (
        "27-year quarterly Federal Housing Finance Agency (FHFA) All-Transactions House Price Index spanning 51 U.S. jurisdictions from 2000 Q1 through 2026 Q3 (107 consecutive quarters, 5,457 rows).",
        [
            ("state_code", "string", "Two-letter USPS state/DC abbreviation (51 jurisdictions)."),
            ("year", "integer", "Four-digit calendar year (2000-2026)."),
            ("qtr", "integer", "Calendar quarter number (1-4)."),
            ("year_qtr", "string", "Formatted year-quarter key ('2000Q1' through '2026Q3')."),
            ("hpi_all_trans", "number", "FHFA All-Transactions House Price Index level (not seasonally adjusted; 1980 Q1 = 100 base)."),
        ],
    ),
    "gov_consumer_enforcement_claims_panel.csv": (
        "Audited state licensing agency enforcement, complaint, and consumer-recovery-fund claim metrics compiled from official annual reports (WA L&I, OR CCB, CA CSLB, CA CMVRC).",
        [
            ("state_code", "string", "Two-letter USPS state code ('CA', 'OR', or 'WA')."),
            ("agency", "string", "Reporting agency acronym ('CCB', 'CMVRC', 'CSLB', or 'L&I')."),
            ("series_id", "string", "Official report series or key performance measure identifier."),
            ("period", "string", "Reporting fiscal or calendar period label."),
            ("metric", "string", "Machine-readable enforcement or recovery-fund metric identifier."),
            ("value", "number", "Audited numerical metric value."),
            ("unit", "string", "Measurement unit ('count', 'percent', or 'usd')."),
            ("notes", "string", "Exact statutory context and arithmetic derivation from the agency report."),
            ("source_url", "string", "Official agency report or portal URL."),
        ],
    ),
    "qcew_border_counties_2019_2026.csv": (
        "Quarterly BLS QCEW private-sector establishment, employment, and wage panel (2019 Q1 - 2026 Q2, 15,058 rows) covering all counties belonging to the 103 contiguous cross-state border pairs in census_border_county_pairs.csv.",
        [
            ("year", "integer", "Four-digit calendar year (2019-2026)."),
            ("qtr", "integer", "Calendar quarter number (1-4)."),
            ("year_qtr", "string", "Formatted year-quarter key ('2019Q1'-'2026Q2')."),
            ("t_index", "integer", "Sequential quarterly time index (0 = 2019Q1 through 29 = 2026Q2)."),
            ("county_fips", "string", "Zero-padded 5-digit Census County FIPS join key matching census_border_county_pairs.csv."),
            ("state_code", "string", "Two-letter USPS state code (10 border-study states)."),
            ("naics", "string", "NAICS industry code: '10' (Total Private), '2361' (Residential Bldg), '2362' (Nonresidential Bldg), '238' (Specialty Trade), '541' (Prof. Services)."),
            ("disclosure_code", "string", "BLS CIPSEA confidentiality flag ('N' = suppressed employment/wages; '-' or blank = disclosed)."),
            ("qtrly_estabs", "integer", "Count of quarterly UI-covered private establishments."),
            ("avg_qtrly_emplvl", "number", "Average monthly covered employment across the 3 months of the quarter (null when CIPSEA-suppressed)."),
            ("total_qtrly_wages", "integer", "Total quarterly covered W-2 wages in USD (null when CIPSEA-suppressed)."),
            ("avg_wkly_wage", "integer", "Average weekly wage in USD across covered workers (null when CIPSEA-suppressed)."),
        ],
    ),
    "qcew_size_class_q1_2019_2026.csv": (
        "Annual Q1 BLS QCEW state establishment size-class panel (2019-2026, 10,503 rows) across size tiers 1-9 for Total Private (10), Construction (23), and Professional Services (54).",
        [
            ("year", "integer", "Four-digit calendar year (2019-2026)."),
            ("qtr", "integer", "Calendar quarter (always 1; BLS publishes size-class breakdowns exclusively in Q1)."),
            ("state_fips", "string", "Zero-padded 2-digit Census state FIPS code."),
            ("state_code", "string", "Two-letter USPS state/DC abbreviation (51 jurisdictions)."),
            ("naics", "string", "NAICS sector code: '10' (Total Private), '23' (Construction), or '54' (Professional/Technical Services)."),
            ("size_code", "integer", "BLS QCEW establishment employment size bracket (1 = <5 emp through 9 = 1,000+ emp)."),
            ("disclosure_code", "string", "BLS CIPSEA confidentiality flag ('N' when suppressed; blank when disclosed)."),
            ("qtrly_estabs", "integer", "Number of establishments in this state-industry-size bracket."),
            ("month3_emplvl", "integer", "March covered employment headcount (null when suppressed)."),
            ("total_qtrly_wages", "integer", "Q1 covered wages in USD (null when suppressed)."),
        ],
    ),
    "qcew_state_4digit_2361_2362_2019_2026.csv": (
        "State-level quarterly BLS QCEW 4-digit construction subsector panel (2019 Q1 - 2026 Q2, 7,650 rows) separating Residential Building (2361), Commercial Building (2362), Foundation/Exterior (2381), Building Equipment HVAC/Elec/Plumb (2382), and Finishing (2383).",
        [
            ("year", "integer", "Four-digit calendar year (2019-2026)."),
            ("qtr", "integer", "Calendar quarter number (1-4)."),
            ("year_qtr", "string", "Formatted year-quarter key ('2019Q1'-'2026Q2')."),
            ("t_index", "integer", "Sequential quarterly time index (0 = 2019Q1 through 29 = 2026Q2)."),
            ("state_fips", "string", "Zero-padded 2-digit Census state FIPS code."),
            ("state_code", "string", "Two-letter USPS state/DC abbreviation (51 jurisdictions)."),
            ("naics", "string", "4-digit Construction NAICS subsector ('2361', '2362', '2381', '2382', or '2383')."),
            ("disclosure_code", "string", "BLS CIPSEA confidentiality flag ('N' when suppressed; blank when disclosed)."),
            ("qtrly_estabs", "integer", "Count of quarterly UI-covered private establishments."),
            ("avg_qtrly_emplvl", "number", "Average monthly covered employment in the quarter (null when suppressed)."),
            ("total_qtrly_wages", "integer", "Total quarterly covered W-2 wages in USD (null when suppressed)."),
            ("avg_wkly_wage", "integer", "Average weekly wage in USD (null when suppressed)."),
        ],
    ),
    "qcew_surety_did_panel_2019_2026.csv": (
        "Balanced 51-jurisdiction × 30-quarter BLS QCEW DiD / Synthetic-DiD panel (2019 Q1 - 2026 Q2, 10,710 rows) spanning Construction (23, 236, 237, 238), Retail Auto Dealers (4411), Professional Services (541), and Total Private (10).",
        [
            ("year", "integer", "Four-digit calendar year (2019-2026)."),
            ("qtr", "integer", "Calendar quarter number (1-4)."),
            ("year_qtr", "string", "Formatted year-quarter key ('2019Q1'-'2026Q2')."),
            ("t_index", "integer", "Sequential quarterly time index (0 = 2019Q1 through 29 = 2026Q2)."),
            ("state_fips", "string", "Zero-padded 2-digit Census state FIPS code."),
            ("state_code", "string", "Two-letter USPS state/DC abbreviation (51 jurisdictions)."),
            ("state_name", "string", "Official U.S. state or district name."),
            ("naics", "string", "NAICS code ('10', '23', '236', '237', '238', '4411', or '541')."),
            ("own_code", "integer", "BLS QCEW ownership code (always 5 = Private sector)."),
            ("disclosure_code", "string", "BLS CIPSEA confidentiality flag ('N' when suppressed; blank when disclosed)."),
            ("qtrly_estabs", "integer", "Count of quarterly UI-covered private establishments."),
            ("month1_emplvl", "integer", "Month 1 covered employment headcount (null when suppressed)."),
            ("month2_emplvl", "integer", "Month 2 covered employment headcount (null when suppressed)."),
            ("month3_emplvl", "integer", "Month 3 covered employment headcount (null when suppressed)."),
            ("avg_qtrly_emplvl", "number", "Average monthly covered employment across months 1-3 (null when suppressed)."),
            ("total_qtrly_wages", "integer", "Total quarterly covered W-2 wages in USD (null when suppressed)."),
            ("avg_wkly_wage", "integer", "Average weekly wage in USD (null when suppressed)."),
        ],
    ),
    "surety_institutional_controls_50states.csv": (
        "50-state statutory political-economy & institutional control table (50 rows × 37 cols) coding residential contractor Shavell financial-responsibility regimes, net-worth/FICO screening, public recovery funds, statewide CGL mandates, homeowner deposit caps, automotive sales/titling taxes, manufacturer direct-sales bans, and NCSL legislative professionalism tiers (powering Sister Paper B).",
        [
            ("state_code", "string", "Two-letter USPS state postal code (AL-WY)."),
            ("state_fips", "string", "Zero-padded 2-digit Census state FIPS code ('01'-'56')."),
            ("state_name", "string", "Official U.S. state name."),
            ("core_contractor_scope", "string", "Primary contractor bonding governance scope ('Statewide', 'Threshold-Based', or 'Trade / Local')."),
            ("has_statewide_res_licensing_board", "boolean", "True for the 34 states operating a statewide residential contractor licensing or registration board."),
            ("shavell_regime_4cat", "string", "4-way Shavell financial-responsibility regime: 'universal_bond' (9), 'asset_credit_screening' (10), 'pure_recovery_fund' (4), or 'decentralized_or_tax' (27)."),
            ("shavell_regime_subtype", "string", "Granular statutory sub-regime classification (20 distinct statutory patterns)."),
            ("true_universal_res_bond_usd", "integer", "Universal statewide residential contractor surety bond penal sum in USD ($0 in 41/50 states; median $0; up to $30,000 in WA)."),
            ("pure_consumer_universal_bond_usd", "integer", "Universal consumer-protection residential bond penal sum excluding tax/wage-only bonds in USD."),
            ("conditional_fallback_bond_usd", "integer", "Optional or conditional fallback bond amount (e.g., substitute for net worth/working capital; up to $175,000 in NC)."),
            ("has_networth_or_fico_screen", "boolean", "True when the licensing board enforces statutory net-worth, working-capital, CPA financial statement, or credit-score screening."),
            ("screening_threshold_detail", "string", "Detailed text summary of net-worth, working-capital, or credit screening thresholds."),
            ("has_contractor_recovery_fund", "boolean", "True for the 12 states with an active statewide residential contractor consumer recovery or guaranty fund."),
            ("recovery_fund_status", "string", "Operational status of state contractor recovery fund ('active_fixed_cap', 'active_pct_cap', 'depleted_2026', 'dissolved', 'no_recovery_fund', etc.)."),
            ("recovery_fund_per_claim_usd", "integer", "Statutory per-claim recovery fund payout cap in USD (null where no fixed-cap fund exists)."),
            ("recovery_fund_per_contractor_cap_usd", "integer", "Statutory aggregate per-contractor recovery fund cap in USD (null where inapplicable)."),
            ("recovery_fund_statute", "string", "Primary state statutory citation for the contractor recovery fund (null if none)."),
            ("recovery_fund_source_url", "string", "Official state licensing board or recovery fund URL (null where municipal-only)."),
            ("statewide_cgl_mandate", "boolean", "True when state statute mandates statewide Commercial General Liability (CGL) insurance for residential contractors."),
            ("cgl_mandate_scope", "string", "Scope of CGL mandate ('statewide_general_or_hic', 'bond_or_cgl_alternative', 'commercial_or_trade_only', or 'local_only')."),
            ("cgl_min_occurrence_usd", "integer", "Minimum statutory CGL per-occurrence coverage limit in USD (null where no statewide floor)."),
            ("cgl_source_url", "string", "Official state agency URL documenting CGL insurance rules."),
            ("has_strict_deposit_cap", "boolean", "True when statute imposes a strict numeric cap on residential contractor upfront down-payments."),
            ("deposit_cap_rule_type", "string", "Deposit cap rule classification ('strict_pct', 'escrow_or_bond_mandate', 'partial_county_cap', 'no_deposit_cap', etc.)."),
            ("deposit_cap_max_pct", "number", "Statutory maximum upfront deposit percentage of contract value (null if no percentage cap)."),
            ("deposit_cap_dollar_ceiling_usd", "integer", "Statutory fixed dollar ceiling on upfront deposits where applicable (e.g., $1,000 in CA)."),
            ("deposit_cap_statute", "string", "Exact statutory citation governing residential construction deposit caps."),
            ("state_sales_tax_pct", "number", "Statewide general sales tax rate in percent (Tax Foundation 2025/2026 schedule)."),
            ("combined_sales_tax_pct", "number", "Population-weighted combined state + average local sales tax rate in percent."),
            ("motor_vehicle_tax_pct", "number", "State-level motor vehicle sales, excise, or highway-use tax rate in percent."),
            ("has_motor_vehicle_tax", "boolean", "True when the state levies a state-level automotive sales, titling, or excise tax."),
            ("motor_vehicle_tax_note", "string", "Statutory note explaining special vehicle tax regimes (e.g., 0% AK/MT/NH/DE/OR privilege tax)."),
            ("auto_has_state_sales_tax", "boolean", "True when the state collects general state sales tax on retail vehicle transactions."),
            ("auto_direct_sales_ban", "boolean", "True when state franchise statutes restrict or ban direct-to-consumer automaker retail sales."),
            ("ncsl_prof_tier", "integer", "National Conference of State Legislatures (NCSL) legislative professionalism tier (1 = full-time through 5 = citizen legislature)."),
            ("recent_bond_reform_2022_2025", "boolean", "True for states enacting major contractor surety bond limit reforms in 2022-2025 (CA, MD, NJ, OR, WA)."),
            ("institutional_notes", "string", "Consolidated statutory audit dossier summarizing regime, recovery fund, CGL, and vehicle tax rules."),
        ],
    ),
}

COMPANION_FILE_DESCRIPTIONS: dict[str, str] = {
    "CHECKSUMS.sha256": (
        "Cryptographic SHA-256 verification digests covering all 15 CSV files in CompBond Academic Vertical #5. "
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
            resources.append({"path": fname, "description": COMPANION_FILE_DESCRIPTIONS[fname]})
    return resources


def build_description() -> str:
    return """# US Construction, 1099 Gig Economy, LLC Legal-Form & Border-County Panel (2000–2026)

- **Permanent Zenodo Archival Dataset DOI (DataCite)**: [`10.5281/zenodo.25092659`](https://doi.org/10.5281/zenodo.25092659) (Concept DOI [`10.5281/zenodo.25092658`](https://doi.org/10.5281/zenodo.25092658))
- **Companion Working Papers**:
  - **Sister Paper B (50-State Political Economy & California $100K LLC Lock-In)**: *The Political Economy and Optimal Architecture of Statutory Financial Responsibility: Contractors vs. Auto Dealers* — **Zenodo DOI [`10.5281/zenodo.25046402`](https://doi.org/10.5281/zenodo.25046402)** · **SSRN [`#7807738`](https://ssrn.com/abstract=7807738)**
  - **Flagship Paper A (Macro & Border-County External Validity)**: *Delegated Screening vs. Insurance Market Inertia* — **Zenodo DOI [`10.5281/zenodo.25044367`](https://doi.org/10.5281/zenodo.25044367)** · **SSRN [`#7807658`](https://ssrn.com/abstract=7807658)**
- **Executable Companion Notebook (103 Border-County Pairs DiD + CA $100K LLC Lock-In + 1099/HPI Macro)**: [`compbond/us-construction-1099-llc-and-border-county-did`](https://www.kaggle.com/code/compbond/us-construction-1099-llc-and-border-county-did)
- **GitHub Open Replication Archive**: [github.com/compbond/compbond-open-data](https://github.com/compbond/compbond-open-data)
- **Interactive Tools & Zero-Auth Public API / MCP Console**: [compbond.com/developers](https://compbond.com/developers) · [compbond.com/open-data](https://compbond.com/open-data) · [compbond.com/bonds](https://compbond.com/bonds)
- **Companion CompBond Kaggle Datasets (Zero Overlap)**: [149K Insurance Churn & Switching RDD](https://www.kaggle.com/datasets/compbond/us-surety-insurance-switching-rdd-panel) · [50-State Surety & DMV Bond Rules](https://www.kaggle.com/datasets/compbond/us-commercial-surety-bond-dmv-rules-2026) · [Workplace Safety & OSHA Panel](https://www.kaggle.com/datasets/compbond/us-workplace-safety-wages-osha-panel) · [50-State WC/Surety/BLS Flagship](https://www.kaggle.com/datasets/compbond/us-workers-comp-surety-bls-open-data)
- **License**: Creative Commons Attribution-ShareAlike 4.0 (**CC BY-SA 4.0** on Kaggle; upstream tables archived under **CC BY 4.0** on Zenodo & GitHub)

---

## Abstract & Research Scope

This harmonized, **zero-PII macroeconomic and spatial-econometrics panel (`113,106` rows · `186` fully documented columns across `15` clean CSV tables · `5.36 MB`)** unifies seven primary U.S. federal statistical agencies and a 50-state statutory audit into one SQL/DuckDB/pandas-ready database (`state_code`, zero-padded `state_fips`, and 5-digit `county_fips` join keys):

1. **Spatial Border-County Pair Fixed Effects (`103` Contiguous County Pairs × `30` Quarters)**: Pair-matched `qcew_border_counties_2019_2026.csv` (`15,058` rows) and `census_border_county_pairs.csv` spanning `10` major U.S. state borders (`OR-WA`, `ID-WA`, `CA-OR`, `CA-NV`, `AZ-CA`, `NJ-NY`, `NJ-PA`, `DE-NJ`, `ID-OR`, `NV-OR`) for cross-border Difference-in-Differences (DiD) and Synthetic DiD.
2. **14-Year Corporate Legal-Form Evolution (`2010–2023` Census CBP) & 1099 Gig Economy (`2019–2024` Census NES)**: Track how statutory licensing mandates distort organizational choice (`C-Corp`, `S-Corp`, `Partnership/LLC`, `Sole Proprietorship`) across construction, auto dealers, retail, wholesale, and professional services—capturing **California's `$100,000` LLC contractor bond lock-in (`#1/50` lowest LLC share: `2.97%` in NAICS 23 / `2.63%` in NAICS 238 vs. `8.2%` / `7.9%` nationally)** alongside **`3.04M` U.S. 1099 construction nonemployers (`$258.2B` receipts, `+10.5%` since 2019)**.
3. **27-Year Housing Cycle, Firm Births/Deaths & 50-State Institutional Controls (`2000–2026`)**: Combines **FHFA quarterly House Price Indexes (`2000 Q1 – 2026 Q3`, `+218.8%` mean appreciation)**, **BLS BED establishment births & deaths (`14,674` rows)**, **Census Business Formation Statistics (`3,162` rows)**, **Building Permits (`2019–2025`)**, **Census Vintage 2025 population**, and a **37-column 50-state statutory control matrix** (Shavell financial-responsibility regimes, recovery funds, CGL mandates, deposit caps, vehicle taxes, and NCSL professionalism tiers).

---

## File Inventory (`15` Clean CSV Tables · `113,106` Rows · `186` Documented Columns)

| File | Rows | Cols | Time Span | Agency / Scope |
| --- | --: | --: | --- | --- |
| `census_nes_nonemployers_2019_2024.csv` | **18,198** | 9 | 2019–2024 | U.S. Census NES — 1099 nonemployer firms & receipts by NAICS & LFO |
| `qcew_border_counties_2019_2026.csv` | **15,058** | 12 | 2019Q1–2026Q2 | BLS QCEW — Contiguous border-county establishments, employment & wages |
| `bls_bed_construction_flows_2019_2026.csv` | **14,674** | 10 | 2019Q1–2026Q1 | BLS BED — Establishment openings, closings, births & deaths |
| `census_cbp_longitudinal_2010_2023.csv` | **14,261** | 13 | 2010–2023 | U.S. Census CBP — 14-year legal form (`C`/`S`/`P`/LLC/`Z`) & size panel |
| `census_cbp_size_and_payroll_2019_2023.csv` | **12,725** | 12 | 2019–2023 | U.S. Census CBP — 10-NAICS micro/small/large size brackets & payroll |
| `qcew_surety_did_panel_2019_2026.csv` | **10,710** | 17 | 2019Q1–2026Q2 | BLS QCEW — 51-jurisdiction × 30-quarter 7-NAICS DiD/SDID panel |
| `qcew_size_class_q1_2019_2026.csv` | **10,503** | 10 | 2019–2026 Q1 | BLS QCEW — Annual Q1 establishment size classes (`size_code` 1–9) |
| `qcew_state_4digit_2361_2362_2019_2026.csv` | **7,650** | 12 | 2019Q1–2026Q2 | BLS QCEW — 4-digit construction subsectors (`2361`, `2362`, `2381–2383`) |
| `fhfa_state_hpi_quarterly_2000_2026.csv` | **5,457** | 5 | 2000Q1–2026Q3 | FHFA — 27-year quarterly All-Transactions House Price Index |
| `bfs_state_quarterly_2019_2026.csv` | **3,162** | 11 | 2019Q1–2026Q3 | U.S. Census BFS — New business applications (`BA`, `HBA`, `WBA`, `CBA`) |
| `census_bps_state_annual_2019_2025.csv` | **469** | 9 | 2019–2025 | U.S. Census BPS — Annual residential building permits & valuation |
| `census_border_county_pairs.csv` | **103** | 9 | Static | 103 contiguous cross-state border county pairs (10 border segments) |
| `census_state_population_2020_2025.csv` | **51** | 11 | 2020–2025 | U.S. Census Vintage 2025 state resident population estimates |
| `surety_institutional_controls_50states.csv` | **50** | 37 | 2026 Audit | 50-state Shavell regimes, recovery funds, CGL, deposit caps & taxes |
| `gov_consumer_enforcement_claims_panel.csv` | **35** | 9 | 2015–2026 | Audited WA L&I, OR CCB, CA CSLB & CA CMVRC claim/enforcement records |
| `CHECKSUMS.sha256` | — | — | Digests | SHA-256 verification digests for all 15 CSV files |

---

## Quick Start (Python / Kaggle Notebook)

```python
from pathlib import Path
import pandas as pd

BASE = Path("/kaggle/input/datasets/compbond/us-construction-labor-border-county-panel")
if not BASE.exists():
    BASE = Path("/kaggle/input/us-construction-labor-border-county-panel")

cbp = pd.read_csv(BASE / "census_cbp_longitudinal_2010_2023.csv", dtype={"state_fips": str, "naics": str})
c23 = cbp[(cbp["year"] == 2023) & (cbp["naics"] == "23") & (cbp["state_code"] != "DC")]
piv = c23.pivot(index="state_code", columns="lfo", values="estabs_total")
piv["llc_partnership_share_pct"] = 100.0 * piv["P"] / piv["-"]
print("5 Lowest-LLC Construction States (2023):")
print(piv["llc_partnership_share_pct"].sort_values().head(5).round(2))
```

---

## Citation

> **Dataset**: Yang, S. (ORCID: [0009-0006-5709-4716](https://orcid.org/0009-0006-5709-4716)). (2026). *US Construction, 1099 Gig Economy, LLC Legal-Form & 103 Contiguous Border-County Macro Panel (2000-2026)* [Data set]. Zenodo / Kaggle. https://doi.org/10.5281/zenodo.25092659
> **Working Paper**: Yang, S. (2026). *The Political Economy and Optimal Architecture of Statutory Financial Responsibility: Contractors vs. Auto Dealers* [Working paper]. Zenodo / SSRN. https://doi.org/10.5281/zenodo.25046402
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
    parser = argparse.ArgumentParser(description="Publish CompBond Vertical #5 to Kaggle.")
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
        [sys.executable, str(PKG_DIR / "analyze_construction_macro_panel.py"), "--json"],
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

    print("[2/5] Verifying 186/186 column-level schema coverage & cover image...")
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
        "keywords": ["economics", "business", "government", "law", "tabular"],
        "description": description,
        "resources": resources,
    }

    rich_metadata = {
        **base_metadata,
        "expectedUpdateFrequency": "quarterly",
        "userSpecifiedSources": (
            "U.S. Census Bureau (County Business Patterns 2010-2023, Nonemployer Statistics 2019-2024, "
            "Business Formation Statistics 2019-2026, Building Permits Survey 2019-2025, Vintage 2025 Population); "
            "U.S. Bureau of Labor Statistics (QCEW State & Border-County Panels 2019-2026, Business Employment Dynamics 2019-2026); "
            "Federal Housing Finance Agency (All-Transactions State HPI 2000-2026); "
            "CompBond Research Program — Sister Paper B & Paper A (Zenodo DOIs: 10.5281/zenodo.25046402, "
            "10.5281/zenodo.25044367; SSRN #7807738 & #7807658; https://compbond.com/developers)"
        ),
        "image": COVER_IMAGE,
    }

    with tempfile.TemporaryDirectory(prefix="compbond-v5-kaggle-") as tmp:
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
                msg = args.message or "CompBond Vertical #5 refresh: US construction, 1099, LLC & border-county macro panel"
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

        print(f"[5/5] Pushing full scholarly metadata (186 cols + provenance + quarterly + {COVER_IMAGE})...")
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

        print("\nDONE: CompBond Academic Vertical #5 is live on Kaggle.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
