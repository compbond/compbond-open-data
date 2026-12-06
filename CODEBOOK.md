# Variable Codebook — CompBond US Workers' Compensation, Surety Bond, Longitudinal BLS & Oregon DCBS Open Datasets (`v2026.12.5`)

- **Release Version**: `2026.12.5` (Schema `2.2.0`)
- **Verification Cutoff**: `2026-12-05`
- **Corpus Size**: **10 normalized tables · 879 observations · 20 SHA-256 verified files (CSV + JSON)**
- **Tabular Form**: Strict First Normal Form (`1NF`) — atomic scalar values (`string`, `integer`, `number`, `boolean`, `null`) with 100% column-name, column-order, row-count, and cell-value parity between `.csv` and `.json` files.
- **Cross-Table Join Keys**: All 50-state tables (`state-wc-2026`, `state-bonds-2026`, `state-settlement-2026`, `bls-saww-2026`) and 51-jurisdiction tables (`panel-bls-qcew-2019-2026`, `oregon-dcbs-wc-rate-ranking-2024`, including District of Columbia `DC`, FIPS `"11"`) share identical `state_code` (USPS 2-letter), `state_fips` (US Census 2-digit zero-padded string, `"01"`–`"56"`), `iso_3166_2` (`"US-AL"`–`"US-WY"`), `census_region`, and `census_division` columns for lossless relational joins with US Census, BLS, ACS, NAIC, and FRED data.

---

## Epistemic Provenance Taxonomy

Every table and analytic column is tagged with one of six explicit epistemic provenance tiers:

| Tier | Identifier | Definition |
| --- | --- | --- |
| **Statutory Exact** | `statutory_exact` | Directly prescribed by active US federal code, state workers' compensation act, state motor vehicle/licensing statute, UK statutory instrument, or official `.gov` / `.gov.uk` rate bulletin. |
| **BLS Official QCEW** | `bls_official_qcew` | Compiled reproducibly via direct HTTP requests to the official U.S. Bureau of Labor Statistics Quarterly Census of Employment and Wages (QCEW) Open Data CSV API (`data.bls.gov/cew/data/api/`). |
| **BLS Official SOII** | `bls_official_soii` | Compiled reproducibly via direct POST requests to the official U.S. Bureau of Labor Statistics Survey of Occupational Injuries and Illnesses (SOII) Public API v1 (`api.bls.gov/publicAPI/v1/timeseries/data/`) with exact Series IDs. |
| **Oregon DCBS Official** | `oregon_dcbs_official` | Verbatim digitization of Table 1 from the official biennial *Oregon Workers' Compensation Premium Rate Ranking* (Oregon Department of Consumer and Business Services, Report `440-2083`, Calendar Year 2024). |
| **Public Benchmark Range** | `public_benchmark_range` | Publicly observable market or advisory rate interval compiled from state Department of Insurance (DOI) filings, independent rating bureaus, and monopolistic state funds. Not proprietary NCCI manual text. |
| **Composite Public Benchmark** | `composite_public_benchmark` | Normalized cross-state relative index (`1.00` ≈ US median) derived from public state loss-cost filings and state-fund rate schedules, empirically audited against Oregon DCBS CY 2024 (Pearson $r = 0.8269$, Spearman $\rho = 0.8472$). |

---

## Table 1: `class-codes-2026.{csv,json}` (50 rows · 17 columns)

Core 4-digit US workers' compensation occupational classifications, public benchmark rate ranges per $100 of payroll, and multi-bureau code cross-references.

| Column | Type | Units / Format | Provenance Tier | Constraints / Coding Notes |
| --- | --- | --- | --- | --- |
| `code` | `string` | 4-digit code (`^[0-9]{4}$`) | Regulatory classification | Primary key; standard 4-digit NCCI-convention occupational code (e.g., `"8810"`, `"5551"`). |
| `title` | `string` | Plain text | Regulatory classification | Full occupational classification description (plain-English public summary, not verbatim copyrighted manual scope text). |
| `short_title` | `string` | Plain text | Derived label | Concise display label for tables and dashboards. |
| `category` | `string` | Enum (6 values) | Taxonomy | `Office & Sales`, `Construction & Trades`, `Transportation & Logistics`, `Services & Hospitality`, `Retail & Wholesale`, `Healthcare & Professional`. |
| `risk_tier` | `string` | Enum (4 values) | Derived tier | Relative loss-cost severity tier: `Low`, `Moderate`, `High`, `Very High`. |
| `rate_low_per_100` | `number` | USD / $100 payroll | `public_benchmark_range` | Lower bound of observed public US benchmark rate interval (`> 0`). |
| `rate_high_per_100` | `number` | USD / $100 payroll | `public_benchmark_range` | Upper bound of observed public US benchmark rate interval (`>= benchmark_mid_per_100`). |
| `benchmark_mid_per_100` | `number` | USD / $100 payroll | `public_benchmark_range` | Representative US midpoint rate (`rate_low_per_100 <= mid <= rate_high_per_100`). |
| `ca_wcirb_code` | `string` | Bureau code string | Regulatory classification | Corresponding California WCIRB classification code (notes dual-wage splits where applicable, e.g., `"5552/5553"`). |
| `ny_nycirb_code` | `string` | Bureau code string | Regulatory classification | Corresponding New York NYCIRB classification code. |
| `pa_pcrb_code` | `string` | Bureau code string | Regulatory classification | Corresponding Pennsylvania PCRB numeric code (distinct numbering system, e.g., `"0953"` for clerical, `"0659"` for roofing). |
| `split_eligible` | `boolean` | `true` / `false` | Underwriting rule | Indicates whether payroll is generally eligible for standard-exception or interchange-of-labor payroll splitting when contemporaneous timecards are maintained. |
| `included_roles` | `string` | `; `-delimited list (1NF) | Descriptive scope | Representative job roles commonly assigned to this classification. |
| `audit_trap` | `string` | Plain text | Underwriting note | Primary payroll-audit reclassification hazard documented across public bureau audit rules. |
| `provenance_tier` | `string` | Const | Metadata | `"public_benchmark_range"` |
| `last_verified_iso` | `string` | ISO 8601 (`YYYY-MM-DD`) | Metadata | Date of most recent verification. |
| `canonical_url` | `string` | HTTPS URL | Identifier | Persistent reference URL on `compbond.com`. |

---

## Table 2: `state-wc-2026.{csv,json}` (50 rows · 28 columns)

All 50 US states' workers' compensation rating bureau jurisdictions, statutory citations, relative public cost indices paired with official Oregon DCBS CY 2024 benchmarks, coverage thresholds, ghost policy rules, exemption forms, and statutory uninsured penalties.

| Column | Type | Units / Format | Provenance Tier | Constraints / Coding Notes |
| --- | --- | --- | --- | --- |
| `state_code` | `string` | USPS 2-letter (`^[A-Z]{2}$`) | Geographic key | Primary key (`"AL"`–`"WY"`). |
| `state_fips` | `string` | 2-digit string (`^[0-9]{2}$`) | Geographic key | US Census Bureau 2-digit FIPS code (`"01"`–`"56"`, zero-padded). |
| `iso_3166_2` | `string` | `^US-[A-Z]{2}$` | Geographic key | ISO 3166-2 subdivision identifier (`"US-AL"`–`"US-WY"`). |
| `state_name` | `string` | Plain text | Geographic key | Full official US state name. |
| `slug` | `string` | Lowercase kebab-case | Geographic key | URL-safe canonical state identifier (e.g., `"new-york"`). |
| `census_region` | `string` | Enum (4 values) | Geographic taxonomy | `Northeast`, `Midwest`, `South`, `West`. |
| `census_division` | `string` | Enum (9 values) | Geographic taxonomy | US Census Bureau Division (`New England` through `Pacific`). |
| `bureau_type` | `string` | Enum (3 values) | `statutory_exact` | `NCCI` (35 states), `Independent Bureau` (11 states: CA, DE, IN, MA, MI, MN, NJ, NY, NC, PA, WI), or `Monopolistic State Fund` (4 states: ND, OH, WA, WY). |
| `bureau_name` | `string` | Plain text | `statutory_exact` | Official rating bureau or monopolistic fund administering loss costs/rates. |
| `state_agency` | `string` | Plain text | `statutory_exact` | Primary state workers' compensation regulatory agency. |
| `agency_url` | `string` | HTTPS URL | `statutory_exact` | Official `.gov` / agency portal URL. |
| `wc_statute` | `string` | Legal citation | `statutory_exact` | Primary statutory title/chapter enacting the state's Workers' Compensation Act. |
| `coverage_threshold` | `string` | Statutory rule text | `statutory_exact` | Employee headcount or payroll threshold triggering mandatory WC coverage (notes construction 1-employee overrides and TX/SD voluntary frameworks). |
| `rate_multiplier` | `number` | Dimensionless index | `composite_public_benchmark` | CompBond relative public cost index (`0.68` IN to `1.48` CA; median `0.97`). |
| `oregon_dcbs_2024_rank` | `integer` | Rank (`1`–`51`) | `oregon_dcbs_official` | Official Oregon DCBS Report `440-2083` CY 2024 premium rank (`1` = highest rate HI, `51` = lowest rate ND; DC occupies rank `43`). |
| `oregon_dcbs_2024_index_usd` | `number` | USD / $100 payroll | `oregon_dcbs_official` | Official Oregon DCBS CY 2024 constant-industry-mix index rate per `$100` of payroll (`$0.50` ND to `$2.52` HI; 51-jurisdiction median `$1.09`). |
| `oregon_dcbs_2024_pct_median` | `integer` | Percent (`%`) | `oregon_dcbs_official` | Official Oregon DCBS index expressed as a percentage of the `$1.09` study median (`45`% ND to `231`% HI). |
| `ghost_policy_status` | `string` | Enum (4 values) | `statutory_exact` | `Allowed` (41), `Restricted` (3: CA, NJ, NY), `Monopolistic Fund` (4: ND, OH, WA, WY), `Not Needed / Optional` (2: SD, TX). |
| `ghost_policy_cost_range` | `string` | USD/yr text range | `composite_public_benchmark` | Publicly observed annual minimum-premium range (or `"N/A — Must use ..."` for monopolistic funds). |
| `exemption_rule` | `string` | Statutory summary | `statutory_exact` | Statutory rules governing sole proprietor, LLC member, and corporate officer opt-outs. |
| `official_form_code` | `string` | Agency form ID | `statutory_exact` | Official state agency exemption, waiver, or officer exclusion form code. |
| `exemption_fee_note` | `string` | Statutory fee/cycle | `statutory_exact` | State statutory filing fee and renewal interval for exemption certificates. |
| `uninsured_penalty` | `string` | Statutory penalty text | `statutory_exact` | Civil fines, stop-work authority, and criminal penalties for operating without mandatory WC coverage. |
| `verification_portal` | `string` | Agency tool name | `statutory_exact` | Official public Proof of Coverage (POC) or exemption lookup registry. |
| `rate_index_provenance` | `string` | Const | Metadata | `"composite_public_benchmark"` (paired with external `oregon_dcbs_official` fields). |
| `statutory_provenance` | `string` | Const | Metadata | `"statutory_exact"` |
| `last_verified_iso` | `string` | ISO 8601 (`YYYY-MM-DD`) | Metadata | Date of most recent verification. |
| `canonical_url` | `string` | HTTPS URL | Identifier | Persistent state reference URL on `compbond.com`. |

---

## Table 3: `state-bonds-2026.{csv,json}` (50 rows · 36 columns)

50-state statutory commercial surety bond limits, hand-audited parsed numeric min/max bounds, notary mandate flags, primary enabling statutes, official licensing/DMV bond form numbers, bonded vehicle title multipliers/retention periods, and notary bond terms.

| Column | Type | Units / Format | Provenance Tier | Constraints / Coding Notes |
| --- | --- | --- | --- | --- |
| `state_code`, `state_fips`, `iso_3166_2`, `state_name`, `slug`, `census_region`, `census_division` | `string` | Standard geo keys | Geographic key | Exact 1:1 foreign-key alignment with `state-wc-2026`. |
| `contractor_scope` | `string` | Enum (3 values) | `statutory_exact` | `Statewide` (12), `Trade / Local` (28), `Threshold-Based` (10). |
| `contractor_statute` | `string` | Legal citation | `statutory_exact` | Primary state statutory citation governing contractor licensing or trade bonds. |
| `contractor_bond_amount` | `string` | Descriptive tier text | `statutory_exact` | Full statutory tier schedule text (e.g., CA `$25,000` SB 607; WA `$30,000 General / $15,000 Specialty` SB 5368). |
| `contractor_bond_baseline_usd` | `integer` | USD | `statutory_exact` | Primary entry-tier residential/retail or representative municipal baseline statutory bond penalty in USD. |
| `contractor_bond_min_usd` | `integer \| null` | USD | `statutory_exact` | Hand-audited lower statutory contractor bond bound in USD (`null` where statute specifies only percentage-based/uncapped or non-uniform local thresholds without a statewide dollar floor). |
| `contractor_bond_max_usd` | `integer \| null` | USD | `statutory_exact` | Hand-audited upper statutory contractor bond bound in USD (`>= contractor_bond_min_usd` whenever both are non-null; `null` when uncapped or formula-based). |
| `contractor_is_tiered` | `boolean` | `true` / `false` | `statutory_exact` | `true` (40 states) when bond requirements vary by license class, revenue volume, trade, or municipal jurisdiction; `false` (10 states) for uniform flat statewide mandates. |
| `contractor_board` | `string` | Plain text | `statutory_exact` | State contractor licensing board or primary local regulatory body. |
| `contractor_board_url` | `string` | HTTPS URL | `statutory_exact` | Official licensing board or municipal portal URL. |
| `dealer_statute` | `string` | Legal citation | `statutory_exact` | Primary state motor vehicle dealer bonding statute. |
| `dealer_bond_form` | `string` | Agency form ID | `statutory_exact` | Official DMV or motor vehicle commission dealer bond form code. |
| `dealer_bond_amount` | `string` | Descriptive tier text | `statutory_exact` | Full statutory motor vehicle dealer surety bond schedule across retail, used, wholesale, and motorcycle tiers. |
| `dealer_bond_baseline_usd` | `integer` | USD | `statutory_exact` | Primary retail/independent motor vehicle dealer statutory bond amount (`$10,000` NJ to `$100,000` AZ/HI/NV; median `$50,000`). |
| `dealer_bond_min_usd` | `integer` | USD | `statutory_exact` | Hand-audited minimum statutory dealer bond across sub-license classes (e.g., motorcycle/wholesale/small-volume tier; `<= dealer_bond_max_usd`). |
| `dealer_bond_max_usd` | `integer` | USD | `statutory_exact` | Hand-audited maximum statutory dealer bond across license/volume tiers (e.g., `$300,000` MD high-volume tier). |
| `dealer_agency` | `string` | Plain text | `statutory_exact` | State DMV, Secretary of State, or Motor Vehicle Commission administering dealer licenses. |
| `bonded_title_statute` | `string` | Legal citation | `statutory_exact` | Primary certificate-of-title indemnity bond statute (or court-order statute where bonded titles are not offered). |
| `bonded_title_forms` | `string` | Agency form IDs | `statutory_exact` | Official DMV title bond application, VIN verification, and surety bond form numbers. |
| `bonded_title_multiplier` | `string` | Enum (4 values) | `statutory_exact` | `1x (Fair Market Value)` (1: CA), `1.5x` (28), `2x` (9), `Not Offered / Court Order` (12). |
| `bonded_title_duration` | `string` | Retention window | `statutory_exact` | Statutory duration the surety bond remains active on file (typically 3 years; 4–5 years in select states). |
| `notary_bond_required` | `boolean` | `true` / `false` | `statutory_exact` | `true` in **30 states** imposing a mandatory statutory notary surety bond; `false` in **20 states** with no statewide notary bond requirement. |
| `notary_bond_usd` | `integer \| null` | USD | `statutory_exact` | Exact parsed statutory notary bond penalty in USD (`$500`–`$50,000`; median `$10,000` across mandatory states); strictly `null` when `notary_bond_required = false`. |
| `notary_bond_amount` | `string` | USD or `"Not required"` | `statutory_exact` | Human-readable statutory notary public surety bond text. |
| `notary_term` | `string` | Commission term | `statutory_exact` | Statutory notary commission validity period. |
| `provenance_tier` | `string` | Const | Metadata | `"statutory_exact"` |
| `last_verified_iso` | `string` | ISO 8601 (`YYYY-MM-DD`) | Metadata | Date of most recent verification. |
| `contractor_url`, `auto_dealer_url`, `bonded_title_url` | `string` | HTTPS URLs | Identifiers | Canonical state-level bond reference URLs on `compbond.com`. |

---

## Table 4: `state-settlement-2026.{csv,json}` (50 rows · 37 columns)

Active 2026 statutory workers' compensation weekly TTD and PPD benefit ceilings (both rounded integer and exact published cent precision), wage-base classification, monthly-statute conversion flags, waiting periods, scheduled loss-of-use body-part weeks, derived scheduled maximums, statutory notice/filing deadlines, and attorney fee caps across all 50 states.

| Column | Type | Units / Format | Provenance Tier | Constraints / Coding Notes |
| --- | --- | --- | --- | --- |
| `state_code`, `state_fips`, `iso_3166_2`, `state_name`, `slug`, `census_region`, `census_division` | `string` | Standard geo keys | Geographic key | Exact 1:1 foreign-key alignment with `state-wc-2026`. |
| `wc_statute` | `string` | Legal citation | `statutory_exact` | Primary Workers' Compensation Act statutory citation. |
| `rate_effective_period` | `string` | Date window text | `statutory_exact` | Official statutory rate bulletin effective window active on verification date. |
| `wage_replacement_rate` | `number` | Decimal ratio (`0.50`–`0.90`) | `statutory_exact` | Statutory base wage replacement ratio applied to the state's statutory wage base (`0.6667` in most states; `0.75` or `0.80` in spendable/after-tax regimes; `0.60` gross in NH). |
| `wage_base_type` | `string` | Enum (2 values) | `statutory_exact` | `"spendable_after_tax"` in **6 states** (`AK, CT, IA, ME, MI, RI`), where statutes apply `75%` or `80%` to net spendable after-tax earnings; `"gross_aww"` in **44 states** (including NH at 60% gross AWW). |
| `is_monthly_converted` | `boolean` | `true` / `false` | `statutory_exact` | `true` in **4 states** (`AZ, NV, WA, WY`) whose statutes codify maximums on a monthly basis (`monthly ÷ 4.3333`); `false` in **46 states** publishing native weekly maximums. |
| `max_weekly_ttd_usd` | `integer` | USD / week | `statutory_exact` | Active 2026 statutory max weekly TTD rounded to nearest whole dollar (`$655` MS to `$2,431` IA). |
| `max_weekly_ttd_exact_usd` | `number` | USD / week (exact cents) | `statutory_exact` | Exact published cent-precision statutory max weekly TTD (`$654.63` MS to `$2,431.00` IA; median `$1,305.25`; diverges from `max_weekly_ttd_usd` by at most `$0.50`). |
| `max_weekly_ppd_usd` | `integer` | USD / week | `statutory_exact` | Active 2026 statutory max weekly PPD rounded to nearest whole dollar (`<= max_weekly_ttd_usd`). |
| `max_weekly_ppd_exact_usd` | `number` | USD / week (exact cents) | `statutory_exact` | Exact published cent-precision statutory max weekly PPD (`<= max_weekly_ttd_exact_usd`; diverges from `max_weekly_ppd_usd` by at most `$0.50`). |
| `waiting_period_days` | `integer` | Calendar days (`1`–`14`) | `statutory_exact` | Statutory initial disability waiting period before indemnity accrues. |
| `arm_weeks`, `leg_weeks`, `hand_weeks`, `foot_weeks`, `eye_weeks`, `thumb_weeks`, `index_finger_weeks`, `hearing_both_ears_weeks` | `integer` | Statutory weeks | `statutory_exact` | Scheduled Loss of Use (SLU) full-loss week allocations for 8 canonical anatomical regions (equivalent comparative weeks for AMA WPI states; consult `impairment_system`). |
| `arm_scheduled_max_usd`, `leg_scheduled_max_usd`, `hand_scheduled_max_usd` | `integer` | USD (derived) | Derived statutory ceiling | Exact product `body_part_weeks × max_weekly_ppd_usd`. |
| `impairment_system` | `string` | Enum (3 values) | `statutory_exact` | `Scheduled Loss of Use`, `AMA Whole Person Impairment`, or `Hybrid Statutory Schedule`. |
| `notice_deadline` | `string` | Statutory deadline | `statutory_exact` | Statutory deadline for injured worker to notify employer of work injury. |
| `filing_limitation` | `string` | Statute of limitations | `statutory_exact` | Formal administrative claim-filing statute of limitations. |
| `attorney_fee_cap` | `string` | Statutory cap text | `statutory_exact` | Statutory claimant attorney contingency fee limit or judicial approval standard. |
| `agency_name` | `string` | Plain text | `statutory_exact` | State workers' compensation board, commission, or labor division publishing the rate bulletin. |
| `agency_url` | `string` | HTTPS URL | `statutory_exact` | Official `.gov` agency URL. |
| `provenance_tier` | `string` | Const | Metadata | `"statutory_exact"` |
| `last_verified_iso` | `string` | ISO 8601 (`YYYY-MM-DD`) | Metadata | Date of most recent verification. |
| `canonical_url` | `string` | HTTPS URL | Identifier | Persistent state settlement chart URL on `compbond.com`. |

---

## Table 5: `federal-and-intl-statutes-2026.{csv,json}` (9 rows · 15 columns)

Normalized table of 9 exact US federal statutory surety bond, federal workers' compensation tax exclusion, Medicare Secondary Payer (WCMSA) review thresholds, and UK compulsory Employers' Liability statutory requirements.

| Column | Type | Units / Format | Provenance Tier | Constraints / Coding Notes |
| --- | --- | --- | --- | --- |
| `statute_id` | `string` | Kebab-case slug | Primary key | Unique persistent identifier (`"us-erisa-412-standard"`, `"us-fmcsa-bmc-84"`, `"uk-elci-act-1969"`, etc.). |
| `jurisdiction` | `string` | Enum (2 values) | Geographic key | `"US Federal"` or `"United Kingdom"`. |
| `iso_3166_1` | `string` | Enum (`US`, `GB`) | Geographic key | ISO 3166-1 alpha-2 country code. |
| `domain` | `string` | Plain text | Taxonomy | Regulatory domain label. |
| `program_name` | `string` | Plain text | `statutory_exact` | Formal statutory program or regulatory mandate name. |
| `primary_citation` | `string` | Legal citation | `statutory_exact` | Exact U.S.C., C.F.R., I.R.C., FAR, CBP Directive, or UK Act / Statutory Instrument citation. |
| `administering_agency` | `string` | Plain text | `statutory_exact` | Administering federal or UK agency (DOL EBSA, FMCSA, GSA, CBP, IRS, CMS, UK HSE). |
| `official_agency_url` | `string` | HTTPS URL | `statutory_exact` | Official `.gov` or `.gov.uk` guidance URL. |
| `currency` | `string` | ISO 4217 (`USD`, `GBP`) | Units | Denominated statutory currency. |
| `statutory_floor_amount` | `integer` | Currency units | `statutory_exact` | Statutory minimum bond penalty, contract threshold, or coverage floor (`0` for tax exclusion). |
| `statutory_ceiling_amount` | `integer \| null` | Currency units | `statutory_exact` | Statutory maximum cap (`null` / empty CSV cell where statute imposes no upper dollar cap). |
| `formula_or_threshold_rule` | `string` | Statutory formula text | `statutory_exact` | Concise exact statutory calculation rule, rounding step, or penalty schedule. |
| `provenance_tier` | `string` | Const | Metadata | `"statutory_exact"` |
| `last_verified_iso` | `string` | ISO 8601 (`YYYY-MM-DD`) | Metadata | Date of most recent verification. |
| `canonical_url` | `string` | HTTPS URL | Identifier | Persistent reference URL on `compbond.com`. |

---

## Table 6: `bls-saww-2026.{csv,json}` (50 rows · 19 columns)

Quarterly synced U.S. Bureau of Labor Statistics (BLS) QCEW Total Covered Employment (Industry `10`, All Ownerships `own_code=0`, `agglvl_code=50`) average weekly wages joined by 2-digit US Census FIPS against CompBond's active 2026 statutory TTD caps.

| Column | Type | Units / Format | Provenance Tier | Constraints / Coding Notes |
| --- | --- | --- | --- | --- |
| `state_code`, `state_fips`, `iso_3166_2`, `state_name`, `slug`, `census_region`, `census_division` | `string` | Standard geo keys | Geographic key | Exact 1:1 foreign-key alignment with `state-wc-2026`. |
| `bls_period` | `string` | `YYYY Q#` | `bls_official_qcew` | Latest published BLS QCEW quarter (`"2026 Q2"`). |
| `bls_avg_weekly_wage_usd` | `integer` | USD / week | `bls_official_qcew` | Official BLS QCEW quarterly average weekly wage (`avg_wkly_wage`). |
| `bls_yoy_wage_change_usd` | `integer` | USD / week | `bls_official_qcew` | Over-the-year dollar change in average weekly wage (`oty_avg_wkly_wage_chg`). |
| `bls_yoy_wage_change_pct` | `number` | Percent (`%`) | `bls_official_qcew` | Over-the-year percentage change in average weekly wage (`oty_avg_wkly_wage_pct_chg`). |
| `bls_covered_employment` | `integer` | Workers | `bls_official_qcew` | Month-3 UI-covered total employment (`month3_emplvl`). |
| `bls_establishments` | `integer` | Count | `bls_official_qcew` | Quarterly UI-covered business establishments (`qtrly_estabs`). |
| `statutory_max_ttd_usd` | `integer` | USD / week | `statutory_exact` | Exact active 2026 statutory max weekly TTD joined from `state-settlement-2026`. |
| `ttd_cap_to_bls_saww_pct` | `number` | Percent (`%`) | Derived ratio | Exact ratio `round((statutory_max_ttd_usd / bls_avg_weekly_wage_usd) * 100, 1)`. |
| `provenance_tier` | `string` | Const | Metadata | `"bls_official_qcew"` |
| `synced_at_iso` | `string` | ISO 8601 (`YYYY-MM-DD`) | Metadata | Date synced from BLS QCEW Open Data API. |
| `source_api_url` | `string` | HTTPS URL | Provenance | Exact BLS QCEW CSV slice URL (`https://data.bls.gov/cew/data/api/...`). |
| `canonical_url` | `string` | HTTPS URL | Identifier | Persistent state settlement chart URL on `compbond.com`. |

---

## Table 7: `panel-bls-qcew-2019-2026.{csv,json}` (459 rows · 25 columns)

Balanced 9-period longitudinal panel (`2019–2025` Annual Averages + `2026 Q1` Rev 1 + `2026 Q2`) across **all 51 US jurisdictions** (50 US states + District of Columbia, FIPS `"11"`), pairing Total Covered wages/employment (NAICS `10`, `own_code=0`, `agglvl_code=50`, `size_code=0`) with Private Construction payroll exposure (NAICS `23`, `own_code=5`, `agglvl_code=54`, `size_code=0`) for panel fixed-effects econometrics and actuarial payroll-base modeling.

| Column | Type | Units / Format | Provenance Tier | Constraints / Coding Notes |
| --- | --- | --- | --- | --- |
| `state_code`, `state_fips`, `iso_3166_2`, `state_name`, `census_region`, `census_division` | `string` | Standard geo keys | Geographic key | Composite primary key part 1 (`state_code`, `period_label`); includes District of Columbia (`DC`, FIPS `"11"`, `US-DC`, `South`, `South Atlantic`). |
| `year` | `integer` | Calendar year (`2019`–`2026`) | Time key | Calendar reference year (`2019`–`2025` annual averages + `2026` Q1 & Q2). |
| `period_type` | `string` | Enum (`annual`, `quarterly`) | Time metadata | `"annual"` for `2019`–`2025`; `"quarterly"` for `2026 Q1` and `2026 Q2`. |
| `period_label` | `string` | Period string | Time metadata | Composite primary key part 2: `"2019"`, `"2020"`, ..., `"2025"`, `"2026 Q1"`, `"2026 Q2"`. |
| `total_covered_avg_weekly_wage_usd` | `integer` | USD / week | `bls_official_qcew` | Official BLS QCEW Total Covered Average Weekly Wage (`own=0, ind=10, agg=50, size=0`; 0 missing cells). |
| `total_covered_yoy_wage_chg_pct` | `number \| null` | Percent (`%`) | `bls_official_qcew` | Over-the-year % change in Total Covered Average Weekly Wage. |
| `total_covered_employment` | `integer` | Workers | `bls_official_qcew` | Annual average employment (`2019`–`2025`) or Month-3 quarterly employment (`2026 Q1` / `2026 Q2`). |
| `total_covered_establishments` | `integer` | Count | `bls_official_qcew` | Annual average or quarterly UI-covered establishments. |
| `total_covered_wages_usd` | `integer` | USD | `bls_official_qcew` | Total 52-week annual wages (`2019`–`2025`) or 13-week quarterly wages (`2026 Q1` / `2026 Q2`) in nominal USD. |
| `construction_disclosure_suppressed` | `boolean` | `true` / `false` | `bls_official_qcew` | `true` when official BLS QCEW sets `disclosure_code = "N"` (CIPSEA complementary disclosure suppression on Private NAICS `23` — 40 cells: 17 in `2025`, 14 in `2026 Q1 Rev 1`, 9 in `2026 Q2`); `false` for all 419 disclosed observations (`100%` disclosed across `2019`–`2024`). |
| `construction_avg_weekly_wage_usd` | `integer \| null` | USD / week | `bls_official_qcew` | Official Private Construction (NAICS `23`, `own=5, agg=54`) average weekly wage; strictly `null` when `construction_disclosure_suppressed = true`. |
| `construction_yoy_wage_chg_pct` | `number \| null` | Percent (`%`) | `bls_official_qcew` | Over-the-year % change in Private Construction average weekly wage; `null` when suppressed. |
| `construction_employment` | `integer \| null` | Workers | `bls_official_qcew` | Private Construction employment; strictly `null` when suppressed. |
| `construction_establishments` | `integer` | Count | `bls_official_qcew` | Private Construction UI-covered establishments (never suppressed by BLS under CIPSEA; 459/459 disclosed). |
| `construction_wages_usd` | `integer \| null` | USD | `bls_official_qcew` | Private Construction total annual/quarterly wages in USD; strictly `null` when suppressed. |
| `construction_payroll_share_pct` | `number \| null` | Percent (`%`) | Derived ratio | Exact ratio `(construction_wages_usd / total_covered_wages_usd) × 100` (2 decimals); `null` when suppressed. |
| `construction_employment_share_pct` | `number \| null` | Percent (`%`) | Derived ratio | Exact ratio `(construction_employment / total_covered_employment) × 100` (2 decimals); `null` when suppressed. |
| `provenance_tier` | `string` | Const | Metadata | `"bls_official_qcew"` |
| `synced_at_iso` | `string` | ISO 8601 (`YYYY-MM-DD`) | Metadata | Date compiled from BLS QCEW Open Data API. |
| `source_api_url` | `string` | HTTPS URL | Provenance | Exact BLS QCEW CSV slice URL for the respective period (`industry/10.csv`; paired with `industry/23.csv`). |

---

## Table 8: `oregon-dcbs-wc-rate-ranking-2024.{csv,json}` (51 rows · 16 columns)

Verbatim machine-readable digitization of Table 1 from **Oregon Department of Consumer and Business Services (DCBS) Report `440-2083`** (*2024 Oregon Workers' Compensation Premium Rate Ranking*, Information Technology and Research Section, October 2024) covering all 50 US states and District of Columbia.

| Column | Type | Units / Format | Provenance Tier | Constraints / Coding Notes |
| --- | --- | --- | --- | --- |
| `state_code`, `state_fips`, `iso_3166_2`, `state_name`, `census_region`, `census_division` | `string` | Standard geo keys | Geographic key | Primary key `state_code`; 51 jurisdictions including `DC` (FIPS `"11"`). |
| `study_year` | `integer` | Const (`2024`) | `oregon_dcbs_official` | Biennial study calendar year (`2024`). |
| `rank_2024` | `integer` | Rank (`1`–`51`) | `oregon_dcbs_official` | Official CY 2024 rank from highest (`1` = HI `$2.52`) to lowest (`51` = ND `$0.50`). |
| `rank_2022` | `integer` | Rank (`1`–`51`) | `oregon_dcbs_official` | Official prior biennial study (CY 2022) rank reported in Table 1. |
| `rank_shift_2022_to_2024` | `integer` | Signed integer | Derived (`rank_2022 - rank_2024`) | Positive values indicate a jurisdiction moved up toward higher relative rates between 2022 and 2024; negative values indicate lower relative rates. |
| `index_rate_per_100_payroll_usd` | `number` | USD / $100 payroll | `oregon_dcbs_official` | Official Oregon-weighted 50-class constant-mix premium index rate per `$100` of payroll (`$0.50`–`$2.52`). |
| `pct_of_study_median` | `integer` | Percent (`%`) | `oregon_dcbs_official` | Official percentage of the `$1.09` 51-jurisdiction median (`45`%–`231`%). |
| `study_median_rate_usd` | `number` | Const (`1.09`) | `oregon_dcbs_official` | Official CY 2024 51-jurisdiction study median (`$1.09` per `$100` payroll). |
| `rate_effective_date_iso` | `string` | ISO 8601 (`YYYY-MM-DD`) | `oregon_dcbs_official` | Effective date of the state's rates evaluated in Report `440-2083` Table 1 (typically `2024-01-01` or the state's most recent rate filing prior to January 1, 2024). |
| `provenance_tier` | `string` | Const | Metadata | `"oregon_dcbs_official"` |
| `source_report_url` | `string` | HTTPS URL | Provenance | Official Oregon.gov PDF report (`https://www.oregon.gov/DCBS/DCBSPubs/reports/general/prem-rpt/24-2083.pdf`). |

---

## Table 9: `bls-soii-injury-rates-2021-2025.{csv,json}` (80 rows · 15 columns)

Official U.S. Bureau of Labor Statistics **Survey of Occupational Injuries and Illnesses (SOII)** Private Industry (`area_code = 100`, All U.S.) nonfatal occupational injury and illness incidence rates per 100 full-time equivalent (FTE) workers across **16 core NAICS industries × 5 years (`2021–2025`)**, mapped directly to CompBond's 4-digit workers' compensation classifications.

| Column | Type | Units / Format | Provenance Tier | Constraints / Coding Notes |
| --- | --- | --- | --- | --- |
| `naics_code` | `string` | NAICS code / `"ALL_PRIVATE"` | Primary key part 1 | Composite primary key (`naics_code`, `year`); covers `"ALL_PRIVATE"` plus 15 core 3- to 6-digit private-sector NAICS codes (`23`, `2361`, `2362`, `238160`, `238210`, `238220`, `238320`, `484`, `493`, `541`, `561730`, `6221`, `6231`, `722`, `8111`). |
| `bls_supersector_code` | `string` | 3-char BLS code | `bls_official_soii` | Official BLS SOII supersector identifier (e.g., `"000"`, `"CON"`, `"TTU"`, `"EHS"`, `"PBS"`). |
| `bls_industry_code` | `string` | 6-digit BLS code | `bls_official_soii` | Official zero-padded 6-character BLS SOII industry code used to construct Series IDs. |
| `industry_name` | `string` | Plain text | `bls_official_soii` | Official NAICS / BLS industry description. |
| `mapped_compbond_class_codes` | `string` | `; `-delimited 4-digit codes (1NF) | Cross-table crosswalk | Crosswalk linking the NAICS industry to corresponding 4-digit CompBond classifications in `class-codes-2026` (e.g., NAICS `238160` → `"5551"` Roofing; NAICS `484` → `"7219; 7228; 7229"` Trucking). |
| `year` | `integer` | Calendar year (`2021`–`2025`) | Primary key part 2 | Survey reference year (`2021`–`2025`). |
| `trc_rate_per_100_fte` | `number \| null` | Cases / 100 FTE | `bls_official_soii` | Total Recordable Cases (`data_type=3, case_type=1`) per 100 FTE workers (`>= dart_rate_per_100_fte`). |
| `dart_rate_per_100_fte` | `number \| null` | Cases / 100 FTE | `bls_official_soii` | Cases with Days Away from Work, Job Transfer, or Restriction (`data_type=3, case_type=2`) per 100 FTE workers (`<= trc`, `>= dafw`). |
| `dafw_rate_per_100_fte` | `number \| null` | Cases / 100 FTE | `bls_official_soii` | Cases with Days Away from Work (`data_type=3, case_type=3`) per 100 FTE workers (`<= dart`). |
| `bls_series_id_trc` | `string` | `^ISU[A-Z0-9]{9}31100$` | `bls_official_soii` | Exact official BLS Public API Series ID for TRC incidence rate. |
| `bls_series_id_dart` | `string` | `^ISU[A-Z0-9]{9}32100$` | `bls_official_soii` | Exact official BLS Public API Series ID for DART incidence rate. |
| `bls_series_id_dafw` | `string` | `^ISU[A-Z0-9]{9}33100$` | `bls_official_soii` | Exact official BLS Public API Series ID for DAFW incidence rate. |
| `provenance_tier` | `string` | Const | Metadata | `"bls_official_soii"` |
| `synced_at_iso` | `string` | ISO 8601 (`YYYY-MM-DD`) | Metadata | Date fetched from BLS Public API v1. |
| `source_api_url` | `string` | HTTPS URL | Provenance | Official BLS Public API v1 endpoint (`https://api.bls.gov/publicAPI/v1/timeseries/data/`). |

---

## Table 10: `compliance-enforcement-2026.{csv,json}` (25 rows · 18 columns)

Primary-source 1NF regulatory enforcement dataset distilling **25 verified 2026 statutory mandates, civil penalty schedules, stop-work orders, surety claim windows, and payroll audit/exemption rules** across US federal CFR schedules (`49 CFR § 387.307` updated through `91 FR 45661`, `29 CFR § 2520.104-46`, `19 CFR § 113.13`, `13 CFR Part 115`, `26 CFR § 1.62-2`, `29 U.S.C. § 2612`), key US state jurisdictions (`CA, FL, NY, TX, WA, OH`), NCCI endorsements, and UK HSE/HMRC mandates.

| Column | Type | Units / Format | Provenance Tier | Constraints / Coding Notes |
| --- | --- | --- | --- | --- |
| `rule_id` | `string` | `^[a-z0-9-]+$` | Primary key | Unique slug identifying each statutory/regulatory enforcement rule. |
| `jurisdiction_code` | `string` | `^[A-Z]{2}$` | Geographic key | 2-letter US state code (`CA`, `FL`, `NY`, `TX`, `WA`, `OH`), `"US"` (Federal / Multi-State NCCI), or `"GB"` (United Kingdom). |
| `state_fips` | `string \| null` | `^[0-9]{2}$` or `null` | Foreign key | Exact 2-digit US Census FIPS code for US state rules (`"06"`, `"12"`, `"36"`, `"39"`, `"48"`, `"53"`), strictly `null` for US Federal and UK rules. |
| `iso_3166_2` | `string` | `US`, `GB`, or `US-[A-Z]{2}` | Geographic key | ISO 3166-2 standard jurisdiction code matching `state-wc-2026`. |
| `jurisdiction_name` | `string` | Plain text | Geographic label | Full jurisdiction name (`California`, `US Federal`, `United Kingdom`, etc.). |
| `domain` | `string` | Enum (10 categories) | Classification | One of `wc_enforcement`, `wc_audit_payroll`, `wc_exemption_owner`, `wc_non_subscriber`, `surety_bond_enforcement`, `erisa_fiduciary`, `customs_trade`, `freight_broker`, `uk_liability`, `injured_worker_protection`. |
| `rule_title` | `string` | Plain text | Metadata | Concise descriptive rule title. |
| `primary_citation` | `string` | Statutory citation | `statutory_exact` | Exact U.S.C., C.F.R., Federal Register (`91 FR 45661`), state code, NCCI endorsement, or UK SI citation. |
| `effective_date_iso` | `string` | ISO 8601 (`YYYY-MM-DD`) | `statutory_exact` | Statutory effective or compliance date (e.g., `2026-01-16` FMCSA rule, `2026-07-21` `91 FR 45661`, `2028-01-01` CA SB 1455). |
| `statutory_deadline_days` | `integer \| null` | Days (`1`–`365`) | `statutory_exact` | Statutory notice, cure, or filing deadline in days where numeric (`2`, `7`, `10`, `15`, `30`, `60`, `84`), else `null`. |
| `deadline_day_type` | `string` | Enum | `statutory_exact` | One of `calendar_days`, `business_days`, `annual_filing`, `ongoing_mandate`. |
| `currency` | `string` | `USD` or `GBP` | Metadata | Currency unit for `penalty_or_threshold_floor` and `penalty_or_threshold_ceiling`. |
| `penalty_or_threshold_floor` | `integer \| null` | Whole currency | `statutory_exact` | Statutory minimum fine, bond floor, or monetary threshold (`<= ceiling` when both non-null). |
| `penalty_or_threshold_ceiling` | `integer \| null` | Whole currency | `statutory_exact` | Statutory maximum fine, aggregate bond cap, or program ceiling (`null` if uncapped or multiplier-based). |
| `enforcement_summary` | `string` | Plain text (1NF) | `statutory_exact` / `regulatory_rule` | Concise scholarly summary of enforcement mechanism and compliance triggers. |
| `official_agency_url` | `string` | HTTPS URL | Provenance | Live-verified official `.gov`, `.gov.uk`, or eCFR reference URL. |
| `provenance_tier` | `string` | Enum | Metadata | `"statutory_exact"` or `"regulatory_rule"`. |
| `canonical_guide_url` | `string` | HTTPS URL | Cross-reference | Canonical CompBond 2026 flagship reference guide and interactive calculator URL. |
