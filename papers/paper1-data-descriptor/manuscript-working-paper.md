# A Relational Dataset of U.S. State Workers' Compensation Statutes, Commercial Surety Mandates, BLS QCEW Wages, and National Industry Injury Rates (2019–2026)

**Author:** Shuo Yang (ORCID: [0009-0006-5709-4716](https://orcid.org/0009-0006-5709-4716))  
**Affiliation:** Independent Researcher & Managing Editor, CompBond Research Desk, Prepflora Ltd (UK Company No. 17274007), London, United Kingdom  
**Correspondence:** research@compbond.com  
**Date:** December 6, 2026  
**Permanent Dataset Archive (Zenodo):** Concept DOI [10.5281/zenodo.24745495](https://doi.org/10.5281/zenodo.24745495) (Release v2026.12.7; prior v2026.12.6 Version DOI [10.5281/zenodo.24890049](https://doi.org/10.5281/zenodo.24890049))  
**Source & Replication Repository:** [https://github.com/compbond/compbond-open-data](https://github.com/compbond/compbond-open-data) (Dual License: CC BY 4.0 Data / MIT Code)

---

## Abstract

Cross-state empirical research on United States mandated financial-responsibility and statutory risk-transfer regimes—encompassing state workers' compensation schedules, national occupational injury dynamics, and commercial surety licensing mandates—is constrained by pronounced subnational regulatory fragmentation. Statutory disability ceilings, permanent partial disability schedules, employer coverage thresholds, and commercial bonding obligations are dispersed across 50 state legislatures, three workers' compensation actuarial governance structures (35 NCCI states, 11 independent rating bureaus, and 4 monopolistic state funds), and more than 150 state contractor boards, departments of motor vehicles, and municipal registries. This working paper introduces and audits **CompBond Open Data v2026.12.7** (Frictionless Data Package v2; CompBond Schema 2.3.0), an open, FAIR-compliant relational corpus comprising **11 core CSV/JSON tables (1,075 observations, 239 typed fields, 9 declared foreign keys, and 22 SHA-256 verified files)** accompanied by two extended analytical verticals (a 791×91 workplace safety panel and a 168×106 commercial surety regulatory panel). To eliminate epistemic ambiguity between official government outputs and author-curated priors, every table and analytic variable is formally stratified under a **four-tier epistemic taxonomy**: **Tier 1** federal Bureau of Labor Statistics (BLS) QCEW longitudinal wage and construction-payroll panels (51 jurisdictions × 9 periods, 2019–2026 Q2) and national 46-NAICS SOII injury panels (2021–2025), independently reproducible via zero-API-key Node.js collectors; **Tier 2** primary statutory codifications incorporating exact-cent weekly TTD/PPD ceilings, exact rational 52/12 monthly-to-weekly conversions, 5 spendable after-tax versus 45 gross wage-base indicators (reflecting Rhode Island's January 1, 2022 repeal under R.I. Gen. Laws § 28-33-17), fixed versus percentage commercial surety flags, nullable municipal board pointers, and separated ISO 3166-1 / nullable ISO 3166-2 compliance codes; **Tier 3** verbatim digitization of Oregon DCBS Report 440-2083 CY 2024 constant-mix premium rate rankings (51 jurisdictions); and **Tier 4** author-curated editorial class-code market-range priors plus an atomic First Normal Form (1NF) 46-pair NAICS-to-class-code crosswalk bridge. Technical diagnostics quantify exact-cent statutory cap dispersion (3.71× across states), cap-binding thresholds relative to 1972 National Commission Recommendation R3.8, **two-sided quarterly BLS QCEW seasonality** (Q1 bonus spikes depressing cap-to-SAWW ratios to 91.8% median versus Q2 seasonal under-measurement overstating 49/50 states by +4.08 percentage points relative to trend-annualized 2026 SAWW), non-MCAR size selection across 40 CIPSEA privacy-suppressed construction cells, silent inner-join attrition on the NAICS-to-class-code bridge (30.2% unmapped leaf industries; 58.1% attrition under `direct_trade_match`), robust 43-leaf SOII safety declines ($\hat{\beta} = -0.1826$ TRC/yr, $p = 1.68\times 10^{-4}$; leverage-sensitive 2025 frequency–severity $r = 0.3976, p_{\text{HC3}} = 0.0061$), and descriptive cross-sector commercial surety asymmetry (87.8% of fixed-USD states set higher dealer than contractor baselines). All tables, statistical tests, and vector figures reproduce end-to-end via a zero-dependency Python 3 script (`replicate_paper1.py`).

**Keywords:** workers' compensation; commercial surety bonds; financial responsibility; FAIR open data; BLS QCEW; BLS SOII; Oregon DCBS; CIPSEA disclosure suppression; state regulatory panels  
**JEL Classification:** C81, G22, J28, J31, K23, L51

---

## 1. Introduction and Motivation

Empirical inquiry into United States commercial risk regulation spans labor economics, social insurance, actuarial science, occupational epidemiology, and law and economics. At a theoretical level, mandatory workers' compensation insurance and statutory commercial surety bonds belong to a single economic class of policy instruments: **mandated financial-responsibility and statutory risk-transfer regimes** designed to mitigate asymmetric information and the judgment-proof problem (Shavell, 1986). Whenever small employers, residential contractors, or retail motor-vehicle dealers hold limited attachable assets relative to the catastrophic workplace injury or consumer-fraud liabilities they can generate, tort liability alone under-deters precaution and shifts uncompensated losses onto workers, households, and public safety nets. Subnational legislatures respond by mandating third-party financial guarantors—private or state-fund workers' compensation insurers on the labor-market margin, and corporate surety carriers on the commercial licensing margin—before a firm can lawfully operate.

Unlike centrally administered national programs such as Social Security Disability Insurance (SSDI) or the United Kingdom's Employers' Liability (Compulsory Insurance) Act 1969, U.S. workers' compensation and commercial surety regimes are deeply decentralized. Every state enacts its own statutory wage-replacement formulas, weekly indemnity ceilings, waiting periods, scheduled extremity duration tables, medical impairment guidelines, and small-employer exemptions. These statutory frameworks operate within three distinct actuarial governance architectures: **35 states** governed under National Council on Compensation Insurance (NCCI) advisory structures, **11 states** operating autonomous independent rating bureaus (CA, DE, IN, MA, MI, MN, NC, NJ, NY, PA, WI), and **4 monopolistic state funds** (ND, OH, WA, WY) where private workers' compensation underwriting is prohibited by statute. Commercial surety mandates—spanning construction contracting, motor-vehicle retailing, Department of Motor Vehicles (DMV) bonded titling, and notary commissioning—exhibit even greater administrative dispersion across more than 150 state licensing boards, revenue departments, and municipal registries.

Over five decades, foundational scholarship has underscored the economic consequences of these institutional choices. The landmark **National Commission on State Workmen's Compensation Laws (1972)** established 19 essential benchmarks for state statutory design—most prominently Recommendation R3.8 calling for maximum Temporary Total Disability (TTD) ceilings of at least 100% of the Statewide Average Weekly Wage (SAWW) and long-run targets up to 200%. Subsequent econometric research quantified how statutory benefit generosity and ceiling hikes alter claim incidence, injury duration, and employer wage pass-through (Krueger, 1990; Gruber & Krueger, 1991; Meyer et al., 1995), while later studies reassessed moral hazard, replacement-rate mechanics, and federal disability interactions (Guo & Burton, 2010; Bronchetti & McInerney, 2012). In parallel, labor and regulatory economists analyzed occupational licensing and bonding as dual quality-assurance and market-entry instruments (Kleiner, 2000), while occupational epidemiologists documented secular declines alongside survey underreporting in the Bureau of Labor Statistics Survey of Occupational Injuries and Illnesses (Boden & Ozonoff, 2008; Ruser, 2008). Yet despite this extensive literature, contemporary empirical work remains constrained by five recurring data-engineering obstacles:

1. **Non-Machine-Readable Statutory Bulletins:** State workers' compensation agencies publish annual and mid-year TTD and Permanent Partial Disability (PPD) cap resets inside heterogeneous PDF circulars and HTML tables across eight distinct statutory effective calendars. Four jurisdictions codify monthly rather than weekly statutory caps, five compute weekly indemnity from after-tax spendable earnings rather than gross Average Weekly Wage (AWW), and nearly half publish fractional-cent ceilings that generate dollar drift when rounded to integers before multiplying by scheduled extremity weeks.
2. **Unflagged, Size-Selected Privacy Suppressions in Federal Wage Extracts:** Raw CSV downloads from the U.S. Bureau of Labor Statistics Quarterly Census of Employment and Wages (QCEW) encode complementary disclosure suppressions under the Confidential Information Protection and Statistical Efficiency Act (CIPSEA, `disclosure_code = "N"`) as literal numeric zeros (`0`). Ingesting raw BLS construction-sector extracts without inspecting `disclosure_code` silently treats suppressed states as having zero construction payroll and employment—and because suppression concentrates heavily in smaller jurisdictions, complete-case dropping introduces size-dependent selection bias.
3. **Two-Sided Quarterly Wage Seasonality:** Evaluating statutory TTD ceilings against single-quarter QCEW snapshots introduces systematic opposite-sign measurement error. First-quarter executive bonus and equity-vesting spikes inflate Q1 average weekly wages (+6.23% median above 2025 annual averages; +22.84% in New York), artificially depressing cap-to-SAWW ratios. Conversely, second-quarter QCEW omits legally covered Q1/Q4 bonuses and reflects spring/summer lower-wage seasonal hiring composition, falling below 2025 annual averages in 30 of 51 jurisdictions despite +4.00% median year-over-year wage growth and overstating 49 of 50 state cap-to-SAWW ratios relative to trend-annualized 2026 SAWW.
4. **Absence of Open NAICS-to-Class-Code Crosswalks:** National occupational injury statistics (BLS SOII) are indexed by North American Industry Classification System (NAICS) codes, whereas commercial workers' compensation underwriting uses 4-digit governing class codes. Because manuals published by NCCI Holdings, Inc. are copyrighted, researchers lack a transparent, non-copyright, normalized crosswalk table—along with explicit documentation of unmapped industry attrition—connecting public federal injury series to underwriting trade classifications.
5. **Empirical Neglect of Commercial Surety Regulation:** While macro summaries such as National Academy of Social Insurance reports (Murphy & Welch, 2026) and the biennial Oregon Workers' Compensation Premium Rate Ranking (Oregon Department of Consumer and Business Services, 2024) track aggregate workers' compensation trends, no unified, machine-readable 50-state relational dataset integrates commercial contractor license bonds, auto dealer bonds, DMV bonded-title statutes, notary bond mandates, and federal surety enforcement clocks (ERISA Section 412, FMCSA BMC-84, CBP continuous customs bonds, and SBA guarantees) alongside workers' compensation statutes and federal labor-market panels.

**CompBond Open Data v2026.12.7** (Yang & CompBond Research Desk, 2026) addresses these constraints within a single, open, FAIR-compliant (Wilkinson et al., 2016) relational corpus archived permanently on Zenodo (Concept DOI: `10.5281/zenodo.24745495`; prior release v2026.12.6 Version DOI: `10.5281/zenodo.24890049`) under a dual license (CC BY 4.0 for data compilation and documentation, explicitly respecting underlying public-domain U.S. government works; MIT License for software collectors and scripts). Grounded in relational database normalization (Codd, 1970), tidy tabular standards (Wickham, 2014), Frictionless Data Package Version 2 metadata (Open Knowledge Foundation, 2024), and structured datasheet provenance (Gebru et al., 2021), this release provides a documented empirical foundation for labor-market, occupational-safety, and law-and-economics research.

---

## 2. Four-Tier Epistemic Provenance Architecture and Compilation Protocol

Multi-source socio-legal datasets lose methodological credibility when official government statistics, primary statutory texts, agency benchmark reports, and author-curated priors are blended without explicit provenance boundaries. Release v2026.12.7 partitions all 11 core tables and analytic fields across a strict **four-tier epistemic taxonomy** (Figure 1), enabling econometricians to restrict causal specifications strictly to Tiers 1–3 while using Tier 4 tables transparently for descriptive mapping and exploratory benchmarking.

![Figure 1. Four-Tier Epistemic Taxonomy and Harmonized Relational Schema of CompBond Open Data v2026.12.7.](figures/fig1_relational_er_epistemic_architecture.png)

### 2.1 Tier 1: Official Federal Statistical APIs (100% Public-API Reproducible)

All Tier 1 observations are fetched directly from official U.S. Department of Labor servers using two standalone, zero-API-key Node.js 18+ collectors distributed inside `scripts/`:

- **BLS QCEW Longitudinal Panel and 2026 Q2 SAWW Snapshot (`scripts/fetch_bls_qcew_panel.mjs`):** Queries the official BLS QCEW Open Data CSV API (https://data.bls.gov/cew/data/api/; U.S. Bureau of Labor Statistics, 2026a) across all 50 states plus the District of Columbia (51 jurisdictions) over nine periods: seven annual averages (2019 through 2025, `period_type = "annual"`) and two 2026 quarterly releases (2026 Q1 Rev. 1 and 2026 Q2, `period_type = "quarterly"`). Two sector slices are extracted per jurisdiction-period: All-Industry Total Covered (`own_code = 0`, `industry_code = 10`, `agglvl_code = 50`, `size_code = 0`) and Private Construction (`own_code = 5`, `industry_code = 23`, `agglvl_code = 54`, `size_code = 0`). The script deterministically sorts rows by (`state_fips`, `year`, `period_label`), inspects `disclosure_code === "N"` to prevent literal-zero corruption, writes `panel-bls-qcew-2019-2026.{csv,json}` (459 rows, 25 columns), and joins the 2026 Q2 Statewide Average Weekly Wage (SAWW) against exact-cent statutory TTD caps from `state-settlement-2026.json` to emit `bls-saww-2026.{csv,json}` (50 rows, 19 columns, uniform `schema_version = "2.3.0"`). Analysts should note that `bls-saww-2026.canonical_url` is a secondary CompBond documentation URI appended during assembly and is not a primary BLS API field, and that single-quarter Q2 denominators exhibit systematic seasonal under-measurement documented in Section 4.2 and Appendix A.
- **Unified 46-NAICS National BLS SOII Injury Incidence Panel (`scripts/fetch_bls_soii_rates.mjs`):** Queries the official BLS SOII Public Data API v1 (https://api.bls.gov/publicAPI/v1/timeseries/data/; U.S. Bureau of Labor Statistics, 2026b) for 2021–2025 **national** private-industry (`area_code = 100`) annual incidence rates per 100 full-time equivalent (FTE) workers (`data_type = 3`) across three severity tiers: Total Recordable Cases (TRC, `case_type = 1`, series suffix `31100`), Days Away, Restricted, or Transferred (DART, `case_type = 2`, suffix `32100`), and Days Away from Work (DAFW, `case_type = 3`, suffix `33100`). All **46 NAICS industries × 5 years = 230 rows** are unified directly inside `bls-soii-injury-rates-2021-2025.{csv,json}`, preserving verbatim BLS series IDs, uniform 1-decimal CSV formatting, and an explicit `is_leaf_industry` boolean separating **43 mutually exclusive leaf industries** from **3 nested parent aggregates** (000000 All Private Industry, 238 Specialty Trade Contractors, and 2381 Foundation, Structure, and Building Exterior Contractors). Because SOII series in this release are national rather than state-stratified, they measure industry-level occupational risk rather than cross-state injury differentials.

### 2.2 Tier 2: Primary Statutory and Regulatory Codifications

Tier 2 tables—`state-settlement-2026` (50 rows), `state-bonds-2026` (50 rows), `federal-and-intl-statutes-2026` (14 rows), `compliance-enforcement-2026` (25 rows), and the institutional governance and statute fields of `state-wc-2026` (50 rows)—codify active 2026 primary legal texts on a semi-annual verification cycle aligned with January 1, July 1, and October 1 statutory resets, supplemented by an automated daily `.gov` endpoint availability check. Five standardization rules govern cross-jurisdiction precision:

1. **Exact-Cent Cap Storage and Exact 52/12 Monthly Normalization:** `state-settlement-2026` stores both whole-dollar display figures (`max_weekly_ttd_usd`, `max_weekly_ppd_usd`) and exact statutory cents (`max_weekly_ttd_exact_usd`, `max_weekly_ppd_exact_usd`). Four states codify statutory disability maximums on a monthly basis (`is_monthly_converted = true`): **Arizona** (A.R.S. § 23-1041(E), $4,087.33/mo → $943.23/wk), **Nevada** (NRS 616C.475, $5,691.79/mo → $1,313.49/wk), **Washington** (RCW 51.32.060, $9,981.00/mo → $2,303.31/wk), and **Wyoming** (Wyo. Stat. § 27-14-403, $5,620.33/mo → $1,297.00/wk; PPD two-thirds = $864.67/wk). All four are converted strictly via exact rational division by 52/12 weeks per month (`ROUND_HALF_UP` to the nearest cent):
   $$\text{Exact Weekly Equivalent (USD)} = \operatorname{round}_2\!\left(\frac{\text{Monthly Statutory Maximum}}{52 / 12}\right)$$
   Across all 21 states with fractional-cent PPD ceilings and 23 states with fractional-cent TTD ceilings, derived extremity maxima (`arm_scheduled_max_usd`, `leg_scheduled_max_usd`, `hand_scheduled_max_usd`) are computed strictly as $\operatorname{round}_2(\text{Scheduled Weeks} \times \text{Exact Weekly PPD})$. For example, New York's 312-week arm schedule evaluates cleanly to $399,828.00 (312 × $1,281.50) rather than $399,984 (a $156.00 integer-rounding error). Likewise, `bls-saww-2026.statutory_max_ttd_usd` matches `max_weekly_ttd_exact_usd` to the cent across all 50 states.
2. **Spendable (After-Tax) vs. Gross Wage-Base Classification:** Every state row in `state-settlement-2026` codes `wage_base_type`, distinguishing the **5 active spendable after-tax states** (AK 80%, CT 75%, IA 80%, ME 80%, MI 80%, applying official tax-exemption schedules to net spendable earnings) from the **45 gross-AWW states** (typically 66.67% of gross wages, with statutory exceptions at 60% in MA, NH, and WA base single rate; 62% in RI, which repealed its legacy 75% spendable base for new injuries effective January 1, 2022 under R.I. Gen. Laws § 28-33-17; 67% in ID; and 70% in NJ, OK, and TX).
3. **Surety Numeric Bounds, Percentage Flag, and Municipal Nullability:** `state-bonds-2026` parses statutory contractor and dealer limits into audited numeric bounds (`min <= baseline <= max`) alongside explicit structural flags. Forty-nine states enforce fixed-USD contractor baselines (`is_percentage_based_bond = false`, including North Carolina reconciled at $175,000 within $175,000–$1,000,000), while **Delaware** enforces a 6% contract-value nonresident contractor tax bond (30 Del. C. § 2502(b), `is_percentage_based_bond = true`, all three USD bound columns strictly `null`). Across the **7 purely municipal-regulated states** lacking any statewide contractor board portal (CO, IN, KY, MO, NY, OH, WY), `contractor_board_url` is strictly `null`. Mandatory notary surety bonds apply in **30 of 50 states** (`notary_bond_required = true`, median $10,000, maximum $50,000 in Alabama; strictly `null` whenever `false`).
4. **Federal and International Statutory Coverage:** `federal-and-intl-statutes-2026` (14 rows) documents federal bonding and compliance thresholds updated through July 21, 2026 (91 FR 45661 FMCSA BMC-84 broker financial security rule, 49 CFR § 387.307; ERISA Section 412, 29 U.S.C. § 1112 & 29 CFR § 2520.104-46; SBA 13 CFR Part 115; Federal Miller Act 40 U.S.C. §§ 3131–3134; U.S. CBP 19 CFR Part 113; IRS 26 U.S.C. § 104(a)(1); CMS WCMSA) alongside two UK Employers' Liability comparator rows (Employers' Liability [Compulsory Insurance] Act 1969 and SI 1998/2573 Reg. 9 sole-director 50% exemption).
5. **Strict ISO 3166-1 / Nullable ISO 3166-2 Separation:** `compliance-enforcement-2026` (25 rows, including the UK HSE £2,500/day uninsured Employers' Liability fine and HMRC 12% standard Insurance Premium Tax comparator under Finance Act 1994 in `uk-hse-elci-2500-daily-fine`) stores country identifiers strictly in `iso_3166_1` (US or GB) and restricts `iso_3166_2` strictly to U.S. state rules (US-XX, $n = 13$), coding all 12 federal and UK-wide rules as `null`.

### 2.3 Tier 3: Verbatim Official Agency Benchmark Digitization

`oregon-dcbs-wc-rate-ranking-2024` (51 rows, 16 columns) transcribes verbatim Table 1 (pp. 11–12) of the biennial *2024 Oregon Workers' Compensation Premium Rate Ranking Summary* (Report 440-2083; Oregon Department of Consumer and Business Services, 2024), evaluated as of January 1, 2024. By applying a constant 50-classification Oregon payroll mix across all 50 states and the District of Columbia, Oregon DCBS isolates interstate insurance pricing differentials from cross-state industrial composition, spanning **$0.50 per $100 payroll** in North Dakota (Rank #51, 45% of median) to **$2.52** in Hawaii (Rank #1, 231% of median), with a 51-jurisdiction study median of **$1.09** (NJ #2 $2.16, NY #3 $1.98, CA #4 $1.86, DC #43 $0.73; 50-state median excluding DC is $1.10, exact $1.095). These official agency index rates are joined 1:1 into `state-wc-2026` for direct relational linkage.

### 2.4 Tier 4: Author-Curated Editorial Market-Range Priors and Atomic 1NF Bridge

`class-codes-2026` (50 core underwriting codes, 17 columns; median midpoint $5.13 per $100 payroll [exact $5.125], mean $5.81, range $0.22 for 8803 CPA & Accounting to $22.15 for 5551 Roofing) and `state-wc-2026.rate_multiplier` are **author-curated editorial market-range priors** synthesized from public State Department of Insurance filings, independent rating bureau circulars, and state fund rate tables. **CompBond does not scrape, reproduce, or distribute copyrighted NCCI Holdings, Inc. manuals or proprietary subscriber loss-cost tables.** Because editorial synthesis involves manual judgment over dispersed public intervals rather than deterministic extraction from a single raw file, Tier 4 rate ranges and multipliers are **not algorithmically reproducible from raw state filings** and must **never** be used as dependent pricing variables, causal instruments, or external-validity benchmarks in econometric inference. To support normalized relational linkage between BLS SOII injury rates and underwriting trade categories without delimited strings, `naics-class-code-bridge-2026` decomposes **46 atomic (`naics_code`, `class_code`) pairs** linking **32 NAICS industries** to **31 core class codes** (22 `direct_trade_match` and 24 `sector_alignment`), subject to explicit coverage boundaries audited in Section 5.2 and Appendix B.

---

## 3. Relational Schema, Extended Verticals, and Verification Suite

All 11 core tables are delivered as byte-synchronized UTF-8 CSV and JSON pairs (22 data files, 1,075 total rows, 239 total typed fields), accompanied by 11 strict Draft 2020-12 JSON Schemas (`additionalProperties: false`, uniform `schema_version = "2.3.0"`), a Frictionless Data Package Version 2 manifest (`datapackage.json`; Open Knowledge Foundation, 2024), and a SHA-256 cryptographic digest file (`CHECKSUMS.sha256`). Complete version-to-version remediation records from pre-publication technical audits (v2026.12.5 through v2026.12.7) are archived in the repository's `CHANGELOG.md`. Every state-level table links via zero-padded 2-digit U.S. Census FIPS codes (`state_fips`), 2-letter postal abbreviations (`state_code`), ISO 3166-2 codes (`iso_3166_2`), and U.S. Census Regions and Divisions for immediate linkage to Census County Business Patterns (CBP), American Community Survey (ACS), Current Population Survey (CPS), NAIC Statutory Filings, and FRED series. Table 1 presents the complete core relational inventory.

| Table Name | Epistemic Tier | Rows | Cols | Primary Key | FKs | Primary Provenance & Scope |
| :--- | :--- | ---: | ---: | :--- | ---: | :--- |
| `panel-bls-qcew-2019-2026` | Tier 1 | 459 | 25 | `state_code`, `period_label` | 1 | BLS QCEW API (51 jur. × 9 periods; 40 CIPSEA nulls) |
| `bls-saww-2026` | Tier 1 | 50 | 19 | `state_code` | 2 | BLS QCEW 2026 Q2 SAWW & exact-cent cap-to-SAWW ratio |
| `bls-soii-injury-rates-2021-2025` | Tier 1 | 230 | 17 | `naics_code`, `year` | 0 | BLS SOII API v1 national (46 NAICS × 5 yrs; 43 leaf, 1 RSE null) |
| `state-settlement-2026` | Tier 2 | 50 | 37 | `state_code` | 2 | Active 2026 exact 52/12 TTD/PPD, 5 spendable/45 gross |
| `state-bonds-2026` | Tier 2 | 50 | 37 | `state_code` | 2 | Contractor, dealer, bonded title & notary statutory limits |
| `federal-and-intl-statutes-2026` | Tier 2 | 14 | 15 | `statute_id` | 0 | U.S. federal (91 FR 45661) & UK statutory programs |
| `compliance-enforcement-2026` | Tier 2 | 25 | 19 | `rule_id` | 0 | Statutory clocks & fines (`iso_3166_1` + nullable `iso_3166_2`) |
| `state-wc-2026` | Mixed T2/3/4 | 50 | 28 | `state_code` | 1 | Hub table: bureaus (T2), Oregon DCBS (T3), editorial prior (T4) |
| `oregon-dcbs-wc-rate-ranking-2024` | Tier 3 | 51 | 16 | `state_code` | 0 | Verbatim Oregon DCBS Report 440-2083 (51 jurisdictions) |
| `class-codes-2026` | Tier 4 | 50 | 17 | `code` | 0 | Editorial class-code market-range priors (non-NCCI) |
| `naics-class-code-bridge-2026` | Tier 4 | 46 | 9 | `naics_code`, `class_code` | 1 | Atomic 1NF many-to-many NAICS↔class-code crosswalk |
| **Core Corpus Total (11 Tables)** | **Tiers 1–4** | **1,075** | **239** | **100% Unique** | **9** | **22 SHA-256 Verified CSV + JSON Files** |

*Table 1. Complete relational inventory of CompBond Open Data v2026.12.7 (CompBond Schema 2.3.0), reproduced via `replicate_paper1.py`.*

### 3.1 Declared Relational Foreign Keys and Extended Analytical Verticals

`datapackage.json` declares and `scripts/validate_datasets.py` enforces **9 formal foreign-key constraints** across the core schema:

1. `state-wc-2026.state_code` → `oregon-dcbs-wc-rate-ranking-2024.state_code`
2. `panel-bls-qcew-2019-2026.state_code` → `oregon-dcbs-wc-rate-ranking-2024.state_code`
3. `state-bonds-2026.{state_code, state_fips}` → `state-wc-2026.{state_code, state_fips}` (2 FKs)
4. `state-settlement-2026.{state_code, state_fips}` → `state-wc-2026.{state_code, state_fips}` (2 FKs)
5. `bls-saww-2026.{state_code, state_fips}` → `state-wc-2026.{state_code, state_fips}` (2 FKs)
6. `naics-class-code-bridge-2026.class_code` → `class-codes-2026.code` (supplemented by programmatic `naics_code` membership verification against `bls-soii-injury-rates-2021-2025.naics_code` inside `validate_datasets.py`).

In addition to the 11 core tables, the `kaggle-verticals/` directory packages two domain-specialized derivative verticals compiled deterministically from the same audited v2026.12.7 foundation for reproducible secondary analysis:

- **Extended Vertical #2 (`us-workplace-safety-wages-osha-panel/`, 791 rows across 4 tables, 91 documented columns):** Pairs the 459-row BLS QCEW longitudinal panel (459×25), the 230-row 46-NAICS national BLS SOII panel (230×20), the 51-row Oregon DCBS ranking (51×16), and a 51-row pre-joined wage-growth and statutory cap-ratio cross-section (51×30), bundled with an executable analytical notebook.
- **Extended Vertical #3 (`us-commercial-surety-bond-dmv-rules-2026/`, 168 rows across 4 tables, 106 documented columns):** Expands Tier 2 commercial surety statutes into dedicated 50-state contractor license bond (`state-contractor-license-bonds-2026.csv`, 50×31), motor-vehicle dealer bond (`state-auto-dealer-bonds-dmv-2026.csv`, 50×28), DMV bonded-title rule (`state-dmv-bonded-title-rules-2026.csv`, 50×27), and 18-program federal commercial surety (`federal-commercial-surety-statutes-2026.csv`, 18×20) tables with filing-method (electronic/hybrid/paper), local-bond layering, and statutory multiplier indicators.

---

## 4. Technical Validation and Cross-Table Empirical Diagnostics

Every release passes six automated gate classes inside `scripts/validate_datasets.py` (zero external dependencies): (1) Draft 2020-12 JSON Schema verification with universal `schema_version = "2.3.0"` and `release_version` parity; (2) 100% CSV↔JSON column, ordering, null, and cell equivalence; (3) Frictionless composite primary-key uniqueness (`["state_code", "period_label"]`) and 9-FK referential integrity; (4) actuarial, statutory, and OSHA mathematical invariants (exact 52/12 monthly conversion on AZ/NV/WA/WY, RI `gross_aww` at 62% and exact 5-state spendable set, `rate_low <= benchmark_mid <= rate_high`, `PPD <= TTD`, exact-cent scheduled extremity formulas, `min <= baseline <= max`, `DAFW <= DART <= TRC`, and exact 35/11/4 bureau counts); (5) prose hygiene; and (6) byte-level SHA-256 checksum parity across all 22 data files. Table 2 summarizes the live cross-table empirical diagnostics verified directly from v2026.12.7 using standard half-away-from-zero rounding.

| Validation Dimension | Sample / Scope | Verified Live Result (`replicate_paper1.py`) | Epistemic Tier |
| :--- | :--- | :--- | :--- |
| Cryptographic & Schema Audit | 22 files · 11 schemas · 9 FKs | 22/22 SHA-256 digests OK; 0 PK/FK/cell errors | All Tiers |
| Tier 4 vs. Tier 3 Concordance | $n = 50$ states vs. Oregon DCBS 2024 | $r = 0.8269$ ($R^2 = 0.6838$, $t_{\text{HC3}} = 7.15$, $p = 4.36\times 10^{-9}$); $\rho = 0.8472$ | Tier 4 vs. Tier 3 |
| Exact-Cent Weekly TTD Caps | $n = 50$ active 2026 bulletins | $654.63 (MS) to $2,431.00 (IA); median $1,305.25 (3.71× spread) | Tier 2 |
| Cap-to-SAWW (4 Denominators) | $n = 50$ states (R3.8 ≥100% counts) | Med: Q1 91.8% (14), 2025 97.9% (20), Q2 98.2% (21), Ann26 95.0% (15) | Tier 2 ÷ Tier 1 |
| Spendable vs. Gross Base (Q2) | 5 Spendable vs. 45 Gross states | 125.6% (106.7% excl. IA) vs. 97.7% ($U = 164.5$, $p_{\text{exact}} = 0.0947$, n.s.) | Tier 2 ÷ Tier 1 |
| Actuarial Governance Split | 4 Monop. / 35 NCCI / 11 Indep. | DCBS $0.99 / $1.09 / $1.30; Q2 Cap/SAWW 111.6% / 102.4% / 90.5% | Tier 2 + 3 + 1 |
| QCEW Two-Sided Seasonality | 51 jur. × 9 periods (459 rows) | Q1 +6.23% vs. 2025; Q2 −0.30% (30/51 lower); Q2 +4.08 pp vs. Ann26 | Tier 1 |
| SOII 43-Leaf Safety Trend | 43 leaf NAICS × 5 yrs (215 rows) | Panel FE $\beta = -0.1826$ TRC/yr ($SE = 0.0442$, $p = 1.68\times 10^{-4}$; robust) | Tier 1 |
| SOII 2025 Frequency–Severity | $n = 43$ leaf industries (2025) | $r = 0.3976$ ($t_{\text{HC3}} = 2.89$, $p_{\text{HC3}} = 0.0061$, $\rho = 0.3275$; leverage-sensitive) | Tier 1 |
| Surety Mandate Asymmetry | 49 fixed-USD states (DE = 6% pct) | Dealer med $50k vs. Contractor $15k (43/49 = 87.8% higher; $r = 0.1032$) | Tier 2 |

*Table 2. Technical validation and cross-table empirical benchmarks verified directly from v2026.12.7.*

### 4.1 Concordance Audit (Tier 4 vs. Tier 3) and Epistemic Discipline

Panel a of Figure 2 evaluates parametric and rank concordance between the Tier 4 editorial prior `rate_multiplier` and Tier 3 official Oregon DCBS CY 2024 constant-mix index rates across all 50 U.S. states. Ordinary least squares with full 2×2 MacKinnon–White (1985) HC3 heteroskedasticity-consistent covariance estimation yields a slope of $\hat{\beta} = 1.80$ ($SE_{\text{HC3}} = 0.25$, $t_{\text{HC3}} = 7.15$, $p = 4.36\times 10^{-9}$), Pearson $r = 0.8269$ ($R^2 = 0.6838$), and midrank Spearman $\rho = 0.8472$, with a matching 95% HC3 pointwise Student-$t$ confidence band. Residual dispersion reflects post-2024 bureau rate filings, Oregon's fixed 50-class industrial weighting versus national payroll mixes, and carrier dividend structures. Crucially, because author-curated editorial priors draw upon publicly observable market filings, **this correlation is reported strictly as an internal consistency check rather than independent external validation.** Researchers estimating econometric pricing models should specify Tier 3 `oregon_dcbs_2024_index_usd` directly.

![Figure 2. Cross-Table Technical Validation: Tier 4–Tier 3 Pricing Concordance and 2026 Q2 Statutory TTD Cap-to-SAWW Ratios Across U.S. Regimes.](figures/fig2_cross_table_validation_adequacy_dcbs.png)

### 4.2 Statutory TTD Cap-to-SAWW Ratios, Cap-Binding Mechanics, and Two-Sided Quarterly Seasonality

Joining Tier 2 exact-cent weekly TTD ceilings (`state-settlement-2026`) against Tier 1 BLS SAWW (`panel-bls-qcew-2019-2026` and `bls-saww-2026`) documents pronounced cross-state dispersion in statutory benefit ceilings (Figure 2, Panel b; Table 3). Across all 50 states, exact-cent TTD ceilings span 3.71×—from $654.63/wk in Mississippi to $2,431.00/wk in Iowa (effective July 1, 2026), with a 50-state median of $1,305.25/wk (exact $1,305.245) and mean of $1,392.13/wk. Divided by local 2026 Q2 SAWW, the **statutory TTD cap-to-SAWW ratio** ranges from 57.4% in Georgia to 201.4% in Iowa (median 98.2%, mean 100.5%).

| Actuarial Governance Regime | States | Mean Oregon DCBS 2024 ($/$100) | Median DCBS ($/$100) | Mean 2026 Exact TTD ($/wk) | Mean 2026 Q2 Cap/SAWW (%) | Median Q2 Cap/SAWW (%) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Monopolistic State Fund (ND, OH, WA, WY) | 4 | $0.99 | $1.02 | $1,623.83 | 111.6% | 112.1% |
| NCCI Advisory States | 35 | $1.09 | $1.09 | $1,371.67 | 102.4% | 98.3% |
| Independent Rating Bureaus | 11 | $1.30 | $1.14 | $1,372.96 | 90.5% | 94.1% |
| **All 50 U.S. States** | **50** | **$1.13** | **$1.10** | **$1,392.13** | **100.5%** | **98.2%** |

*Table 3. Cross-regime comparison of employer cost index (Tier 3 Oregon DCBS) and statutory TTD cap-to-SAWW ratio (Tier 2 ÷ Tier 1 2026 Q2 SAWW) using standard half-up rounding matching DuckDB SQL (unrounded medians: Monopolistic DCBS $1.015, Monopolistic mean DCBS $0.9850, All-50 DCBS $1.095 vs. 51-jurisdiction incl. DC study median $1.09). Omnibus Kruskal–Wallis across the three regimes yields $H = 3.391$ ($p = 0.1835$) for cap-to-SAWW ratios and $H = 1.513$ ($p = 0.4693$) for DCBS rates, reflecting limited non-parametric power with $n = 4$ monopolistic funds.*

Three economic and measurement distinctions are essential when interpreting these ratios in labor-economics research:

1. **Cap-to-SAWW Ratio vs. Effective Wage Replacement (Cap-Binding Threshold):** The ratio $\text{Max TTD} \div \text{SAWW}$ benchmarks statutory ceiling headroom against Recommendation R3.8 (≥100% SAWW) of the National Commission on State Workmen's Compensation Laws (1972)—not effective wage replacement for an average worker. Under the modal 66.67% gross-wage formula, the weekly maximum binds a worker earning exactly 1.00× SAWW only where $\text{Max TTD} \div \text{SAWW} \le 0.6667$ (i.e., a binding wage multiple ≤1.00× SAWW). Evaluated against 2025 annual SAWW, the statutory cap binds strictly below 1.00× SAWW in only **three gross-wage states**—Georgia (binds at 0.855× SAWW), Mississippi (0.959×), and Delaware (0.992×), with New York binding right at 1.000× SAWW (against 2026 Q2 SAWW: Georgia 0.861×, Mississippi 0.946×, and Arizona 0.991×). Across 46 or more states, a worker earning 1.00× SAWW receives the exact statutory replacement rate regardless of whether the state's ceiling is set at 100% or 200% of SAWW; higher caps bind selectively in the upper tail of the wage distribution (Krueger, 1990; Meyer et al., 1995). Estimating true population-level benefit adequacy therefore requires linking these statutory schedules to microdata wage distributions such as CPS-ASEC or ACS.
2. **IRC § 104(a)(1) Tax-Wedge Equivalence and Spendable Wage Bases:** Because Internal Revenue Code 26 U.S.C. § 104(a)(1) excludes workers' compensation indemnity from federal gross income, a tax-exempt replacement rate of 66.67% of gross pre-injury wages typically replaces 80%–85% of net after-tax earnings—closely comparable to the 75%–80% after-tax spendable formulas enacted in the **five active spendable-base states** (AK, CT, IA, ME, MI) following Rhode Island's statutory shift to 62% gross AWW under R.I. Gen. Laws § 28-33-17. Descriptively, those five spendable states average 125.6% Q2 cap-to-SAWW (median 111.5%) versus 97.7% (median 98.0%) across the 45 gross-AWW states (+27.9 percentage points), but this gap is **not** statistically significant at 5% (two-sided Mann–Whitney $U = 164.5$, $z = 1.682$, asymptotic $p = 0.0926$, exact combinatorial permutation $p = 0.0947$). Excluding Iowa reduces the remaining 4-state spendable mean to 106.7% (median 108.2%, $U = 119.5$, exact permutation $p = 0.2968$). Importantly, Iowa's 201.4% outlier reflects its legislative adoption of the 1972 National Commission's long-run 200% SAWW target rather than spendable-base mechanics—as confirmed by Michigan, which pairs an 80% spendable base with a statutory 90% SAWW ceiling (88.4% against 2026 Q2 SAWW).
3. **Two-Sided Quarterly BLS QCEW Seasonality Bias:** Empirical inspection of all four denominators in `panel-bls-qcew-2019-2026` demonstrates that **neither Q1 nor Q2 single-quarter QCEW wages provide an unbiased proxy for annual SAWW** (Appendix A, Table 5). On the upside, first-quarter bonus and equity payouts push 2026 Q1 average weekly wages +6.23% (median) above 2025 full-year averages (+22.84% in NY, +18.80% in CT, +14.18% in MA, +13.32% in NJ, +12.41% in IL, +10.45% in DE), depressing the 50-state median cap-to-SAWW ratio to **91.8%** and leaving only **14 of 50 states** at or above the 100% R3.8 threshold (with CT dropping 16.1 pp, IL 14.7 pp, MA 13.0 pp, and NY 12.4 pp vs. 2025 annual; Iowa drops 12.4 pp via a mechanical base-ratio multiplier on its 200% cap despite near-median Q1 wage growth of +6.63%). Conversely, **2026 Q2 introduces an opposite downward denominator bias**: despite a +4.00% median year-over-year wage gain (mean +4.19%), 2026 Q2 SAWW falls **below** 2025 full-year SAWW in **30 of 51 jurisdictions** (median −0.30%; NY −4.58%, DC −3.63%, CT −3.14%, MN −2.36%, NJ −2.35%, DE −2.20%), both because Q2 omits legally covered Q1/Q4 bonuses that enter statutory workers' compensation AWW and because spring/summer seasonal hiring shifts employment toward lower-wage hospitality, leisure, and agriculture sectors. Constructing a **trend-annualized 2026 SAWW benchmark** ($\text{SAWW}_{2025,\text{Annual}} \times [1 + g_{2026\,\text{Q2 YoY}}]$) reveals that 2026 Q2 **overstates** statutory cap-to-SAWW ratios in **49 of 50 states** by a median of **+4.08 percentage points** (mean +4.21 pp: IA +10.88 pp, CT +7.85 pp, IL +7.69 pp, NH +6.96 pp, RI +6.69 pp, MA +6.67 pp, NY +6.62 pp). Across the four benchmarks, the 50-state median shifts from **91.8%** (2026 Q1) to **95.0%** (trend-annualized 2026), **97.9%** (2025 annual), and **98.2%** (2026 Q2), while apparent compliance with Recommendation R3.8 (≥100% SAWW) is inflated from **15 of 50 states** under trend-annualized 2026 SAWW to **21 of 50 states** under 2026 Q2 (six states—CT, MA, MD, MO, UT, and WY—cross the 100% threshold solely from Q2 seasonality). Researchers using `bls-saww-2026` as a timely snapshot should therefore benchmark policy conclusions against **annual or four-quarter rolling SAWW** derived directly from `panel-bls-qcew-2019-2026`.

### 4.3 Cross-Sector Commercial Surety Dispersion and Institutional Substitution Caveats

Across the 49 fixed-USD jurisdictions in `state-bonds-2026` (excluding Delaware's 6% nonresident tax bond), **43 states (87.8%)** mandate higher baseline surety bonds on retail motor-vehicle dealers (median $50,000) than on construction contractors (median $15,000; median dealer-to-contractor ratio 2.50×, mean 3.09×), with weak linear correlation across sectors (Pearson $r = 0.1032$, Spearman $\rho = 0.3817$). Because `contractor_bond_baseline_usd` spans four statutory constructs—12 statewide-mandatory contractor bond regimes, optional net-worth or working-capital alternative bonds (NC $175,000, VA $50,000, MD $30,000), out-of-state-only mandates (IA $25,000), and representative baselines in 28 locally regulated `Trade / Local` jurisdictions—we audit subsample stability directly. Within the **12 statewide-mandatory contractor bond states** (`contractor_scope = "Statewide"`), the descriptive gap persists (contractor median $15,000 vs. dealer median $50,000; 10/12 = 83.3% higher; $r = -0.1178$), and excluding North Carolina's net-worth alternative ($n = 48$) lowers the contractor mean from $18,571 to $15,313 ($r = 0.1723$).

Crucially, **this descriptive cross-sector gap does not by itself establish regulatory miscalibration or departmental path dependence.** Even within the 12 `Statewide` states, statutory structures differ markedly: Arkansas limits its $10,000 bond to commercial projects ≥$50,000; Minnesota covers specialty trades alongside a state contractor recovery fund; Arizona and Nevada pair monetary-limit tiers ($1,000–$500,000) with statutory recovery funds; Wisconsin permits a $25,000 financial-responsibility commercial general liability (CGL) substitute; and California (SB 607, 2023: $15,000 → $25,000) and Washington (HB 1534, effective July 2024: $12,000 → $30,000, a 2.5× increase) recently enacted substantial legislative increases. More fundamentally, construction buyers are protected by a **bundle of substitute financial-responsibility instruments**—mandatory CGL insurance ($300,000–$2,000,000), state contractor recovery funds, mechanics' liens, and Little Miller Act public-project performance bonds—whereas motor-vehicle dealer bonds specifically cover intentional title, odometer, sales-tax, and floor-plan fraud that standard CGL policies explicitly exclude. Causal analyses of subnational surety floors (cf. Kleiner, 2000; Shavell, 1986) must therefore control for substitute protection regimes, statutory enactment vintage, and sector-specific fraud-loss distributions.

---

## 5. Missingness Transparency, Provenance Boundaries, and Limitations

Administrative datasets gain credibility from explicit documentation of suppressed observations, selection mechanisms, and structural scope boundaries (Figure 3; Appendix B, Table 6).

![Figure 3. Missingness Transparency (40 BLS CIPSEA Null Cells) and Unified 46-NAICS National BLS SOII Frequency–Severity Structure.](figures/fig3_missingness_cipsea_soii_coverage.png)

### 5.1 BLS QCEW CIPSEA Disclosure Ledger and Size-Dependent Selection (Non-MCAR)

Under CIPSEA, BLS suppresses Private Construction (NAICS 23, `own_code = 5`) wage and employment figures whenever publication would permit residual subtraction of suppressed public-sector construction cells (`own_code = 2` or `3`), outputting literal `0` in raw BLS CSV extracts while preserving exact establishment counts. Across all 459 rows of `panel-bls-qcew-2019-2026`, All-Industry Total Covered data are **100% disclosed (459/459)** and 2019–2024 Private Construction cells are **100% disclosed (306/306)**, with average construction payroll share equal to 6.22% across all 51 jurisdictions in 2024. Across 2025, 2026 Q1, and 2026 Q2, **40 cells across 21 distinct jurisdictions** carry `disclosure_code = "N"` and are coded as explicit `null` (`""` in CSV) alongside `construction_disclosure_suppressed = true` (Table 4).

Crucially, **CIPSEA missingness is strongly non-random (non-MCAR) with respect to jurisdiction size.** The **7 jurisdictions** suppressed across all three recent periods (AK, DC, DE, MA, RI, SD, VT) had a 2024 median total covered employment of **477,336**—roughly **one-fifth** of the **2,381,354** median among the 30 never-suppressed states (and 1,714,013 across all 21 ever-suppressed jurisdictions). Dropping suppressed rows in unweighted 2025–2026 construction-payroll regressions therefore systematically undersamples small-economy states; analysts should use the complete 2019–2024 balanced panel for unweighted state-level inference, apply employment weighting, or model selection explicitly using observable 2024 covered employment and public-sector establishment shares.

| Period (`period_label`) | Period Type | Disclosed Jur. | Suppressed Jur. | Exact Suppressed Jurisdictions (`construction_disclosure_suppressed = true`) |
| :--- | :--- | ---: | ---: | :--- |
| 2019 – 2024 (6 annual) | `annual` | 51 / 51 each | 0 each | None (100% disclosed across all 306 cells) |
| 2025 | `annual` | 34 / 51 | 17 | AK, AR, CT, DC, DE, IN, LA, MA, ME, MO, NC, RI, SC, SD, UT, VT, WI |
| 2026 Q1 | `quarterly` | 37 / 51 | 14 | AK, AL, CT, DC, DE, IN, KS, MA, NC, PA, RI, SD, UT, VT |
| 2026 Q2 | `quarterly` | 42 / 51 | 9 | AK, AR, DC, DE, MA, RI, SD, VT, WA |
| **Total (9 Periods · 459 Rows)** | **—** | **419 / 459** | **40** | **21 jurisdictions affected ≥1 period; 30 jurisdictions 100% disclosed** |

*Table 4. Complete spatiotemporal ledger of all 40 BLS QCEW CIPSEA privacy-suppressed cells encoded as explicit `null` in `panel-bls-qcew-2019-2026.csv`.*

### 5.2 BLS SOII Hierarchical Nesting, Silent Bridge Attrition, and Leverage Diagnostics

In `bls-soii-injury-rates-2021-2025` (230 rows), **1 cell** is suppressed by BLS for Relative Standard Error reliability: **Painting and Wall Covering Contractors (NAICS 238320, 2022, `dafw_rate_per_100_fte`, Series `ISUCON23832033100`)**, coded strictly as `null`. Because 3 of the 46 NAICS series (000000, 238, 2381) are parent aggregates, regression models and cross-industry averages must restrict to `is_leaf_industry = true` ($n = 43$). For backward compatibility with human-readable exports, `bls-soii-injury-rates-2021-2025` retains the semicolon-delimited display column `mapped_compbond_class_codes` (155 of 230 rows contain multiple codes); all relational joins must traverse the atomic 1NF bridge table `naics-class-code-bridge-2026`.

Analysts joining SOII to `class-codes-2026` must account for **substantial silent inner-join attrition** (Appendix B, Table 6). Across the 43 SOII leaf industries, **13 industries (30.2%)** have **no entry** in `naics-class-code-bridge-2026`—including all eight manufacturing industries (`311, 321, 325, 326, 331, 332, 333, 336`), Utilities (`221`), Air Transportation (`481`), Transit/Ground Passenger (`485`), Waste Management (`562`), and General Medical and Surgical Hospitals (`6221`). Conversely, **19 of 50 (38.0%)** underwriting class codes lack SOII links, and 2 of the 32 bridged NAICS codes (`238`, `2381`) are parent aggregates. Most sharply, filtering an inner join to `mapping_basis = "direct_trade_match"` retains only 18 leaf industries, **silently dropping 25 of 43 (58.1%)** SOII leaf sectors—including high-risk manufacturing, hospital, and aviation sectors. Economy-wide safety studies must therefore use left joins or analyze the full 43-leaf SOII panel prior to crosswalk subsetting.

Within the 43-leaf balanced panel (2021–2025, $N = 215$), entity fixed-effects estimation with industry-clustered standard errors documents a robust secular decline in total recordable injuries ($\hat{\beta}_{\text{TRC}} = -0.1826$/yr, $SE_{\text{cluster}} = 0.0442$, $t = -4.132$, $p = 1.68\times 10^{-4}$) and severe DART injuries ($\hat{\beta}_{\text{DART}} = -0.1428$/yr, $p = 1.27\times 10^{-3}$). Excluding both the 2021 COVID-19 reporting shock and all four Healthcare & Social Assistance industries (NAICS 62xx) leaves a 39-industry, 2022–2025 balanced panel with an even tighter downward estimate ($\hat{\beta}_{\text{TRC}} = -0.1644$/yr, $t = -5.905$, $p = 7.68\times 10^{-7}$).

In contrast, 2025 cross-sectional frequency–severity coupling—anchored at the upper right by **Couriers and Messengers** (NAICS 492, TRC 8.5, 84.7% DART), **Air Transportation** (481, TRC 6.6, 84.8% DART), **Nursing Care Facilities** (6231, TRC 5.0), **Hospitals** (6221, TRC 4.9, 38.8% DART), and **Warehousing and Storage** (493, TRC 4.5, 86.7% DART), versus **Credit Intermediation** (522, TRC 0.4), **Professional/Technical Services** (541, TRC 0.7), and **Nonresidential Building Construction** (2362, TRC 1.1)—must be interpreted with statistical caution. Although full-sample OLS yields $r = 0.3976$ ($t_{\text{HC3}} = 2.894$, $p_{\text{HC3}} = 0.0061$, midrank Spearman $\rho = 0.3275$), this cross-sectional association depends heavily on two high-leverage logistics industries: excluding NAICS 492 drops significance below 5% ($n = 42$, $r = 0.3105$, $t_{\text{HC3}} = 1.727$, $p_{\text{HC3}} = 0.0918$), and excluding both NAICS 492 and NAICS 481 eliminates statistical significance ($n = 41$, $r = 0.2068$, $t_{\text{HC3}} = 1.091$, $p_{\text{HC3}} = 0.2818$). Moreover, regressing the ratio $\text{DART}/\text{TRC}$ on its denominator $\text{TRC}$ carries well-known shared-denominator coupling risks (Kronmal, 1993); causal severity modeling should therefore specify counts or direct DART and non-DART rates separately.

### 5.3 Scope, Timing, Institutional Heterogeneity, and Provenance Boundaries

1. **Jurisdictional Scope & Temporal Alignment (Appendix B, Table 6):** The District of Columbia is included in Tier 1 (`panel-bls-qcew-2019-2026`, $n = 51$) and Tier 3 (`oregon-dcbs-wc-rate-ranking-2024`, $n = 51$) but excluded from Tier 2 state statutory tables ($n = 50$). Cross-table reference windows are not contemporaneous: Oregon DCBS rates reflect January 1, 2024; SOII spans 2021–2025 national averages; and `state-settlement-2026` spans **8 distinct statutory effective calendars**, with **29 of 50 states** taking effect on or after July 1, 2026 (21 on July 1, 5 on October 1, plus July 15, September 1, and Q4 resets)—after the 2026 Q2 QCEW window. Cross-sectional joins across Tiers 1–3 should therefore be treated as institutional snapshots rather than synchronized causal panels.
2. **Within-Group Workers' Compensation Coverage Heterogeneity:** Even within the three broad actuarial governance groups, coverage mandates vary substantially in `state-wc-2026`: **Texas** and **South Dakota** permit private-sector employers to opt out of workers' compensation coverage (Texas requires coverage only on public contracts; South Dakota removes tort immunity for non-subscribers); **13 states** (AL, AR, FL, GA, MI, MO, MS, NC, NM, SC, TN, VA, WI) exempt non-construction firms below 3–5 employees (with Kansas applying a $20,000 payroll threshold and Wyoming limiting mandatory coverage to extra-hazardous trades); and roughly 18 NCCI and independent-bureau states operate competitive state insurance funds alongside private carriers.
3. **PPD Schedule Heterogeneity:** Statutory weekly PPD maximums cannot be interpreted in isolation from duration formulas—for instance, California pairs $290.00/wk PD ceilings with permanent life pensions for ratings ≥70%; Wisconsin pairs $454.00/wk with a 500-week arm schedule ($227,000.00); Pennsylvania pairs 410 arm weeks with full TTD-tier rates ($1,394.00/wk = $571,540.00); and Rhode Island's specific-loss compensation pays *in addition to* ongoing weekly indemnity.
4. **Oregon DCBS Constant-Mix Weighting & Washington Hourly Rating:** Oregon DCBS weights 50 classifications by Oregon's payroll distribution; states with disproportionate maritime, mining, or agricultural payrolls may face different aggregate effective costs. Washington L&I assesses premiums per worker-hour rather than per $100 payroll; Oregon DCBS converts Washington's hourly schedules into annualized payroll-equivalent index rates.
5. **Secondary Documentation URIs & Non-Advisory Scope:** Seven of the 11 core tables (`class-codes-2026`: 50; `state-wc-2026`: 50; `state-bonds-2026`: 150; `state-settlement-2026`: 50; `federal-and-intl-statutes-2026`: 14; `bls-saww-2026`: 50; `compliance-enforcement-2026`: 25; 389 cells total) include links to CompBond reference pages (`canonical_url`, `canonical_guide_url`, `contractor_url`, `auto_dealer_url`, `bonded_title_url`). These columns function strictly as secondary human-readable documentation URIs; authoritative `.gov`/`.gov.uk` URLs and legal citations constitute the primary provenance layer. In the 28 states coded `Trade / Local` under `contractor_scope`, cities and counties impose local license and permit bonds independent of state statutes. All datasets are distributed strictly for academic research and educational benchmarking—not legal, tax, or actuarial advice.

---

## 6. Reuse Potential and Multi-Language Reproduction Recipes

Release v2026.12.7 anchors a modular empirical research agenda spanning (1) **labor economics and statutory benefit measurement** (quantifying two-sided quarterly SAWW seasonality, cap-binding thresholds via CPS/ACS microdata linkage, and bureau cost–ceiling relationships), (2) **occupational safety and trade risk mapping** (analyzing national injury trends and bridging selected trades to commercial underwriting classes), (3) **law and economics of commercial surety regulation** (evaluating staggered state bond-increase reforms such as CA 2023 and WA 2024 alongside substitute financial-responsibility instruments and BLS QCEW/CBP contractor entry), and (4) **regulatory NLP / LegalTech ground-truth benchmarking**.

### 6.1 One-Command Zero-Dependency Verification and Replication

```bash
# 1. Verify all 22 SHA-256 cryptographic digests
shasum -a 256 -c CHECKSUMS.sha256

# 2. Run full JSON Schema, PK/FK, CIPSEA, RI/52-12, exact-cent & OSHA QA suite
python3 scripts/validate_datasets.py

# 3. Reproduce every statistic, robustness test, table, and vector figure (Python stdlib only)
python3 papers/paper1-data-descriptor/replicate_paper1.py

# 4. Optionally rebuild Tier 1 BLS QCEW & SOII datasets directly from live .gov APIs
node scripts/fetch_bls_qcew_panel.mjs
node scripts/fetch_bls_soii_rates.mjs
```

### 6.2 Python (`pandas`), R (`tidyverse`), and DuckDB SQL Quick-Start Recipes

**Python (`pandas`) — Atomic 1NF NAICS-to-Class-Code Join (Caution: filtering an inner join to `direct_trade_match` drops 25/43 = 58.1% of SOII leaf industries; use `how="left"` on the full bridge for economy-wide inference):**

```python
import pandas as pd

BASE = "https://raw.githubusercontent.com/compbond/compbond-open-data/v2026.12.7/data"
soii = pd.read_csv(f"{BASE}/bls-soii-injury-rates-2021-2025.csv", dtype={"naics_code": str})
bridge = pd.read_csv(f"{BASE}/naics-class-code-bridge-2026.csv", dtype={"naics_code": str, "class_code": str})
codes = pd.read_csv(f"{BASE}/class-codes-2026.csv", dtype={"code": str})

# Direct trade subset (18/43 leaf industries matched; see Table 6 for 58.1% attrition audit)
joined = (
    soii[(soii["year"] == 2025) & (soii["is_leaf_industry"])]
    .merge(bridge[bridge["mapping_basis"] == "direct_trade_match"], on="naics_code", how="inner")
    .merge(codes[["code", "short_title", "benchmark_mid_per_100"]], left_on="class_code", right_on="code")
)
```

**R (`tidyverse`) — Spendable vs. Gross Statutory Cap-to-SAWW Comparison:**

```r
library(readr); library(dplyr)
base <- "https://raw.githubusercontent.com/compbond/compbond-open-data/v2026.12.7/data"
settle <- read_csv(file.path(base, "state-settlement-2026.csv"), show_col_types = FALSE)
saww   <- read_csv(file.path(base, "bls-saww-2026.csv"), show_col_types = FALSE)

settle |>
  inner_join(saww, by = c("state_code", "state_fips")) |>
  group_by(wage_base_type) |>
  summarise(n = n(), mean_ratio = mean(ttd_cap_to_bls_saww_pct), med_ratio = median(ttd_cap_to_bls_saww_pct))
```

**DuckDB (Zero-Download SQL Across Hosted CSVs):**

```sql
SELECT w.bureau_type,
       COUNT(*) AS states,
       ROUND(AVG(w.oregon_dcbs_2024_index_usd), 2) AS mean_dcbs_usd,
       ROUND(AVG(b.ttd_cap_to_bls_saww_pct), 1)    AS mean_q2_cap_saww_pct
FROM read_csv_auto(
       'https://raw.githubusercontent.com/compbond/compbond-open-data/v2026.12.7/data/state-wc-2026.csv'
     ) AS w
JOIN read_csv_auto(
       'https://raw.githubusercontent.com/compbond/compbond-open-data/v2026.12.7/data/bls-saww-2026.csv'
     ) AS b
  USING (state_fips)
GROUP BY w.bureau_type
ORDER BY mean_dcbs_usd DESC;
```

---

## Appendix A. Four-Benchmark SAWW Denominator Sensitivity

Table 5 quantifies the two-sided quarterly seasonality documented in Section 4.2 by evaluating identical 2026 exact-cent statutory TTD maximums (`state-settlement-2026`) against four BLS QCEW wage denominators from `panel-bls-qcew-2019-2026`: (1) `2026 Q1` (bonus-inflated), (2) `2025 Annual` (latest full-year average), (3) `2026 Q2` (snapshot stored in `bls-saww-2026`), and (4) `Trend-Annualized 2026` ($\text{SAWW}_{2025,\text{Annual}} \times [1 + g_{2026\,\text{Q2 YoY}}]$). Notably, Connecticut (104.8% vs. 96.9%) and Massachusetts (106.0% vs. 99.3%)—alongside MD, MO, UT, and WY—shift across the 1972 National Commission R3.8 100% threshold solely because of Q2 seasonal under-measurement.

| Jurisdiction / Summary | 2026 Q1 (%) | 2025 Annual (%) | 2026 Q2 (%) | Trend-Ann. 2026 (%) | Q2 − Ann. 26 (pp) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Iowa (IA · 200% statutory target) | 186.7% | 199.1% | 201.4% | 190.5% | +10.88 |
| Connecticut (CT · crosses R3.8) | 85.4% | 101.5% | 104.8% | 96.9% | +7.85 |
| Illinois (IL · bonus-intensive) | 118.2% | 132.9% | 135.7% | 128.1% | +7.69 |
| New Hampshire (NH · 150% cap) | 140.0% | 149.3% | 149.0% | 142.0% | +6.96 |
| Rhode Island (RI · 62% gross) | 113.8% | 123.6% | 123.5% | 116.8% | +6.69 |
| Massachusetts (MA · crosses R3.8) | 91.3% | 104.3% | 106.0% | 99.3% | +6.67 |
| New York (NY · +22.84% Q1 spike) | 54.3% | 66.7% | 69.9% | 63.3% | +6.62 |
| Georgia (GA · lowest statutory cap) | 52.0% | 57.0% | 57.4% | 54.7% | +2.65 |
| **All 50 U.S. States (Median)** | **91.8%** | **97.9%** | **98.2%** | **95.0%** | **+4.08 (49/50 > 0)** |
| **States ≥ 100% SAWW (1972 R3.8)** | **14 / 50** | **20 / 50** | **21 / 50** | **15 / 50** | **+6 states** |

*Table 5. Sensitivity of 2026 statutory TTD cap-to-SAWW ratios and 1972 National Commission R3.8 compliance counts across four BLS QCEW denominators (`replicate_paper1.py`).*

---

## Appendix B. Cross-Table Temporal Alignment, Jurisdictional Scope, and Bridge Attrition

Table 6 summarizes the exact reference windows, unit scopes, missingness/attrition rates, and econometric usage boundaries across the 8 primary state- and industry-level analytical tables (complete 11-table inventory in Table 1) to prevent silent misalignment during multi-table merges.

| Core Table | Reference Window | Scope / Units | Missingness & Attrition | Recommended Analytical Use |
| :--- | :--- | :--- | :--- | :--- |
| `panel-bls-qcew-2019-2026` | 2019–2025 Ann., 2026 Q1–Q2 | 51 jur. (incl. DC) × 9 periods | 0% All-Ind.; 40/459 CIPSEA nulls in NAICS 23 (size-selected) | Annual/4-qtr rolling SAWW; balanced 2019–24 construction panel |
| `bls-saww-2026` | 2026 Q2 SAWW vs. 2026 caps | 50 states (excl. DC) | 0 nulls; Q2 overstates 49/50 vs. Ann26 (+4.08 pp med) | Timely snapshot; benchmark against annual SAWW in policy models |
| `state-settlement-2026` | 8 effective periods (29 ≥Jul 1, 2026) | 50 states (excl. DC) | 0 cap nulls; 4 monthly `52/12`; 5 spendable vs. 45 gross | Statutory cap-binding rules; link to CPS/ACS for effective adequacy |
| `state-wc-2026` | Active 2026 statutes + Jan 2024 DCBS | 50 states (excl. DC) | TX/SD optional; 13 states 3–5 worker threshold | Governance & coverage controls; use Tier 3 DCBS (not Tier 4 prior) |
| `state-bonds-2026` | Active 2026 statutory bounds | 50 states (excl. DC) | DE 6% pct (`null` USD); 7 municipal `null` URLs; 30 notary | Descriptive surety floors; control for CGL, recovery funds & vintage |
| `oregon-dcbs-wc-rate-ranking-2024` | Effective Jan 1, 2024 (Report 440-2083) | 51 jur. (incl. DC) | 0 nulls; constant 50-class Oregon payroll mix | Primary Tier 3 dependent/control variable for interstate WC pricing |
| `bls-soii-injury-rates-2021-2025` | 2021–2025 annual national rates | 46 NAICS (43 leaf, 3 parent) | 1/230 RSE null (238320, 2022 DAFW); national only | Filter `is_leaf_industry = true`; industry-level injury dynamics |
| `naics-class-code-bridge-2026` | 2026 editorial crosswalk (1NF) | 46 pairs (32 NAICS, 31 codes) | 13/43 (30.2%) unmapped leaf; 58.1% drop on `direct_trade_match` | Left-join for trade mapping; never infer economy-wide totals on inner join |

*Table 6. Cross-table temporal alignment, jurisdictional scope, missingness/attrition profile, and recommended econometric usage boundaries across the 8 primary state/industry analytical tables (full 11-table inventory in Table 1).*

---

## Declarations

**Data Availability & Dual Licensing:** All 11 core datasets (22 CSV/JSON files), Draft 2020-12 JSON Schemas, Frictionless `datapackage.json`, SHA-256 checksums, public BLS API collectors, extended Kaggle verticals, and Paper 1 replication code are permanently archived at Zenodo (Concept DOI: [https://doi.org/10.5281/zenodo.24745495](https://doi.org/10.5281/zenodo.24745495); prior release v2026.12.6 DOI: [https://doi.org/10.5281/zenodo.24890049](https://doi.org/10.5281/zenodo.24890049)) and mirrored at [https://github.com/compbond/compbond-open-data](https://github.com/compbond/compbond-open-data). Underlying U.S. federal statistics (17 U.S.C. § 105), enacted state and federal statutes (*Georgia v. Public.Resource.Org, Inc.*, 590 U.S. 255 [2020]), and official Oregon agency reports remain in the public domain; CompBond's original relational compilation, schemas, derived indicators, documentation, figures, and Tier 4 tables are licensed under CC BY 4.0, while all software collectors, validators, and replication scripts are licensed under the MIT License.

**Funding:** This research received no external grant funding or commercial insurance industry sponsorship.

**Competing Interests:** The author is the founder of Prepflora Ltd (UK Company No. 17274007), which operates the public statutory reference portal CompBond (`compbond.com`). All Tier 1–3 datasets analyzed in this paper are derived exclusively from public U.S. federal/state statutory sources, BLS open APIs, and official state agency reports, and are released openly via Zenodo with full SHA-256 verification and zero proprietary carrier or copyrighted NCCI manual data.

**Ethics Statement:** All records consist exclusively of aggregated public government statistics and publicly enacted statutes; no human-subjects or personally identifiable data were collected.

---

## References

Boden, L. I., & Ozonoff, A. (2008). Capture–recapture estimates of nonfatal workplace injuries and illnesses. *Annals of Epidemiology*, *18*(6), 500–506. https://doi.org/10.1016/j.annepidem.2007.11.003

Bronchetti, E. T., & McInerney, M. P. (2012). Revisiting incentive effects in workers' compensation: Do higher benefits really induce more claims? *ILR Review*, *65*(2), 286–315. https://doi.org/10.1177/001979391206500205

Codd, E. F. (1970). A relational model of data for large shared data banks. *Communications of the ACM*, *13*(6), 377–387. https://doi.org/10.1145/362384.362685

Gebru, T., Morgenstern, J., Vecchione, B., Vaughan, J. W., Wallach, H., Daumé, H., III, & Crawford, K. (2021). Datasheets for datasets. *Communications of the ACM*, *64*(12), 86–92. https://doi.org/10.1145/3458723

Gruber, J., & Krueger, A. B. (1991). The incidence of mandated employer-provided insurance: Lessons from workers' compensation insurance. In D. R. Bradford (Ed.), *Tax policy and the economy* (Vol. 5, pp. 111–144). MIT Press. (Earlier version issued as NBER Working Paper No. 3557, https://doi.org/10.3386/w3557)

Guo, X., & Burton, J. F., Jr. (2010). Workers' compensation: Recent developments in moral hazard and benefit payments. *ILR Review*, *63*(2), 340–355. https://doi.org/10.1177/001979391006300209

Kleiner, M. M. (2000). Occupational licensing. *Journal of Economic Perspectives*, *14*(4), 189–202. https://doi.org/10.1257/jep.14.4.189

Kronmal, R. A. (1993). Spurious correlation and the fallacy of the ratio standard revisited. *Journal of the Royal Statistical Society: Series A (Statistics in Society)*, *156*(3), 379–392. https://doi.org/10.2307/2983064

Krueger, A. B. (1990). Incentive effects of workers' compensation insurance. *Journal of Public Economics*, *41*(1), 73–99. https://doi.org/10.1016/0047-2727(92)90057-M

MacKinnon, J. G., & White, H. (1985). Some heteroskedasticity-consistent covariance matrix estimators with improved finite sample properties. *Journal of Econometrics*, *29*(3), 305–325. https://doi.org/10.1016/0304-4076(85)90158-7

Meyer, B. D., Viscusi, W. K., & Durbin, D. L. (1995). Workers' compensation and injury duration: Evidence from a natural experiment. *American Economic Review*, *85*(3), 322–340. https://www.jstor.org/stable/2118172

Murphy, G. T., & Welch, T. Q. (2026). *Workers' compensation: Benefits, coverage, and costs (2023 data)*. National Academy of Social Insurance. https://www.nasi.org/

National Commission on State Workmen's Compensation Laws. (1972). *The report of the National Commission on State Workmen's Compensation Laws*. U.S. Government Printing Office.

Open Knowledge Foundation. (2024). *Frictionless Data Package Specification (Version 2)*. https://datapackage.org/

Oregon Department of Consumer and Business Services. (2024). *2024 Oregon workers' compensation premium rate ranking summary (Report 440-2083)*. State of Oregon. https://www.oregon.gov/DCBS/DCBSPubs/reports/general/prem-rpt/24-2083.pdf

Ruser, J. W. (2008). Examining evidence on whether BLS undercounts workplace injuries and illnesses. *Monthly Labor Review*, *131*(8), 20–32. https://www.bls.gov/opub/mlr/2008/08/art2full.pdf

Shavell, S. (1986). The judgment proof problem. *International Review of Law and Economics*, *6*(1), 45–58. https://doi.org/10.1016/0144-8188(86)90038-4

U.S. Bureau of Labor Statistics. (2026a). *Quarterly Census of Employment and Wages (QCEW) open data CSV API (2019–2026 Q2)*. U.S. Department of Labor. https://data.bls.gov/cew/data/api/

U.S. Bureau of Labor Statistics. (2026b). *Survey of Occupational Injuries and Illnesses (SOII) public data API v1 (2021–2025)*. U.S. Department of Labor. https://www.bls.gov/iif/

Wickham, H. (2014). Tidy data. *Journal of Statistical Software*, *59*(10), 1–23. https://doi.org/10.18637/jss.v059.i10

Wilkinson, M. D., Dumontier, M., Aalbersberg, I. J., Appleton, G., Axton, M., Baak, A., Blomberg, N., Boiten, J.-W., da Silva Santos, L. B., Bourne, P. E., Bouwman, J., Brookes, A. J., Clark, T., Crosas, M., Dillo, I., Dumon, O., Edmunds, S., Evelo, C. T., Finkers, R., ... Mons, B. (2016). The FAIR guiding principles for scientific data management and stewardship. *Scientific Data*, *3*(1), Article 160018. https://doi.org/10.1038/sdata.2016.18

Yang, S., & CompBond Research Desk. (2026). *CompBond 2026 US workers' compensation, surety bond, longitudinal BLS & Oregon DCBS open datasets* (Version 2026.12.7) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.24745495
