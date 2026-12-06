# Data Descriptor & Compilation Methodology (`v2026.12.5`)

## 1. Background & Summary

Cross-state empirical research on US commercial workers' compensation, occupational injury benefit adequacy, workplace injury incidence, and commercial surety bonding is routinely impeded by extreme regulatory fragmentation. Unlike centralized federal insurance programs, US workers' compensation spans **50 state statutory regimes (plus the District of Columbia)** divided across three distinct actuarial governance models — **35 NCCI jurisdictions**, **11 Independent Rating Bureaus**, and **4 Monopolistic State Funds** — while surety bond requirements are dispersed across more than 150 state contractor licensing boards, motor vehicle divisions, and secretary of state offices.

The **CompBond Open Data `v2026.12.5`** release (Schema `2.2.0`) provides a clean, relational, strictly **First Normal Form (`1NF`)** academic data suite spanning **10 normalized tables and 879 observations**:

1. **Cross-Sectional 2026 Statutory & Regulatory Micro-Tables** (`class-codes-2026`, `state-wc-2026`, `state-bonds-2026`, `state-settlement-2026`, `federal-and-intl-statutes-2026` [14 programs updated through `91 FR 45661`], `bls-saww-2026` [BLS QCEW `2026 Q2`]), featuring exact published cent-precision TTD/PPD benefit caps, spendable vs. gross wage-base indicators, monthly-conversion flags, and hand-audited numeric surety bond min/max bounds.
2. **Official 9-Period Longitudinal Economic Panel** (`panel-bls-qcew-2019-2026`, 459 balanced observations across all 50 US states + DC, `2019–2025` annual averages + `2026 Q1` Rev 1 + `2026 Q2`) compiled reproducibly from the U.S. BLS QCEW Open Data API, pairing Total Covered SAWW with Private Construction (`NAICS 23`) payroll exposure and rigorous CIPSEA confidentiality-suppression handling.
3. **Official External Cross-State Rate Benchmark** (`oregon-dcbs-wc-rate-ranking-2024`, 51 jurisdictions incl. DC), a verbatim machine-readable digitization of Table 1 from **Oregon DCBS Report `440-2083` (CY 2024)** joined into `state-wc-2026` to provide transparent external-validity auditing of CompBond's composite cost index.
4. **Official Multi-Year Occupational Injury Incidence Panel** (`bls-soii-injury-rates-2021-2025`, 80 observations across 16 private-sector NAICS industries × 5 years), compiled directly from the U.S. BLS SOII Public API v1 with exact official Series IDs and mapped to CompBond's 4-digit workers' compensation class codes.
5. **2026 Statutory Compliance Enforcement & Penalty Matrix** (`compliance-enforcement-2026`, 25 primary-source rules × 18 columns), distilling federal CFR deadlines (`49 CFR § 387.307` / `91 FR 45661`, `29 CFR § 2520.104-46`, `19 CFR § 113.13`, `13 CFR Part 115`), state stop-work and licensing mandates (`CA`, `FL`, `NY`, `TX`, `WA`, `OH`), NCCI policy endorsements, and UK HSE/HMRC enforcement schedules.

Every jurisdiction-level table is standardized on **US Census 2-digit zero-padded FIPS codes (`state_fips`)**, **ISO 3166-2 subdivision codes (`iso_3166_2`)**, and **US Census Regions and Divisions** to support zero-friction econometric, legal, and actuarial joins with external microdata (BLS, Census CBP, ACS, NAIC Statutory Filings, NASI annual reports, and FRED).

---

## 2. Compilation Protocol & Primary Sources

Statutory cross-sectional tables are audited on a **semi-annual verification cycle** aligned with the two dominant US statutory rate-reset dates (**January 1** and **July 1**, plus **October 1** fiscal resets in CT, MA, RI, and TX), supplemented by a daily automated 50-state `.gov` freshness sentinel and weekly BLS QCEW sync.

### 2.1 Primary Statutory & Government Data Sources
1. **State Workers' Compensation Weekly Benefit Bulletins (50 States)**: Official active 2026 maximum TTD and PPD benefit bulletins published by state departments of labor, industrial commissions, and workers' compensation boards (e.g., CA DIR/DWC, TX TDI-DWC, FL CFO/DWC, NY WCB, IL IWCC, IA DWC, WA L&I, WI DWD, AZ ICA, NV DIR).
2. **U.S. Bureau of Labor Statistics — QCEW Open Data CSV API (`data.bls.gov/cew/data/api/`)**:
   - All-Industry Total Covered (`own_code = 0`, `industry_code = 10`, `agglvl_code = 50`) for `2019/a`–`2025/a`, `2026/1`, and `2026/2`.
   - Private Construction Sector (`own_code = 5`, `industry_code = 23`, `agglvl_code = 54`) for `2019/a`–`2025/a`, `2026/1`, and `2026/2`.
   - Reproducibly built via `compbond/scripts/build-bls-panel.mjs` (zero API key, deterministic sort by `state_fips`, `year`).
3. **Oregon Department of Consumer and Business Services (DCBS) — Report `440-2083`**:
   - *2024 Oregon Workers' Compensation Premium Rate Ranking* (`https://www.oregon.gov/DCBS/DCBSPubs/reports/general/prem-rpt/24-2083.pdf`), Table 1 (pp. 11–12), covering all 50 US states + DC using a constant 50-class Oregon-weighted payroll mix (study median = `$1.09` per `$100` payroll).
4. **U.S. Bureau of Labor Statistics — SOII Public API v1 (`api.bls.gov/publicAPI/v1/timeseries/data/`)**:
   - Private Industry (`area_code = 100`) annual incidence rates per 100 full-time equivalent (FTE) workers (`data_type = 3`): Total Recordable Cases (`TRC`, `case_type = 1`), Days Away/Restricted/Transfer (`DART`, `case_type = 2`), and Days Away from Work (`DAFW`, `case_type = 3`) across 16 NAICS industries (`2021–2025`), storing every exact BLS Series ID (`ISU...31100`, `ISU...32100`, `ISU...33100`).
5. **Rating Bureau & Monopolistic Fund Classifications**: Public classification schedules and rule summaries published by independent rating bureaus (CA WCIRB, NY NYCIRB, PA PCRB, DE DCRB, NJ NJCRIB, MA WCRIBMA, MN MWCIA, WI WCRB, MI CAOM, NC NCRB, IN ICRB) and monopolistic state funds (Ohio BWC, Washington L&I, North Dakota WSI, Wyoming DWS).
6. **State Surety Bond Statutes & Agency Forms**: State legislative codes and active licensing forms published by contractor licensing boards (e.g., CA CSLB, WA L&I, OR CCB, AZ ROC, NV NSCB, MD MHIC), motor vehicle divisions (DMV/BMV/MVD/MVA), and Secretaries of State.
7. **Federal & UK Statutes**:
   - U.S. DOL EBSA: ERISA Section 412 (`29 U.S.C. § 1112`; `29 CFR § 2580.412`).
   - FMCSA: `49 U.S.C. § 13906`; `49 CFR § 387.307`.
   - GSA / FAR: Federal Miller Act (`40 U.S.C. §§ 3131–3134`; `FAR 28.102`).
   - U.S. CBP: `19 U.S.C. § 1623`; `19 CFR Part 113`; CBP Directive `3510-004`.
   - IRS: `26 U.S.C. § 104(a)(1)` (Publication 525).
   - CMS: `42 U.S.C. § 1395y(b)(2)` (WCMSA Reference Guide).
   - UK HSE: Employers' Liability (Compulsory Insurance) Act 1969 (`SI 1998/2573`, HSE40).

### 2.2 Non-Copyright Compliance Statement
CompBond **does not scrape, reproduce, or redistribute copyrighted proprietary manuals, loss-cost tables, or subscriber-only underwriting guides** published by NCCI Holdings, Inc. or private insurers. All `class-codes-2026` pricing metrics are broad, publicly observable US benchmark intervals derived from public state DOI filings, independent bureau publications, and state funds, explicitly tagged with `provenance_tier = "public_benchmark_range"`.

---

## 3. External Validity Audit & Normalization Formulas

### 3.1 External Validity of CompBond Cost Index vs. Oregon DCBS CY 2024
Because CompBond's `rate_multiplier` (`state-wc-2026`) is a composite cross-state index (`composite_public_benchmark`), `v2026.12.2` joins the gold-standard external government benchmark — **Oregon DCBS Report `440-2083` CY 2024** — directly into `state-wc-2026` and computes exact parametric and non-parametric rank agreement across all 50 US states (`scripts/analyze_2026_benchmarks.py`):

| Benchmark Pair (`n = 50` US States) | Pearson $r$ | Spearman $\rho$ (midrank) | Notes |
| --- | ---: | ---: | --- |
| CompBond `rate_multiplier` vs. Oregon DCBS CY 2024 `index_rate_per_100_payroll_usd` | **`0.8269`** | **`0.8472`** | High convergent validity; residual dispersion reflects post-2024 rate filings, Oregon's 50-class fixed industrial weighting vs. national multi-sector mix, and carrier-dividend adjustments in monopolistic funds. |

Researchers requiring an audited pure-government dependent or control variable for cross-state workers' compensation pricing should use `oregon_dcbs_2024_index_usd` (or Table 8 `oregon-dcbs-wc-rate-ranking-2024`, which also includes District of Columbia) directly.

### 3.2 Exact Published Cents & Monthly-to-Weekly Statutory Cap Conversion (`state-settlement-2026`)
`v2026.12.2` preserves **both** the rounded whole-dollar weekly ceiling (`max_weekly_ttd_usd`, `max_weekly_ppd_usd`) for backward compatibility **and** exact published cent precision (`max_weekly_ttd_exact_usd`, `max_weekly_ppd_exact_usd`).

Four US jurisdictions codify statutory disability maximums on a **monthly** rather than weekly basis (flagged via `is_monthly_converted = true`):
- **Arizona (`A.R.S. § 23-1041(E)`)**: 2026 Max Average Monthly Wage `$6,131.00/mo` × `66.67%` = `$4,087.33/mo` → **`$943.24/wk`** (rounded `$943`).
- **Nevada (`NRS 616C.475`)**: FY 2027 (eff. Jul 1, 2026) max monthly compensation `$5,691.79/mo` → **`$1,313.49/wk`** (rounded `$1,313`).
- **Washington (`RCW 51.32.060`)**: Eff. Jul 1, 2026 (120% SAMW), max monthly TTD `$9,981.00/mo` → **`$2,303.32/wk`** (rounded `$2,303`).
- **Wyoming (`Wyo. Stat. § 27-14-403`)**: Quarterly-indexed statewide average monthly wage `$5,620.33/mo` → **`$1,297.01/wk`** (rounded `$1,297`).

Monthly statutory ceilings are normalized to weekly equivalents using the standard actuarial divisor of **4.3333 weeks per month** (`52 ÷ 12`):

$$\text{Exact Weekly Equivalent (USD)} = \operatorname{round}_{2}\!\left(\frac{\text{Monthly Statutory Max}}{52 / 12}\right)$$

### 3.3 Gross AWW vs. Spendable (After-Tax) Wage-Base Taxonomy (`state-settlement-2026`)
Every state record now explicitly codes `wage_base_type`:
- **`spendable_after_tax` (6 states)**: **Alaska (`AK`), Connecticut (`CT`), Iowa (`IA`), Maine (`ME`), Michigan (`MI`), and Rhode Island (`RI`)**, which compute weekly TTD/PPD as `75%` or `80%` of spendable after-tax earnings using official tax/exemption tables.
- **`gross_aww` (44 states)**: All remaining jurisdictions, typically applying `66.67%` of gross Average Weekly Wage (with statutory exceptions such as **New Hampshire** at `60%` of gross AWW and **Massachusetts** / **Ohio** initial-period formulas).

### 3.4 Derived Scheduled Extremity Ceilings (`state-settlement-2026`)
Three derived columns (`arm_scheduled_max_usd`, `leg_scheduled_max_usd`, `hand_scheduled_max_usd`) are computed deterministically as `body_part_weeks × max_weekly_ppd_usd`. They represent unadjusted scheduled indemnity ceilings for 100% anatomical loss and exclude medical care, vocational rehabilitation, disfigurement awards, and unscheduled body-as-a-whole / lifetime pension claims.

### 3.5 Hand-Audited Surety Bond Numeric Bounds (`state-bonds-2026`)
In addition to preserving complete statutory text (`contractor_bond_amount`, `dealer_bond_amount`, `notary_bond_amount`) and entry-tier baselines (`*_baseline_usd`), `v2026.12.2` introduces 7 hand-audited quantitative variables:
- `contractor_bond_min_usd`, `contractor_bond_max_usd`, and `contractor_is_tiered` (`40/50` tiered states; `null` min/max where no uniform statewide dollar floor or ceiling exists).
- `dealer_bond_min_usd` and `dealer_bond_max_usd` (spanning sub-classes from motorcycle/wholesale floors up to `$300,000` high-volume ceilings such as MD MVA).
- `notary_bond_required` (`true` in `30/50` states; `false` in `20/50` states) and `notary_bond_usd` (strictly `null` whenever `notary_bond_required = false`; median `$10,000`, range `$500`–`$50,000` across mandatory states).

### 3.6 Handling of BLS QCEW CIPSEA Complementary Disclosure Suppression (`panel-bls-qcew-2019-2026`)
Under the Confidential Information Protection and Statistical Efficiency Act (CIPSEA), BLS suppresses Private Construction (`NAICS 23`, `own_code = 5`) employment and wage totals via `disclosure_code = "N"` whenever secondary disclosure suppression is required to protect smaller government construction cells (`own_code = 2` or `3`) from residual subtraction — while continuing to publish exact `establishments` counts.

In raw BLS CSV files, suppressed numeric cells appear as literal `0`. **Treating CIPSEA-suppressed `0`s as valid zeros introduces severe downward measurement bias in panel regressions.** CompBond's panel compiler (`build-bls-panel.mjs`) explicitly inspects `disclosure_code`:
- Across all **459** observations (`51 jurisdictions × 9 periods`), **100% of All-Industry Total Covered (`NAICS 10`) cells (459/459)** and **100% of `2019–2024` Private Construction cells (306/306)** are fully disclosed.
- For the **40** Private Construction cells suppressed by BLS in `2025` (17 jurisdictions), `2026 Q1` (14 jurisdictions), and `2026 Q2` (9 jurisdictions), `construction_disclosure_suppressed` is set to `true` and all six suppressed employment, wage, and share fields are coded as explicit **`null`** (`""` in CSV), while exact disclosed `construction_establishments` are retained.

---

## 4. Technical Validation & Quality Assurance

Every release is audited via our zero-dependency verification suite ([`scripts/validate_datasets.py`](scripts/validate_datasets.py); CI template in [`docs/github-actions-validate.yml`](docs/github-actions-validate.yml)):

1. **JSON Schema Draft 2020-12 Validation**: All 10 dataset JSON files validated against `schemas/*.schema.json` with `additionalProperties: false`, strict regex patterns (`state_fips`, `iso_3166_2`, ISO dates, BLS SOII Series IDs, official `.gov` URLs), enums, and numeric bounds.
2. **100% 1NF CSV ↔ JSON Parity**: Verifies identical column names, identical column order, identical row counts, and exact numeric/boolean/null/string cell equivalence across all 10 CSV/JSON pairs (879 observations).
3. **50-State & 51-Jurisdiction FIPS Referential Integrity**: Confirms exact 1:1 presence of all 50 US states across 4 state tables and all 51 jurisdictions (incl. DC FIPS `"11"`) across the BLS QCEW panel and Oregon DCBS table, with identical FIPS, ISO 3166-2, and Census Region/Division keys.
4. **Actuarial, Statutory & Federal Statistical Invariants**:
   - Class codes: `rate_low <= benchmark_mid <= rate_high` across all 50 codes.
   - Bureau governance split: exact `35 NCCI / 11 Independent / 4 Monopolistic`.
   - Oregon DCBS CY 2024: exact ranks `1..51`, monotonic non-increasing index rates, and 1:1 parity with joined columns in `state-wc-2026`.
   - Surety bonds: `min <= max` for contractor and dealer bounds; exact boolean-nullability equivalence `(notary_bond_usd is not None) == notary_bond_required`.
   - Settlement caps: `PPD <= TTD` (both integer and exact cents), `|exact - int| <= $0.51`, and exact arithmetic derivation of `arm/leg/hand_scheduled_max_usd`.
   - BLS QCEW panel: exact `51 × 9 = 459` balanced `(state_code, period_label)` cells, strict CIPSEA null-coding invariant on all `construction_disclosure_suppressed = true` rows, `construction < total_covered` on all disclosed rows, and exact `2026 Q2` SAWW parity against `bls-saww-2026`.
   - BLS SOII panel: strict OSHA recordkeeping subset identity `DAFW <= DART <= TRC` across all 80 industry-year rows.
5. **Scholarly Prose Hygiene**: Zero informal exclamation marks, zero leading/trailing whitespace, zero sentinel `"NaN"` / `"undefined"` strings.
6. **Cross-Document Metadata Parity & Cryptographic Digest Sync**: Automatically checks that `README.md`, `CITATION.cff`, `.zenodo.json`, `datapackage.json`, and `METHODOLOGY.md` agree on exact release version, observation counts (`879` total / `459` panel), ORCID attribution, and canonical `github.com/compbond/compbond-open-data` repository URLs, alongside all 20 SHA-256 digests in [`CHECKSUMS.sha256`](CHECKSUMS.sha256).

---

## 5. Limitations & Measurement Caveats

1. **PPD Structural Heterogeneity**: Comparing `max_weekly_ppd_usd` across states requires controlling for statutory regime architecture — e.g., **Wisconsin** pairs `$454/wk` PPD with a 500-week arm schedule (`$227,000`), **Pennsylvania** pairs 410 arm weeks with full TTD-tier weekly rates (`$1,394/wk` = `$571,540`), **California** caps standard PD at `$290/wk` while granting life pensions for PD ≥ 70%, and **Rhode Island**'s `$180/wk` specific-loss schedule pays *in addition to* ongoing weekly indemnity.
2. **Oregon DCBS Constant-Mix Weighting**: Oregon DCBS CY 2024 index rates weight 50 classifications using **Oregon's** payroll distribution to isolate pure pricing differences from state industry composition; states with heavy mining, maritime, or agricultural sectors may exhibit different aggregate employer costs than the 50-class standardized index.
3. **BLS QCEW `2026 Q1` Seasonality vs. Annual Averages**: In `panel-bls-qcew-2019-2026`, periods `2019–2025` are full-year annual averages (`period_type = "annual"`) whereas `2026 Q1` is a first-quarter observation (`period_type = "quarterly"`, which typically exhibits elevated average weekly wages due to Q1 bonuses and profit-sharing). Econometric growth models (e.g., 6-year SAWW CAGR) should restrict to `period_type == "annual"` (`2019–2025`) or include quarter fixed effects.
4. **Washington Per-Hour Rating**: Washington L&I assesses workers' compensation premiums per **worker-hour** rather than per `$100` of payroll; both `rate_multiplier` and Oregon DCBS convert WA rates into annualized per-`$100`-payroll equivalents for interstate comparison.
5. **Municipal Contractor Bond Overrides**: In the 28 states coded `Trade / Local` under `contractor_scope`, cities and counties impose independent local license and permit bond limits that vary by municipality.
6. **No Legal, Tax, or Actuarial Advice**: Datasets are published strictly for academic research, economic journalism, and educational benchmarking under CC BY 4.0. Always confirm binding obligations against official state statutes and licensed professionals.

---

## 6. Maintenance & Public Corrections SLA

CompBond refreshes BLS QCEW weekly on an automated schedule, monitors 50-state `.gov` agencies daily via its regulatory freshness sentinel, audits all statutory tables semi-annually (following January 1 and July 1 statutory rate resets), and investigates documented corrections submitted via [GitHub Issues](https://github.com/compbond/compbond-open-data/issues) or [compbond.com/contact](https://compbond.com/contact) within **5 business days**. Every substantive revision increments the semantic release version (`YYYY.MM.patch`) and is logged in [`CHANGELOG.md`](CHANGELOG.md).
