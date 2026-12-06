#!/usr/bin/env python3
"""
CompBond Academic Vertical Package #3 — Kaggle Publisher & Metadata Synchronizer
================================================================================
Publishes and maintains the standalone academic Kaggle dataset:
  `compbond/us-commercial-surety-bond-dmv-rules-2026`
  Title: "US Surety Bond, Contractor & DMV Title Data 2026" (48 chars)

Features:
  1. Executes mandatory 8-point academic QA & empirical analyzer
     (`analyze_surety_regulatory_panel.py --json`) before any upload.
  2. Verifies 100% column-description coverage (106/106 columns across 4 CSVs
     plus CHECKSUMS.sha256 = 5 resources).
  3. Keeps non-tabular files (.py / .md) outside the Kaggle staging payload
     so Kaggle computes 10.0/10.0 tabular Usability cleanly.
  4. Supports --dry-run, --create, --metadata-only, and version updates, pushing
     full schema metadata, provenance, quarterly cadence, and CAVS 2.0 cover PNG.

Usage:
  python3 scripts/publish_surety_regulatory_kaggle.py --dry-run
  python3 scripts/publish_surety_regulatory_kaggle.py --create
  python3 scripts/publish_surety_regulatory_kaggle.py --metadata-only
  python3 scripts/publish_surety_regulatory_kaggle.py -m "Q1 2027 statutory refresh"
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
PKG_DIR = ROOT / "kaggle-verticals" / "us-commercial-surety-bond-dmv-rules-2026"

OWNER = "compbond"
SLUG = "us-commercial-surety-bond-dmv-rules-2026"
DATASET_ID = f"{OWNER}/{SLUG}"
TITLE = "US Surety Bond, Contractor & DMV Title Data 2026"
SUBTITLE = "50-state contractor, auto dealer, bonded title DMV & federal surety statutes"

DATA_FILES = [
    "state-contractor-license-bonds-2026.csv",
    "state-auto-dealer-bonds-dmv-2026.csv",
    "state-dmv-bonded-title-rules-2026.csv",
    "federal-commercial-surety-statutes-2026.csv",
    "CHECKSUMS.sha256",
]

COVER_IMAGE = "dataset-cover.png"

# Complete 106/106 column-level metadata across all 4 1NF CSV tables
COLUMN_SCHEMAS: dict[str, tuple[str, list[tuple[str, str, str]]]] = {
    "state-contractor-license-bonds-2026.csv": (
        "Comprehensive 50-state statutory & operational registry of U.S. construction contractor license surety bonds (50 rows x 31 cols, joined on 2-digit Census FIPS). Covers governance scope (Statewide / Threshold-Based / Trade or Local), entry/minimum/maximum statutory penal sums (with Delaware's 6% non-resident contract formula transparently coded via is_percentage_based_bond=true and null fixed-USD columns), prime vs. subprime annual underwriting estimates, filing digitization channels, cancellation notice windows, non-resident tax bond rules, special add-on mandates (e.g., CA $100k LLC Worker Bond), and 4-step compliance workflows.",
        [
            ("state_code", "string", "2-letter USPS state postal abbreviation (AL-WY)."),
            ("state_fips", "string", "Zero-padded 2-digit U.S. Census FIPS code ('01'-'56'); primary geographic join key."),
            ("iso_3166_2", "string", "ISO 3166-2 subdivision identifier ('US-AL' through 'US-WY')."),
            ("state_name", "string", "Official U.S. state name."),
            ("census_region", "string", "U.S. Census Bureau region (Northeast, Midwest, South, West)."),
            ("census_division", "string", "U.S. Census Bureau 9-level geographic division."),
            ("contractor_scope", "string", "Primary contractor bonding governance model: 'Statewide' (12), 'Threshold-Based' (10), or 'Trade / Local' (28)."),
            ("contractor_is_tiered", "boolean", "True when statutory bond amounts vary by license classification, project revenue volume, or municipal tier."),
            ("is_percentage_based_bond", "boolean", "True for Delaware (6% of contract value for non-resident contractors on contracts >=$20,000), where fixed-USD bond amount columns are coded null."),
            ("contractor_bond_baseline_usd", "integer", "Representative entry-tier statutory contractor surety bond penal sum in USD (null for DE percentage formula; $175,000 Limited working-capital substitution floor for NC)."),
            ("contractor_bond_min_usd", "integer", "Minimum statutory fixed-USD contractor license bond tier in the state (null for DE percentage formula)."),
            ("contractor_bond_max_usd", "integer", "Maximum statutory fixed-USD contractor license bond ceiling in the state, reaching $1,000,000 in NC and $500,000 in NV (null for DE percentage formula)."),
            ("contractor_bond_spread_usd", "integer", "Statutory tier spread (contractor_bond_max_usd - contractor_bond_min_usd) in USD (null for DE)."),
            ("estimated_prime_annual_premium_usd", "number", "Estimated annual surety premium in USD at a 1.0% prime credit underwriting benchmark (700+ FICO; null for DE)."),
            ("estimated_subprime_annual_premium_usd", "number", "Estimated annual surety premium in USD at a 7.5% subprime credit underwriting benchmark (<620 FICO; null for DE)."),
            ("filing_channel_type", "string", "Dominant surety bond submission channel: 'electronic' (11 states), 'hybrid' (15 states), or 'mail_or_in_person' (24 states)."),
            ("cancellation_notice_days", "integer", "Explicit statutory written cancellation notice window in days (30 or 60) where fixed by statute; null when bond release is tied to tax clearance or financial filing."),
            ("has_nonresident_tax_bond", "boolean", "True when the state imposes a documented out-of-state / non-resident contractor tax or withholding surety bond mandate (17 states)."),
            ("has_municipal_addon_bonds", "boolean", "True when major cities, counties, or right-of-way permit offices require separate municipal contractor bonds (39 states)."),
            ("contractor_statute", "string", "Primary state statutory or municipal code citation governing contractor surety bonding."),
            ("contractor_board", "string", "Primary state contractor licensing board or representative municipal permitting authority."),
            ("bond_tiers_detail", "string", "Detailed breakdown of statutory bond dollar tiers across residential, commercial, specialty, and financial-threshold classes."),
            ("special_addon_bonds_detail", "string", "State-specific supplementary surety obligations (such as California's $100,000 LLC Employee/Worker Bond, Nevada Pool Consumer Protection Bond, or Arizona Recovery Fund)."),
            ("filing_system_detail", "string", "Operational bond submission system, official form number, and filing destination."),
            ("claim_and_cancellation_rule", "string", "Statutory claim coverage scope, claimant priority, cancellation notice wording, and license-suspension/disgorgement consequences."),
            ("local_rejection_trap", "string", "Most frequent real-world underwriting or licensing rejection risk observed in the state."),
            ("compliance_workflow_summary", "string", "Pipe-delimited 4-step operational checklist for executing and filing a compliant contractor license bond."),
            ("contractor_board_url", "string", "Official state licensing board or municipal authority URL."),
            ("provenance_tier", "string", "Data provenance classification ('statutory_exact')."),
            ("last_verified_iso", "date", "ISO-8601 date of last statutory and agency verification (2026-12-04)."),
            ("canonical_url", "string", "Canonical CompBond state contractor license bond reference guide URL."),
        ],
    ),
    "state-auto-dealer-bonds-dmv-2026.csv": (
        "Comprehensive 50-state DMV and Department of Revenue auto dealer surety bond dataset (50 rows x 28 cols, joined on 2-digit Census FIPS). Captures retail, used, wholesale, and motorcycle penal sum tiers ($5,000 to $300,000), exact official state DMV bond form numbers, bond continuity vs. license renewal cycles (annual/biennial/triennial), mandatory pre-licensing education courses, dealer/garage liability insurance mandates, underwriting pitfalls, and 4-step licensing checklists.",
        [
            ("state_code", "string", "2-letter USPS state postal abbreviation (AL-WY)."),
            ("state_fips", "string", "Zero-padded 2-digit U.S. Census FIPS code ('01'-'56'); primary geographic join key."),
            ("iso_3166_2", "string", "ISO 3166-2 subdivision identifier ('US-AL' through 'US-WY')."),
            ("state_name", "string", "Official U.S. state name."),
            ("census_region", "string", "U.S. Census Bureau region (Northeast, Midwest, South, West)."),
            ("census_division", "string", "U.S. Census Bureau 9-level geographic division."),
            ("dealer_bond_baseline_usd", "integer", "Standard retail motor vehicle dealer surety bond penal sum in USD (50-state median $50,000; range $10,000 NJ to $100,000 AZ/HI/NV)."),
            ("dealer_bond_min_usd", "integer", "Lowest statutory auto/powersports/wholesale dealer bond tier in the state in USD."),
            ("dealer_bond_max_usd", "integer", "Highest statutory auto dealer bond ceiling in the state in USD (up to $300,000 in Maryland and $200,000 in Hawaii)."),
            ("dealer_bond_spread_usd", "integer", "Statutory tier spread (dealer_bond_max_usd - dealer_bond_min_usd) in USD."),
            ("is_license_or_volume_tiered", "boolean", "True when the state differentiates bond penal sums by license type (new/used/wholesale/motorcycle) or annual vehicle sales volume (26 states)."),
            ("bond_continuity_type", "string", "Statutory bond form continuity: 'continuous' (46 states) or 'term_matched' (4 states)."),
            ("license_renewal_cycle", "string", "Dealer license renewal cadence: 'annual' (30), 'biennial' (17), 'triennial' (2), or 'continuous_indefinite' (1: AZ)."),
            ("requires_prelicensing_course", "boolean", "True when the state requires a mandatory pre-licensing dealer education seminar, course, or written mastery exam (22 states)."),
            ("mentions_dealer_liability_insurance", "boolean", "True when the state's pre-licensing summary explicitly mandates garage liability, dealer plate insurance, or commercial fleet coverage (44 states)."),
            ("estimated_prime_annual_premium_usd", "number", "Estimated annual surety premium in USD at a 1.0% prime credit benchmark applied to dealer_bond_baseline_usd."),
            ("estimated_subprime_annual_premium_usd", "number", "Estimated annual surety premium in USD at a 7.5% subprime credit benchmark applied to dealer_bond_baseline_usd."),
            ("dealer_statute", "string", "Primary state statutory citation governing motor vehicle dealer surety bonding."),
            ("dealer_agency", "string", "Administering state DMV, Secretary of State, Department of Revenue, or Motor Vehicle Commission."),
            ("dealer_bond_form", "string", "Exact official state surety bond form number and submission channel (e.g., CA Form OL 25, TX Form LF-601, FL Form 86020)."),
            ("license_tier_split_detail", "string", "Detailed breakdown of penal sums across franchised new, independent used, wholesale, auction, trailer, and motorcycle dealer classes."),
            ("renewal_and_term_detail", "string", "License expiration dates, multi-year bond term obligations, and statutory cancellation notice windows."),
            ("prelicensing_and_garage_detail", "string", "Pre-licensing coursework, fingerprinting, commercial lot/signage zoning, and garage/plate liability requirements."),
            ("underwriting_pitfall", "string", "Primary dealer licensing or surety underwriting rejection trap specific to the state."),
            ("compliance_workflow_summary", "string", "Pipe-delimited 4-step operational licensing and bond filing sequence."),
            ("provenance_tier", "string", "Data provenance classification ('statutory_exact')."),
            ("last_verified_iso", "date", "ISO-8601 date of last statutory and DMV verification (2026-12-04)."),
            ("canonical_url", "string", "Canonical CompBond state auto dealer surety bond guide URL."),
        ],
    ),
    "state-dmv-bonded-title-rules-2026.csv": (
        "Comprehensive 50-state DMV Bonded Vehicle Title & Defective-Title regulatory dataset (50 rows x 27 cols, joined on 2-digit Census FIPS). Cleanly distinguishes the 38 statutory bonded-title states (28 at 1.5x FMV, 9 at 2.0x FMV, 1 California at 1.0x FMV >$5,000) from the 12 judicial court-order/administrative-only states (HI, KS, KY, LA, MD, NJ, OH, OK, OR, PA, VA, WV), including standardized $10,000-vehicle bond amounts and estimated surety fees, 3-to-5-year indemnity retention periods (GA 4 yrs, WI 5 yrs), exact DMV forms, VIN inspection rules, certified-mail notice mandates, and title brand removal rules.",
        [
            ("state_code", "string", "2-letter USPS state postal abbreviation (AL-WY)."),
            ("state_fips", "string", "Zero-padded 2-digit U.S. Census FIPS code ('01'-'56'); primary geographic join key."),
            ("iso_3166_2", "string", "ISO 3166-2 subdivision identifier ('US-AL' through 'US-WY')."),
            ("state_name", "string", "Official U.S. state name."),
            ("census_region", "string", "U.S. Census Bureau region (Northeast, Midwest, South, West)."),
            ("census_division", "string", "U.S. Census Bureau 9-level geographic division."),
            ("bonded_title_offered", "boolean", "True for the 38 U.S. states offering a statutory DMV bonded vehicle title; False for the 12 court-order or administrative-review-only states."),
            ("title_regime_category", "string", "4-level policy classification: 'standard_1_5x' (28), 'strict_2_0x' (9), 'fmv_1_0x_gt5k' (1: CA), or 'court_order_or_admin_only' (12)."),
            ("bonded_title_multiplier_label", "string", "Human-readable statutory valuation multiplier label ('1.5x', '2x', '1x (Fair Market Value)', or 'Not Offered / Court Order')."),
            ("multiplier_numeric", "number", "Numeric statutory multiplier applied to appraised/book vehicle value (1.0, 1.5, or 2.0; null for the 12 non-bonded states)."),
            ("bond_term_years", "integer", "Statutory indemnity retention period in years during which the bonded title brand remains active (3 in 36 states, 4 in GA, 5 in WI; null for 12 non-bonded states)."),
            ("sample_10k_vehicle_bond_usd", "integer", "Required surety bond penal sum in USD for a standardized $10,000 FMV vehicle (10000 x multiplier_numeric; null for 12 non-bonded states)."),
            ("estimated_10k_vehicle_bond_fee_usd", "integer", "Estimated one-time multi-year surety fee in USD for a $10,000 vehicle at market $15/$1,000 ($100 minimum; null for 12 non-bonded states)."),
            ("requires_physical_vin_inspection", "boolean", "True when the state's missing-title procedure explicitly requires physical VIN verification by law enforcement, DMV, or a designated agent."),
            ("mentions_certified_mail_notice", "boolean", "True when the state procedure explicitly emphasizes certified-mail diligent-effort notification to the prior recorded owner or lienholder."),
            ("has_classic_or_low_value_exemption", "boolean", "True when the state documents a vintage model-year exemption or low-value self-certification path bypassing a title bond."),
            ("bonded_title_statute", "string", "Primary state statutory citation governing bonded titles or court-ordered title remedies."),
            ("bonded_title_forms", "string", "Exact official state DMV title application, VIN verification, affidavit, and surety bond form numbers."),
            ("bonded_title_duration_detail", "string", "Verbatim description of statutory bond retention duration or non-offered court-order remedy."),
            ("vin_and_valuation_detail", "string", "Physical VIN inspection authority, approved valuation guide (NADA/KBB/MVD table/dealer appraisal), and value exemptions."),
            ("filing_office_and_window_detail", "string", "Receiving state DMV headquarters or county tax/clerk office and bond execution submission deadline."),
            ("local_pitfall", "string", "Most common missing-title rejection error or procedural trap in the jurisdiction."),
            ("brand_removal_rule", "string", "Statutory mechanism for extinguishing bond liability and obtaining a clean unbranded certificate of title."),
            ("compliance_workflow_summary", "string", "Pipe-delimited 4-step operational missing-title or bonded-title filing checklist."),
            ("provenance_tier", "string", "Data provenance classification ('statutory_exact')."),
            ("last_verified_iso", "date", "ISO-8601 date of last statutory and DMV verification (2026-12-04)."),
            ("canonical_url", "string", "Canonical CompBond state bonded vehicle title guide URL."),
        ],
    ),
    "federal-commercial-surety-statutes-2026.csv": (
        "Authoritative schedule of 15 U.S. federal commercial surety statutes & enforcement clocks plus 3 landmark state contractor bond mandates (18 rows x 20 cols). Fully verified against eCFR and DOL instructions as of December 2026, including the 2026 FMCSA Final Rule (91 FR 45661; 49 CFR § 387.307(c) prohibiting loan/finance companies as BMC-85 trustees; 2-day drawdown alert & 7-business-day rebuttal/MC suspension window), ERISA § 412 Form 5500-SF Line 10c & Schedule I/H Line 4e reporting, US CBP 15-day eBond insufficiency cure, Federal Miller Act, FAR Bid Bonds, SBA $500k/$9M/$14M guarantees, and U.S. Treasury Circular 570.",
        [
            ("statute_rule_id", "string", "Unique kebab-case identifier for the federal or landmark state surety rule."),
            ("jurisdiction_code", "string", "Jurisdiction code: 'US' for federal statutes, or 2-letter USPS code ('CA', 'WA') for landmark state rules."),
            ("state_fips", "string", "Zero-padded 2-digit Census FIPS code for state rules ('06' CA, '53' WA); null for US Federal rules."),
            ("iso_3166_2", "string", "ISO 3166 identifier ('US' for federal; 'US-CA' / 'US-WA' for state rules)."),
            ("jurisdiction_name", "string", "Full jurisdiction label ('US Federal', 'California', 'Washington')."),
            ("surety_domain", "string", "Regulatory domain: freight_broker, erisa_fiduciary, public_works_contract, small_business_contract, customs_trade, federal_surety_underwriting, or state_contractor_landmark."),
            ("rule_category", "string", "Functional rule type (bond_requirement, enforcement_clock, trust_liquidity_and_trustee, audit_waiver_bond, bid_guarantee, guarantee_program, carrier_solvency_standard, claim_cap_and_interpleader, entity_addon_bond)."),
            ("program_or_rule_name", "string", "Descriptive statutory program or enforcement rule title."),
            ("primary_citation", "string", "Exact U.S.C., CFR, FAR, Federal Register, or state statutory citation."),
            ("administering_agency", "string", "Responsible federal or state administering regulatory body."),
            ("effective_date_iso", "date", "ISO-8601 statutory or regulatory effective date."),
            ("statutory_deadline_days", "integer", "Numeric statutory notice, cure, claim, or suspension deadline in days (2, 7, 15, 30, 60, or 90); null when not a day-counted clock."),
            ("deadline_day_type", "string", "Day-counting or cadence classification ('business_days', 'calendar_days', 'ongoing_mandate', 'annual_filing', 'annual_continuous', 'annual_renewal', 'per_solicitation')."),
            ("statutory_floor_usd", "integer", "Minimum statutory bond penal sum, paid-up capital floor, or contract trigger threshold in USD."),
            ("statutory_ceiling_usd", "integer", "Maximum statutory bond ceiling or guarantee cap in USD (null when uncapped / formula-scaled)."),
            ("formula_or_enforcement_summary", "string", "Concise statutory calculation formula, reporting line, trustee eligibility restriction, or enforcement consequence."),
            ("official_agency_url", "string", "Official .gov, eCFR, or statutory text reference URL."),
            ("provenance_tier", "string", "Data provenance classification ('statutory_exact')."),
            ("last_verified_iso", "date", "ISO-8601 verification date (2026-12-04)."),
            ("canonical_url", "string", "Canonical CompBond commercial surety reference guide URL."),
        ],
    ),
}

COMPANION_FILE_DESCRIPTIONS = {
    "CHECKSUMS.sha256": (
        "Cryptographic SHA-256 verification digests for all four 1NF CSV tables in this dataset release."
    ),
}


def find_kaggle_bin() -> str:
    for candidate in (shutil.which("kaggle"), str(Path.home() / ".local" / "bin" / "kaggle")):
        if candidate and Path(candidate).exists():
            return candidate
    raise RuntimeError("kaggle CLI not found.")


def verify_column_coverage() -> None:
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
    return """# US 50-State Surety Bond, Contractor License & DMV Title Regulatory Data (2026)

- **Interactive Surety Calculators & 50-State Guides**: [compbond.com/bonds](https://compbond.com/bonds) · [50-State Bonded Title Guide](https://compbond.com/bonds/bonded-title) · [50-State Contractor License Bonds](https://compbond.com/bonds/contractor-license) · [50-State Auto Dealer Bonds](https://compbond.com/bonds/auto-dealer) · [Open Data Hub](https://compbond.com/open-data)
- **Executable Companion Kaggle Notebook (4 CAVS 2.0 Plates · 8 Empirical Panels & Full QA)**: [compbond/us-50-state-surety-bond-contractor-dmv-analysis](https://www.kaggle.com/code/compbond/us-50-state-surety-bond-contractor-dmv-analysis)
- **Permanent Zenodo Concept DOI (Parent Archive)**: `10.5281/zenodo.24745495` ([https://doi.org/10.5281/zenodo.24745495](https://doi.org/10.5281/zenodo.24745495)) · v2 Release DOI: `10.5281/zenodo.24822180` ([https://zenodo.org/records/24822180](https://zenodo.org/records/24822180))
- **GitHub Source & Zero-Dependency CLI QA Script (`analyze_surety_regulatory_panel.py`)**: [https://github.com/compbond/compbond-open-data](https://github.com/compbond/compbond-open-data)
- **Companion Kaggle Datasets**: [10-Table Flagship WC/Surety/BLS Suite](https://www.kaggle.com/datasets/compbond/us-workers-comp-surety-bls-open-data) · [Workplace Safety, Wages & OSHA Panel](https://www.kaggle.com/datasets/compbond/us-workplace-safety-wages-osha-panel)
- **License**: Creative Commons Attribution-ShareAlike 4.0 (**CC BY-SA 4.0** on Kaggle; upstream tables archived under **CC BY 4.0** on Zenodo & GitHub)

---

## Abstract & Research Scope

This research-grade relational dataset provides the **first open, strictly First Normal Form (1NF), SHA-256 verified 50-state regulatory database of U.S. commercial surety bonds, contractor licensing, motor vehicle dealer bonding, DMV bonded vehicle titles, and federal commercial surety statutes (`168` rows · `106` fully documented columns across `4` CSV tables)**.

Every state record carries standardized **2-digit U.S. Census FIPS (`01`–`56`)**, **ISO 3166-2 (`US-AL`–`US-WY`)**, and **Census Region / Division** keys for one-line joins in SQL, DuckDB, Python (`pandas`/`polars`), or R (`tidyverse`) with Census, BLS QCEW, or municipal permit microdata.

---

## File Inventory (4 CSV Tables · 168 Rows · 106 Documented Columns)

| File | Rows | Cols | Primary Key | Scope & Official Statutory Provenance |
| --- | --: | --: | --- | --- |
| `state-contractor-license-bonds-2026.csv` | 50 | 31 | `state_fips` | 50-state contractor license bond tiers, governance scope, filing channel digitization, non-resident tax bond rules, cancellation clocks, special add-ons (e.g., CA `$100k` LLC Worker Bond) & compliance workflows |
| `state-auto-dealer-bonds-dmv-2026.csv` | 50 | 28 | `state_fips` | 50-state DMV/DOR auto dealer penal sums (`$5k`–`$300k`), exact official DMV bond forms (`OL 25`, `LF-601`, `86020`), renewal cycles, pre-licensing education, dealer liability mandates & underwriting pitfalls |
| `state-dmv-bonded-title-rules-2026.csv` | 50 | 27 | `state_fips` | 50-state DMV bonded vehicle title regimes (`38` statutory states vs. `12` court-order-only states), multipliers (`1x/1.5x/2x`), `$10k`-vehicle bond & fee benchmarks, `3`–`5` yr retention tails, VIN rules & brand removal |
| `federal-commercial-surety-statutes-2026.csv` | 18 | 20 | `statute_rule_id` | 15 federal commercial surety statutes (`FMCSA BMC-84/85` `49 CFR § 387.307`, `ERISA § 412` Form 5500-SF Line 10c & Sch. I/H Line 4e, `US CBP` `19 CFR § 113.13`, `SBA` `$500k/$9M/$14M`, `Miller Act`, `FAR Bid Bond`, `Treasury Circular 570`) + 3 landmark state contractor statutes |
| `CHECKSUMS.sha256` | — | — | Digests | Cryptographic SHA-256 verification hashes for all 4 CSV tables |

---

## Key Empirical Findings (`analyze_surety_regulatory_panel.py`)

### 1. Intra-State Consumer-Protection Asymmetry: Auto Dealer Bonds Dwarf Contractor Bonds (`87.8%` of States)
- Across the `49` fixed-dollar states (Delaware applies a `6%` non-resident contract-value formula), **statutory auto dealer entry baselines exceed contractor baselines in `43 / 49` states (`87.8%`)**, with a median dealer-to-contractor ratio of **`2.5×`** (`$50,000` vs. `$15,000` national medians; mean ratio `3.09×`).
- **Positive Rank Co-Movement**: Across all `49` fixed-dollar states, non-parametric **Spearman `ρ = +0.3817` (`p = 0.0068`)** confirms that jurisdictions enacting stricter contractor licensing bonds also tend to mandate higher motor vehicle dealer bonds. North Carolina (`$175,000` optional working-capital substitution contractor bond vs. `$50,000` dealer bond, `0.29×`) is the sole extreme inversion.
- **Regional Dealer Bond Spread**: Census **West** averages **`$57,692`** (driven by `$100,000` retail baselines in `AZ`, `HI`, and `NV`, and `$75,000` in `UT`) vs. **Midwest (`$41,667`)**, **South (`$36,563`)**, and **Northeast (`$32,222`)** (`Kruskal–Wallis H = 7.49, p = 0.0578`). Statutory ceilings peak at **`$300,000` in Maryland** (high-volume tier) and **`$200,000` in Hawaii** (franchised new dealers).

### 2. Governance Scope Drives Contractor Bond Stringency (`KW H = 18.38, p = 0.000102`) & Digitization Lags
- **Highly Significant Governance Split (`n = 49` fixed-USD states)**: `Trade / Local` jurisdictions (`n = 28`) cluster at **`$10,000` median**, `Statewide` licensing boards (`n = 12`) step up to **`$15,000` median**, and `Threshold-Based` financial-substitution jurisdictions (`n = 9` fixed) rise to **`$20,000` median** (`Kruskal–Wallis H = 18.3819, df = 2, p = 0.000102`), with statutory ceilings reaching **`$1,000,000` (`NC`)**, **`$500,000` (`NV`)**, **`$400,000` (`SC`)**, **`$100,000` (`AZ`)**, and **`$80,000` (`OR`)**.
- **Paper Filing & Interstate Friction**: **`24 / 50` states (`48%`)** still require wet-signed paper or in-person contractor bond filings (`15` hybrid, only `11` fully electronic), **`39 / 50` (`78%`)** exhibit separate municipal/right-of-way add-on bonds, and **`17 / 50` (`34%`)** enforce out-of-state / non-resident contractor tax withholding bonds.
- **Credit Underwriting Dispersion (`7.5×`)**: Subprime applicants (`<620` credit, ~`7.5%` annual rate) face a **`7.5×`** annual cash outlay multiplier relative to prime credit (`700+`, ~`1.0%`), turning a `$50,000` dealer bond from `$500/yr` into `~$3,750/yr` and a `$100,000` AZ/HI/NV bond from `$1,000/yr` into `~$7,500/yr`.

### 3. DMV Bonded Vehicle Title Federalism (`76%` Statutory vs. `24%` Judicial Court-Order Wall)
- **`38 / 50` states (`76%`)** offer a statutory DMV Bonded Vehicle Title (`28` at **`1.5×` FMV**, `9` at **`2.0×` FMV** [`CO, CT, FL, GA, MI, MO, NM, UT, WY`], and **`1` California** at **`1.0×` FMV** strictly above `$5,000`).
- **`12 / 50` states (`24%`)** — **`HI, KS, KY, LA, MD, NJ, OH, OK, OR, PA, VA, WV`** — prohibit over-the-counter bonded titles, requiring Circuit, District, or Common Pleas court orders or formal DMV administrative ownership hearings.
- **Indemnity Duration Outliers & Regional Divide**: **`36 / 38`** statutory bonded-title states use a standard **3-year** retention period, while **Georgia (`4 years`, O.C.G.A. § 40-3-28)** and **Wisconsin (`5 years`, Wis. Stat. § 342.12)** impose extended tails. Adoption is highest in the **West (`84.6%`, `11/13`)** and **Midwest (`83.3%`, `10/12`)**, vs. **Northeast (`77.8%`, `7/9`)** and **South (`62.5%`, `10/16`)**.

### 4. Federal Commercial Surety Mandates & 2026 Enforcement Clocks (`18` Statutory Rules)
- Captures four orders of magnitude from **`$1,000` ERISA § 412** (Form 5500-SF Part V **Line 10c** & Form 5500 Schedule I/H **Line 4e**; `>5%` NQA `100%` audit-waiver bond under `29 CFR § 2520.104-46`) through **`$50,000+` US CBP Activity Code 1** (`15`-calendar-day insufficiency cure under `19 CFR § 113.13(c)`) and **`$75,000` FMCSA BMC-84/85** (`49 CFR § 387.307` / `91 FR 45661`, eff. Jan 16 & Jul 21, 2026: `2`-business-day drawdown alert, `7`-business-day broker rebuttal & immediate MC suspension under `§ 387.307(e)(1)(ii)`, `60`-day Register claim window, and `§ 387.307(c)` prohibition on loan/finance companies acting as BMC-85 trustees) up to **`$9,000,000` / `$14,000,000` SBA Surety Bond Guarantees** (`13 CFR Part 115`) and **`U.S. Treasury Circular 570`** (`31 CFR Part 223`).

---

## Methodological & Missing-Data Transparency

1. **Delaware Percentage-Based Contractor Bond (`DE`, `30 Del. C. § 2502(b)`)**: Delaware imposes a `6%` non-resident contract-value bond on contracts `≥ $20,000` rather than a fixed-dollar bond. To prevent mixing a `$20,000` contract trigger with fixed surety penal sums, `is_percentage_based_bond` is set to `true` and all six fixed-USD numeric columns are transparently coded `null`.
2. **North Carolina Optional Working-Capital Substitution Bond (`NC`, `N.C. Gen. Stat. § 87-10`)**: North Carolina general contractors who do not meet CPA working-capital minimums may substitute a `$175,000` (Limited), `$500,000` (Intermediate), or `$1,000,000` (Unlimited) surety bond (`contractor_bond_baseline_usd = 175000` preserves strict `min <= baseline <= max` across all `49` fixed-dollar states; Irrigation and Landscape trades carry separate `$10,000` state bonds noted in `special_addon_bonds_detail`).
3. **12 Non-Bonded-Title States**: For the `12` jurisdictions where bonded titles are not offered (`bonded_title_offered = false`), `multiplier_numeric`, `bond_term_years`, `sample_10k_vehicle_bond_usd`, and `estimated_10k_vehicle_bond_fee_usd` are explicitly `null` while their statutory court-order/administrative process remains fully documented in the text fields.
4. **Underwriting Rate Benchmarks**: `estimated_prime_annual_premium_usd` (`1.0%`), `estimated_subprime_annual_premium_usd` (`7.5%`), and `estimated_10k_vehicle_bond_fee_usd` (`$15/$1,000`, `$100` min) are standardized illustrative underwriting benchmarks; actual surety quotes depend on personal credit, liquid working capital, and carrier filing rates.

---

## Quick Start (Python / Kaggle Notebook)

```python
from pathlib import Path
import pandas as pd
from scipy import stats

BASE = Path("/kaggle/input/datasets/compbond/us-commercial-surety-bond-dmv-rules-2026")
if not BASE.exists():
    BASE = Path("/kaggle/input/us-commercial-surety-bond-dmv-rules-2026")

con = pd.read_csv(BASE / "state-contractor-license-bonds-2026.csv", dtype={"state_fips": str})
dlr = pd.read_csv(BASE / "state-auto-dealer-bonds-dmv-2026.csv", dtype={"state_fips": str})
bt  = pd.read_csv(BASE / "state-dmv-bonded-title-rules-2026.csv", dtype={"state_fips": str})
fed = pd.read_csv(BASE / "federal-commercial-surety-statutes-2026.csv", dtype={"state_fips": str})

# 1. Intra-state Auto Dealer vs. Contractor asymmetry across 49 fixed-USD states
m = con[~con["is_percentage_based_bond"]].merge(dlr, on=["state_fips", "state_code"])
print("Dealer > Contractor:", int((m["dealer_bond_baseline_usd"] > m["contractor_bond_baseline_usd"]).sum()), "/ 49")
print("Spearman rho:", stats.spearmanr(m["contractor_bond_baseline_usd"], m["dealer_bond_baseline_usd"]))

# 2. DMV Bonded Title regime split by Census Region
print(pd.crosstab(bt["census_region"], bt["title_regime_category"]))
```

Or fork the official **4-plate (8-panel) CAVS 2.0 executable notebook**: [US 50-State Surety Bond, Contractor & DMV Analysis](https://www.kaggle.com/code/compbond/us-50-state-surety-bond-contractor-dmv-analysis).

---

## Citation

> Yang, S. (ORCID: [0009-0006-5709-4716](https://orcid.org/0009-0006-5709-4716)), & CompBond Research Desk (Prepflora Ltd). (2026). *US 50-State Surety Bond, Contractor License & DMV Title Regulatory Data (2026): Statutory Limits, Official DMV Forms, Bonded Title Regimes & Federal Commercial Surety Clocks* [Data set]. Kaggle / Zenodo. https://doi.org/10.5281/zenodo.24745495 (v2 Archive: https://doi.org/10.5281/zenodo.24822180)
"""


def wait_until_ready(kaggle_bin: str, env: dict[str, str], max_polls: int = 35) -> bool:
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
    parser = argparse.ArgumentParser(description="Publish CompBond Vertical #3 to Kaggle.")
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
        [sys.executable, str(PKG_DIR / "analyze_surety_regulatory_panel.py"), "--json"],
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
        f"  QA PASS: {qa_payload['qa']['total_rows']} rows, "
        f"{qa_payload['qa']['total_columns']} cols, SHA-256 {qa_payload['qa']['sha256_verified']}."
    )

    print("[2/5] Verifying 106/106 column-level schema coverage & cover image...")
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
        "keywords": ["business", "economics", "government", "law", "tabular"],
        "description": description,
        "resources": resources,
    }

    rich_metadata = {
        **base_metadata,
        "expectedUpdateFrequency": "quarterly",
        "userSpecifiedSources": (
            "U.S. 50-State Contractor Licensing Boards, State DMVs & Departments of Revenue "
            "(Official Statutory Bond Schedules & DMV Bond Forms), "
            "eCFR Title 49 (49 CFR § 387.307 / 91 FR 45661 FMCSA BMC-84/85), "
            "U.S. Department of Labor EBSA (29 U.S.C. § 1112 / 29 CFR § 2520.104-46 / Form 5500-SF Instructions), "
            "U.S. Customs & Border Protection (19 CFR Part 113), U.S. SBA (13 CFR Part 115), "
            "U.S. Treasury Circular 570 (31 CFR Part 223), "
            "CompBond Open Data (Zenodo Concept DOI: 10.5281/zenodo.24745495, "
            "v2 DOI: 10.5281/zenodo.24822180, https://compbond.com/bonds)"
        ),
        "image": COVER_IMAGE,
    }

    with tempfile.TemporaryDirectory(prefix="compbond-v3-kaggle-") as tmp:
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

        # Metadata staging folder carries dataset-cover.png exclusively for Kaggle cover slot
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
                msg = args.message or "CompBond Vertical #3 refresh: 50-state contractor, auto dealer, DMV bonded title & federal surety statutes"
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

        print(f"[5/5] Pushing full scholarly metadata (106 cols + provenance + quarterly + {COVER_IMAGE})...")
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

        print("\nDONE: CompBond Academic Vertical #3 is live on Kaggle.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
