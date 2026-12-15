# Changelog

All notable factual corrections, new official datasets, statutory updates, and schema changes to **CompBond Open Data** are documented in this file. Release identifiers follow Calendar + Patch versioning (`vYYYY.MM.patch`).

---

## [v2026.12.8] — 2026-12-15 (Non-Scheduled PPD Nullification, `ppd_regime_type` Taxonomy & Exact Washington RCW 51.32.080 Arm Cap — Schema `2.3.0` · Zenodo Version DOI `10.5281/zenodo.25237271`)

### Fixed — Elimination of Synthetic Scheduled-Week Placeholders (`state-settlement-2026`, 37 → 40 cols)
1. **Strict `null` Encoding for All 14 Non-Scheduled-Weeks Jurisdictions (`state-settlement-2026.{csv,json}`)**:
   - Permanently eliminated synthetic placeholder week counts and derived dollar overstatements from `v2026.12.7` (such as Washington `arm_weeks = 250` / `arm_scheduled_max_usd = $575,827.50`, a `3.63x` overstatement vs. Washington's actual statutory arm cap of `$158,599.41`; California `290 / $84,100`; Florida `250 / $254,625`; Texas `240 / $220,800`; plus `AK, KY, MN, MT, ND, NV, OR, TN, WV, WY`).
   - Across all **14 non-scheduled-weeks jurisdictions** (`WA, CA, FL, TX, WY, ND, AK, KY, MN, MT, NV, OR, TN, WV`), all 11 scheduled-week and scheduled-maximum columns (`arm_weeks`, `leg_weeks`, `hand_weeks`, `foot_weeks`, `eye_weeks`, `thumb_weeks`, `index_finger_weeks`, `hearing_both_ears_weeks`, `arm_scheduled_max_usd`, `leg_scheduled_max_usd`, `hand_scheduled_max_usd`) now strictly emit **`null`** in JSON and RFC 4180 empty string **`""`** in CSV.
2. **Three New Schema-Documented Statutory Columns (`37 → 40` columns)**:
   - **`ppd_regime_type`**: 3-value enum explicitly separating **`scheduled_weeks`** (36 states), **`fixed_dollar_schedule`** (1 state: **Washington** under `RCW 51.32.080` FY 2025–2026 CPI dollar schedule), and **`wpi_impairment_rating`** (13 AMA Whole Person Impairment states: `AK, CA, FL, KY, MN, MT, ND, NV, OR, TN, TX, WV, WY`).
   - **`statutory_arm_cap_usd`**: exact statutory dollar cap for 100% arm loss where codified (`158599.41` for **Washington** under `RCW 51.32.080`; exact `arm_scheduled_max_usd` for all 36 `scheduled_weeks` states; strictly `null` for all 13 `wpi_impairment_rating` states without a standalone arm cap).
   - **`provenance_notes`**: transparent per-state statutory formula and nullability annotation explaining the exact statutory basis for all 50 jurisdictions (including hybrid nuances in `AZ, CO, IN, MA, MD, ME, NM, OH, RI, VT`).

### Fixed — 5-State Bonded-Title Statutory Alignment (`state-bonds-2026.{csv,json}`)
- Corrected 5 vehicle bonded-title jurisdictions to match primary 2026 state DMV statutes: moved **Delaware (`DE`)** (`21 Del. C. Ch. 23` lacks bond authority; JP/Superior Court order), **Indiana (`IN`)** (`Ind. Code § 9-17-2-10` repealed; BMV Form 23037 affidavit `≤$5,000` or County Court Order `>$5,000`), **North Dakota (`ND`)** (`N.D.C.C. § 39-05-20` Untitled Vehicle review / District Court order), and **South Carolina (`SC`)** (Form TI-021A review / Court of Common Pleas declaratory judgment) to `"Not Offered / Court Order"`, and recoded **Maryland (`MD`)** to `"1.5x"` under `Md. Code, Transp. § 13-109` (strictly subject to prior MVA Glen Burnie administrative review under `§ 13-107`), bringing the US national total to **15 non-bonded states + DC** and **35 states offering bonded titles**.

### Changed — Schemas, Frictionless Data Package, Validator & Release Parity
- Updated `schemas/state-settlement-2026.schema.json` (Draft 2020-12: `40` fields, nullable `["integer", "null"]` / `["number", "null"]` scheduled columns, `ppd_regime_type` enum, `statutory_arm_cap_usd`, `provenance_notes`) and `datapackage.json` (`version: "2026.12.8"`).
- Upgraded `scripts/validate_datasets.py` to permanently assert strict `null` coding across all 14 non-scheduled jurisdictions, `WA.ppd_regime_type == "fixed_dollar_schedule"`, `WA.statutory_arm_cap_usd == 158599.41`, and exact-cent parity across all 36 `scheduled_weeks` states.
- Synchronized envelope `release_version` to `"2026.12.8"` across all 11 canonical JSON files (and bumped `mcp/index.mjs` banners to `v2026.12.8`; all 9 unchanged `.csv` files remain byte-for-byte identical to `v2026.12.7`) and recomputed all 22 SHA-256 digests in `CHECKSUMS.sha256` (100% byte-identical with `compbond.com/data/`).
- Archival DOIs: Zenodo Concept DOI [`10.5281/zenodo.24745495`](https://doi.org/10.5281/zenodo.24745495) resolves directly to **`v2026.12.8`** (Version DOI [`10.5281/zenodo.25237271`](https://doi.org/10.5281/zenodo.25237271)); superseded `v2026.12.7` remains permanently archived under [`10.5281/zenodo.24917465`](https://doi.org/10.5281/zenodo.24917465).

---

## [v2026.12.7] — 2026-12-06 (Peer-Review Statutory Hardening: RI Wage Base Correction, Exact 52/12 Monthly Normalization, WA HB 1534 Fix, Schema Parity & Dual License — Schema `2.3.0` · Zenodo Version DOI `10.5281/zenodo.24917465`)

### Fixed — Primary Statutory Codification & Exact-Cent Precision
1. **Rhode Island (`RI`) Statutory Wage-Base Correction (`state-settlement-2026`)**:
   - Corrected `RI.wage_base_type` from `"spendable_after_tax"` to **`"gross_aww"`** to match `R.I. Gen. Laws § 28-33-17` (effective January 1, 2022, Rhode Island repealed its legacy 75% spendable wage base for new injuries and enacted **62% of gross average weekly wages**, matching the existing `wage_replacement_rate = 0.6200`). Active U.S. wage-base split is now **5 spendable after-tax states (`AK, CT, IA, ME, MI`) vs. 45 gross-AWW states**.
2. **Exact Rational `52/12` Monthly-to-Weekly Normalization (`state-settlement-2026` & `bls-saww-2026`)**:
   - Eliminated `$0.01` truncation drift from earlier `÷ 4.3333` approximations across three monthly-statute jurisdictions by enforcing exact rational division `round_2(Monthly ÷ (52/12))`: **Arizona** `$4,087.33/mo → $943.23/wk` (arm max `$245,239.80`, leg/hand `$204,680.91`), **Nevada** `$5,691.79/mo → $1,313.49/wk` (unchanged), **Washington** `$9,981.00/mo → $2,303.31/wk` (arm `$575,827.50`, leg `$506,728.20`, hand `$460,662.00`), and **Wyoming** `$5,620.33/mo → $1,297.00/wk` (PPD `2/3` = `$864.67/wk`, unchanged). Synchronized `bls-saww-2026` and Kaggle Vertical #2 (`state-wage-inflation-and-wc-adequacy-2019-2026.csv`).
3. **JSON Envelope `schema_version` Parity (`bls-saww-2026.json`) & Automated Assertions**:
   - Added `"schema_version": "2.3.0"` to `data/bls-saww-2026.json`, `schemas/bls-saww-2026.schema.json`, and `scripts/fetch_bls_qcew_panel.mjs`, and added permanent assertions in `scripts/validate_datasets.py` verifying `RI` (`gross_aww` at `0.62`), exact 5-state spendable set, exact `52/12` conversions on `AZ/NV/WA/WY`, and universal `schema_version` + `release_version` parity across all 11 datasets.

### Changed — Dual Licensing & Paper 1 Peer-Review Revision
- Upgraded [`LICENSE`](LICENSE) to explicit **Dual License** (**CC BY 4.0** for relational compilation, schemas, derived fields, documentation & Tier 4 tables, with explicit public-domain boundary under `17 U.S.C. § 105` and *Georgia v. Public.Resource.Org*, 2020; **MIT License** for all code/scripts) with persistent Zenodo Concept DOI attribution (`10.5281/zenodo.24745495`).
- Completed full peer-review revision of **Paper 1** (`papers/paper1-data-descriptor/`): exact permutation tests, HC3 confidence bands, `statistics.quantiles` IQR, zero hardcoded figure labels, full-parity APA 7 `.tex`, native RDJ `.docx`, and clean journal-grade PDFs.

---

## [v2026.12.6] — 2026-12-06 (Peer-Review Hardening, 46-NAICS SOII Unification, Atomic Bridge Table & Frictionless PK/FK Audit — Schema `2.3.0` · Zenodo Version DOI `10.5281/zenodo.24890049`)

### Fixed — Critical Schema, Numerical Precision & ISO Standardization Audits
1. **Frictionless `datapackage.json` Composite Primary Key Fix (`panel-bls-qcew-2019-2026`)**:
   - Corrected `primaryKey` from `["state_code", "year"]` (which produced 51 duplicate keys across `2026 Q1` and `2026 Q2`) to **`["state_code", "period_label"]`** (459 unique tuples), and upgraded `scripts/validate_datasets.py` to enforce full Frictionless primary-key uniqueness and foreign-key referential integrity across all 11 resources.
2. **Surety Bond Boundary & Municipal URL Corrections (`state-bonds-2026`, 36 → 37 cols)**:
   - Corrected **North Carolina (`NC`)** `contractor_bond_baseline_usd` from `25000` to **`175000`** (satisfying `min <= baseline <= max` inside `$175,000–$1,000,000`, resolving parity with Kaggle Vertical #3).
   - Corrected **Delaware (`DE`)** `contractor_bond_baseline_usd` from `20000` to **`null`** and added explicit boolean **`is_percentage_based_bond`** (`true` for `DE` 6% non-resident contract ratio; `false` for all 49 fixed-USD states).
   - Set `contractor_board_url = null` consistently across all **7 purely municipal-regulated jurisdictions** (`CO, IN, KY, MO, NY, OH, WY`) that lack a statewide contractor licensing board portal (synchronized across both Core and Kaggle Vertical #3).
3. **Exact-Cent Statutory Arithmetic Consistency (`state-settlement-2026` & `bls-saww-2026`)**:
   - Recomputed `arm_scheduled_max_usd`, `leg_scheduled_max_usd`, and `hand_scheduled_max_usd` strictly from `round(weeks * max_weekly_ppd_exact_usd, 2)` across all 50 states, eliminating rounding drift across all 21 fractional-cent jurisdictions (e.g., New York arm max `$399,984 → $399,828.00`, removing `$156.00` discrepancy).
   - Upgraded `bls-saww-2026.statutory_max_ttd_usd` to exact published cents (`max_weekly_ttd_exact_usd`) across all 23 fractional-cent states so `ttd_cap_to_bls_saww_pct` is 100% arithmetically self-consistent.
4. **Strict ISO 3166-1 / ISO 3166-2 Separation (`compliance-enforcement-2026`, 18 → 19 cols)**:
   - Added explicit **`iso_3166_1`** (`"US"`, `"GB"`) and set **`iso_3166_2 = null`** across all 12 non-state federal/UK rules while preserving `"US-XX"` for all 13 US state rules.

### Added — Corpus Expansion to 11 Tables · 1,075 Observations · 22 SHA-256 Verified Files
1. **Unified 46-NAICS Official BLS SOII Panel (`bls-soii-injury-rates-2021-2025`, 80 → 230 rows, 15 → 17 cols)**:
   - Expanded core Table 9 from 16 NAICS to all **46 NAICS industries × 5 years (`2021–2025`)** (43 mutually exclusive leaf industries + 3 parent benchmarks, adding `is_leaf_industry` and `supersector_name`), standardized uniform 1-decimal CSV formatting (eliminating float-format drift vs. Kaggle Vertical #2), and added core code `8380` (Auto Repair Shops) to NAICS `8111`.
2. **Table 11 — Atomic 1NF NAICS-to-Class-Code Crosswalk Bridge (`data/naics-class-code-bridge-2026.{csv,json}`, 46 rows · 9 cols)**:
   - Decomposes every valid `(naics_code, class_code)` pair linking `bls-soii-injury-rates-2021-2025` (32 NAICS) to `class-codes-2026` (31 core class codes) with composite primary key `["naics_code", "class_code"]`, formal Frictionless foreign key to `class-codes-2026.code`, and `mapping_basis` (`direct_trade_match` vs. `sector_alignment`).
3. **Open-Source Pure Public-API BLS Collection Scripts**:
   - Added standalone zero-API-key Node.js collectors [`scripts/fetch_bls_qcew_panel.mjs`](scripts/fetch_bls_qcew_panel.mjs) and [`scripts/fetch_bls_soii_rates.mjs`](scripts/fetch_bls_soii_rates.mjs) inside this repository so any peer reviewer can reproduce all Tier 1 BLS tables without external private scripts.

### Changed — Four-Tier Epistemic Taxonomy & Documentation Hygiene
- Replaced `"strictly 1NF"` claims with **`"Harmonized Relational"`** across all documentation and metadata, explicitly distinguishing atomic relational keys/bridge tables from semicolon-delimited narrative text columns.
- Formalized the **4-Tier Epistemic Provenance Taxonomy** in `METHODOLOGY.md`, `CODEBOOK.md`, `README.md`, and dataset envelopes — explicitly labeling `rate_multiplier` and `class-codes-2026` as Tier 4 heuristic reference benchmarks and directing causal econometric users to Tier 1 BLS APIs and Tier 3 Oregon DCBS Report `440-2083`.
- Eliminated legacy version/row-count drift across `examples/analyze_2026_benchmarks.py`, `METHODOLOGY.md`, `CODEBOOK.md`, `datapackage.json`, and Vertical #2's `analyze_workplace_safety_panel.py`.

---

## [v2026.12.5] — 2026-12-05 (Verified GitHub Organization Migration, ORCID Scholar Attribution & Automated Metadata Parity — Schema `2.2.0`)

### Changed — Institutional Governance & Scholarly Metadata
1. **Verified Official GitHub Organization (`github.com/compbond`)**:
   - Transferred canonical open-data repository to the domain-verified organization [`https://github.com/compbond/compbond-open-data`](https://github.com/compbond/compbond-open-data) (`compbond.com` DNS-verified under Prepflora Ltd, UK Company No. `17274007`).
   - Updated canonical `repository_url` across all JSON dataset packages, `$id` URIs across all 10 Draft 2020-12 JSON Schemas, `README.md`, `CITATION.cff`, `METHODOLOGY.md`, Kaggle publish scripts, and notebooks, and recomputed all 20 cryptographic digests in `CHECKSUMS.sha256`.
2. **ORCID & Structured Academic Authorship**:
   - Added persistent author identifier **ORCID `0009-0006-5709-4716`** (`https://orcid.org/0009-0006-5709-4716`) and structured `family-names: "Yang"` / `given-names: "Shuo"` (`Yang, Shuo`) across `CITATION.cff`, `.zenodo.json`, `datapackage.json`, and `README.md` BibTeX/APA citation blocks.
3. **Full `879`-Observation Metadata Parity & Automated Anti-Drift Gate**:
   - Synchronized `CITATION.cff`, `.zenodo.json`, `METHODOLOGY.md`, `CODEBOOK.md`, and `README.md` citation blocks to reflect the full **10-table, 879-observation** corpus (including the 9-period, **459-row** BLS QCEW `2026 Q2` panel with **40** CIPSEA null-coded cells and `98.2%` median TTD/SAWW adequacy).
   - Extended `scripts/validate_datasets.py` with `validate_metadata_sync()` to enforce automated cross-file version, observation-count, panel-row, ORCID, and canonical repository URL parity on every release.

---

## [v2026.12.4] — 2026-12-04 (2026 Statutory Enforcement Table, Live eCFR Audit & Broken-Link Remediation — Schema `2.2.0`)

### Added — 10th Normalized Dataset & Expanded Federal/UK Statutory Coverage (Corpus Expanded from 9 → 10 Tables, 798 → 828 Records, 18 → 20 SHA-256 Files)
1. **10th Dataset — 2026 US Federal, State & UK Compliance Enforcement Rules (`data/compliance-enforcement-2026.{csv,json}`, 25 rows · 18 columns)**:
   - Distills 25 primary-source 2026 statutory compliance deadlines, stop-work order penalties, surety bond interpleader caps, and audit/exemption mandates across US federal CFR schedules (`49 CFR § 387.307`, `29 CFR § 2520.104-46`, `19 CFR § 113.13`, `13 CFR Part 115`, `26 CFR § 1.62-2`, `29 U.S.C. § 2612`), key US states (`CA, FL, NY, TX, WA, OH`), NCCI endorsements (`Item 3A/3C`, `WC 00 04 24 ANCC`), and UK HSE/HMRC rules (`ELCI Act 1969`, `12% IPT`).
   - Joined on US Census 2-digit `state_fips` and `iso_3166_2` with `schemas/compliance-enforcement-2026.schema.json` (Draft 2020-12) and full referential integrity validation in `scripts/validate_datasets.py`.
2. **Expanded Table 5 (`data/federal-and-intl-statutes-2026.{csv,json}`, 9 → 14 rows)**:
   - Added 5 verified 2026 federal/UK statutory entries: ERISA Small-Plan 5% Non-Qualifying Assets 100% Bond Audit Waiver (`29 CFR § 2520.104-46`), SBA Surety Bond Guarantee QuickApp & $9M/$14M ceilings (`13 CFR Part 115`), Davis-Bacon ERISA Fringe Trust Payroll Rule (`29 CFR Part 5`), US CBP 15-Day Continuous Bond Insufficiency Cure (`19 CFR § 113.13(c)`), and UK Sole-Director 50%+ Shareholding EL Exemption (`SI 1998/2573 Reg. 2(1)(b)`).
   - Updated FMCSA `49 CFR § 387.307` citations (`us-fmcsa-bmc-84`, `us-fmcsa-bmc-85`) following live eCFR Versioner API verification to include **`91 FR 45661` (July 21, 2026)** alongside the January 16, 2026 compliance date.

### Fixed — Live 50-State `.gov` Sentinel Audit Remediation (`state-wc-2026`, `state-settlement-2026`)
- Verified live eCFR Title 49 (`2026-12-02` amendment affected Parts 171–173 HazMat only; Part 387 intact through `91 FR 45661`) and audited all 11 sentinel-flagged state portals (`AK, GA, HI, IL, IA, MN, MS, ND, OR, RI, VT`: confirmed active 2026 exact-cent TTD/PPD ceilings remain 100% accurate).
- Replaced two retired state agency URLs returning HTTP 404:
  - **Kentucky (`KY`)**: `https://labor.ky.gov/comp/` → `https://elc.ky.gov/Workers-Compensation/Pages/default.aspx`
  - **Nevada (`NV`)**: `https://dir.nv.gov/WCS/` → `https://www.dir.nv.gov/workers-comp/`

---

## [v2026.12.3] — 2026-12-02 (Zenodo Archival Metadata & DOI Minting Release — Schema `2.1.0`)

### Added
- Added publication-grade **`.zenodo.json`** archive descriptor at repository root so Zenodo's InvenioRDM GitHub harvester classifies the release explicitly as `upload_type: "dataset"` (rather than defaulting to `"software"`), with full scholarly HTML abstract, CC BY 4.0 license (`cc-by-4.0`), author affiliations, 15 academic keywords, and persistent `related_identifiers` links to CompBond Methodology, the 2026 50-State Cost Index report, and Oregon DCBS Report `440-2083`.
- Zero modifications to the 9 canonical datasets (all 18 CSV/JSON SHA-256 digests remain byte-for-byte identical to `v2026.12.2`).

---

## [v2026.12.2] — 2026-12-02 (Publication-Grade Longitudinal Panel, External Validity & Micro-Audit Release — Schema `2.1.0`)

### Added — Three New Official Empirical Datasets (Corpus Expanded from 6 → 9 Tables, 259 → 798 Records)
1. **7th Dataset — 2019–2026 51-Jurisdiction BLS QCEW Longitudinal Panel (`data/panel-bls-qcew-2019-2026.{csv,json}`, 408 rows · 25 columns)**:
   - Balanced panel covering **all 50 US states + District of Columbia (`DC`, FIPS `"11"`) × 8 periods** (`2019–2025` annual averages + `2026 Q1`) compiled reproducibly from the official U.S. BLS QCEW Open Data API.
   - Pairs All-Industry Total Covered SAWW/employment/wages (`own=0, ind=10, agg=50`) with Private Construction payroll exposure (`own=5, ind=23, agg=54`) and derived construction payroll/employment shares.
   - Implements federal statistical best practice for BLS CIPSEA secondary disclosure suppression (`disclosure_code = "N"`): adds `construction_disclosure_suppressed` boolean and codes all 27 suppressed cells (`2025` & `2026 Q1`) strictly as `null` (`""` in CSV) while retaining disclosed establishment counts — preventing fake `$0` bias in panel regressions.
2. **8th Dataset — Oregon DCBS CY 2024 Official Workers' Comp Premium Rate Ranking (`data/oregon-dcbs-wc-rate-ranking-2024.{csv,json}`, 51 rows · 16 columns)**:
   - Verbatim machine-readable digitization of Table 1 from **Oregon DCBS Report `440-2083`** (*2024 Oregon Workers' Compensation Premium Rate Ranking*, 51 jurisdictions incl. DC; study median `$1.09` per `$100` payroll; range `$0.50` ND Rank #51 to `$2.52` HI Rank #1).
   - Joined directly into `state-wc-2026` (`oregon_dcbs_2024_rank`, `oregon_dcbs_2024_index_usd`, `oregon_dcbs_2024_pct_median`), establishing audited external convergent validity of CompBond's `rate_multiplier` (**Pearson $r = 0.8269$**, **midrank Spearman $\rho = 0.8472$** across $n = 50$ states).
3. **9th Dataset — BLS SOII 2021–2025 Occupational Injury & Illness Incidence Rates (`data/bls-soii-injury-rates-2021-2025.{csv,json}`, 80 rows · 15 columns)**:
   - Official U.S. BLS Survey of Occupational Injuries and Illnesses (`area_code = 100`, Private Industry) annual incidence rates per 100 FTE workers (`TRC`, `DART`, `DAFW`) across **16 core NAICS industries × 5 years (`2021–2025`)** with exact official BLS Series IDs (`ISU...31100`, `ISU...32100`, `ISU...33100`) and a direct crosswalk (`mapped_compbond_class_codes`) to CompBond's 4-digit class codes.

### Upgraded — Micro-Level Academic Precision Across Core 50-State Tables (Schema `2.1.0`)
- **`state-wc-2026` (25 → 28 columns)**: Joined official `oregon_dcbs_2024_rank`, `oregon_dcbs_2024_index_usd`, and `oregon_dcbs_2024_pct_median` with automated 1:1 cross-table parity verification.
- **`state-bonds-2026` (29 → 36 columns)**: Added 7 hand-audited quantitative variables: `contractor_bond_min_usd`, `contractor_bond_max_usd`, `contractor_is_tiered` (`40/50` tiered regimes), `dealer_bond_min_usd`, `dealer_bond_max_usd`, `notary_bond_required` (`30/50` mandatory states), and `notary_bond_usd` (strictly `null` when not required; median `$10,000`, max `$50,000`).
- **`state-settlement-2026` (33 → 37 columns)**:
  - Added exact published cent-precision ceilings `max_weekly_ttd_exact_usd` (`$654.63` MS to `$2,431.00` IA; median `$1,305.25`) and `max_weekly_ppd_exact_usd`.
  - Added `is_monthly_converted` boolean identifying all **4** monthly-statute jurisdictions (**`AZ, NV, WA, WY`**; caught Nevada `NRS 616C.475` `$5,691.79/mo` → `$1,313.49/wk` in addition to AZ/WA/WY).
  - Added `wage_base_type` enum distinguishing all **6** spendable/after-tax states (**`AK, CT, IA, ME, MI, RI`**) from the **44** gross-AWW states (correcting NH as 60% gross AWW and adding ME as 80% after-tax).

### Verification, Schemas & Documentation
- Expanded Draft 2020-12 JSON Schema suite (`schemas/*.schema.json`) to **9 schemas** with `additionalProperties: false`.
- Upgraded `scripts/validate_datasets.py` to audit all **9 tables (798 records)**, **18 SHA-256 digests**, Oregon DCBS monotonicity/parity, BLS QCEW CIPSEA null invariants, BLS SOII OSHA hierarchy (`DAFW <= DART <= TRC`), exact-cent rounding bounds, and bond numeric/nullability invariants.
- Upgraded `examples/analyze_2026_benchmarks.py` with midrank-adjusted Spearman $\rho$ (matching R/SciPy), 6-year BLS SAWW CAGR (`4.85%/yr`), CIPSEA-clean construction payroll shares, and 2025 BLS SOII injury rankings.
- Updated `datapackage.json` (9 resources with composite primary keys and foreign keys), `CODEBOOK.md`, `METHODOLOGY.md`, `CITATION.cff`, `CHECKSUMS.sha256` (18 entries), and `README.md`.

---

## [v2026.12.1] — 2026-12-01 (Academic & Schema `2.0.0` Release)

### Statutory Fact-Check & 50-State Data Corrections (`state-settlement-2026`)
Completed a full 50-state verification audit against active 2026 state labor department rate bulletins as of `2026-12-01`:
- **Arizona (`AZ`)**: Corrected 2026 max weekly TTD/PPD equivalent from `$1,218` to **`$943/wk`** (verified against ICA 2026 Max Average Monthly Wage `$6,131/mo` × `66.67%` = `$4,087.33/mo` ÷ `4.3333`).
- **Maine (`ME`)**: Updated effective July 1, 2026 (125% SAWW) max weekly TTD/PPD from `$1,185` to **`$1,561/wk`** (`$1,561.40`).
- **Iowa (`IA`)**: Updated effective July 1, 2026 max weekly TTD to **`$2,431/wk`** and PPD to **`$2,237/wk`** (highest statutory TTD ceiling nationally).
- **New Hampshire (`NH`)**: Updated effective July 1, 2026 (150% SAWW) max weekly TTD/PPD to **`$2,323/wk`**.
- **Washington (`WA`)**: Updated effective July 1, 2026 (120% SAMW, `$9,981/mo`) to **`$2,303/wk`** equivalent.
- **California (`CA`)**: Updated 2026 max weekly TTD from `$1,680` to **`$1,764/wk`** (`$1,764.11` eff. Jan 1, 2026; standard PD cap remains `$290/wk`).
- **Texas (`TX`)**: Updated FY 2027 (eff. Oct 1, 2026) max weekly TTD from `$1,231` to **`$1,314/wk`** and PPD/IIBs from `$862` to **`$920/wk`**.
- **Florida (`FL`)**: Updated 2026 max weekly TTD from `$1,295` to **`$1,358/wk`** and Impairment Income Benefits (75% TTD) from `$971` to **`$1,019/wk`**.
- **New York (`NY`)**: Updated effective July 1, 2026 max weekly TTD/PPD from `$1,218` to **`$1,282/wk`** (`$1,281.50`).
- **Illinois (`IL`)**: Updated effective July 15, 2026 max weekly TTD to **`$2,046/wk`** (`$2,045.63`).
- **Massachusetts (`MA`)**: Updated effective Oct 1, 2026 max weekly TTD to **`$2,007/wk`** (`$2,007.20`).
- **Wisconsin (`WI`)**: Updated statutory PPD cap effective Apr 1, 2026 under 2025 Wis. Act 145 from `$438` to **`$454/wk`** (TTD `$1,375/wk`).
- **Mississippi (`MS`)**: Updated 2026 max weekly TTD/PPD to **`$655/wk`** (`$654.63`, lowest statutory TTD ceiling nationally; 50-state spread updated from `3.5x` to **`3.71x`**; 50-state median TTD updated from `$1,223` to **`$1,305/wk`**).
- Updated remaining active 2026 statutory rate windows across all 50 states and added `rate_effective_period` to every record.

### Added (Schema `2.0.0` & Academic Infrastructure)
- **New 5th & 6th Normalized Datasets**: `data/federal-and-intl-statutes-2026.{csv,json}` (9 records) and `data/bls-saww-2026.{csv,json}` (50-state quarterly BLS QCEW SAWW & TTD adequacy ratio).
- **Standard Academic Geographic Keys**: Added US Census 2-digit `state_fips` (`01`–`56`), `iso_3166_2` (`US-AL`–`US-WY`), `census_region`, and `census_division` to all state tables.
- **Primary Statutory & Regulatory Provenance**: Joined statutory citations, official agency form numbers, penalties, filing deadlines, attorney fee caps, and epistemic provenance metadata directly into exported tables.
- **Formal Validation & Documentation Suite**: Draft 2020-12 JSON Schemas, `CODEBOOK.md`, `METHODOLOGY.md`, `CHECKSUMS.sha256`, `scripts/validate_datasets.py`, `examples/analyze_2026_benchmarks.py`, and `docs/github-actions-validate.yml`.

### Changed (Breaking Schema Normalization)
- **100% 1NF CSV ↔ JSON Parity**: Standardized JSON `records` from legacy `camelCase` keys to canonical `snake_case` keys matching CSV headers 1:1.
- **Scholarly Prose Hygiene**: Removed informal exclamation marks from structured text fields across all exported datasets.

---

## [v2026.12.0] — 2026-12-01 (Initial Public Release)
- Initial public CC BY 4.0 release of 4 tables (`class-codes-2026`, `state-wc-2026`, `state-bonds-2026`, `state-settlement-2026`), `datapackage.json`, `CITATION.cff`, and `LICENSE`.
