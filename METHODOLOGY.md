# Data Descriptor & Compilation Methodology (`v2026.12.8`)

## 1. Background & Summary

Cross-state empirical research on US commercial workers' compensation, statutory disability ceilings, workplace injury incidence, and commercial surety bonding is routinely impeded by pronounced subnational regulatory fragmentation. Unlike centralized federal insurance programs, US workers' compensation spans **50 state statutory regimes (plus the District of Columbia)** divided across three distinct actuarial governance models — **35 NCCI jurisdictions**, **11 Independent Rating Bureaus**, and **4 Monopolistic State Funds** — while surety bond requirements are dispersed across more than 150 state contractor licensing boards, motor vehicle divisions, and secretary of state offices.

The **CompBond Open Data `v2026.12.8`** release (Schema `2.3.0`) provides an open, FAIR-compliant **Relational** academic data suite spanning **11 tables and 1075 observations** (22 SHA-256 verified CSV + JSON files). All primary keys, foreign keys, numeric bounds, dates, and boolean indicators are atomic scalar columns suitable for direct relational joins; semicolon-delimited narrative text fields (such as `included_roles` and `mapped_compbond_class_codes`) are preserved for backward-compatible human readability, while the many-to-many NAICS-to-class-code crosswalk is explicitly decomposed into an atomic First Normal Form (`1NF`) bridge table (`naics-class-code-bridge-2026`).

### Four-Tier Epistemic Provenance Architecture

To prevent empirical conflation of official federal statistical outputs, statutory legal rules, official state agency rankings, and author-curated editorial priors, every table and analytic field in `v2026.12.8` is classified under an explicit **four-tier epistemic taxonomy**:

| Epistemic Tier | Data Class | Tables / Key Columns | Recommended Research Use |
| --- | --- | --- | --- |
| **Tier 1** | **Official Federal Statistical APIs** (`bls_official_qcew`, `bls_official_soii`) | `panel-bls-qcew-2019-2026` (459 rows), `bls-saww-2026` (50 rows), `bls-soii-injury-rates-2021-2025` (46 NAICS × 5 yrs = 230 rows) | Primary econometric dependent/independent variables; longitudinal wage, construction payroll exposure, and national OSHA injury panel regressions. |
| **Tier 2** | **Primary Statutory & Regulatory Codification** (`statutory_exact`, `regulatory_rule`) | `state-settlement-2026` (50 rows), `state-bonds-2026` (50 rows), `federal-and-intl-statutes-2026` (14 rows), `compliance-enforcement-2026` (25 rows), plus statutory bureau/statute/exemption columns in `state-wc-2026` | Policy difference-in-differences, statutory TTD cap-to-SAWW ratios, institutional governance classification, and regulatory compliance modeling. |
| **Tier 3** | **Verbatim Official Agency Benchmark Digitization** (`oregon_dcbs_official`) | `oregon-dcbs-wc-rate-ranking-2024` (51 jurisdictions, Report `440-2083`) and joined `oregon_dcbs_2024_*` columns in `state-wc-2026` | Audited pure-government dependent or control variable for cross-state workers' compensation pricing comparisons. |
| **Tier 4** | **Author-Curated Editorial Market-Range Priors & Crosswalk** (`public_benchmark_range`, `composite_public_benchmark`, `heuristic_crosswalk`) | `class-codes-2026` (50 codes), `rate_multiplier` & `ghost_policy_cost_range` in `state-wc-2026`, `naics-class-code-bridge-2026` (46 atomic pairs) | Exploratory descriptive stratification and industry-to-class-code mapping — synthesized editorially from public filings (not algorithmically reproducible from raw filings) and **never** suitable as causal pricing variables (use Tier 3 `oregon_dcbs_2024_index_usd` instead). |

Every jurisdiction-level table is standardized on **US Census 2-digit zero-padded FIPS codes (`state_fips`)**, **ISO 3166-1 country codes (`iso_3166_1`)**, **strictly subdivision-scoped ISO 3166-2 codes (`iso_3166_2`, nullable for federal/national rows)**, and **US Census Regions and Divisions** to support direct relational joins with BLS, Census CBP, ACS, NAIC Statutory Filings, NASI annual reports, and FRED.

---

## 2. Compilation Protocol, Reproducible Collectors & Primary Sources

Statutory cross-sectional tables are audited on a **semi-annual verification cycle** aligned with the two dominant US statutory rate-reset dates (**January 1** and **July 1**, plus **October 1** fiscal resets in CT, MA, RI, and TX), supplemented by a daily automated 50-state `.gov` freshness sentinel and weekly BLS QCEW sync.

### 2.1 Open-Source Pure Public-API Collection Scripts
All Tier 1 federal statistical tables in this repository can be independently reproduced from scratch using standalone, zero-API-key Node.js 18+ collectors bundled directly inside `scripts/`:

1. **`scripts/fetch_bls_qcew_panel.mjs`** — Queries the official **U.S. BLS QCEW Open Data CSV API (`https://data.bls.gov/cew/data/api/`)**:
   - All-Industry Total Covered (`own_code = 0`, `industry_code = 10`, `agglvl_code = 50`, `size_code = 0`) for `2019/a`–`2025/a`, `2026/1`, and `2026/2`.
   - Private Construction Sector (`own_code = 5`, `industry_code = 23`, `agglvl_code = 54`, `size_code = 0`) for `2019/a`–`2025/a`, `2026/1`, and `2026/2`.
   - Deterministic sort by `(state_fips, year, period_label)` and automatic CIPSEA `disclosure_code === "N"` null encoding.
   - Rebuilds both `data/panel-bls-qcew-2019-2026.{csv,json}` (459 rows) and `data/bls-saww-2026.{csv,json}` (50 rows joined against exact-cent `max_weekly_ttd_exact_usd` from `data/state-settlement-2026.json`).
2. **`scripts/fetch_bls_soii_rates.mjs`** — Queries the official **U.S. BLS SOII Public API v1 (`https://api.bls.gov/publicAPI/v1/timeseries/data/`)**:
   - Private Industry (`area_code = 100`) annual incidence rates per 100 full-time equivalent (FTE) workers (`data_type = 3`): Total Recordable Cases (`TRC`, `case_type = 1`), Days Away/Restricted/Transfer (`DART`, `case_type = 2`), and Days Away from Work (`DAFW`, `case_type = 3`) across all **46 NAICS industries** (43 mutually exclusive leaf industries + 3 parent benchmarks, `2021–2025`), preserving exact BLS Series IDs (`ISU...31100`, `ISU...32100`, `ISU...33100`) and uniform 1-decimal CSV formatting.
   - Rebuilds both `data/bls-soii-injury-rates-2021-2025.{csv,json}` (230 rows) and the atomic 1NF bridge table `data/naics-class-code-bridge-2026.{csv,json}` (46 pairs) against `data/class-codes-2026.json`.

### 2.2 Primary Statutory, Agency & International Sources
1. **State Workers' Compensation Weekly Benefit Bulletins (50 States)**: Official active 2026 maximum TTD and PPD benefit bulletins published by state departments of labor, industrial commissions, and workers' compensation boards (e.g., CA DIR/DWC, TX TDI-DWC, FL CFO/DWC, NY WCB, IL IWCC, IA DWC, WA L&I, WI DWD, AZ ICA, NV DIR).
2. **Oregon Department of Consumer and Business Services (DCBS) — Report `440-2083`**:
   - *2024 Oregon Workers' Compensation Premium Rate Ranking* (`https://www.oregon.gov/DCBS/DCBSPubs/reports/general/prem-rpt/24-2083.pdf`), Table 1 (pp. 11–12), covering all 50 US states + DC using a constant 50-class Oregon-weighted payroll mix (study median = `$1.09` per `$100` payroll).
3. **Rating Bureau & Monopolistic Fund Classifications**: Public classification schedules and rule summaries published by independent rating bureaus (CA WCIRB, NY NYCIRB, PA PCRB, DE DCRB, NJ NJCRIB, MA WCRIBMA, MN MWCIA, WI WCRB, MI CAOM, NC NCRB, IN ICRB) and monopolistic state funds (Ohio BWC, Washington L&I, North Dakota WSI, Wyoming DWS).
4. **State Surety Bond Statutes & Agency Forms**: State legislative codes and active licensing forms published by contractor licensing boards (e.g., CA CSLB, WA L&I, OR CCB, AZ ROC, NV NSCB, MD MHIC), motor vehicle divisions (DMV/BMV/MVD/MVA), and Secretaries of State.
5. **Federal & UK Statutes**:
   - U.S. DOL EBSA: ERISA Section 412 (`29 U.S.C. § 1112`; `29 CFR § 2580.412`; `29 CFR § 2520.104-46`).
   - FMCSA: `49 U.S.C. § 13906`; `49 CFR § 387.307` (updated through `91 FR 45661`, July 21, 2026).
   - SBA / GSA / FAR: SBA Surety Bond Guarantee (`15 U.S.C. § 694b`; `13 CFR Part 115`); Federal Miller Act (`40 U.S.C. §§ 3131–3134`; `FAR 28.102`).
   - U.S. CBP: `19 U.S.C. § 1623`; `19 CFR Part 113` (`§ 113.13(c)`); CBP Directive `3510-004`.
   - IRS & CMS: `26 U.S.C. § 104(a)(1)` (Pub. 525); `26 CFR § 1.62-2` (Pub. 463); `42 U.S.C. § 1395y(b)(2)` (WCMSA Reference Guide).
   - UK HSE / HMRC: Employers' Liability (Compulsory Insurance) Act 1969 (`SI 1998/2573`, HSE40); Finance Act 1994 (12% IPT).

### 2.3 Primary Source URLs vs. Secondary Documentation URIs (`canonical_url`)
Every statutory record stores the authoritative government endpoint (`agency_url`, `official_agency_url`, `contractor_board_url`, `source_api_url`, or `source_report_url`) as its **primary provenance pointer**. Fields named `canonical_url`, `canonical_guide_url`, `contractor_url`, `auto_dealer_url`, and `bonded_title_url` (including `bls-saww-2026.canonical_url`, which is appended during assembly and is not a primary BLS API field) are **secondary documentation URIs** linking to CompBond's structured human-readable reference pages; they are never substitutes for primary `.gov` / `.gov.uk` statutory citations.

### 2.4 Non-Copyright Compliance Statement
CompBond **does not scrape, reproduce, or redistribute copyrighted proprietary manuals, loss-cost tables, or subscriber-only underwriting guides** published by NCCI Holdings, Inc. or private insurers. All `class-codes-2026` pricing metrics are broad, publicly observable US benchmark intervals compiled from public state DOI filings, independent bureaus, and state funds, explicitly tagged as Tier 4 (`provenance_tier = "public_benchmark_range"`).

---

## 3. Concordance Audit & Normalization Formulas

### 3.1 Tier 4 vs. Tier 3 Concordance Audit (`rate_multiplier` vs. Oregon DCBS CY 2024)
Because CompBond's `rate_multiplier` (`state-wc-2026`) is a **Tier 4 heuristic relative benchmark (`composite_public_benchmark`)**, `state-wc-2026` pairs it side-by-side with the **Tier 3 official government benchmark** — **Oregon DCBS Report `440-2083` CY 2024** — and reproduces exact parametric and non-parametric rank concordance across all 50 US states (`python3 examples/analyze_2026_benchmarks.py`):

| Benchmark Pair (`n = 50` US States) | Pearson $r$ | Spearman $\rho$ (midrank) | Epistemic Guidance |
| --- | ---: | ---: | --- |
| Tier 4 CompBond `rate_multiplier` vs. Tier 3 Oregon DCBS CY 2024 `index_rate_per_100_payroll_usd` | **`0.8269`** | **`0.8472`** | Internal consistency / concordance diagnostic only (not independent causal validation); residual dispersion reflects post-2024 rate filings, Oregon's 50-class fixed industrial weighting vs. national multi-sector mix, and dividend adjustments. **Use `oregon_dcbs_2024_index_usd` (Tier 3) for causal/econometric regressions.** |

### 3.2 Exact Published Cents & Exact `52/12` Monthly-to-Weekly Conversion (`state-settlement-2026`)
`state-settlement-2026` preserves **both** the rounded whole-dollar weekly ceiling (`max_weekly_ttd_usd`, `max_weekly_ppd_usd`) for human readability **and** exact published cent precision (`max_weekly_ttd_exact_usd`, `max_weekly_ppd_exact_usd`).

Four US jurisdictions codify statutory disability maximums on a **monthly** rather than weekly basis (flagged via `is_monthly_converted = true`). Starting in `v2026.12.7`, all four are converted strictly via exact rational division by **`52 / 12` weeks per month** (`ROUND_HALF_UP` to nearest cent, eliminating prior `÷ 4.3333` 1-cent truncation drift):
- **Arizona (`A.R.S. § 23-1041(E)`)**: 2026 Max Average Monthly Wage `$6,131.00/mo` × `2/3` = `$4,087.33/mo` ÷ `(52/12)` = **`$943.23/wk`** (rounded `$943`).
- **Nevada (`NRS 616C.475`)**: FY 2027 (eff. Jul 1, 2026) max monthly compensation `$5,691.79/mo` ÷ `(52/12)` = **`$1,313.49/wk`** (rounded `$1,313`).
- **Washington (`RCW 51.32.060`)**: Eff. Jul 1, 2026 (120% SAMW), max monthly TTD `$9,981.00/mo` ÷ `(52/12)` = **`$2,303.31/wk`** (rounded `$2,303`).
- **Wyoming (`Wyo. Stat. § 27-14-403`)**: Quarterly-indexed statewide average monthly wage `$5,620.33/mo` ÷ `(52/12)` = **`$1,297.00/wk`** (rounded `$1,297`; PPD `2/3` = `$864.67/wk`).

$$\text{Exact Weekly Equivalent (USD)} = \operatorname{round}_{2}\!\left(\frac{\text{Monthly Statutory Max}}{52 / 12}\right)$$

### 3.3 Gross AWW vs. Spendable (After-Tax) Wage-Base Taxonomy (`state-settlement-2026`)
Every state record explicitly codes `wage_base_type`:
- **`spendable_after_tax` (5 states)**: **Alaska (`AK`, 80%), Connecticut (`CT`, 75%), Iowa (`IA`, 80%), Maine (`ME`, 80%), and Michigan (`MI`, 80%)**, which compute weekly TTD/PPD as `75%` or `80%` of spendable after-tax earnings using official tax/exemption tables.
- **`gross_aww` (45 states)**: All remaining jurisdictions, typically applying `66.67%` of gross Average Weekly Wage, with statutory exceptions at `60%` (**Massachusetts**, **New Hampshire**, and **Washington** base single rate), `62%` (**Rhode Island**, which repealed its legacy 75% spendable base for new injuries effective January 1, 2022 under `R.I. Gen. Laws § 28-33-17`), `67%` (**Idaho**), and `70%` (**New Jersey**, **Oklahoma**, and **Texas**).

### 3.4 Exact-Cent Derived Scheduled Extremity Ceilings, Non-Scheduled PPD Nullability & SAWW Adequacy (`v2026.12.8`)
To eliminate both rounding drift across fractional-cent states and synthetic scheduled-week placeholders in non-scheduled-weeks regimes:
- **36 `scheduled_weeks` states**: `arm_scheduled_max_usd`, `leg_scheduled_max_usd`, and `hand_scheduled_max_usd` are computed strictly as `round(body_part_weeks * max_weekly_ppd_exact_usd, 2)` (e.g., New York `$1,281.50/wk × 312 wks = $399,828.00`), and `statutory_arm_cap_usd` equals `arm_scheduled_max_usd`.
- **14 non-scheduled-weeks jurisdictions (`v2026.12.8`)**: All 11 scheduled-week and scheduled-max columns (`arm_weeks` through `hand_scheduled_max_usd`) are strictly coded `null` (`""` in CSV) alongside explicit `ppd_regime_type` (`"fixed_dollar_schedule"` for **Washington** under `RCW 51.32.080` with exact `statutory_arm_cap_usd = $158,599.41`; `"wpi_impairment_rating"` with `statutory_arm_cap_usd = null` across `AK, CA, FL, KY, MN, MT, ND, NV, OR, TN, TX, WV, WY`) and transparent per-state `provenance_notes`.
- `bls-saww-2026.statutory_max_ttd_usd` stores exact published cents (`max_weekly_ttd_exact_usd`), ensuring `ttd_cap_to_bls_saww_pct = round((statutory_max_ttd_usd / bls_avg_weekly_wage_usd) * 100, 1)` is 100% self-consistent across all 50 states.

### 3.5 Hand-Audited Surety Bond Numeric Bounds, Percentage Flag & Municipal Nullability (`state-bonds-2026`)
- `contractor_bond_baseline_usd`, `contractor_bond_min_usd`, `contractor_bond_max_usd`, `contractor_is_tiered`, and `is_percentage_based_bond` (`true` for **Delaware**, whose non-resident contractor tax bond under `30 Del. C. § 2502(b)` is `6%` of contract value with `baseline = min = max = null`; `false` for all 49 fixed-USD states, with **North Carolina** baseline `175000` strictly satisfying `min <= baseline <= max`).
- `contractor_board_url` is strictly **`null`** (`""` in CSV) across the **7 purely municipal-regulated jurisdictions** (`CO, IN, KY, MO, NY, OH, WY`) that lack a statewide contractor licensing board portal, avoiding misrepresentation of a single city website as statewide authority.
- `notary_bond_required` (`true` in `30/50` states; `false` in `20/50` states) and `notary_bond_usd` (strictly `null` whenever `notary_bond_required = false`; median `$10,000`, range `$500`–`$50,000`).

### 3.6 Handling of BLS QCEW CIPSEA Complementary Disclosure Suppression (`panel-bls-qcew-2019-2026`)
Under the Confidential Information Protection and Statistical Efficiency Act (CIPSEA), BLS suppresses Private Construction (`NAICS 23`, `own_code = 5`) employment and wage totals via `disclosure_code = "N"` whenever secondary disclosure suppression is required to protect smaller government construction cells (`own_code = 2` or `3`) from residual subtraction — while continuing to publish exact `establishments` counts.

In raw BLS CSV files, suppressed numeric cells appear as literal `0`. **Treating CIPSEA-suppressed `0`s as valid zeros introduces severe downward measurement bias in panel regressions.** CompBond's open-source collector (`scripts/fetch_bls_qcew_panel.mjs`) explicitly inspects `disclosure_code`:
- Across all **459** observations (`51 jurisdictions × 9 periods`), **100% of All-Industry Total Covered (`NAICS 10`) cells (459/459)** and **100% of `2019–2024` Private Construction cells (306/306)** are fully disclosed.
- For the **40** Private Construction cells suppressed by BLS in `2025` (17 jurisdictions), `2026 Q1` (14 jurisdictions), and `2026 Q2` (9 jurisdictions), `construction_disclosure_suppressed` is set to `true` and all six suppressed employment, wage, and share fields are coded as explicit **`null`** (`""` in CSV), while exact disclosed `construction_establishments` are retained.
- Similarly, in `bls-soii-injury-rates-2021-2025` (230 rows), the **1** BLS-suppressed cell (`NAICS 238320` Painting Contractors, `2022`, `DAFW` Series `ISUCON23832033100`) is strictly coded `null`.

---

## 4. Technical Validation & Quality Assurance

Every release is audited via our zero-dependency verification suite ([`scripts/validate_datasets.py`](scripts/validate_datasets.py); CI template in [`docs/github-actions-validate.yml`](docs/github-actions-validate.yml)):

1. **JSON Schema Draft 2020-12 Validation**: All **11** dataset JSON files validated against `schemas/*.schema.json` with `additionalProperties: false`, strict regex patterns (`state_fips`, `iso_3166_1`, `iso_3166_2`, ISO dates, BLS SOII Series IDs, official `.gov` URLs), enums, and numeric bounds.
2. **100% CSV ↔ JSON Parity**: Verifies identical column names, identical column order, identical row counts, and exact numeric/boolean/null/string cell equivalence across all **11 CSV/JSON pairs (1,075 observations)**.
3. **Frictionless Data Package Primary Key & Foreign Key Enforcement**: Validates `datapackage.json` resource completeness, field-list parity, **100% primary key uniqueness** (including composite keys `["state_code", "period_label"]` on `panel-bls-qcew-2019-2026`, `["naics_code", "year"]` on `bls-soii-injury-rates-2021-2025`, and `["naics_code", "class_code"]` on `naics-class-code-bridge-2026`), and **100% foreign key referential integrity**.
4. **Actuarial, Statutory & Federal Statistical Invariants**:
   - Class codes: `rate_low <= benchmark_mid <= rate_high` across all 50 codes.
   - Bureau governance split: exact `35 NCCI / 11 Independent / 4 Monopolistic`.
   - Oregon DCBS CY 2024: exact ranks `1..51`, monotonic non-increasing index rates, and 1:1 parity with joined columns in `state-wc-2026`.
   - Surety bonds: `min <= baseline <= max` for all non-null contractor & dealer bounds, `(baseline is None) == is_percentage_based_bond`, and `(notary_bond_usd is not None) == notary_bond_required`.
   - Settlement caps & BLS SAWW: `PPD <= TTD` (both integer and exact cents), `|exact - int| <= $0.51`, strict `null` coding across all 11 scheduled columns for all 14 non-scheduled jurisdictions (`WA` `fixed_dollar_schedule` with `statutory_arm_cap_usd = $158,599.41`; 13 `wpi_impairment_rating` states with `statutory_arm_cap_usd = null`), exact-cent derivation of `arm/leg/hand_scheduled_max_usd = round(weeks * max_weekly_ppd_exact_usd, 2)` across all 36 `scheduled_weeks` states, and exact-cent `bls-saww-2026.statutory_max_ttd_usd == max_weekly_ttd_exact_usd`.
   - Compliance enforcement: strict ISO 3166-1 (`US`/`GB`) and strictly nullable ISO 3166-2 (`US-XX` for state rules, `null` for federal/UK rules).
   - BLS QCEW panel: exact `51 × 9 = 459` balanced `(state_code, period_label)` cells, strict CIPSEA null-coding invariant on all 40 suppressed rows, `construction < total_covered` on all disclosed rows, and exact `2026 Q2` SAWW parity against `bls-saww-2026`.
   - BLS SOII panel & atomic bridge: exact `46 NAICS × 5 years = 230` rows (43 leaf + 3 parent), consistent 1-decimal CSV formatting, strict OSHA recordkeeping subset identity `DAFW <= DART <= TRC`, and 100% dual referential integrity on all 46 rows of `naics-class-code-bridge-2026`.
5. **Scholarly Prose Hygiene**: Zero informal exclamation marks, zero leading/trailing whitespace, zero sentinel `"NaN"` / `"undefined"` strings.
6. **Cross-Document Metadata Parity & Cryptographic Digest Sync**: Automatically checks that `README.md`, `CITATION.cff`, `.zenodo.json`, `datapackage.json`, `METHODOLOGY.md`, and `CODEBOOK.md` agree on exact release version, observation counts (`1075` total / `459` panel), ORCID attribution, and canonical `github.com/compbond/compbond-open-data` repository URLs, alongside all **22 SHA-256 digests** in [`CHECKSUMS.sha256`](CHECKSUMS.sha256).

---

## 5. Limitations & Measurement Caveats

1. **PPD Structural Heterogeneity**: Comparing `max_weekly_ppd_usd` across states requires controlling for statutory regime architecture — e.g., **Wisconsin** pairs `$454.00/wk` PPD with a 500-week arm schedule (`$227,000.00`), **Pennsylvania** pairs 410 arm weeks with full TTD-tier weekly rates (`$1,394.00/wk` = `$571,540.00`), **California** caps standard PD at `$290.00/wk` while granting life pensions for PD ≥ 70%, and **Rhode Island**'s `$180.00/wk` specific-loss schedule pays *in addition to* ongoing weekly indemnity.
2. **Oregon DCBS Constant-Mix Weighting**: Oregon DCBS CY 2024 index rates weight 50 classifications using **Oregon's** payroll distribution to isolate pure pricing differences from state industry composition; states with heavy mining, maritime, or agricultural sectors may exhibit different aggregate employer costs than the 50-class standardized index.
3. **Two-Sided BLS QCEW Quarterly Seasonality (`2026 Q1` vs. `2026 Q2` vs. Annual Averages)**: In `panel-bls-qcew-2019-2026`, periods `2019–2025` are full-year annual averages (`period_type = "annual"`) whereas `2026 Q1` and `2026 Q2` are quarterly observations (`period_type = "quarterly"`). Single-quarter denominators exhibit opposite seasonal biases: Q1 bonus spikes (+6.23% median above 2025; +22.84% in NY) depress cap-to-SAWW ratios (91.8% median; 14/50 states ≥100%), whereas Q2 omits Q1/Q4 bonuses and reflects seasonal lower-wage hiring, falling below 2025 annual SAWW in 30/51 jurisdictions (−0.30% median) despite +4.00% median YoY growth and overstating 49/50 state cap-to-SAWW ratios by +4.08 pp median relative to trend-annualized 2026 SAWW (inflating R3.8 compliance from 15/50 to 21/50 states). Policy and econometric studies should prefer annual or four-quarter rolling SAWW denominators (`period_type == "annual"` or rolling 4-quarter means).
4. **CIPSEA Size Selection & BLS SOII Bridge Attrition**: The 7 jurisdictions CIPSEA-suppressed in all three recent periods (`AK, DC, DE, MA, RI, SD, VT`) have a 2024 median covered employment of `477,336` (~1/5th of the `2,381,354` median across 30 never-suppressed states), warning against unweighted complete-case 2025–2026 construction regressions. In `bls-soii-injury-rates-2021-2025`, filter to `is_leaf_industry == true` ($n = 43$) to avoid double-counting parent aggregates (`000000`, `238`, `2381`); when joining to `naics-class-code-bridge-2026`, note that `13/43` (`30.2%`) leaf industries have no bridge match (including all 8 manufacturing industries) and filtering an inner join to `direct_trade_match` drops `25/43` (`58.1%`) leaf sectors.
5. **Washington Per-Hour Rating**: Washington L&I assesses workers' compensation premiums per **worker-hour** rather than per `$100` of payroll; both `rate_multiplier` and Oregon DCBS convert WA rates into annualized per-`$100`-payroll equivalents for interstate comparison.
6. **Municipal Contractor Bond Overrides**: In the 28 states coded `Trade / Local` under `contractor_scope`, cities and counties impose independent local license and permit bond limits that vary by municipality; the 7 states lacking any statewide contractor board portal (`CO, IN, KY, MO, NY, OH, WY`) intentionally code `contractor_board_url = null`.
7. **No Legal, Tax, or Actuarial Advice**: Datasets are published strictly for academic research, economic journalism, and educational benchmarking under CC BY 4.0. Always confirm binding obligations against official state statutes and licensed professionals.

---

## 6. Maintenance & Public Corrections SLA

CompBond refreshes BLS QCEW weekly on an automated schedule, monitors 50-state `.gov` agencies daily via its regulatory freshness sentinel, audits all statutory tables semi-annually (following January 1 and July 1 statutory rate resets), and investigates documented corrections submitted via [GitHub Issues](https://github.com/compbond/compbond-open-data/issues) or [compbond.com/contact](https://compbond.com/contact) within **5 business days**. Every substantive revision increments the semantic release version (`YYYY.MM.patch`) and is logged in [`CHANGELOG.md`](CHANGELOG.md).
