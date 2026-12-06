#!/usr/bin/env python3
"""
CompBond Academic Vertical Package #2 — Kaggle Publisher & Metadata Synchronizer
================================================================================
Publishes and maintains the standalone academic Kaggle dataset:
  `compbond/us-workplace-safety-wages-osha-panel`
  Title: "US Workplace Safety, Wages & OSHA Panel 2019-2026"

Features:
  1. Executes mandatory 7-point academic QA & econometric reproduction script
     (`analyze_workplace_safety_panel.py`) before any upload.
  2. Verifies 100% column-description coverage (88/88 columns across 4 CSVs
     plus 2 companion files = 6 resources).
  3. Supports --dry-run, --create, --metadata-only, and version updates.
  4. Automatically pushes rich Kaggle metadata (`resources`, `userSpecifiedSources`,
     `expectedUpdateFrequency: "quarterly"`, and bespoke `dataset-cover.png`)
     via `kaggle datasets metadata --update` to secure 10.0/10.0 Usability.

Usage:
  python3 scripts/publish_workplace_safety_kaggle.py --dry-run
  python3 scripts/publish_workplace_safety_kaggle.py --create
  python3 scripts/publish_workplace_safety_kaggle.py -m "Q2 2026 BLS QCEW refresh"
  python3 scripts/publish_workplace_safety_kaggle.py --metadata-only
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
PKG_DIR = ROOT / "kaggle-verticals" / "us-workplace-safety-wages-osha-panel"

OWNER = "compbond"
SLUG = "us-workplace-safety-wages-osha-panel"
DATASET_ID = f"{OWNER}/{SLUG}"
TITLE = "US Workplace Safety, Wages & OSHA Panel 2019-2026"
SUBTITLE = "BLS QCEW 51-state wages, 46 NAICS OSHA rates (2021-25) & WC benefit lag"

DATA_FILES = [
    "bls-soii-46-naics-injury-panel-2021-2025.csv",
    "bls-qcew-51-jurisdiction-panel-2019-2026.csv",
    "state-wage-inflation-and-wc-adequacy-2019-2026.csv",
    "oregon-dcbs-wc-rate-ranking-2024.csv",
    "CHECKSUMS.sha256",
]

COVER_IMAGE = "dataset-cover.png"

# Scholarly column-level metadata (all 91 columns across 4 CSVs)
COLUMN_SCHEMAS: dict[str, tuple[str, list[tuple[str, str, str]]]] = {
    "bls-soii-46-naics-injury-panel-2021-2025.csv": (
        "Balanced 5-year panel (2021-2025) of official U.S. Bureau of Labor Statistics Survey of Occupational Injuries and Illnesses (SOII) incidence rates across 46 private-sector NAICS industries spanning 10 supersectors (230 rows x 20 cols). Includes explicit is_leaf_industry hierarchy flag (43 strictly non-overlapping leaves vs. 3 aggregates: 000000, 238, 2381) and enforces OSHA monotonicity (0 <= DAFW <= DART <= TRC) with 1 transparent BLS reliability-suppressed cell (NAICS 238320, 2022 DAFW) preserved as null.",
        [
            ("naics_code", "string", "NAICS industry code (3- to 6-digit, plus '000000' for the U.S. All Private Industry benchmark)."),
            ("is_leaf_industry", "boolean", "True for the 43 strictly non-overlapping leaf NAICS industries; False for aggregate parent codes ('000000' U.S. Benchmark, '238' Specialty Trade Contractors, and '2381' Foundation/Structure/Exterior) to prevent double-counting in cross-industry regressions."),
            ("bls_supersector_code", "string", "3-character BLS SOII supersector code (000, NRM, CON, MFG, TTU, FIA, PBS, EHS, LEH, OTS)."),
            ("supersector_name", "string", "Official BLS supersector title corresponding to bls_supersector_code."),
            ("bls_industry_code", "string", "Zero-padded 6-character BLS industry code embedded in official SOII series identifiers."),
            ("industry_name", "string", "Official NAICS / BLS private-sector industry title."),
            ("mapped_compbond_class_codes", "string", "Semicolon-delimited crosswalk to representative NCCI / state workers' compensation class codes."),
            ("year", "integer", "Calendar survey reference year (2021 through 2025)."),
            ("trc_rate_per_100_fte", "number", "Total Recordable Cases (TRC) of nonfatal occupational injuries and illnesses per 100 full-time equivalent (FTE) workers (200,000 hours)."),
            ("dart_rate_per_100_fte", "number", "Cases with Days Away from Work, Job Transfer, or Restriction (DART) per 100 FTE workers (subset of TRC)."),
            ("dafw_rate_per_100_fte", "number", "Cases with Days Away from Work (DAFW) per 100 FTE workers (subset of DART). Null for 1 BLS-suppressed cell: NAICS 238320 in 2022."),
            ("severity_share_dart_of_trc_pct", "number", "Disabling severity share: (DART / TRC) x 100, measuring the percentage of recordable cases causing lost workdays or job restrictions."),
            ("lost_workday_share_dafw_of_dart_pct", "number", "Lost-workday intensity share: (DAFW / DART) x 100, measuring the percentage of DART cases involving full days away from work. Null where DAFW is suppressed."),
            ("trc_yoy_change_pct", "number", "Year-over-year percentage change in TRC rate relative to year t-1. Null for base year 2021 (46 rows)."),
            ("trc_2021_to_2025_pct_change", "number", "Cumulative 5-year percentage change in TRC rate from 2021 to 2025 (constant across years within each NAICS industry)."),
            ("bls_series_id_trc", "string", "Exact official BLS Public API v1 series ID for TRC (suffix 31100)."),
            ("bls_series_id_dart", "string", "Exact official BLS Public API v1 series ID for DART (suffix 32100)."),
            ("bls_series_id_dafw", "string", "Exact official BLS Public API v1 series ID for DAFW (suffix 33100)."),
            ("provenance_tier", "string", "Data provenance classification ('bls_official_soii')."),
            ("synced_at_iso", "date", "ISO-8601 UTC date when the BLS Public API v1 pull was verified."),
        ],
    ),
    "bls-qcew-51-jurisdiction-panel-2019-2026.csv": (
        "Balanced longitudinal BLS Quarterly Census of Employment and Wages (QCEW) panel covering all 50 U.S. states plus the District of Columbia across 9 periods (finalized annual 2019-2025 + live 2026 Q1 Rev 1 + 2026 Q2; 459 rows x 25 cols). Tracks all-industry covered payroll/wages and NAICS 23 Construction with 40 federal CIPSEA disclosure_code='N' suppressions (17 in 2025, 14 in 2026 Q1 Rev 1, 9 in 2026 Q2) faithfully coded as null.",
        [
            ("state_code", "string", "2-letter USPS jurisdiction postal abbreviation (AL-WY plus DC)."),
            ("state_fips", "string", "Zero-padded 2-digit U.S. Census FIPS code ('01'-'56'); primary geographic join key."),
            ("iso_3166_2", "string", "ISO 3166-2 subdivision identifier ('US-AL' through 'US-WY' and 'US-DC')."),
            ("state_name", "string", "Full official U.S. state or federal district name."),
            ("census_region", "string", "U.S. Census Bureau region (Northeast, Midwest, South, West)."),
            ("census_division", "string", "U.S. Census Bureau 9-level geographic division."),
            ("year", "integer", "Reference calendar year (2019 through 2026)."),
            ("period_type", "string", "Observation frequency ('annual' for 2019-2025; 'quarterly' for 2026 Q1)."),
            ("period_label", "string", "Human-readable reporting period ('2019'-'2025', '2026 Q1', '2026 Q2')."),
            ("total_covered_avg_weekly_wage_usd", "integer", "All-industry total covered State Average Weekly Wage (SAWW) in nominal USD (BLS QCEW NAICS 10, own_code=0)."),
            ("total_covered_yoy_wage_chg_pct", "number", "Year-over-year percentage change in all-industry average weekly wage (reported directly by BLS QCEW)."),
            ("total_covered_employment", "integer", "Annual average (or Q1 March) covered employment across all UI-covered industries."),
            ("total_covered_establishments", "integer", "Total count of UI-covered reporting business establishments."),
            ("total_covered_wages_usd", "integer", "Total covered aggregate wages paid in nominal USD during the reporting period."),
            ("construction_disclosure_suppressed", "boolean", "True when BLS withheld NAICS 23 Construction metrics under federal CIPSEA confidentiality rules (disclosure_code='N'; 40 of 459 rows: 17 in 2025, 14 in 2026 Q1 Rev 1, 9 in 2026 Q2)."),
            ("construction_avg_weekly_wage_usd", "integer", "Private NAICS 23 Construction average weekly wage in nominal USD (null when CIPSEA-suppressed)."),
            ("construction_yoy_wage_chg_pct", "number", "Year-over-year percentage change in NAICS 23 Construction weekly wage (null when CIPSEA-suppressed)."),
            ("construction_employment", "integer", "Private NAICS 23 Construction covered employment (null when CIPSEA-suppressed)."),
            ("construction_establishments", "integer", "Count of private NAICS 23 Construction reporting establishments (always disclosed by BLS)."),
            ("construction_wages_usd", "integer", "Total private NAICS 23 Construction aggregate wages in nominal USD (null when CIPSEA-suppressed)."),
            ("construction_payroll_share_pct", "number", "Construction share of total covered payroll: (construction_wages_usd / total_covered_wages_usd) x 100 (null when suppressed)."),
            ("construction_employment_share_pct", "number", "Construction share of total covered employment: (construction_employment / total_covered_employment) x 100 (null when suppressed)."),
            ("provenance_tier", "string", "Data provenance classification ('bls_official_qcew')."),
            ("synced_at_iso", "date", "ISO-8601 UTC date of BLS QCEW Open Data CSV ingestion."),
            ("source_api_url", "string", "Exact canonical BLS QCEW Open Data API CSV endpoint for reproducibility."),
        ],
    ),
    "state-wage-inflation-and-wc-adequacy-2019-2026.csv": (
        "Regression-ready 51-jurisdiction econometric master cross-section (51 rows x 30 cols) linking 6-year BLS QCEW wage inflation (2019-2025), bonus-free 2026 Q2 and Q1 Rev 1 SAWW, 2024 construction wage premiums (100% disclosed across all 51 jurisdictions), Oregon DCBS CY 2024 premium cost indices, and exact-cent 2026 statutory workers' compensation TTD/PPD benefit ceilings across all three SAWW denominators (n=50 states; DC state-only statutory columns cleanly null).",
        [
            ("state_code", "string", "2-letter USPS jurisdiction postal abbreviation (AL-WY plus DC)."),
            ("state_fips", "string", "Zero-padded 2-digit U.S. Census FIPS code ('01'-'56'); primary geographic join key."),
            ("iso_3166_2", "string", "ISO 3166-2 subdivision identifier ('US-AL' through 'US-WY' and 'US-DC')."),
            ("state_name", "string", "Full official U.S. state or federal district name."),
            ("census_region", "string", "U.S. Census Bureau region (Northeast, Midwest, South, West)."),
            ("census_division", "string", "U.S. Census Bureau 9-level geographic division."),
            ("saww_2019_annual_usd", "integer", "2019 annual all-industry State Average Weekly Wage (SAWW) in nominal USD (BLS QCEW)."),
            ("saww_2025_annual_usd", "integer", "2025 annual all-industry State Average Weekly Wage (SAWW) in nominal USD (BLS QCEW)."),
            ("saww_2026_q1_usd", "integer", "2026 Q1 (Rev 1) all-industry State Average Weekly Wage (SAWW) in nominal USD (captures Q1 financial-sector bonus spikes)."),
            ("saww_2026_q2_usd", "integer", "2026 Q2 all-industry State Average Weekly Wage (SAWW) in nominal USD (bonus-free latest official BLS QCEW release)."),
            ("saww_6yr_cum_growth_pct", "number", "Cumulative 6-year nominal SAWW inflation from 2019 to 2025: ((saww_2025 - saww_2019) / saww_2019) x 100."),
            ("saww_6yr_cagr_pct", "number", "Compound annual growth rate (CAGR %) of nominal SAWW over 2019-2025: ((saww_2025 / saww_2019)^(1/6) - 1) x 100."),
            ("construction_saww_2024_usd", "integer", "2024 annual private NAICS 23 Construction average weekly wage in nominal USD (100% disclosed across all 51 jurisdictions)."),
            ("construction_wage_premium_ratio_2024", "number", "Ratio of 2024 Construction SAWW to 2024 All-Industry SAWW (>1.0 indicates construction wage premium; <1.0 in DC, WA, NY, CA)."),
            ("construction_payroll_share_2024_pct", "number", "2024 NAICS 23 Construction share of total statewide UI-covered payroll (%)."),
            ("construction_emp_share_2024_pct", "number", "2024 NAICS 23 Construction share of total statewide UI-covered employment (%)."),
            ("oregon_dcbs_2024_rank", "integer", "Official Oregon DCBS CY 2024 workers' compensation premium rate rank (1 = highest cost [HI], 51 = lowest [ND])."),
            ("oregon_dcbs_2022_rank", "integer", "Prior biennial Oregon DCBS CY 2022 premium rate rank (1-51)."),
            ("oregon_dcbs_rank_shift_22_24", "integer", "Two-year rank change (rank_2022 - rank_2024; positive values indicate upward movement toward higher relative WC cost)."),
            ("oregon_dcbs_2024_index_usd", "number", "Official Oregon DCBS CY 2024 constant-industry-mix index rate per $100 of payroll in USD (study median = $1.09)."),
            ("oregon_dcbs_pct_median", "integer", "Oregon DCBS CY 2024 index rate expressed as a percentage of the 51-jurisdiction study median ($1.09 = 100)."),
            ("bureau_type", "string", "State workers' compensation rating organization regime ('NCCI' [35], 'Independent Bureau' [11], 'Monopolistic State Fund' [4]; null for DC)."),
            ("compbond_rate_multiplier", "number", "CompBond 2026 normalized state workers' compensation actuarial cost multiplier (1.00 = national baseline; null for DC)."),
            ("wage_base_type", "string", "Statutory indemnity wage-replacement base ('gross_aww' [45 states, incl. RI 62% gross per R.I. Gen. Laws § 28-33-17 eff. 2022] vs 'spendable_after_tax' [5 states: AK, CT, IA, ME, MI]; null for DC)."),
            ("is_monthly_converted", "boolean", "True when a state publishes its statutory benefit ceiling monthly and CompBond converts it to exact weekly equivalents (null for DC)."),
            ("max_weekly_ttd_exact_usd", "number", "Active 2026 statutory maximum weekly Temporary Total Disability (TTD) benefit ceiling in exact USD cents (null for DC)."),
            ("max_weekly_ppd_exact_usd", "number", "Active 2026 statutory maximum weekly Permanent Partial Disability (PPD) benefit ceiling in exact USD cents (null for DC)."),
            ("ttd_to_saww_2025_annual_pct", "number", "Statutory TTD benefit adequacy ratio benchmarked against full-year 2025 annual SAWW: (max_weekly_ttd_exact / saww_2025_annual) x 100 (null for DC)."),
            ("ttd_to_saww_2026_q1_pct", "number", "Statutory TTD benefit adequacy ratio benchmarked against 2026 Q1 Rev 1 SAWW: (max_weekly_ttd_exact / saww_2026_q1) x 100 (null for DC)."),
            ("ttd_to_saww_2026_q2_pct", "number", "Statutory TTD benefit adequacy ratio benchmarked against bonus-free 2026 Q2 SAWW: (max_weekly_ttd_exact / saww_2026_q2) x 100 (50-state median 98.2%; null for DC)."),
        ],
    ),
    "oregon-dcbs-wc-rate-ranking-2024.csv": (
        "Verbatim Table 1 from the Oregon Department of Consumer and Business Services (DCBS) 2024 Workers' Compensation Premium Rate Ranking Summary, Report 440-2083 (51 jurisdictions x 16 cols), providing the standard academic external-validity benchmark for cross-state workers' compensation cost comparisons.",
        [
            ("state_code", "string", "2-letter USPS jurisdiction postal abbreviation (AL-WY plus DC)."),
            ("state_fips", "string", "Zero-padded 2-digit U.S. Census FIPS code ('01'-'56'); primary geographic join key."),
            ("iso_3166_2", "string", "ISO 3166-2 subdivision identifier ('US-AL' through 'US-WY' and 'US-DC')."),
            ("state_name", "string", "Full official U.S. state or federal district name."),
            ("census_region", "string", "U.S. Census Bureau region (Northeast, Midwest, South, West)."),
            ("census_division", "string", "U.S. Census Bureau 9-level geographic division."),
            ("study_year", "integer", "Oregon DCBS biennial publication study year (2024)."),
            ("rank_2024", "integer", "2024 premium cost rank across 51 jurisdictions (1 = highest cost [Hawaii, $2.52], 51 = lowest cost [North Dakota, $0.58])."),
            ("rank_2022", "integer", "2022 biennial study rank for longitudinal comparison (1-51)."),
            ("rank_shift_2022_to_2024", "integer", "Rank shift from 2022 to 2024 (rank_2022 - rank_2024; positive = moved higher in cost ranking)."),
            ("index_rate_per_100_payroll_usd", "number", "Weighted constant-mix manual premium index rate per $100 of payroll in USD across 50 standardized class codes."),
            ("pct_of_study_median", "integer", "Index rate expressed as a percentage of the 51-jurisdiction median rate ($1.09 = 100)."),
            ("study_median_rate_usd", "number", "Constant national study median rate ($1.09 per $100 of payroll in CY 2024)."),
            ("rate_effective_date_iso", "date", "ISO-8601 effective date of the state's underlying manual rate filing used in Oregon DCBS Report 440-2083."),
            ("provenance_tier", "string", "Data provenance classification ('oregon_dcbs_official')."),
            ("source_report_url", "string", "Canonical URL of Oregon DCBS Report 440-2083 PDF."),
        ],
    ),
}

COMPANION_FILE_DESCRIPTIONS = {
    "analyze_workplace_safety_panel.py": (
        "Zero-dependency Python 3.9+ QA auditor and econometric reproduction script. Verifies all 4 SHA-256 checksums, enforces OSHA monotonicity and CIPSEA confidentiality invariants, and reproduces every correlation, OLS regression, Student-t p-value, Welch t-test, and regional/institutional table reported in this Data Descriptor."
    ),
    "CHECKSUMS.sha256": (
        "Cryptographic SHA-256 verification digests for all four CSV tables in this dataset release."
    ),
}


def find_kaggle_bin() -> str:
    for candidate in (shutil.which("kaggle"), str(Path.home() / ".local" / "bin" / "kaggle")):
        if candidate and Path(candidate).exists():
            return candidate
    raise RuntimeError("kaggle CLI not found. Install via: uv tool install --python 3.12 --with six kaggle")


def verify_column_coverage() -> None:
    """Guarantee that COLUMN_SCHEMAS matches every single CSV header 1-to-1 in exact order."""
    total_cols = 0
    for fname, (_fdesc, fields) in COLUMN_SCHEMAS.items():
        with (PKG_DIR / fname).open("r", encoding="utf-8", newline="") as f:
            actual_cols = next(csv.reader(f))
        declared_cols = [c[0] for c in fields]
        if actual_cols != declared_cols:
            raise ValueError(
                f"Schema mismatch for {fname}:\n  actual  ={actual_cols}\n  declared={declared_cols}"
            )
        total_cols += len(actual_cols)
    print(f"  Verified 100% column schema parity: {total_cols}/{total_cols} columns across 4 CSVs.")


def build_resources_meta() -> list[dict]:
    resources: list[dict] = []
    for fname in DATA_FILES:
        if fname in COLUMN_SCHEMAS:
            fdesc, fields = COLUMN_SCHEMAS[fname]
            resources.append({
                "path": fname,
                "description": fdesc,
                "schema": {
                    "fields": [
                        {"name": col_name, "type": col_type, "description": col_desc}
                        for col_name, col_type, col_desc in fields
                    ]
                },
            })
        else:
            resources.append({
                "path": fname,
                "description": COMPANION_FILE_DESCRIPTIONS[fname],
            })
    return resources


def build_description() -> str:
    return """# US Workplace Safety, Wages & OSHA Injury Panel (2019–2026)

- **Companion Open Data Portal & Interactive Explorers**: [https://compbond.com/open-data](https://compbond.com/open-data)
- **Permanent Zenodo Concept DOI (Parent Archive)**: `10.5281/zenodo.24745495` ([https://doi.org/10.5281/zenodo.24745495](https://doi.org/10.5281/zenodo.24745495))
- **Zenodo v2 Release Archive (`v2026.12.4`)**: `10.5281/zenodo.24822180` ([https://zenodo.org/records/24822180](https://zenodo.org/records/24822180))
- **Executable Companion Kaggle Notebook (4 CAVS 2.0 Plates · 8 Empirical Panels & Full QA/Econometrics)**: [compbond/us-workplace-safety-wages-osha-econometrics](https://www.kaggle.com/code/compbond/us-workplace-safety-wages-osha-econometrics)
- **GitHub Source & Zero-Dependency CLI Script (`analyze_workplace_safety_panel.py`)**: [https://github.com/compbond/compbond-open-data](https://github.com/compbond/compbond-open-data)
- **Flagship Companion Dataset on Kaggle (10-Table Master Suite)**: [compbond/us-workers-comp-surety-bls-open-data](https://www.kaggle.com/datasets/compbond/us-workers-comp-surety-bls-open-data)
- **License**: Creative Commons Attribution-ShareAlike 4.0 (**CC BY-SA 4.0** on Kaggle; canonical upstream tables archived under **CC BY 4.0** on Zenodo & GitHub)

---

## Abstract & Research Scope

This research-grade relational dataset suite unites **four harmonized relational, SHA-256 verified CSV tables (791 observations · 91 documented columns)** paired with an **executable 4-plate (8-panel) CAVS 2.0 Kaggle replication notebook** (`compbond/us-workplace-safety-wages-osha-econometrics`) and a zero-dependency Python reproduction script (`analyze_workplace_safety_panel.py` on GitHub), designed for empirical work in **labor economics, occupational epidemiology, public health, actuarial science, and regional wage inequality**.

Specifically, the panel integrates:
1. **Industry-Level Occupational Safety (`2021–2025`, 46 NAICS × 5 years = 230 rows × 20 cols)** pulled directly from the official U.S. Bureau of Labor Statistics **Survey of Occupational Injuries and Illnesses (BLS SOII Public API v1)** across 10 private-sector supersectors, capturing Total Recordable Cases (`TRC`), Days Away / Restricted / Transfer (`DART`), Days Away From Work (`DAFW`), derived disabling severity shares (`DART / TRC`), lost-workday shares (`DAFW / DART`), explicit **`is_leaf_industry`** hierarchy flags (`43` non-overlapping leaves vs. `3` aggregate parents), and NCCI class-code crosswalks.
2. **State-Level Longitudinal Wages & Construction Labor Markets (`2019–2026 Q2`, 51 jurisdictions × 9 periods = 459 rows × 25 cols)** from the official **BLS Quarterly Census of Employment and Wages (QCEW)** (synchronized to the December 2026 BLS QCEW `2026 Q2` & `2026 Q1 Rev 1` release; **0** live upstream `.gov` discrepancies), preserving federal CIPSEA confidentiality suppressions (`disclosure_code = 'N'`, 40 cells) explicitly as `null`.
3. **Econometric Master Cross-Section (`51 jurisdictions × 30 cols`)** combining 6-year nominal wage inflation (`2019–2025` cumulative growth & CAGR), **triple SAWW benchmarks (`2025 Annual`, `2026 Q1 Rev 1`, and bonus-free `2026 Q2`)**, 2024 construction wage premiums (100% disclosed across all 51 jurisdictions), official **Oregon DCBS CY 2024** constant-mix workers' compensation cost rankings, institutional rating regimes (`NCCI`, `Independent Bureau`, `Monopolistic State Fund`), statutory wage bases (`gross_aww` vs `spendable_after_tax`), and exact-cent 2026 TTD/PPD statutory disability ceilings (all three adequacy ratios computed symmetrically from exact-cent statutory maximums).
4. **External Validity Benchmark (`51 jurisdictions × 16 cols`)** reproducing verbatim Table 1 of **Oregon DCBS Report 440-2083 (CY 2024)**.

Every geographic record includes standardized **2-digit U.S. Census FIPS (`01`–`56`)**, **ISO 3166-2 (`US-AL`–`US-WY`, `US-DC`)**, and **Census Region / Division** keys for frictionless SQL, DuckDB, Python (`pandas`/`polars`), or R (`tidyverse`) joins.

---

## File Inventory (4 CSV Tables · 791 Rows · 91 Documented Columns)

| File | Rows | Cols | Primary Key | Scope & Official Provenance |
| --- | --: | --: | --- | --- |
| `bls-soii-46-naics-injury-panel-2021-2025.csv` | 230 | 20 | `(naics_code, year)` | 46 private-sector NAICS industries × 5 yrs (2021–2025), BLS SOII API v1 (`is_leaf_industry` + `DAFW ≤ DART ≤ TRC` verified) |
| `bls-qcew-51-jurisdiction-panel-2019-2026.csv` | 459 | 25 | `(state_fips, period_label)` | Balanced 50 states + DC × 9 periods (2019–2025 annual + live 2026 Q1 Rev 1 + 2026 Q2), BLS QCEW Open Data APIs |
| `state-wage-inflation-and-wc-adequacy-2019-2026.csv` | 51 | 30 | `state_fips` | Regression-ready cross-section: 6-yr SAWW growth, 2024 construction wage premium, DCBS index & exact-cent triple 2026 TTD adequacy |
| `oregon-dcbs-wc-rate-ranking-2024.csv` | 51 | 16 | `state_fips` | Verbatim Table 1 of Oregon DCBS Report 440-2083 (CY 2024 & CY 2022 constant-mix rankings) |
| `CHECKSUMS.sha256` | — | — | Hashes | SHA-256 verification digests for all four CSV tables |

---

## Key Empirical Findings & Peer-Review Robustness (`analyze_workplace_safety_panel.py`)

### 1. Occupational Frequency–Severity Coupling & Panel Fixed-Effects Safety Trend (`2021–2025`)
- Across the 45 non-benchmark private industries, **37 improved**, **2 remained flat**, and only **6 deteriorated** between 2021 and 2025 (U.S. All Private benchmark `TRC` fell **-14.8%**, from `2.7` to `2.3` per 100 FTE).
- **Statistically significant frequency–severity coupling (robust to NAICS de-nesting, HC3 SEs & outlier removal)**:
  - All 45 private NAICS: **Pearson `r = +0.3956`** (`OLS p = 0.0072`, `HC3 p = 0.0061`, `Spearman ρ = +0.3221`, `95% bootstrap CI [+0.034, +0.633]`).
  - Strictly non-overlapping leaves (`is_leaf_industry = true`, `n = 43`, excluding nested parent aggregates `238` & `2381`): **`r = +0.3973`**, **`HC3 t = +2.894` (`p = 0.0061`)**.
  - Leave-3-out sensitivity (`n = 40`, additionally dropping Couriers `492`, Air Transportation `481`, and Hospitals `6221`): **`r = +0.3364`**, **`HC3 t = +2.232` (`p = 0.0316`)**.
- **Within-Industry Panel Fixed-Effects Trend (`N = 215`, `G = 43` non-overlapping clusters, Arellano cluster-robust SEs)**:
  - Secular decline of **`-0.1826` TRC cases/100 FTE per year** (`cluster SE = 0.0395`, `t = -4.623`, **`p = 3.59e-05`**) and **`-0.1428` DART cases/100 FTE per year** (`cluster SE = 0.0369`, `t = -3.866`, **`p = 3.77e-04`**).
- **Logistics & Aviation Dominance**: **Trade, Transportation & Utilities (`TTU`, `n = 10`)** averages a **74.9%** disabling severity share (`DART / TRC`), led by **Warehousing & Storage (`NAICS 493`: 86.7%)**, **Air Transportation (`481`: 84.8%)**, and **Couriers & Messengers (`492`: 84.7%, highest 2025 TRC at `8.5`, surging `+19.7%` since 2021)**. By contrast, **General Hospitals (`6221`)** post high frequency (`TRC = 4.9`) yet only **38.8%** `DART / TRC`. See also [2021–2025 Workplace Injury Study](https://compbond.com/reports/us-workplace-injury-rates-bls-soii).

### 2. Post-2019 State Wage Inflation & Absence of Inter-State β-Convergence (`n = 51`, 2019–2025)
- Mean nominal SAWW across all 51 jurisdictions climbed **+32.92%** (`$1,059.9/wk` → `$1,408.1/wk`, **+4.85% CAGR**), rising to `$1,512.9/wk` in `2026 Q1` (Rev 1).
- **No statistically significant neoclassical β-convergence**: Regressing 6-year cumulative SAWW growth on `ln(SAWW_2019)` yields **`r = -0.1059`**, **`ρ = -0.1741`**, slope `-2.53`, `t = -0.746`, **`p = 0.4594`**. High-wage **Washington (`WA`, +43.27%)** led alongside Mountain West & Sunbelt migration hubs (`ID +41.01%`, `FL +40.60%`, `MT +40.09%`, `ME +39.47%`), whereas energy states lagged (`ND +25.00%`, `OK +26.95%`, `WY +27.42%`, `LA +27.95%`, `NJ +28.11%`).
- **Regional Dispersion**: Census **West** led at **+35.76%** (`5.22%` CAGR), followed by **Northeast** (`+32.92%`), **South** (`+32.32%`), and **Midwest** (`+30.68%`, `4.56%` CAGR).

### 3. Steep Inverse Construction Wage Premium (`n = 51` & `n = 50` excl. DC, CY 2024)
- Private NAICS 23 Construction pays a median **1.151×** premium over all-industry wages (`46` jurisdictions `> 1.0×`, `1` exactly `1.000×` [`CT`], and `4` `< 1.0×`: `DC 0.763×`, `WA 0.901×`, `NY 0.936×`, `CA 0.971×`).
- **Highly robust inverse wage-level slope**: **`r = -0.7442`** (`ρ = -0.5889`, `OLS p = 3.88e-10`, **`HC3 t = -11.521, p = 1.49e-15`**) across all 51 jurisdictions; **excluding DC's extreme leverage (`n = 50` states)**, the inverse slope remains overwhelming at **`r = -0.6583`** (`HC3 t = -7.525, p = 1.16e-09`, `95% bootstrap CI [-0.829, -0.421]`).

### 4. Policy Institutions — Not Macroeconomics — Drive Workers' Comp Benefit Adequacy (`n = 50` States)
- **External Convergent Validity**: CompBond's 2026 state cost multiplier correlates strongly with official Oregon DCBS CY 2024 index rates (**`r = +0.8269`**, **midrank Spearman `ρ = +0.8472`**, **OLS `R² = 0.6838`**, `HC3 p = 4.36e-09`, `95% boot CI [+0.719, +0.918]`) ([2026 50-State Cost Index 2.0](https://compbond.com/reports/2026-us-workers-comp-surety-index)).
- **Macroeconomic Orthogonality (Bivariate & Multivariate OLS, `VIF = 1.07–1.39`)**: Active 2026 TTD replacement adequacy (`ttd_to_saww_2025_annual_pct`, spanning **57.0% in Georgia** to **199.1% in Iowa**, median **98.0%**) is orthogonal to 6-year wage inflation (`r = +0.0900, p = 0.5342`), absolute 2025 SAWW (`r = +0.0036, p = 0.9800`), and Oregon DCBS premium cost (`r = +0.0412, p = 0.7763`), even after excluding Iowa (`n = 49, r = +0.1736, p = 0.2329`) or controlling simultaneously in multivariate OLS (`R² = 0.2231`, all macro HC3 `p > 0.35`) ([2026 Benefit Adequacy Study](https://compbond.com/reports/workers-comp-benefit-adequacy-2026)).
- **Institutional Rating Regime Divergence (Directional Pattern & Power Caveat)**:
  - **Monopolistic State Funds** (`ND, OH, WA, WY`, `n = 4`): lowest mean Oregon DCBS cost (**`$0.98`**) paired with the highest mean TTD cap (**`$1,623.83/wk`**) and highest adequacy (**`112.0%`**, median `113.2%`).
  - **Independent Rating Bureaus** (`CA, DE, IN, MA, MI, MN, NC, NJ, NY, PA, WI`, `n = 11`): highest mean Oregon DCBS cost (**`$1.30`**) paired with the lowest mean TTD adequacy (**`89.2%`**, median `94.6%`).
  - **NCCI States** (`n = 35`): intermediate mean cost (**`$1.09`**) and **`102.6%`** mean adequacy (median `98.0%`). *Statistical power note*: Non-parametric Kruskal–Wallis omnibus test across all 3 regimes yields `H = 3.917, df = 2, p = 0.1411` due to small `n = 4` monopolistic sample size.
- **Spendable-Earnings vs. Gross-AWW States**: The 5 spendable-after-tax states (`AK, CT, IA, ME, MI`, after correcting `RI` to 62% gross AWW per `R.I. Gen. Laws § 28-33-17` eff. Jan. 1, 2022) average **124.88%** TTD adequacy vs. **97.66%** for the 45 gross-AWW states (`+27.22 pp` descriptive gap; **non-parametric Mann–Whitney `U = 164.0, z = +1.666, p_asymp = 0.0958, p_exact = 0.0987`** — marginal directional pattern driven by small `n = 5` sample size and Iowa's 200%-SAWW statutory ceiling; excluding Iowa yields `106.33% vs. 97.66%`).
- **Q1 Bonus Seasonality vs. Bonus-Free 2026 Q2 (`2026 Q1 Rev 1` & `2026 Q2`)**: Comparing `2026 Q1` against full-year `2025` SAWW reveals a median **+6.23%** Q1 seasonal jump—spiking **+22.84% in New York** (`$1,922` → `$2,361`, shifting apparent TTD adequacy by `12.4 pp`), **+18.80% in Connecticut** (`16.1 pp`), and **+14.18% in Massachusetts** (`13.0 pp`). In bonus-free **`2026 Q2`** (51-jurisdiction mean `$1,402.0`, US national `$1,500`, `+4.5% YoY`), the 50-state median TTD adequacy rebounds to **`98.2%`** (`57.4%` GA to `201.4%` IA), matching the full-year 2025 annual baseline (`98.0%`). Providing all three denominators side-by-side prevents Wall Street / Q1 bonus bias in cross-state studies.

---

## Methodological & Missing-Data Transparency

1. **BLS SOII Suppression (`1 / 230` cells = `0.43%`)**: Official BLS series `ISUCON23832033100` (NAICS `238320`, Painting and Wall Covering Contractors) omits calendar year `2022` DAFW under BLS relative-standard-error publication thresholds. It is preserved strictly as `null` (never imputed), alongside its derived `lost_workday_share_dafw_of_dart_pct`.
2. **NAICS Hierarchy Nesting (`is_leaf_industry`)**: Table 1 includes `000000` (All Private Benchmark) and two parent construction aggregates (`238` Specialty Trade Contractors and `2381` Foundation/Structure/Exterior) alongside 43 non-overlapping leaf industries. Filter `is_leaf_industry == True` before computing cross-industry means or panel regressions.
3. **BLS QCEW CIPSEA Confidentiality (`40 / 459` rows = `8.71%`)**: Where BLS QCEW suppresses NAICS 23 Construction totals (`disclosure_code = 'N'`: 17 rows in `2025`, 14 rows in `2026 Q1 Rev 1`, 9 rows in `2026 Q2`), `construction_disclosure_suppressed` is `true` and all 6 dependent construction columns are coded `null`. All 51 jurisdictions are 100% disclosed in calendar year `2024` (used in the cross-section table).
4. **Annual vs. Quarterly Flow-Variable Warning (`Table 2`)**: Rows with `period_type == 'annual'` (`2019–2025`) report **52-week aggregate wages** (`total_covered_wages_usd`, `construction_wages_usd`) and annual average employment, whereas `period_type == 'quarterly'` (`2026 Q1`, `2026 Q2`) reports **13-week quarterly aggregate wages** and Month-3 employment (`month3_emplvl`). Weekly wage rates (`*_avg_weekly_wage_usd`) and percentage shares are directly comparable; never sum raw `*_wages_usd` flow totals across `annual` and `quarterly` rows without annualizing (`× 4`).
5. **District of Columbia (`DC`)**: Included in all 51-jurisdiction BLS QCEW and Oregon DCBS tables (`state_fips = '11'`); the 8 50-state-only statutory workers' compensation columns in `state-wage-inflation-and-wc-adequacy-2019-2026.csv` are explicitly `null` for `DC`.

---

## Quick Start (Python / Kaggle Notebook)

```python
from pathlib import Path
import pandas as pd
from scipy import stats

BASE = Path("/kaggle/input/datasets/compbond/us-workplace-safety-wages-osha-panel")
if not BASE.exists():
    BASE = Path("/kaggle/input/us-workplace-safety-wages-osha-panel")

soii = pd.read_csv(BASE / "bls-soii-46-naics-injury-panel-2021-2025.csv", dtype={"naics_code": str})
qcew = pd.read_csv(BASE / "bls-qcew-51-jurisdiction-panel-2019-2026.csv", dtype={"state_fips": str})
cs   = pd.read_csv(BASE / "state-wage-inflation-and-wc-adequacy-2019-2026.csv", dtype={"state_fips": str})

# 1. Frequency vs. disabling severity share across 45 private NAICS industries (2025)
s25 = soii[(soii["year"] == 2025) & (soii["naics_code"] != "000000")]
r_sev, p_sev = stats.pearsonr(s25["trc_rate_per_100_fte"], s25["severity_share_dart_of_trc_pct"])
print(f"2025 Frequency-Severity Coupling (n={len(s25)}): r={r_sev:.4f}, p={p_sev:.4f}")

# 2. Inverse Construction Wage Premium across all 51 jurisdictions (2024)
r_con, p_con = stats.pearsonr(cs["saww_2025_annual_usd"], cs["construction_wage_premium_ratio_2024"])
print(f"Construction Premium vs SAWW (n={len(cs)}): r={r_con:.4f}, p={p_con:.2e}")

# 3. Institutional Rating Regime comparison across 50 states
states = cs[cs["state_code"] != "DC"]
print(states.groupby("bureau_type")[["oregon_dcbs_2024_index_usd", "max_weekly_ttd_exact_usd", "ttd_to_saww_2025_annual_pct"]].mean().round(2))
```

Or fork the official **4-plate (8-panel) CAVS 2.0 executable replication notebook**: [US Workplace Safety, Wages & OSHA Econometrics](https://www.kaggle.com/code/compbond/us-workplace-safety-wages-osha-econometrics).

---

## Citation

> Yang, S. (ORCID: [0009-0006-5709-4716](https://orcid.org/0009-0006-5709-4716)), & CompBond Research Desk (Prepflora Ltd). (2026). *US Workplace Safety, Wages & OSHA Injury Panel (2019–2026): Longitudinal BLS QCEW/SOII, Construction Wage Premiums, Oregon DCBS & Statutory Benefit Adequacy* [Data set]. Kaggle / Zenodo. https://doi.org/10.5281/zenodo.24745495 (v2 Archive: https://doi.org/10.5281/zenodo.24822180)
"""


def wait_until_ready(kaggle_bin: str, env: dict[str, str], max_polls: int = 30) -> bool:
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
            print(f"  WARNING: Kaggle ingestion failed with status=error", file=sys.stderr)
            return False
        time.sleep(3)
    print("  WARNING: Timed out waiting for Kaggle status=ready.", file=sys.stderr)
    return False


def main() -> int:
    parser = argparse.ArgumentParser(description="Publish CompBond Vertical #2 to Kaggle.")
    parser.add_argument("--create", action="store_true", help="Create the brand-new public Kaggle dataset.")
    parser.add_argument("--metadata-only", action="store_true", help="Push metadata + cover image only.")
    parser.add_argument("--dry-run", action="store_true", help="Validate everything without uploading.")
    parser.add_argument("-m", "--message", default="", help="Version notes when updating an existing dataset.")
    args = parser.parse_args()

    # Validate title/subtitle/slug lengths up front against Kaggle CLI constraints
    assert 6 <= len(SLUG) <= 50, f"Slug length out of range: {len(SLUG)}"
    assert 6 <= len(TITLE) <= 50, f"Title length out of range: {len(TITLE)}"
    assert 20 <= len(SUBTITLE) <= 80, f"Subtitle length out of range: {len(SUBTITLE)}"

    print("[1/5] Running 7-point academic QA & econometric auditor...")
    qa_proc = subprocess.run(
        [sys.executable, str(PKG_DIR / "analyze_workplace_safety_panel.py"), "--json"],
        capture_output=True,
        text=True,
    )
    if qa_proc.returncode != 0:
        print(qa_proc.stdout)
        print(qa_proc.stderr, file=sys.stderr)
        return qa_proc.returncode
    qa_payload = json.loads(qa_proc.stdout)
    assert qa_payload["qa"]["passed"] is True
    print(f"  QA PASS: {qa_payload['qa']['total_rows']} rows, {qa_payload['qa']['total_columns']} cols, SHA-256 {qa_payload['qa']['sha256_verified']}.")

    print("[2/5] Verifying 91/91 column-level schema coverage & cover image...")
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
        "keywords": ["economics", "business", "government", "tabular", "public health"],
        "description": description,
        "resources": resources,
    }

    rich_metadata = {
        **base_metadata,
        "expectedUpdateFrequency": "quarterly",
        "userSpecifiedSources": (
            "U.S. Bureau of Labor Statistics (SOII Public API v1 & QCEW Open Data APIs), "
            "Oregon DCBS Workers' Compensation Premium Rate Ranking Report 440-2083 (CY 2024), "
            "U.S. State Workers' Compensation Commissions & Statutory Benefit Schedules, "
            "CompBond Open Data (Zenodo Concept DOI: 10.5281/zenodo.24745495, "
            "v2 DOI: 10.5281/zenodo.24822180, https://compbond.com/open-data)"
        ),
        "image": COVER_IMAGE,
    }

    with tempfile.TemporaryDirectory(prefix="compbond-v2-kaggle-") as tmp:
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

        # Separate metadata staging folder includes cover image so cover PNG is uploaded
        # exclusively to Kaggle's cover-image slot (not as an extra downloadable data file)
        shutil.copy2(cover_path, stage_meta / COVER_IMAGE)
        (stage_meta / "dataset-metadata.json").write_text(
            json.dumps(rich_metadata, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

        print("[3/5] Staging summary:")
        print(f"  Dataset ID  : {DATASET_ID}")
        print(f"  Title       : {TITLE} ({len(TITLE)} chars)")
        print(f"  Subtitle    : {SUBTITLE} ({len(SUBTITLE)} chars)")
        print(f"  Data files  : {len(DATA_FILES)} ({', '.join(DATA_FILES)})")
        print(f"  Resources   : {len(resources)} files / {sum(len(r.get('schema', {}).get('fields', [])) for r in resources)} documented columns")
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
                msg = args.message or "CompBond Vertical #2 refresh: 46 NAICS SOII + 51-state QCEW + Oregon DCBS + 2026 TTD adequacy"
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

        print(f"[5/5] Pushing full scholarly metadata (91 cols + provenance + quarterly + {COVER_IMAGE})...")
        meta_proc = subprocess.run(
            [kaggle_bin, "datasets", "metadata", "--update", "-p", str(stage_meta), DATASET_ID],
            env=env,
        )
        if meta_proc.returncode != 0:
            return meta_proc.returncode

        # Verify live metadata & Usability Rating
        verify_dir = Path(tmp) / "verify"
        verify_dir.mkdir()
        time.sleep(2)
        subprocess.run([kaggle_bin, "datasets", "metadata", "-p", str(verify_dir), DATASET_ID], env=env, check=False)
        dl_meta = verify_dir / "dataset-metadata.json"
        if dl_meta.exists():
            info = json.loads(dl_meta.read_text(encoding="utf-8")).get("info", {})
            print(f"\nLIVE VERIFICATION:")
            print(f"  URL             : https://www.kaggle.com/datasets/{DATASET_ID}")
            print(f"  usabilityRating : {info.get('usabilityRating')}")
            print(f"  expectedUpdate  : {info.get('expectedUpdateFrequency')}")
            print(f"  keywords        : {info.get('keywords')}")
            print(f"  licenses        : {info.get('licenses')}")
            print(f"  sources_set     : {bool(info.get('userSpecifiedSources'))}")

        print("\nDONE: CompBond Academic Vertical #2 is live on Kaggle.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
