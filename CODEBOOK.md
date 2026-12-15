# Variable Codebook — CompBond US Workers' Compensation, Surety Bond, Longitudinal BLS & Oregon DCBS Open Datasets (`v2026.12.8`)

- **Release Version**: `2026.12.8` (Schema `2.3.0`)
- **Verification Cutoff**: `2026-12-15`
- **Corpus Size**: **11 harmonized relational tables · 1075 observations · 22 SHA-256 verified files (CSV + JSON)**
- **Tabular Form**: **Harmonized Relational** — atomic scalar primary keys, foreign keys, numeric bounds, dates, and boolean flags (`string`, `integer`, `number`, `boolean`, `null`) with 100% column-name, column-order, row-count, and cell-value parity between `.csv` and `.json` files. Semicolon-delimited narrative text columns (`included_roles`, `mapped_compbond_class_codes`) are preserved for convenience, while the many-to-many NAICS-to-class-code mapping is atomically normalized into Table 11 (`naics-class-code-bridge-2026`).
- **Cross-Table Join Keys**: All 50-state tables (`state-wc-2026`, `state-bonds-2026`, `state-settlement-2026`, `bls-saww-2026`) and 51-jurisdiction tables (`panel-bls-qcew-2019-2026`, `oregon-dcbs-wc-rate-ranking-2024`, including District of Columbia `DC`, FIPS `"11"`) share identical `state_code` (USPS 2-letter), `state_fips` (US Census 2-digit zero-padded string, `"01"`–`"56"`), `iso_3166_2` (`"US-AL"`–`"US-WY"`), `census_region`, and `census_division` columns. Multi-jurisdiction tables (`federal-and-intl-statutes-2026`, `compliance-enforcement-2026`) standardize on `iso_3166_1` (`"US"`, `"GB"`) and strictly nullable subdivision codes (`iso_3166_2 = null` for federal/UK-wide rows).

---

## Four-Tier Epistemic Provenance Taxonomy

Every table and analytic column is tagged with a machine-readable `provenance_tier` mapped cleanly to four epistemic tiers:

| Epistemic Tier | Identifier | Definition |
| --- | --- | --- |
| **Tier 1 — Official Federal API (QCEW)** | `bls_official_qcew` | Compiled reproducibly via `scripts/fetch_bls_qcew_panel.mjs` from the official U.S. BLS QCEW Open Data CSV API (`data.bls.gov/cew/data/api/`). |
| **Tier 1 — Official Federal API (SOII)** | `bls_official_soii` | Compiled reproducibly via `scripts/fetch_bls_soii_rates.mjs` from the official U.S. BLS SOII Public API v1 (`api.bls.gov/publicAPI/v1/timeseries/data/`) with exact Series IDs. |
| **Tier 2 — Primary Statutory Codification** | `statutory_exact` / `regulatory_rule` | Directly codified from active US federal code/CFR, state workers' compensation acts, state motor vehicle/licensing statutes, NCCI standard endorsements, UK statutory instruments, or official `.gov` / `.gov.uk` rate bulletins. |
| **Tier 3 — Official Agency Benchmark** | `oregon_dcbs_official` | Verbatim digitization of Table 1 from *2024 Oregon Workers' Compensation Premium Rate Ranking* (Oregon DCBS Report `440-2083`, CY 2024). |
| **Tier 4 — Heuristic Benchmarks & Crosswalk** | `public_benchmark_range`, `composite_public_benchmark`, `heuristic_crosswalk` | Publicly observable market rate ranges, normalized composite relative index (`rate_multiplier`, audited vs. Oregon DCBS at $r = 0.8269$, $\rho = 0.8472$), and heuristic NAICS↔Class Code mapping. For audited pure-government causal econometrics, use Tier 1/3 variables. |

---

## Table 1: `class-codes-2026.{csv,json}` (50 rows · 17 columns · Tier 4)

Core 4-digit US workers' compensation occupational classifications, public benchmark rate ranges per $100 of payroll, and multi-bureau code cross-references.

| Column | Type | Units / Format | Provenance Tier | Constraints / Coding Notes |
| --- | --- | --- | --- | --- |
| `code` | `string` | 4-digit code (`^[0-9]{4}$`) | Regulatory classification | Primary key; standard 4-digit NCCI-convention occupational code (e.g., `"8810"`, `"5551"`). |
| `title` | `string` | Plain text | Regulatory classification | Full occupational classification description (plain-English public summary, not verbatim copyrighted manual scope text). |
| `short_title` | `string` | Plain text | Derived label | Concise display label for tables and dashboards. |
| `category` | `string` | Enum (6 values) | Taxonomy | `Office & Sales`, `Construction & Trades`, `Transportation & Logistics`, `Services & Hospitality`, `Retail & Wholesale`, `Healthcare & Professional`. |
| `risk_tier` | `string` | Enum (4 values) | Derived tier | Relative loss-cost severity tier: `Low`, `Moderate`, `High`, `Very High`. |
| `rate_low_per_100` | `number` | USD / $100 payroll | `public_benchmark_range` (Tier 4) | Lower bound of observed public US benchmark rate interval (`> 0`). |
| `rate_high_per_100` | `number` | USD / $100 payroll | `public_benchmark_range` (Tier 4) | Upper bound of observed public US benchmark rate interval (`>= benchmark_mid_per_100`). |
| `benchmark_mid_per_100` | `number` | USD / $100 payroll | `public_benchmark_range` (Tier 4) | Representative US midpoint rate (`rate_low_per_100 <= mid <= rate_high_per_100`). |
| `ca_wcirb_code` | `string` | Bureau code string | Regulatory classification | Corresponding California WCIRB classification code (notes dual-wage splits where applicable, e.g., `"5552/5553"`). |
| `ny_nycirb_code` | `string` | Bureau code string | Regulatory classification | Corresponding New York NYCIRB classification code. |
| `pa_pcrb_code` | `string` | Bureau code string | Regulatory classification | Corresponding Pennsylvania PCRB numeric code (distinct numbering system, e.g., `"0953"` for clerical, `"0659"` for roofing). |
| `split_eligible` | `boolean` | `true` / `false` | Underwriting rule | Indicates whether payroll is generally eligible for standard-exception or interchange-of-labor payroll splitting when contemporaneous timecards are maintained. |
| `included_roles` | `string` | `; `-delimited narrative text | Descriptive scope | Representative job roles commonly assigned to this classification (descriptive text list; not a join key). |
| `audit_trap` | `string` | Plain text | Underwriting note | Primary payroll-audit reclassification hazard documented across public bureau audit rules. |
| `provenance_tier` | `string` | Const | Metadata | `"public_benchmark_range"` |
| `last_verified_iso` | `string` | ISO 8601 (`YYYY-MM-DD`) | Metadata | Date of most recent verification. |
| `canonical_url` | `string` | HTTPS URL | Secondary URI | Documentation reference URI on `compbond.com`. |

---

## Table 2: `state-wc-2026.{csv,json}` (50 rows · 28 columns · Mixed Tier 2/3/4)

All 50 US states' workers' compensation rating bureau jurisdictions, statutory citations, relative heuristic cost indices paired with official Oregon DCBS CY 2024 benchmarks, coverage thresholds, ghost policy rules, exemption forms, and statutory uninsured penalties.

| Column | Type | Units / Format | Provenance Tier | Constraints / Coding Notes |
| --- | --- | --- | --- | --- |
| `state_code`, `state_fips`, `iso_3166_2`, `state_name`, `slug`, `census_region`, `census_division` | `string` | Standard geo keys | Geographic key | Primary key `state_code` (`"AL"`–`"WY"`); 2-digit zero-padded FIPS (`"01"`–`"56"`); ISO 3166-2 (`"US-AL"`–`"US-WY"`). |
| `bureau_type` | `string` | Enum (3 values) | `statutory_exact` (Tier 2) | `NCCI` (35), `Independent Bureau` (11: CA, DE, IN, MA, MI, MN, NJ, NY, NC, PA, WI), `Monopolistic State Fund` (4: ND, OH, WA, WY). |
| `bureau_name` | `string` | Plain text | `statutory_exact` (Tier 2) | Official rating bureau or monopolistic fund administering loss costs/rates. |
| `state_agency` | `string` | Plain text | `statutory_exact` (Tier 2) | Primary state workers' compensation regulatory agency. |
| `agency_url` | `string` | HTTPS URL | `statutory_exact` (Tier 2) | Primary official `.gov` / agency portal URL. |
| `wc_statute` | `string` | Legal citation | `statutory_exact` (Tier 2) | Primary statutory title/chapter enacting the state's Workers' Compensation Act. |
| `coverage_threshold` | `string` | Statutory rule text | `statutory_exact` (Tier 2) | Employee headcount or payroll threshold triggering mandatory WC coverage. |
| `rate_multiplier` | `number` | Dimensionless index | `composite_public_benchmark` (Tier 4) | Heuristic relative public cost index (`0.68` IN to `1.48` CA; median `0.97`). For pure-government econometrics, use `oregon_dcbs_2024_index_usd`. |
| `oregon_dcbs_2024_rank` | `integer` | Rank (`1`–`51`) | `oregon_dcbs_official` (Tier 3) | Official Oregon DCBS Report `440-2083` CY 2024 premium rank (`1` = HI highest, `51` = ND lowest; DC occupies rank `43`). |
| `oregon_dcbs_2024_index_usd` | `number` | USD / $100 payroll | `oregon_dcbs_official` (Tier 3) | Official Oregon DCBS CY 2024 constant-industry-mix index rate per `$100` payroll (`$0.50` ND to `$2.52` HI; 51-jurisdiction median `$1.09`). |
| `oregon_dcbs_2024_pct_median` | `integer` | Percent (`%`) | `oregon_dcbs_official` (Tier 3) | Official Oregon DCBS index as a percentage of the `$1.09` study median (`45`%–`231`%). |
| `ghost_policy_status` | `string` | Enum (4 values) | `statutory_exact` (Tier 2) | `Allowed` (41), `Restricted` (3: CA, NJ, NY), `Monopolistic Fund` (4: ND, OH, WA, WY), `Not Needed / Optional` (2: SD, TX). |
| `ghost_policy_cost_range` | `string` | USD/yr text range | `composite_public_benchmark` (Tier 4) | Publicly observed annual minimum-premium range (or `"N/A — Must use ..."` for monopolistic funds). |
| `exemption_rule`, `official_form_code`, `exemption_fee_note`, `uninsured_penalty`, `verification_portal` | `string` | Statutory text | `statutory_exact` (Tier 2) | Primary sole-proprietor/LLC/officer exemption rules, form numbers, filing fees, civil/criminal penalties, and Proof of Coverage portals. |
| `rate_index_provenance` | `string` | Const | Metadata | `"composite_public_benchmark"` |
| `statutory_provenance` | `string` | Const | Metadata | `"statutory_exact"` |
| `last_verified_iso` | `string` | ISO 8601 (`YYYY-MM-DD`) | Metadata | Date of most recent verification. |
| `canonical_url` | `string` | HTTPS URL | Secondary URI | Secondary state reference URI on `compbond.com`. |

---

## Table 3: `state-bonds-2026.{csv,json}` (50 rows · 37 columns · Tier 2)

50-state statutory commercial surety bond limits, hand-audited parsed numeric min/max/baseline bounds, percentage-based bond flag, nullable statewide board URLs, notary mandate flags, primary enabling statutes, official licensing/DMV bond form numbers, bonded vehicle title multipliers/retention periods, and notary bond terms.

| Column | Type | Units / Format | Provenance Tier | Constraints / Coding Notes |
| --- | --- | --- | --- | --- |
| `state_code`, `state_fips`, `iso_3166_2`, `state_name`, `slug`, `census_region`, `census_division` | `string` | Standard geo keys | Geographic key | Exact 1:1 foreign-key alignment with `state-wc-2026`. |
| `contractor_scope` | `string` | Enum (3 values) | `statutory_exact` | `Statewide` (12), `Trade / Local` (28), `Threshold-Based` (10). |
| `contractor_statute` | `string` | Legal citation | `statutory_exact` | Primary state statutory citation governing contractor licensing or trade bonds. |
| `contractor_bond_amount` | `string` | Descriptive tier text | `statutory_exact` | Full statutory tier schedule text (e.g., CA `$25,000` SB 607; WA `$30,000 General / $15,000 Specialty` HB 1534). |
| `contractor_bond_baseline_usd` | `integer \| null` | USD | `statutory_exact` | Primary entry-tier residential/retail or representative municipal baseline statutory bond penalty in USD (strictly satisfies `min <= baseline <= max` across all 49 fixed-USD states, including `NC = 175000`; strictly `null` for `DE` where `is_percentage_based_bond = true`). |
| `contractor_bond_min_usd` | `integer \| null` | USD | `statutory_exact` | Hand-audited lower statutory contractor bond bound in USD (`null` for `DE` 6% contract-ratio formula). |
| `contractor_bond_max_usd` | `integer \| null` | USD | `statutory_exact` | Hand-audited upper statutory contractor bond bound in USD (`>= contractor_bond_min_usd` whenever non-null; `null` for `DE`). |
| `contractor_is_tiered` | `boolean` | `true` / `false` | `statutory_exact` | `true` (40 states) when bond requirements vary by license class, volume, trade, or municipality; `false` (10 states) for uniform flat statewide mandates. |
| `is_percentage_based_bond` | `boolean` | `true` / `false` | `statutory_exact` | `true` strictly for **Delaware (`DE`)** (6% of contract value for non-resident contractors under `30 Del. C. § 2502(b)`); `false` for all 49 fixed-USD states. Strictly satisfies `(contractor_bond_baseline_usd is None) == is_percentage_based_bond`. |
| `contractor_board` | `string` | Plain text | `statutory_exact` | State contractor licensing board or descriptive local regulatory authority. |
| `contractor_board_url` | `string \| null` | HTTPS URL or `null` | `statutory_exact` | Primary official statewide licensing board or state agency portal URL; strictly **`null`** (`""` in CSV) across the **7 purely municipal-regulated states** (`CO, IN, KY, MO, NY, OH, WY`) that lack a statewide contractor licensing board portal. |
| `dealer_statute`, `dealer_bond_form`, `dealer_bond_amount`, `dealer_agency` | `string` | Statutory text | `statutory_exact` | Primary DMV dealer bonding statute, form number, tier description, and administering agency. |
| `dealer_bond_baseline_usd`, `dealer_bond_min_usd`, `dealer_bond_max_usd` | `integer` | USD | `statutory_exact` | Hand-audited retail baseline, minimum sub-class floor, and maximum tier ceiling (`min <= baseline <= max`; median baseline `$50,000`). |
| `bonded_title_statute`, `bonded_title_forms`, `bonded_title_multiplier`, `bonded_title_duration` | `string` | Statutory text / Enum | `statutory_exact` | Multiplier enum: `1x (Fair Market Value)` (1: CA), `1.5x` (28), `2x` (9), `Not Offered / Court Order` (12). |
| `notary_bond_required` | `boolean` | `true` / `false` | `statutory_exact` | `true` in **30 states**; `false` in **20 states**. |
| `notary_bond_usd` | `integer \| null` | USD | `statutory_exact` | Exact parsed statutory notary bond penalty (`$500`–`$50,000`; median `$10,000`); strictly `null` when `notary_bond_required = false`. |
| `notary_bond_amount`, `notary_term` | `string` | Statutory text | `statutory_exact` | Human-readable statutory notary bond requirement and commission length. |
| `provenance_tier`, `last_verified_iso` | `string` | Metadata | Metadata | `"statutory_exact"` and ISO date (`YYYY-MM-DD`). |
| `contractor_url`, `auto_dealer_url`, `bonded_title_url` | `string` | HTTPS URLs | Secondary URIs | Secondary state-level reference URIs on `compbond.com`. |

---

## Table 4: `state-settlement-2026.{csv,json}` (50 rows · 40 columns · Tier 2)

Active 2026 statutory workers' compensation weekly TTD and PPD benefit ceilings (both rounded integer and exact published cent precision), wage-base classification, monthly-statute conversion flags, waiting periods, explicit PPD regime taxonomy (`ppd_regime_type`), exact statutory arm caps (`statutory_arm_cap_usd`), nullable scheduled loss-of-use body-part weeks and exact-cent derived scheduled maximums (strictly `null` across all 14 non-scheduled-weeks jurisdictions), per-state `provenance_notes`, statutory notice/filing deadlines, and attorney fee caps across all 50 states.

| Column | Type | Units / Format | Provenance Tier | Constraints / Coding Notes |
| --- | --- | --- | --- | --- |
| `state_code`, `state_fips`, `iso_3166_2`, `state_name`, `slug`, `census_region`, `census_division` | `string` | Standard geo keys | Geographic key | Exact 1:1 foreign-key alignment with `state-wc-2026`. |
| `wc_statute`, `rate_effective_period` | `string` | Legal / window text | `statutory_exact` | Primary Workers' Compensation Act citation and active 2026 statutory rate window. |
| `wage_replacement_rate` | `number` | Decimal ratio (`0.50`–`0.90`) | `statutory_exact` | Statutory base wage replacement ratio (`0.60`, `0.62`, `0.6667`, `0.67`, `0.70`, `0.75`, or `0.80`). |
| `wage_base_type` | `string` | Enum (2 values) | `statutory_exact` | `"spendable_after_tax"` in **5 states** (`AK, CT, IA, ME, MI`); `"gross_aww"` in **45 states** (incl. `RI` at `62%` gross per `R.I. Gen. Laws § 28-33-17`, eff. Jan. 1, 2022). |
| `is_monthly_converted` | `boolean` | `true` / `false` | `statutory_exact` | `true` in **4 states** (`AZ, NV, WA, WY`) whose statutes codify monthly maximums converted via exact `monthly ÷ (52/12)`; `false` in **46 states**. |
| `max_weekly_ttd_usd`, `max_weekly_ttd_exact_usd` | `integer` / `number` | USD / week | `statutory_exact` | Rounded whole-dollar and exact published cent-precision weekly TTD ceilings (`$654.63` MS to `$2,431.00` IA; median `$1,305.25`; `|exact - int| <= $0.50`). |
| `max_weekly_ppd_usd`, `max_weekly_ppd_exact_usd` | `integer` / `number` | USD / week | `statutory_exact` | Rounded whole-dollar and exact published cent-precision weekly PPD ceilings (`<= TTD`). |
| `waiting_period_days` | `integer` | Calendar days (`1`–`14`) | `statutory_exact` | Statutory initial disability waiting period before indemnity accrues. |
| `arm_weeks`, `leg_weeks`, `hand_weeks`, `foot_weeks`, `eye_weeks`, `thumb_weeks`, `index_finger_weeks`, `hearing_both_ears_weeks` | `integer \| null` | Statutory weeks or `null` | `statutory_exact` | Scheduled Loss of Use (SLU) full-loss week allocations for 8 canonical anatomical regions across **36 scheduled-weeks states**; strictly **`null`** (`""` in CSV) across all **14 non-scheduled-weeks jurisdictions** (`WA, CA, FL, TX, WY, ND, AK, KY, MN, MT, NV, OR, TN, WV`). |
| `arm_scheduled_max_usd`, `leg_scheduled_max_usd`, `hand_scheduled_max_usd` | `number \| null` | USD (exact cents) or `null` | Derived statutory ceiling | Exact-cent product `round(body_part_weeks * max_weekly_ppd_exact_usd, 2)` across **36 scheduled-weeks states** (e.g., NY arm: `312 × $1,281.50 = $399,828.00`); strictly **`null`** (`""` in CSV) across all **14 non-scheduled-weeks jurisdictions**. |
| `ppd_regime_type` | `string` | Enum (3 values) | `statutory_exact` | `"scheduled_weeks"` (36 states), `"fixed_dollar_schedule"` (1 state: `WA` under `RCW 51.32.080`), or `"wpi_impairment_rating"` (13 AMA WPI states: `AK, CA, FL, KY, MN, MT, ND, NV, OR, TN, TX, WV, WY`). |
| `statutory_arm_cap_usd` | `number \| null` | USD (exact cents) or `null` | `statutory_exact` | Exact statutory dollar cap for 100% arm loss where codified: equals `arm_scheduled_max_usd` for all 36 `scheduled_weeks` states, exact **`158599.41`** for Washington (`RCW 51.32.080` FY 2025–2026 CPI schedule), and strictly **`null`** for all 13 `wpi_impairment_rating` states without a standalone arm cap. |
| `impairment_system`, `notice_deadline`, `filing_limitation`, `attorney_fee_cap`, `agency_name`, `agency_url` | `string` | Statutory text / URL | `statutory_exact` | Impairment architecture enum (`Scheduled Loss of Use`, `AMA Whole Person Impairment`, `Hybrid Statutory Schedule`), statutory deadlines, fee caps, and primary `.gov` agency URL. |
| `provenance_tier`, `provenance_notes`, `last_verified_iso`, `canonical_url` | `string` | Metadata / Secondary URI | Metadata | `"statutory_exact"`, per-state statutory methodology/nullability note, ISO date, and secondary reference URI. |

---

## Table 5: `federal-and-intl-statutes-2026.{csv,json}` (14 rows · 15 columns · Tier 2)

Normalized reference table of **14** exact US federal and UK statutory programs (ERISA § 412 standard & employer securities, ERISA 5% NQA bond audit waiver, FMCSA BMC-84 & BMC-85 updated through `91 FR 45661`, SBA Surety Bond Guarantee, Federal Miller Act, Davis-Bacon ERISA fringe rule, US CBP Activity Code 1 & 15-day insufficiency cure, IRC § 104(a)(1), CMS WCMSA thresholds, UK ELCI Act 1969, and UK sole-director 50% exemption).

| Column | Type | Units / Format | Provenance Tier | Constraints / Coding Notes |
| --- | --- | --- | --- | --- |
| `statute_id` | `string` | Kebab-case slug | Primary key | Unique persistent identifier (`"us-erisa-412-standard"`, `"us-fmcsa-bmc-84"`, `"uk-elci-act-1969"`, etc.). |
| `jurisdiction` | `string` | Enum (`US Federal`, `United Kingdom`) | Geographic key | Administering sovereign jurisdiction. |
| `iso_3166_1` | `string` | Enum (`US`, `GB`) | Geographic key | ISO 3166-1 alpha-2 country code. |
| `domain`, `program_name`, `primary_citation`, `administering_agency`, `official_agency_url` | `string` | Statutory text / `.gov` URL | `statutory_exact` | Domain label, statutory program title, legal citation, administering agency, and primary `.gov` / `.gov.uk` URL. |
| `currency` | `string` | ISO 4217 (`USD`, `GBP`) | Units | Denominated statutory currency. |
| `statutory_floor_amount`, `statutory_ceiling_amount` | `integer` / `integer \| null` | Currency units | `statutory_exact` | Statutory minimum floor (`>= 0`) and upper ceiling (`null` when uncapped; `>= floor` whenever non-null). |
| `formula_or_threshold_rule`, `provenance_tier`, `last_verified_iso`, `canonical_url` | `string` | Statutory text / Metadata | `statutory_exact` | Concise exact statutory formula, verification date, and secondary documentation URI. |

---

## Table 6: `bls-saww-2026.{csv,json}` (50 rows · 19 columns · Tier 1)

Quarterly synced U.S. Bureau of Labor Statistics (BLS) QCEW Total Covered Employment (Industry `10`, All Ownerships `own_code=0`, `agglvl_code=50`) average weekly wages joined by 2-digit US Census FIPS against CompBond's active 2026 exact-cent statutory TTD caps.

| Column | Type | Units / Format | Provenance Tier | Constraints / Coding Notes |
| --- | --- | --- | --- | --- |
| `state_code`, `state_fips`, `iso_3166_2`, `state_name`, `slug`, `census_region`, `census_division` | `string` | Standard geo keys | Geographic key | Exact 1:1 foreign-key alignment with `state-wc-2026`. |
| `bls_period` | `string` | `YYYY Q#` | `bls_official_qcew` | Latest published BLS QCEW quarter (`"2026 Q2"`). |
| `bls_avg_weekly_wage_usd`, `bls_yoy_wage_change_usd`, `bls_yoy_wage_change_pct`, `bls_covered_employment`, `bls_establishments` | `integer` / `number` | Official BLS QCEW | `bls_official_qcew` | Official BLS QCEW quarterly SAWW, over-the-year dollar and `%` wage changes, Month-3 employment, and establishment counts. |
| `statutory_max_ttd_usd` | `number` | USD / week (exact cents) | `statutory_exact` | Exact active 2026 statutory max weekly TTD joined 1:1 from `state-settlement-2026.max_weekly_ttd_exact_usd`. |
| `ttd_cap_to_bls_saww_pct` | `number` | Percent (`%`, 1 decimal) | Derived ratio | Exact ratio `round((statutory_max_ttd_usd / bls_avg_weekly_wage_usd) * 100, 1)` (50-state median `98.2%`). |
| `provenance_tier`, `synced_at_iso`, `source_api_url`, `canonical_url` | `string` | Metadata / URIs | Provenance | `"bls_official_qcew"`, API sync date, exact `data.bls.gov` CSV slice URL, and secondary state URI. |

---

## Table 7: `panel-bls-qcew-2019-2026.{csv,json}` (459 rows · 25 columns · Tier 1)

Balanced 9-period longitudinal panel (`2019–2025` Annual Averages + `2026 Q1` Rev 1 + `2026 Q2`) across **all 51 US jurisdictions** (50 US states + District of Columbia, FIPS `"11"`), pairing Total Covered wages/employment (`NAICS 10`) with Private Construction payroll exposure (`NAICS 23`).

| Column | Type | Units / Format | Provenance Tier | Constraints / Coding Notes |
| --- | --- | --- | --- | --- |
| `state_code`, `state_fips`, `iso_3166_2`, `state_name`, `census_region`, `census_division` | `string` | Standard geo keys | Geographic key | Composite primary key part 1 (`state_code`, `period_label`); includes `DC` (FIPS `"11"`, `US-DC`). |
| `year` | `integer` | Calendar year (`2019`–`2026`) | Time key | Calendar reference year (`2019`–`2025` annual averages + `2026` Q1 & Q2). |
| `period_type` | `string` | Enum (`annual`, `quarterly`) | Time metadata | `"annual"` for `2019`–`2025`; `"quarterly"` for `2026 Q1` and `2026 Q2`. |
| `period_label` | `string` | Period string | Primary key part 2 | Composite primary key part 2: `"2019"`, ..., `"2025"`, `"2026 Q1"`, `"2026 Q2"` (459 unique `(state_code, period_label)` tuples). |
| `total_covered_avg_weekly_wage_usd`, `total_covered_yoy_wage_chg_pct`, `total_covered_employment`, `total_covered_establishments`, `total_covered_wages_usd` | `integer` / `number \| null` | Official BLS QCEW | `bls_official_qcew` | All-Industry Total Covered (`own=0, ind=10, agg=50, size=0`; 459/459 disclosed). |
| `construction_disclosure_suppressed` | `boolean` | `true` / `false` | `bls_official_qcew` | `true` when official BLS QCEW sets `disclosure_code = "N"` (40 cells: 17 in `2025`, 14 in `2026 Q1`, 9 in `2026 Q2`); `false` for all 419 disclosed rows (`100%` disclosed `2019`–`2024`). |
| `construction_avg_weekly_wage_usd`, `construction_yoy_wage_chg_pct`, `construction_employment`, `construction_wages_usd`, `construction_payroll_share_pct`, `construction_employment_share_pct` | `integer \| null` / `number \| null` | Official BLS QCEW / Derived | `bls_official_qcew` | Private Construction (`NAICS 23`, `own=5, agg=54`); strictly `null` (`""` in CSV) whenever `construction_disclosure_suppressed = true`. |
| `construction_establishments` | `integer` | Count | `bls_official_qcew` | Private Construction UI-covered establishments (never suppressed by BLS under CIPSEA; 459/459 disclosed). |
| `provenance_tier`, `synced_at_iso`, `source_api_url` | `string` | Metadata / URL | Provenance | `"bls_official_qcew"`, API sync date, and exact `data.bls.gov` CSV slice URL. |

---

## Table 8: `oregon-dcbs-wc-rate-ranking-2024.{csv,json}` (51 rows · 16 columns · Tier 3)

Verbatim machine-readable digitization of Table 1 from **Oregon DCBS Report `440-2083`** (*2024 Oregon Workers' Compensation Premium Rate Ranking*, October 2024) covering all 50 US states and District of Columbia.

| Column | Type | Units / Format | Provenance Tier | Constraints / Coding Notes |
| --- | --- | --- | --- | --- |
| `state_code`, `state_fips`, `iso_3166_2`, `state_name`, `census_region`, `census_division` | `string` | Standard geo keys | Geographic key | Primary key `state_code`; 51 jurisdictions including `DC` (FIPS `"11"`). |
| `study_year` | `integer` | Const (`2024`) | `oregon_dcbs_official` | Biennial study calendar year (`2024`). |
| `rank_2024`, `rank_2022`, `rank_shift_2022_to_2024` | `integer` | Rank (`1`–`51`) / Signed diff | `oregon_dcbs_official` | Official CY 2024 rank (`1` = HI `$2.52` to `51` = ND `$0.50`), prior CY 2022 rank, and `rank_2022 - rank_2024`. |
| `index_rate_per_100_payroll_usd`, `pct_of_study_median`, `study_median_rate_usd` | `number` / `integer` | USD / $100 payroll / `%` | `oregon_dcbs_official` | Official 50-class Oregon-weighted index rate, `%` of `$1.09` median (`45`%–`231`%), and constant `$1.09` study median. |
| `rate_effective_date_iso`, `provenance_tier`, `source_report_url` | `string` | ISO date / URL | `oregon_dcbs_official` | Effective date evaluated in Table 1, `"oregon_dcbs_official"`, and official `oregon.gov` PDF URL. |

---

## Table 9: `bls-soii-injury-rates-2021-2025.{csv,json}` (230 rows · 17 columns · Tier 1)

Official U.S. Bureau of Labor Statistics **Survey of Occupational Injuries and Illnesses (SOII)** Private Industry (`area_code = 100`, All U.S.) nonfatal occupational injury and illness incidence rates per 100 FTE workers unified across **46 NAICS industries × 5 years (`2021–2025`)** (43 mutually exclusive leaf industries + 3 parent benchmarks: `000000` All Private, `238` Specialty Trade Contractors, `2381` Foundation/Structure/Exterior).

| Column | Type | Units / Format | Provenance Tier | Constraints / Coding Notes |
| --- | --- | --- | --- | --- |
| `naics_code` | `string` | NAICS code / `"000000"` | Primary key part 1 | Composite primary key (`naics_code`, `year`); covers `"000000"` (All Private Industry) plus 45 private-sector 3- to 6-digit NAICS codes. |
| `is_leaf_industry` | `boolean` | `true` / `false` | Taxonomy flag | `true` for the **43 mutually exclusive leaf industries** (215 rows); `false` for the **3 parent aggregates** (`000000`, `238`, `2381`). Filter to `true` for non-overlapping cross-industry statistics. |
| `bls_supersector_code` | `string` | 3-char BLS code (`^[A-Z0-9]{3}$`) | `bls_official_soii` | Official BLS SOII supersector identifier (`000`, `NRM`, `CON`, `MFG`, `TTU`, `FIA`, `PBS`, `EHS`, `LEH`, `OTS`). |
| `supersector_name` | `string` | Plain text | `bls_official_soii` | Official BLS supersector title. |
| `bls_industry_code` | `string` | 6-digit BLS code (`^[0-9]{6}$`) | `bls_official_soii` | Zero-padded 6-digit BLS industry code used to construct Series IDs. |
| `industry_name` | `string` | Plain text | `bls_official_soii` | Official NAICS / BLS industry description. |
| `mapped_compbond_class_codes` | `string` | `; `-delimited text | Convenience label | Human-readable NCCI class-code summary (includes broader standard NCCI codes beyond the 50-code subset). **For atomic SQL/pandas joins against `class-codes-2026`, join via Table 11 (`naics-class-code-bridge-2026`).** |
| `year` | `integer` | Calendar year (`2021`–`2025`) | Primary key part 2 | Survey reference year (`2021`–`2025`). |
| `trc_rate_per_100_fte`, `dart_rate_per_100_fte`, `dafw_rate_per_100_fte` | `number \| null` | Cases / 100 FTE (1 decimal) | `bls_official_soii` | Official TRC (`case_type=1`), DART (`case_type=2`), and DAFW (`case_type=3`) incidence rates satisfying `0 <= DAFW <= DART <= TRC`. One BLS-suppressed cell (`238320`, `2022`, `DAFW`) is explicitly coded `null`. |
| `bls_series_id_trc`, `bls_series_id_dart`, `bls_series_id_dafw` | `string` | `^ISU[A-Z0-9]{9}3[123]100$` | `bls_official_soii` | Exact official BLS Public API v1 Series IDs. |
| `provenance_tier`, `synced_at_iso`, `source_api_url` | `string` | Metadata / URL | Provenance | `"bls_official_soii"`, API sync date, and `https://api.bls.gov/publicAPI/v1/timeseries/data/`. |

---

## Table 10: `compliance-enforcement-2026.{csv,json}` (25 rows · 19 columns · Tier 2)

Primary-source regulatory enforcement dataset distilling **25 verified 2026 statutory mandates, civil penalty schedules, stop-work orders, surety claim windows, and payroll audit/exemption rules** across US federal CFR schedules (`49 CFR § 387.307` / `91 FR 45661`, `29 CFR § 2520.104-46`, `19 CFR § 113.13`, `13 CFR Part 115`, `26 CFR § 1.62-2`, `29 U.S.C. § 2612`), key US state jurisdictions (`CA, FL, NY, TX, WA, OH`), NCCI endorsements, and UK HSE/HMRC mandates.

| Column | Type | Units / Format | Provenance Tier | Constraints / Coding Notes |
| --- | --- | --- | --- | --- |
| `rule_id` | `string` | `^[a-z0-9-]+$` | Primary key | Unique slug identifying each statutory/regulatory enforcement rule. |
| `jurisdiction_code` | `string` | `^[A-Z]{2}$` | Geographic key | 2-letter US state code (`CA, FL, NY, TX, WA, OH`), `"US"` (Federal / Multi-State NCCI), or `"GB"` (United Kingdom). |
| `state_fips` | `string \| null` | `^[0-9]{2}$` or `null` | Foreign key | Exact 2-digit US Census FIPS code for US state rules (`"06"`, `"12"`, `"36"`, `"39"`, `"48"`, `"53"`); strictly `null` for US Federal and UK rules. |
| `iso_3166_1` | `string` | Enum (`US`, `GB`) | Geographic key | ISO 3166-1 alpha-2 country code (`"US"` for US federal & state rules; `"GB"` for UK rules). |
| `iso_3166_2` | `string \| null` | `^US-[A-Z]{2}$` or `null` | Geographic key | Strict ISO 3166-2 subdivision code (`"US-CA"`, ..., `"US-WA"`) for US state rules; strictly **`null`** (`""` in CSV) for the 12 non-state federal/UK rules (`(iso_3166_2 is not None) == (state_fips is not None)`). |
| `jurisdiction_name`, `domain`, `rule_title`, `primary_citation`, `effective_date_iso` | `string` | Label / Enum / Citation / ISO date | `statutory_exact` / `regulatory_rule` | Full jurisdiction name, 10-value domain enum, rule title, primary legal citation, and statutory effective date. |
| `statutory_deadline_days`, `deadline_day_type` | `integer \| null` / Enum | Days (`1`–`365`) / Enum | `statutory_exact` | Numeric notice/cure window where applicable (`2, 7, 10, 15, 30, 60, 84`) and day-type enum (`calendar_days`, `business_days`, `annual_filing`, `ongoing_mandate`). |
| `currency`, `penalty_or_threshold_floor`, `penalty_or_threshold_ceiling` | Enum / `integer \| null` | `USD` or `GBP` | `statutory_exact` | Statutory minimum fine/threshold and upper ceiling (`floor <= ceiling` whenever both non-null). |
| `enforcement_summary`, `official_agency_url`, `provenance_tier`, `canonical_guide_url` | `string` | Plain text / URLs | Provenance | Concise enforcement summary, live-verified primary `.gov`/`.gov.uk`/eCFR URL, provenance enum, and secondary reference URI. |

---

## Table 11: `naics-class-code-bridge-2026.{csv,json}` (46 rows · 9 columns · Tier 4)

Atomic First Normal Form (`1NF`) many-to-many relational bridge table decomposing every `(naics_code, class_code)` link connecting **Table 9 (`bls-soii-injury-rates-2021-2025`, 46 NAICS)** to **Table 1 (`class-codes-2026`, 50 core US workers' compensation class codes)** with 100% verified referential integrity (46 pairs spanning 32 distinct NAICS industries and 31 core class codes).

| Column | Type | Units / Format | Provenance Tier | Constraints / Coding Notes |
| --- | --- | --- | --- | --- |
| `naics_code` | `string` | NAICS code | Composite PK part 1 / FK | Strictly matches an existing `naics_code` in `bls-soii-injury-rates-2021-2025`. |
| `class_code` | `string` | 4-digit code (`^[0-9]{4}$`) | Composite PK part 2 / FK | Strictly matches an existing primary key `code` in `class-codes-2026` (declared as formal Frictionless Foreign Key in `datapackage.json`). |
| `bls_supersector_code` | `string` | 3-char BLS code | `bls_official_soii` | Supersector code matching `bls-soii-injury-rates-2021-2025`. |
| `industry_name` | `string` | Plain text | `bls_official_soii` | Industry title matching `bls-soii-injury-rates-2021-2025`. |
| `is_leaf_industry` | `boolean` | `true` / `false` | Taxonomy flag | `true` for mutually exclusive leaf NAICS rows; `false` for parent aggregates (`238`, `2381`). |
| `class_short_title` | `string` | Plain text | Derived label | Exact `short_title` matching `class-codes-2026`. |
| `class_category` | `string` | Enum (6 values) | Taxonomy | Exact `category` matching `class-codes-2026`. |
| `mapping_basis` | `string` | Enum (2 values) | `heuristic_crosswalk` (Tier 4) | `"direct_trade_match"` (22 pairs: 4- to 6-digit leaf NAICS directly matching trade) or `"sector_alignment"` (24 pairs: 3-digit sector or parent aggregate alignment). |
| `provenance_tier` | `string` | Const | Metadata | `"heuristic_crosswalk"` |
