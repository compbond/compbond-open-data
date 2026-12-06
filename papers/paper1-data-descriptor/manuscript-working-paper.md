# A Harmonized Relational Cross-State Dataset of U.S. Workers' Compensation Statutory Schedules, Commercial Surety Mandates, BLS QCEW Wages, and OSHA Injury Incidence (2019–2026)

**Author:** Shuo Yang (ORCID: [0009-0006-5709-4716](https://orcid.org/0009-0006-5709-4716))  
**Affiliation:** Independent Researcher & Managing Editor, CompBond Research Desk, Prepflora Ltd (UK Company No. 17274007), London, United Kingdom  
**Correspondence:** research@compbond.com  
**Date:** December 6, 2026  
**Permanent Dataset Archive (Zenodo):** Concept DOI [10.5281/zenodo.24745495](https://doi.org/10.5281/zenodo.24745495) (Release v2026.12.7; prior v2026.12.6 Version DOI [10.5281/zenodo.24890049](https://doi.org/10.5281/zenodo.24890049))  
**Source & Replication Repository:** [https://github.com/compbond/compbond-open-data](https://github.com/compbond/compbond-open-data) (Dual License: CC BY 4.0 Data / MIT Code)

---

## Abstract

Cross-state empirical research on United States workers' compensation, occupational injury dynamics, and commercial surety regulation is systematically hindered by extreme institutional fragmentation. Statutory disability ceilings, permanent partial disability schedules, employer coverage thresholds, and commercial bonding obligations are dispersed across 50 state legislatures, the District of Columbia, three distinct workers' compensation actuarial governance structures (35 NCCI states, 11 independent rating bureaus, and 4 monopolistic state funds), and more than 150 state contractor boards, departments of motor vehicles, and municipal registries. This working paper introduces and validates **CompBond Open Data v2026.12.7** (Frictionless Data Package v2; CompBond Schema 2.3.0), an open, FAIR-compliant, harmonized relational corpus comprising **11 core CSV/JSON tables (1,075 observations, 239 typed fields, 9 declared foreign keys, and 22 SHA-256 verified files)** accompanied by two extended analytical verticals (a 791×91 workplace safety panel and a 168×106 commercial surety regulatory panel). To eliminate epistemic ambiguity between official government outputs and exploratory market benchmarks, every table and analytic variable is formally stratified under a **four-tier epistemic taxonomy**: **Tier 1** federal Bureau of Labor Statistics (BLS) QCEW longitudinal wage and construction-payroll panels (51 jurisdictions × 9 periods, 2019–2026 Q2) and unified 46-NAICS SOII injury panels (2021–2025), independently reproducible via zero-API-key Node.js collectors; **Tier 2** primary statutory codifications incorporating exact-cent weekly TTD/PPD ceilings, exact rational 52/12 monthly-to-weekly normalizations, 5 spendable after-tax versus 45 gross wage-base indicators (reflecting Rhode Island's January 1, 2022 repeal of spendable wages under R.I. Gen. Laws § 28-33-17), fixed versus percentage commercial surety flags, nullable municipal board pointers, and separated ISO 3166-1 / nullable ISO 3166-2 compliance codes; **Tier 3** verbatim digitization of Oregon DCBS Report 440-2083 CY 2024 constant-mix premium rate rankings (51 jurisdictions); and **Tier 4** non-copyright public class-code benchmark intervals plus an atomic First Normal Form (1NF) 46-pair NAICS-to-class-code crosswalk bridge. Complete audit diagnostics document exact-cent statutory dispersion (3.71× across states), 2026 Q2 bonus-free benefit adequacy (98.2% median; 125.6% spendable vs. 97.7% gross, Mann–Whitney exact permutation $p = 0.0947$, non-significant at 5%), first-quarter QCEW bonus distortion (+6.23% median vs. 2025; +6.26% vs. 2026 Q2; +22.84% in New York), explicit `null` encoding across all 40 BLS CIPSEA privacy-suppressed construction cells and 1 SOII RSE-suppressed cell, robust 43-leaf SOII secular safety declines ($\hat{\beta} = -0.1826$ TRC/yr, $p = 1.68\times 10^{-4}$; leverage-sensitive 2025 frequency–severity $r = 0.3976, p_{\text{HC3}} = 0.0061$), and cross-sector surety bond asymmetry (87.8% of fixed-USD states mandate higher dealer than contractor bonds, median ratio 2.50×, confirmed in the 12-state statewide-mandatory subsample). All tables, statistical tests, and vector figures reproduce end-to-end via a zero-dependency Python 3 script (`replicate_paper1.py`).

**Keywords:** workers' compensation; commercial surety bonds; FAIR open data; BLS QCEW; BLS SOII; Oregon DCBS; benefit adequacy; CIPSEA disclosure suppression; state regulatory panels  
**JEL Classification:** C81, G22, J28, J31, K23, L51

---

## 1. Introduction and Motivation

Empirical inquiry into United States workplace risk regulation sits at the intersection of labor economics, social insurance, actuarial science, occupational epidemiology, and administrative law. Unlike centrally administered national systems such as Social Security Disability Insurance (SSDI) or the United Kingdom's Employers' Liability (Compulsory Insurance) Act 1969, American workers' compensation and commercial surety bonding operate as highly fragmented subnational regimes. Every U.S. state enacts its own statutory wage-replacement formulas, weekly benefit ceilings, waiting periods, scheduled extremity duration tables, medical impairment guidelines, and coverage exemptions. These statutory differences are overlaid onto three structurally distinct actuarial governance architectures: **35 states** administered under National Council on Compensation Insurance (NCCI) advisory frameworks, **11 states** governed by autonomous independent rating bureaus (CA, DE, IN, MA, MI, MN, NC, NJ, NY, PA, WI), and **4 monopolistic state funds** (ND, OH, WA, WY) where private workers' compensation underwriting is prohibited by statute. Commercial surety bond mandates—protecting consumers, subcontractors, and state treasuries across construction contracting, motor-vehicle retailing, Department of Motor Vehicles (DMV) bonded titling, and notary commissioning—exhibit even deeper administrative dispersion across more than 150 state licensing commissions, revenue agencies, and local municipal authorities.

Over four decades, foundational scholarship has established the economic importance of these interstate institutional differences. Seminal econometric studies demonstrated how statutory benefit generosity alters claim incidence, injury duration, and employer wage pass-through (Krueger, 1990; Gruber & Krueger, 1991), while subsequent work examined benefit adequacy, moral hazard, and interactions with federal disability programs (Guo & Burton, 2010; Bronchetti & McInerney, 2012). In parallel, occupational safety researchers investigated secular injury declines alongside systematic underreporting and survey-scope limitations in the Bureau of Labor Statistics Survey of Occupational Injuries and Illnesses (Boden & Ozonoff, 2008; Ruser, 2008). Yet despite the richness of this theoretical literature, contemporary cross-state empirical work remains bottlenecked by five recurring data-engineering obstacles:

1. **Non-Machine-Readable Statutory Bulletins:** State workers' compensation agencies publish annual and mid-year maximum Temporary Total Disability (TTD) and Permanent Partial Disability (PPD) rate resets inside heterogeneous PDF circulars and HTML tables. Four jurisdictions codify monthly rather than weekly statutory caps, five currently compute weekly indemnity from after-tax spendable earnings rather than gross Average Weekly Wage (AWW), and nearly half publish fractional-cent ceilings that generate substantial dollar errors when naively rounded to integers prior to multiplying by scheduled extremity weeks.
2. **Unflagged Privacy Suppressions in Federal Wage Downloads:** Raw CSV downloads from the U.S. Bureau of Labor Statistics Quarterly Census of Employment and Wages (QCEW) encode complementary disclosure suppressions under the Confidential Information Protection and Statistical Efficiency Act (CIPSEA, `disclosure_code = "N"`) as literal numeric zeros (`0`). Ingesting raw BLS construction-sector files without inspecting `disclosure_code` silently treats suppressed states as having zero construction wages and zero construction employment, severely biasing interstate payroll-share regressions.
3. **First-Quarter Bonus Seasonality Distortion:** Because executive bonuses, profit-sharing payouts, and equity vestings concentrate heavily in the first calendar quarter, calculating workers' compensation benefit adequacy ratios ($\text{TTD Cap} \div \text{SAWW}$) against first-quarter QCEW snapshots artificially depresses apparent statutory adequacy by 8.5 to 16.1 percentage points relative to full-year 2025 averages and by 10.2 to 19.4 percentage points relative to bonus-free second-quarter benchmarks across major finance- and headquarters-intensive states (CT, IL, MA, NY, and NJ).
4. **Absence of Open NAICS-to-Class-Code Crosswalks:** Federal occupational injury statistics (BLS SOII) are indexed by North American Industry Classification System (NAICS) codes, whereas commercial workers' compensation underwriting and loss-cost manuals use 4-digit governing class codes. Because proprietary manuals published by NCCI Holdings, Inc. are strictly copyrighted, researchers lack a transparent, non-copyright, normalized crosswalk table connecting public federal injury panels to commercial trade risk tiers.
5. **Empirical Neglect of Commercial Surety Regulation:** While aggregate annual summaries such as National Academy of Social Insurance reports (Murphy & Welch, 2026) and the biennial Oregon Workers' Compensation Premium Rate Ranking (Oregon Department of Consumer and Business Services, 2024) track workers' compensation macro trends, no harmonized, machine-readable 50-state relational dataset integrates commercial contractor license bonds, auto dealer bonds, DMV bonded-title statutes, notary bond mandates, and federal surety enforcement clocks (ERISA Section 412, FMCSA BMC-84, CBP continuous customs bonds, and SBA performance guarantees) alongside workers' compensation and labor-market exposure panels.

**CompBond Open Data v2026.12.7** (Yang & CompBond Research Desk, 2026) addresses all five barriers within a single, open, FAIR-compliant (Wilkinson et al., 2016) relational corpus archived permanently on Zenodo (Concept DOI: `10.5281/zenodo.24745495`; prior release v2026.12.6 Version DOI: `10.5281/zenodo.24890049`) under a dual license (CC BY 4.0 for data compilation and documentation, acknowledging underlying public-domain U.S. government works; MIT License for code and collectors). Grounded in classical relational database normalization (Codd, 1970), tidy tabular conventions (Wickham, 2014), Frictionless Data Package Version 2 specifications (Open Knowledge Foundation, 2024), and structured datasheet documentation (Gebru et al., 2021), this release serves as a unified methodological anchor for downstream empirical studies on workers' compensation adequacy, occupational safety dynamics, and commercial surety regulatory asymmetry.

---

## 2. Four-Tier Epistemic Provenance Architecture and Compilation Protocol

Multi-source socio-legal datasets frequently fail peer review when objective government statistics, primary statutory texts, agency benchmark reports, and author-constructed heuristic indicators are blended together without epistemic boundaries. Release v2026.12.7 resolves this structural risk by partitioning all 11 core tables and analytic fields across a strict **four-tier epistemic taxonomy** (Figure 1). Downstream econometricians can filter strictly to Tiers 1–3 for pure government and statutory causal designs while utilizing Tier 4 tables transparently for exploratory benchmarking and occupational crosswalks.

![Figure 1. Four-Tier Epistemic Taxonomy and Harmonized Relational Schema of CompBond Open Data v2026.12.7.](figures/fig1_relational_er_epistemic_architecture.png)

### 2.1 Tier 1: Official Federal Statistical APIs (100% Public-API Reproducible)

All Tier 1 observations are fetched directly from official U.S. Department of Labor servers using two standalone, zero-API-key Node.js 18+ collectors distributed inside `scripts/`:

- **BLS QCEW Longitudinal Panel and Bonus-Free SAWW Snapshot (`scripts/fetch_bls_qcew_panel.mjs`):** Queries the official BLS QCEW Open Data CSV API (https://data.bls.gov/cew/data/api/; U.S. Bureau of Labor Statistics, 2026a) across all 50 states plus the District of Columbia (51 jurisdictions) over nine periods: seven annual averages (2019 through 2025, `period_type = "annual"`) and two 2026 quarterly releases (2026 Q1 Rev. 1 and bonus-free 2026 Q2, `period_type = "quarterly"`). Two sector slices are extracted per jurisdiction-period: All-Industry Total Covered (`own_code = 0`, `industry_code = 10`, `agglvl_code = 50`, `size_code = 0`) and Private Construction (`own_code = 5`, `industry_code = 23`, `agglvl_code = 54`, `size_code = 0`). The script deterministically sorts rows by (`state_fips`, `year`, `period_label`), inspects `disclosure_code === "N"` to prevent zero corruption, writes `panel-bls-qcew-2019-2026.{csv,json}` (459 rows, 25 columns), and joins the bonus-free 2026 Q2 Statewide Average Weekly Wage (SAWW) against exact-cent statutory TTD caps from `state-settlement-2026.json` to emit `bls-saww-2026.{csv,json}` (50 rows, 19 columns, uniform `schema_version = "2.3.0"`).
- **Unified 46-NAICS BLS SOII Injury Incidence Panel (`scripts/fetch_bls_soii_rates.mjs`):** Queries the official BLS SOII Public Data API v1 (https://api.bls.gov/publicAPI/v1/timeseries/data/; U.S. Bureau of Labor Statistics, 2026b) for 2021–2025 national private-industry (`area_code = 100`) annual incidence rates per 100 full-time equivalent (FTE) workers (`data_type = 3`) across three severity tiers: Total Recordable Cases (TRC, `case_type = 1`, series suffix `31100`), Days Away, Restricted, or Transferred (DART, `case_type = 2`, suffix `32100`), and Days Away from Work (DAFW, `case_type = 3`, suffix `33100`). To eliminate earlier scope divergence between core and vertical distributions, all **46 NAICS industries × 5 years = 230 rows** are unified directly inside `bls-soii-injury-rates-2021-2025.{csv,json}`, preserving verbatim BLS series IDs, uniform 1-decimal CSV formatting, and an explicit `is_leaf_industry` boolean separating **43 mutually exclusive leaf industries** from **3 nested parent aggregates** (000000 All Private Industry, 238 Specialty Trade Contractors, and 2381 Foundation, Structure, and Building Exterior Contractors).

### 2.2 Tier 2: Primary Statutory and Regulatory Codifications

Tier 2 tables—`state-settlement-2026` (50 rows), `state-bonds-2026` (50 rows), `federal-and-intl-statutes-2026` (14 rows), `compliance-enforcement-2026` (25 rows), and the institutional governance and statute fields of `state-wc-2026` (50 rows)—codify active 2026 primary legal texts on a semi-annual verification cycle aligned with dominant January 1, July 1, and October 1 statutory reset dates, supplemented by an automated daily `.gov` endpoint freshness sentinel. Five technical standardization rules enforce cross-jurisdiction precision:

1. **Exact-Cent Cap Storage and Exact 52/12 Monthly Normalization:** `state-settlement-2026` stores both whole-dollar display figures (`max_weekly_ttd_usd`, `max_weekly_ppd_usd`) and exact statutory cents (`max_weekly_ttd_exact_usd`, `max_weekly_ppd_exact_usd`). Four states codify statutory disability maximums on a monthly basis (`is_monthly_converted = true`): **Arizona** (A.R.S. § 23-1041(E), $4,087.33/mo → $943.23/wk), **Nevada** (NRS 616C.475, $5,691.79/mo → $1,313.49/wk), **Washington** (RCW 51.32.060, $9,981.00/mo → $2,303.31/wk), and **Wyoming** (Wyo. Stat. § 27-14-403, $5,620.33/mo → $1,297.00/wk; PPD two-thirds = $864.67/wk). All four are converted strictly via exact rational division by 52/12 weeks per month (`ROUND_HALF_UP` to the nearest cent, eliminating 1-cent truncation drift from 4.3333 approximations):
   $$\text{Exact Weekly Equivalent (USD)} = \operatorname{round}_2\!\left(\frac{\text{Monthly Statutory Maximum}}{52 / 12}\right)$$
   To eliminate rounding drift across all 21 states with fractional-cent PPD caps and 23 states with fractional-cent TTD caps, derived extremity ceilings (`arm_scheduled_max_usd`, `leg_scheduled_max_usd`, `hand_scheduled_max_usd`) are computed strictly as $\operatorname{round}_2(\text{Scheduled Weeks} \times \text{Exact Weekly PPD})$. For example, New York's 312-week arm schedule evaluates cleanly to $399,828.00 (312 × $1,281.50) rather than $399,984 (a $156.00 integer-rounding error). Likewise, `bls-saww-2026.statutory_max_ttd_usd` matches `max_weekly_ttd_exact_usd` to the cent across all 50 states.
2. **Spendable (After-Tax) vs. Gross Wage-Base Classification:** Every state row in `state-settlement-2026` codes `wage_base_type`, distinguishing the **5 active spendable after-tax states** (AK 80%, CT 75%, IA 80%, ME 80%, MI 80%, which apply official tax-exemption schedules to net spendable earnings) from the **45 gross-AWW states** (typically 66.67% of gross wages, with statutory exceptions at 60% in MA, NH, and WA base single rate; 62% in RI, which repealed its legacy 75% spendable base for new injuries effective January 1, 2022 under R.I. Gen. Laws § 28-33-17; 67% in ID; and 70% in NJ, OK, and TX).
3. **Surety Numeric Bounds, Percentage Flag, and Municipal Nullability:** `state-bonds-2026` parses statutory contractor and dealer limits into audited numeric bounds (`min <= baseline <= max`) alongside explicit structural flags. Forty-nine states enforce fixed-USD contractor baselines (`is_percentage_based_bond = false`, including North Carolina reconciled at $175,000 within $175,000–$1,000,000), while **Delaware** enforces a 6% contract-value nonresident contractor tax bond (30 Del. C. § 2502(b), `is_percentage_based_bond = true`, all three USD bound columns strictly `null`). Across the **7 purely municipal-regulated states** lacking any statewide contractor board portal (CO, IN, KY, MO, NY, OH, WY), `contractor_board_url` is strictly `null` rather than substituting an individual city website. Mandatory notary surety bonds apply in **30 of 50 states** (`notary_bond_required = true`, median $10,000, maximum $50,000 in Alabama; strictly `null` whenever `false`).
4. **Federal and International Statutory Coverage:** `federal-and-intl-statutes-2026` (14 rows) documents federal bonding and compliance thresholds updated through July 21, 2026 (91 FR 45661 FMCSA BMC-84 broker financial security rule, 49 CFR § 387.307; ERISA Section 412, 29 U.S.C. § 1112 & 29 CFR § 2520.104-46; SBA 13 CFR Part 115; Federal Miller Act 40 U.S.C. §§ 3131–3134; U.S. CBP 19 CFR Part 113; IRS 26 U.S.C. § 104(a)(1); CMS WCMSA) alongside two UK Employers' Liability comparator rows (Employers' Liability [Compulsory Insurance] Act 1969 and SI 1998/2573 Reg. 9 sole-director 50% exemption).
5. **Strict ISO 3166-1 / Nullable ISO 3166-2 Separation:** `compliance-enforcement-2026` (25 rows, including the UK HSE £2,500/day uninsured Employers' Liability fine and HMRC 12% standard Insurance Premium Tax comparator under Finance Act 1994 in `uk-hse-elci-2500-daily-fine`) stores country identifiers strictly in `iso_3166_1` (US or GB) and restricts `iso_3166_2` strictly to U.S. state rules (US-XX, $n = 13$), coding all 12 federal and UK-wide rules as `null` to prevent invalid country-in-subdivision overloading.

### 2.3 Tier 3: Verbatim Official Agency Benchmark Digitization

`oregon-dcbs-wc-rate-ranking-2024` (51 rows, 16 columns) transcribes verbatim Table 1 (pp. 11–12) of the biennial *2024 Oregon Workers' Compensation Premium Rate Ranking Summary* (Report 440-2083; Oregon Department of Consumer and Business Services, 2024). By applying a constant 50-classification Oregon payroll mix across all 50 states and the District of Columbia, Oregon DCBS isolates interstate insurance pricing differentials from cross-state industrial composition, spanning **$0.50 per $100 payroll** in North Dakota (Rank #51, 45% of median) to **$2.52** in Hawaii (Rank #1, 231% of median), with a 51-jurisdiction study median of **$1.09** (NJ #2 $2.16, NY #3 $1.98, CA #4 $1.86, DC #43 $0.73; 50-state median excluding DC is $1.10, exact $1.095). These pure-government index rates are joined 1:1 into `state-wc-2026` for zero-friction cross-table joins.

### 2.4 Tier 4: Heuristic Public Benchmarks and Atomic 1NF Bridge

`class-codes-2026` (50 core underwriting codes, 17 columns; median midpoint $5.13 per $100 payroll [exact $5.125], mean $5.81, range $0.22 for 8803 CPA & Accounting to $22.15 for 5551 Roofing) and `state-wc-2026.rate_multiplier` represent broad, publicly observable benchmark intervals compiled exclusively from public State Department of Insurance filings, independent rating bureaus, and state fund rate tables. **CompBond does not scrape, reproduce, or distribute copyrighted NCCI Holdings, Inc. manuals or proprietary subscriber loss-cost tables.** To support lossless relational joins between BLS SOII injury rates and underwriting risk classes without repeating delimited lists, `naics-class-code-bridge-2026` decomposes **46 validated atomic (`naics_code`, `class_code`) pairs** linking **32 NAICS industries** to **31 core class codes** (22 `direct_trade_match` and 24 `sector_alignment`).

---

## 3. Relational Schema, Extended Verticals, and Verification Suite

All 11 core tables are delivered as byte-synchronized UTF-8 CSV and JSON pairs (22 data files, 1,075 total rows, 239 total typed fields), accompanied by 11 strict Draft 2020-12 JSON Schemas (`additionalProperties: false`, uniform `schema_version = "2.3.0"`), a Frictionless Data Package Version 2 manifest (`datapackage.json`; Open Knowledge Foundation, 2024), and a SHA-256 cryptographic digest file (`CHECKSUMS.sha256`). Every state-level table harmonizes on zero-padded 2-digit U.S. Census FIPS codes (`state_fips`), 2-letter postal abbreviations (`state_code`), ISO 3166-2 codes (`iso_3166_2`), and U.S. Census Regions and Divisions for immediate linkage to Census County Business Patterns (CBP), American Community Survey (ACS), NAIC Statutory Filings, and FRED series. Table 1 presents the complete core relational inventory.

| Table Name | Epistemic Tier | Rows | Cols | Primary Key | FKs | Primary Provenance & Scope |
| :--- | :--- | ---: | ---: | :--- | ---: | :--- |
| `panel-bls-qcew-2019-2026` | Tier 1 | 459 | 25 | `state_code`, `period_label` | 1 | BLS QCEW API (51 jur. × 9 periods; 40 CIPSEA nulls) |
| `bls-saww-2026` | Tier 1 | 50 | 19 | `state_code` | 2 | BLS QCEW 2026 Q2 bonus-free SAWW & exact-cent adequacy |
| `bls-soii-injury-rates-2021-2025` | Tier 1 | 230 | 17 | `naics_code`, `year` | 0 | BLS SOII API v1 (46 NAICS × 5 yrs; 43 leaf, 1 RSE null) |
| `state-settlement-2026` | Tier 2 | 50 | 37 | `state_code` | 2 | Active 2026 exact 52/12 TTD/PPD, 5 spendable/45 gross |
| `state-bonds-2026` | Tier 2 | 50 | 37 | `state_code` | 2 | Contractor, dealer, bonded title & notary statutory limits |
| `federal-and-intl-statutes-2026` | Tier 2 | 14 | 15 | `statute_id` | 0 | U.S. federal (91 FR 45661) & UK statutory programs |
| `compliance-enforcement-2026` | Tier 2 | 25 | 19 | `rule_id` | 0 | Statutory clocks & fines (`iso_3166_1` + nullable `iso_3166_2`) |
| `state-wc-2026` | Mixed T2/3/4 | 50 | 28 | `state_code` | 1 | Hub table: bureaus (T2), Oregon DCBS (T3), multiplier (T4) |
| `oregon-dcbs-wc-rate-ranking-2024` | Tier 3 | 51 | 16 | `state_code` | 0 | Verbatim Oregon DCBS Report 440-2083 (51 jurisdictions) |
| `class-codes-2026` | Tier 4 | 50 | 17 | `code` | 0 | Public class-code benchmark rate intervals (non-NCCI) |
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

In addition to the 11 core tables, the `kaggle-verticals/` directory packages two domain-specialized derivative verticals compiled deterministically from the same audited v2026.12.7 foundation for community econometrics and Kaggle reproducibility:

- **Extended Vertical #2 (`us-workplace-safety-wages-osha-panel/`, 791 rows across 4 tables, 91 documented columns):** Pairs the 459-row BLS QCEW longitudinal panel (459×25), the 230-row 46-NAICS BLS SOII panel (230×20), the 51-row Oregon DCBS ranking (51×16), and a 51-row pre-joined wage-inflation and statutory-adequacy cross-section (51×30), bundled with an executable 4-plate CAVS 2.0 econometric notebook.
- **Extended Vertical #3 (`us-commercial-surety-bond-dmv-rules-2026/`, 168 rows across 4 tables, 106 documented columns):** Expands Tier 2 commercial surety statutes into dedicated 50-state contractor license bond (`state-contractor-license-bonds-2026.csv`, 50×31), motor-vehicle dealer bond (`state-auto-dealer-bonds-dmv-2026.csv`, 50×28), DMV bonded-title rule (`state-dmv-bonded-title-rules-2026.csv`, 50×27), and 18-program federal commercial surety (`federal-commercial-surety-statutes-2026.csv`, 18×20) tables with filing-method (electronic/hybrid/paper), local-bond layering, and statutory multiplier indicators.

---

## 4. Technical Validation and Cross-Table Empirical Diagnostics

Every release passes six automated gate classes inside `scripts/validate_datasets.py` (zero external dependencies): (1) Draft 2020-12 JSON Schema verification with universal `schema_version = "2.3.0"` and `release_version` parity; (2) 100% CSV↔JSON column, ordering, null, and cell equivalence; (3) Frictionless composite primary-key uniqueness (`["state_code", "period_label"]` resolving an earlier 51-row collision when 2026 Q1 and 2026 Q2 shared `year = 2026`) and 9-FK referential integrity; (4) actuarial, statutory, and OSHA mathematical invariants (exact 52/12 monthly conversion on AZ/NV/WA/WY, RI `gross_aww` at 62% and exact 5-state spendable set, `rate_low <= benchmark_mid <= rate_high`, `PPD <= TTD`, exact-cent scheduled extremity formulas, `min <= baseline <= max`, `DAFW <= DART <= TRC`, and exact 35/11/4 bureau counts); (5) scholarly prose hygiene; and (6) byte-level SHA-256 checksum parity across all 22 data files. Table 2 summarizes the live cross-table empirical benchmarks verified directly from v2026.12.7 using standard half-away-from-zero rounding.

| Validation Dimension | Sample / Scope | Verified Live Result (`replicate_paper1.py`) | Epistemic Tier |
| :--- | :--- | :--- | :--- |
| Cryptographic & Schema Audit | 22 files · 11 schemas · 9 FKs | 22/22 SHA-256 digests OK; 0 PK/FK/cell errors | All Tiers |
| Tier 4 vs. Tier 3 Concordance | $n = 50$ states vs. Oregon DCBS 2024 | $r = 0.8269$ ($R^2 = 0.6838$, $t_{\text{HC3}} = 7.15$, $p = 4.36\times 10^{-9}$); $\rho = 0.8472$ | Tier 4 vs. Tier 3 |
| Exact-Cent Weekly TTD Caps | $n = 50$ active 2026 bulletins | $654.63 (MS) to $2,431.00 (IA); median $1,305.25 (3.71× spread) | Tier 2 |
| 2026 Q2 SAWW Benefit Adequacy | $n = 50$ states (bonus-free Q2) | Median 98.2% (mean 100.5%; range 57.4% GA – 201.4% IA) | Tier 2 ÷ Tier 1 |
| Spendable vs. Gross Wage Base | 5 Spendable vs. 45 Gross states | 125.6% (106.7% excl. IA) vs. 97.7% ($U = 164.5$, $p_{\text{exact}} = 0.0947$, n.s.) | Tier 2 ÷ Tier 1 |
| Actuarial Governance Split | 4 Monop. / 35 NCCI / 11 Indep. | DCBS $0.99 / $1.09 / $1.30; Adeq. 111.6% / 102.4% / 90.5% | Tier 2 + 3 + 1 |
| QCEW Wage Growth & Q1 Bonus | 51 jur. × 9 periods (459 rows) | 2019–25 +32.9% (4.85% CAGR); Q1 med +6.23% vs. 2025 (+6.26% vs. Q2) | Tier 1 |
| SOII 43-Leaf Safety Trend | 43 leaf NAICS × 5 yrs (215 rows) | Panel FE $\beta = -0.1826$ TRC/yr ($SE = 0.0442$, $p = 1.68\times 10^{-4}$; robust) | Tier 1 |
| SOII 2025 Frequency–Severity | $n = 43$ leaf industries (2025) | $r = 0.3976$ ($t_{\text{HC3}} = 2.89$, $p_{\text{HC3}} = 0.0061$, $\rho = 0.3275$; leverage-sensitive) | Tier 1 |
| Surety Mandate Asymmetry | 49 fixed-USD states (DE = 6% pct) | Dealer med $50k vs. Contractor $15k (43/49 = 87.8% higher; $r = 0.1032$) | Tier 2 |

*Table 2. Technical validation and cross-table empirical benchmarks verified directly from v2026.12.7.*

### 4.1 Concordance Audit (Tier 4 vs. Tier 3) and Epistemic Discipline

Panel a of Figure 2 evaluates parametric and rank concordance between the Tier 4 heuristic `rate_multiplier` and Tier 3 official Oregon DCBS CY 2024 constant-mix index rates across all 50 U.S. states. Ordinary least squares with full 2×2 MacKinnon–White (1985) HC3 heteroskedasticity-consistent covariance estimation yields a slope of $\hat{\beta} = 1.80$ ($SE_{\text{HC3}} = 0.25$, $t_{\text{HC3}} = 7.15$, $p = 4.36\times 10^{-9}$), Pearson $r = 0.8269$ ($R^2 = 0.6838$), and midrank Spearman $\rho = 0.8472$, with a matching 95% HC3 pointwise Student-$t$ confidence band. Residual dispersion reflects post-2024 bureau rate filings, Oregon's fixed 50-class industrial weighting versus national sector mixes, and carrier dividend structures. Crucially, because heuristic multipliers may reflect publicly observable rate environments, **this correlation is reported strictly as an internal consistency and concordance diagnostic rather than independent causal validation.** Researchers estimating causal pricing regressions should specify Tier 3 `oregon_dcbs_2024_index_usd` directly as the dependent or control variable.

![Figure 2. Cross-Table Technical Validation: Tier 4–Tier 3 Pricing Concordance and 2026 Q2 Statutory Benefit Adequacy Across U.S. Regimes.](figures/fig2_cross_table_validation_adequacy_dcbs.png)

### 4.2 Statutory Benefit Adequacy, Wage-Base Regimes, and Q1 Bonus Distortion

Joining Tier 2 exact-cent weekly TTD ceilings (`state-settlement-2026`) against Tier 1 bonus-free 2026 Q2 BLS SAWW (`bls-saww-2026`) reveals wide interstate variation (Figure 2, Panel b; Table 3). Across all 50 states, exact-cent TTD ceilings span 3.71×—from $654.63/wk in Mississippi to $2,431.00/wk in Iowa (effective July 1, 2026), with a 50-state median of $1,305.25/wk (exact $1,305.245) and mean of $1,392.13/wk. Expressed as a share of local 2026 Q2 SAWW, statutory adequacy ranges from 57.4% in Georgia to 201.4% in Iowa (median 98.2%, mean 100.5%).

| Actuarial Governance Regime | States | Mean Oregon DCBS 2024 ($/$100) | Median DCBS ($/$100) | Mean 2026 Exact TTD ($/wk) | Mean 2026 Q2 Adequacy (%) | Median Q2 Adequacy (%) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Monopolistic State Fund (ND, OH, WA, WY) | 4 | $0.99 | $1.02 | $1,623.83 | 111.6% | 112.1% |
| NCCI Advisory States | 35 | $1.09 | $1.09 | $1,371.67 | 102.4% | 98.3% |
| Independent Rating Bureaus | 11 | $1.30 | $1.14 | $1,372.96 | 90.5% | 94.1% |
| **All 50 U.S. States** | **50** | **$1.13** | **$1.10** | **$1,392.13** | **100.5%** | **98.2%** |

*Table 3. Cross-regime comparison of employer cost index (Tier 3 Oregon DCBS) and worker statutory adequacy (Tier 2 ÷ Tier 1 2026 Q2 SAWW) using standard half-up rounding matching DuckDB SQL (unrounded medians: Monopolistic DCBS $1.015, Monopolistic mean DCBS $0.9850, All-50 DCBS $1.095 vs. 51-jurisdiction incl. DC study median $1.09). Omnibus Kruskal–Wallis across the three regimes yields $H = 3.391$ ($p = 0.1835$) for adequacy and $H = 1.513$ ($p = 0.4693$) for DCBS rates, reflecting limited non-parametric power with $n = 4$ monopolistic funds.*

Two institutional measurement findings emerge immediately from the harmonized join:

1. **Spendable vs. Gross Wage-Base Stratification (Descriptive Pattern, Non-Significant at 5%):** Following Rhode Island's statutory repeal of spendable-wage calculation for post-2021 injuries (R.I. Gen. Laws § 28-33-17), the five active spendable after-tax states (AK, CT, IA, ME, MI) average 125.6% statutory cap-to-SAWW adequacy (median 111.5%) versus 97.7% (median 98.0%) across the 45 gross-AWW states—a descriptive mean difference of +27.9 percentage points. However, because of small group size ($n = 5$) and Iowa's 201.4% statutory outlier, this difference does **not** reach conventional 5% statistical significance (two-sided Mann–Whitney $U = 164.5$, $z = 1.682$, asymptotic $p = 0.0926$, exact combinatorial permutation $p = 0.0947$). Excluding Iowa reduces the remaining 4-state spendable mean to 106.7% (median 104.3%, $U = 119.5$, exact permutation $p = 0.2968$), illustrating why small-$n$ institutional indicators require exact permutation inference and outlier sensitivity checks.
2. **Quantifying the BLS Q1 Bonus Distortion:** Across all 51 jurisdictions in `panel-bls-qcew-2019-2026`, 2026 Q1 average weekly wages exceed 2025 full-year averages by a median of +6.23% and exceed 2026 Q2 wages by a median of +6.26%. The spike is acute in finance and corporate-headquarters states: **New York** (2026 Q1 $2,361/wk vs. 2025 $1,922/wk, +22.84%; vs. 2026 Q2 $1,834/wk, +28.74%), **Connecticut** (+18.80% vs. 2025), **Massachusetts** (+14.18%), **New Jersey** (+13.32%), **Illinois** (+12.41%), and **Delaware** (+10.45%). Evaluating statutory TTD caps against 2026 Q1 wages depresses apparent adequacy in major finance and headquarters hubs by 8.5 to 16.1 percentage points relative to 2025 annual SAWW (CT 16.1 pp, IL 14.7 pp, MA 13.0 pp, NY 12.4 pp, NJ 8.5 pp) and by 10.2 to 19.4 percentage points relative to bonus-free 2026 Q2 SAWW (CT 19.4 pp, IL 17.5 pp, NY 15.6 pp, MA 14.7 pp, NJ 10.2 pp). Iowa exhibits a comparably large percentage-point decline (12.4 pp vs. 2025; 14.7 pp vs. Q2), not from financial-sector bonus concentration—its Q1 wage uptick (+6.63% vs. 2025; +7.87% vs. Q2) tracks the national median—but through a mechanical base-ratio multiplier on its unusually high 201.4% statutory cap. Anchoring `bls-saww-2026` to bonus-free 2026 Q2 removes this denominator inflation uniformly.

### 4.3 Cross-Sector Commercial Surety Asymmetry and Construct Robustness

Across the 49 fixed-USD jurisdictions in `state-bonds-2026` (excluding Delaware's 6% percentage regime), **43 states (87.8%)** impose higher baseline surety bonds on retail motor-vehicle dealers (median $50,000) than on residential/commercial construction contractors (median $15,000; median dealer-to-contractor ratio 2.50×, mean 3.09×), with near-zero linear correlation across sectors (Pearson $r = 0.1032$, Spearman $\rho = 0.3817$). Because `contractor_bond_baseline_usd` spans four distinct statutory constructs—12 statewide-mandatory contractor bond regimes, optional net-worth or working-capital alternative bonds (such as NC $175,000, VA $50,000, and MD $30,000), out-of-state-only mandates (IA $25,000), and representative baselines in 28 locally regulated `Trade / Local` jurisdictions—we test subsample construct validity directly. Restricting strictly to the **12 statewide-mandatory contractor bond states** (`contractor_scope = "Statewide"`), the cross-sector asymmetry persists in full force: contractor median $15,000 versus dealer median $50,000 (10/12 = 83.3% higher, Pearson $r = -0.1178$). Excluding North Carolina's optional net-worth alternative ($n = 48$) lowers the contractor mean from $18,571 to $15,313 ($r = 0.1723$), confirming that subnational surety floors reflect departmental path dependence rather than unified consumer-loss actuarial calibration.

---

## 5. Missingness Transparency, Provenance Boundaries, and Limitations

Administrative datasets gain credibility from explicit documentation of suppressed observations and structural boundaries (Figure 3).

![Figure 3. Missingness Transparency (40 BLS CIPSEA Null Cells) and Unified 46-NAICS BLS SOII Frequency–Severity Structure.](figures/fig3_missingness_cipsea_soii_coverage.png)

### 5.1 Complete 40-Cell BLS QCEW CIPSEA Disclosure Ledger

Under CIPSEA, BLS suppresses Private Construction (NAICS 23, `own_code = 5`) wage and employment figures whenever publication would allow residual subtraction of suppressed public-sector construction cells (`own_code = 2` or `3`), outputting literal `0` in raw BLS CSV extracts while retaining exact establishment counts. Across all 459 rows of `panel-bls-qcew-2019-2026`, All-Industry Total Covered data are **100% disclosed (459/459)** and 2019–2024 Private Construction cells are **100% disclosed (306/306)**, with average construction payroll share equal to 6.22% across all 51 jurisdictions in 2024. Across 2025, 2026 Q1, and 2026 Q2, **40 cells across 21 distinct jurisdictions** carry `disclosure_code = "N"` and are coded as explicit `null` (`""` in CSV) alongside `construction_disclosure_suppressed = true` (Table 4).

| Period (`period_label`) | Period Type | Disclosed Jur. | Suppressed Jur. | Exact Suppressed Jurisdictions (`construction_disclosure_suppressed = true`) |
| :--- | :--- | ---: | ---: | :--- |
| 2019 – 2024 (6 annual) | `annual` | 51 / 51 each | 0 each | None (100% disclosed across all 306 cells) |
| 2025 | `annual` | 34 / 51 | 17 | AK, AR, CT, DC, DE, IN, LA, MA, ME, MO, NC, RI, SC, SD, UT, VT, WI |
| 2026 Q1 | `quarterly` | 37 / 51 | 14 | AK, AL, CT, DC, DE, IN, KS, MA, NC, PA, RI, SD, UT, VT |
| 2026 Q2 | `quarterly` | 42 / 51 | 9 | AK, AR, DC, DE, MA, RI, SD, VT, WA |
| **Total (9 Periods · 459 Rows)** | **—** | **419 / 459** | **40** | **21 jurisdictions affected ≥1 period; 30 jurisdictions 100% disclosed** |

*Table 4. Complete spatiotemporal ledger of all 40 BLS QCEW CIPSEA privacy-suppressed cells encoded as explicit `null` in `panel-bls-qcew-2019-2026.csv`.*

### 5.2 BLS SOII Hierarchical Nesting, Secular Trend Robustness, and Leverage Diagnostics

In `bls-soii-injury-rates-2021-2025` (230 rows), **1 cell** is suppressed by BLS for Relative Standard Error reliability: **Painting and Wall Covering Contractors (NAICS 238320, 2022, `dafw_rate_per_100_fte`, Series `ISUCON23832033100`)**, coded strictly as `null`. Because 3 of the 46 NAICS series (000000, 238, 2381) are parent aggregates, regression models and cross-industry averages must restrict to `is_leaf_industry = true` ($n = 43$). For backward compatibility with human-readable exports, `bls-soii-injury-rates-2021-2025` retains the semicolon-delimited display column `mapped_compbond_class_codes` (155 of 230 rows contain multiple codes); all relational joins must traverse the atomic 1NF bridge table `naics-class-code-bridge-2026`.

Within the 43-leaf balanced panel (2021–2025, $N = 215$), entity fixed-effects estimation with industry-clustered standard errors documents a highly significant and **exceptionally robust** secular decline in total recordable injuries ($\hat{\beta}_{\text{TRC}} = -0.1826$/yr, $SE_{\text{cluster}} = 0.0442$, $t = -4.132$, $p = 1.68\times 10^{-4}$) and severe DART injuries ($\hat{\beta}_{\text{DART}} = -0.1428$/yr, $p = 1.27\times 10^{-3}$). Crucially, excluding both the 2021 COVID-19 reporting shock and all four Healthcare & Social Assistance industries (NAICS 62xx) leaves a 39-industry, 2022–2025 balanced panel with an even more precise downward trend ($\hat{\beta}_{\text{TRC}} = -0.1644$/yr, $t = -5.905$, $p = 7.68\times 10^{-7}$).

In contrast, 2025 cross-sectional frequency–severity coupling—anchored at the upper right by **Couriers and Messengers** (NAICS 492, TRC 8.5, 84.7% DART), **Air Transportation** (481, TRC 6.6, 84.8% DART), **Nursing Care Facilities** (6231, TRC 5.0), **Hospitals** (6221, TRC 4.9, 38.8% DART), and **Warehousing and Storage** (493, TRC 4.5, 86.7% DART), versus **Credit Intermediation** (522, TRC 0.4), **Professional/Technical Services** (541, TRC 0.7), and **Nonresidential Building Construction** (2362, TRC 1.1)—must be interpreted with statistical caution. Although full-sample OLS yields $r = 0.3976$ ($t_{\text{HC3}} = 2.894$, $p_{\text{HC3}} = 0.0061$, midrank Spearman $\rho = 0.3275$), this cross-sectional association is driven heavily by two high-leverage logistics industries: excluding NAICS 492 drops significance below 5% ($n = 42$, $r = 0.3105$, $t_{\text{HC3}} = 1.727$, $p_{\text{HC3}} = 0.0918$), and excluding both NAICS 492 and NAICS 481 eliminates statistical significance ($n = 41$, $r = 0.2068$, $t_{\text{HC3}} = 1.091$, $p_{\text{HC3}} = 0.2818$). Moreover, regressing the ratio $\text{DART}/\text{TRC}$ on its denominator $\text{TRC}$ carries well-known shared-denominator coupling risks (Kronmal, 1993); causal severity modeling should therefore specify counts or direct DART and non-DART rates separately.

### 5.3 Provenance Boundaries, Documentation URIs, and Methodological Caveats

1. **Secondary Documentation URIs (`documentation_uri`):** Seven of the 11 core tables (`class-codes-2026`: 50; `state-wc-2026`: 50; `state-bonds-2026`: 150; `state-settlement-2026`: 50; `federal-and-intl-statutes-2026`: 14; `bls-saww-2026`: 50; `compliance-enforcement-2026`: 25; 389 cells total) include links to CompBond reference pages (`canonical_url`, `canonical_guide_url`, `contractor_url`, `auto_dealer_url`, `bonded_title_url`). These fields function strictly as secondary human-readable documentation URIs; authoritative `.gov`/`.gov.uk` URLs and legal citations always constitute the primary provenance layer.
2. **PPD Schedule Heterogeneity:** Statutory weekly PPD maximums cannot be interpreted in isolation from duration formulas—for instance, California pairs $290.00/wk PD ceilings with permanent life pensions for ratings ≥70%; Wisconsin pairs $454.00/wk with a 500-week arm schedule ($227,000.00); Pennsylvania pairs 410 arm weeks with full TTD-tier rates ($1,394.00/wk = $571,540.00); and Rhode Island's specific-loss compensation pays *in addition to* ongoing weekly indemnity.
3. **Oregon DCBS Constant-Mix Weighting & Washington Hourly Rating:** Oregon DCBS weights 50 classifications by Oregon's payroll distribution; states with disproportionate maritime, mining, or agricultural payrolls may face different aggregate effective costs. Washington L&I assesses workers' compensation premiums per worker-hour rather than per $100 payroll; Oregon DCBS converts Washington's hourly schedules into annualized payroll-equivalent index rates.
4. **Municipal Overrides & Non-Advisory Scope:** In the 28 states coded `Trade / Local` under `contractor_scope`, cities and counties impose local license and permit bonds independent of state statutes. All datasets are distributed strictly for academic research, economic journalism, and educational benchmarking—not legal, tax, or actuarial advice.

---

## 6. Reuse Potential and Multi-Language Reproduction Recipes

Release v2026.12.7 anchors a multi-paper research program spanning (1) **labor economics and benefit adequacy** (quantifying spendable-base patterns, bureau cost–adequacy divergence, and Q1 bonus bias), (2) **occupational safety and actuarial experience rating** (modeling secular injury declines and trade risk tiers across 46 NAICS industries bridged to underwriting classes), (3) **law and economics of commercial surety regulation** (measuring contractor vs. dealer bond asymmetry, digital filing friction, and DMV bonded-title vs. court quiet-title federalism), and (4) **regulatory NLP / LegalTech ground-truth benchmarking**.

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

**Python (`pandas`) — Atomic 1NF NAICS-to-Class-Code Join:**

```python
import pandas as pd

BASE = "https://raw.githubusercontent.com/compbond/compbond-open-data/v2026.12.7/data"
soii = pd.read_csv(f"{BASE}/bls-soii-injury-rates-2021-2025.csv", dtype={"naics_code": str})
bridge = pd.read_csv(f"{BASE}/naics-class-code-bridge-2026.csv", dtype={"naics_code": str, "class_code": str})
codes = pd.read_csv(f"{BASE}/class-codes-2026.csv", dtype={"code": str})

joined = (
    soii[(soii["year"] == 2025) & (soii["is_leaf_industry"])]
    .merge(bridge[bridge["mapping_basis"] == "direct_trade_match"], on="naics_code")
    .merge(codes[["code", "short_title", "benchmark_mid_per_100"]], left_on="class_code", right_on="code")
)
```

**R (`tidyverse`) — Spendable vs. Gross Benefit Adequacy Audit:**

```r
library(readr); library(dplyr)
base <- "https://raw.githubusercontent.com/compbond/compbond-open-data/v2026.12.7/data"
settle <- read_csv(file.path(base, "state-settlement-2026.csv"), show_col_types = FALSE)
saww   <- read_csv(file.path(base, "bls-saww-2026.csv"), show_col_types = FALSE)

settle |>
  inner_join(saww, by = c("state_code", "state_fips")) |>
  group_by(wage_base_type) |>
  summarise(n = n(), mean_adeq = mean(ttd_cap_to_bls_saww_pct), med_adeq = median(ttd_cap_to_bls_saww_pct))
```

**DuckDB (Zero-Download SQL Across Hosted CSVs):**

```sql
SELECT w.bureau_type,
       COUNT(*) AS states,
       ROUND(AVG(w.oregon_dcbs_2024_index_usd), 2) AS mean_dcbs_usd,
       ROUND(AVG(b.ttd_cap_to_bls_saww_pct), 1)    AS mean_q2_adequacy_pct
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

## Appendix A. Pre-Publication Audit Remediation Log (v2026.12.5 → v2026.12.7)

Prior to finalizing this data paper, two sequential pre-publication technical audits remediated all structural, statutory, numerical, and licensing defects across releases v2026.12.6 and v2026.12.7:

1. **Composite Primary Key Repair (v2026.12.6):** Updated `datapackage.json` primary key on `panel-bls-qcew-2019-2026` from `["state_code", "year"]` (which triggered 51 duplicate collisions across 2026 Q1 and 2026 Q2) to `["state_code", "period_label"]`, adding automated PK uniqueness enforcement to `validate_datasets.py`.
2. **Cross-Table Surety Reconciliation (v2026.12.6):** Reconciled North Carolina's contractor bond baseline to $175,000 (eliminating `baseline < min` inconsistency) and added explicit `is_percentage_based_bond` for Delaware (6%, numeric bounds `null`).
3. **Atomic 1NF Crosswalk Decomposition (v2026.12.6):** Extracted delimited NAICS↔class-code lists into the 46-row atomic bridge table `naics-class-code-bridge-2026` (`PK: [naics_code, class_code]`), retaining `mapped_compbond_class_codes` in SOII strictly as a legacy display column.
4. **Open-Source Public-API Collectors (v2026.12.6):** Bundled standalone zero-key `scripts/fetch_bls_qcew_panel.mjs` and `scripts/fetch_bls_soii_rates.mjs` inside the public repository.
5. **Four-Tier Epistemic Separation (v2026.12.6):** Formally isolated Tier 4 heuristic indicators from Tiers 1–3 and reframed Tier 4–Tier 3 correlation strictly as concordance checking rather than independent causal validation.
6. **Exact-Cent Derived Precision (v2026.12.6):** Recomputed all scheduled extremity maxima across 21 fractional-cent PPD states (resolving up to $156.00 drift in NY) and synchronized exact-cent `statutory_max_ttd_usd` across all 23 fractional-cent states in `bls-saww-2026`.
7. **Unified 46-NAICS SOII Core Integration (v2026.12.6):** Merged the full 46-NAICS (230-row) SOII series directly into core `data/` with uniform 1-decimal CSV formatting, eliminating 16-vs-46 NAICS divergence with Kaggle Vertical #2.
8. **Strict ISO 3166 & Municipal Nullability Hygiene (v2026.12.6):** Split `compliance-enforcement-2026` into `iso_3166_1` + strictly nullable `iso_3166_2`, and set `contractor_board_url = null` across all 7 purely municipal jurisdictions (CO, IN, KY, MO, NY, OH, WY).
9. **Rhode Island Wage-Base Statutory Correction & Exact 52/12 Monthly Normalization (v2026.12.7):** Corrected `RI.wage_base_type` from `spendable_after_tax` to `gross_aww` per R.I. Gen. Laws § 28-33-17 (effective January 1, 2022, 62% of gross AWW; yielding 5 spendable vs. 45 gross states), enforced exact rational `52/12` monthly-to-weekly conversions across AZ ($943.23), NV ($1,313.49), WA ($2,303.31), and WY ($1,297.00) with refreshed extremity maxima and Vertical #2 parity, and added automated assertions in `validate_datasets.py`.
10. **Schema Envelope Parity, Dual Licensing & Statistical Robustness (v2026.12.7):** Added `"schema_version": "2.3.0"` to `bls-saww-2026.json` and `schemas/bls-saww-2026.schema.json`, established explicit dual licensing (CC BY 4.0 data compilation with public-domain statutory boundary; MIT License code/scripts), harmonized standard half-up rounding with DuckDB SQL, added exact combinatorial permutation tests and full 2×2 HC3 confidence bands, and documented SOII leverage sensitivity and surety construct robustness.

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

Kronmal, R. A. (1993). Spurious correlation and the fallacy of the ratio standard revisited. *Journal of the Royal Statistical Society: Series A (Statistics in Society)*, *156*(3), 379–392. https://doi.org/10.2307/2983064

Krueger, A. B. (1990). Incentive effects of workers' compensation insurance. *Journal of Public Economics*, *41*(1), 73–99. https://doi.org/10.1016/0047-2727(92)90057-M

MacKinnon, J. G., & White, H. (1985). Some heteroskedasticity-consistent covariance matrix estimators with improved finite sample properties. *Journal of Econometrics*, *29*(3), 305–325. https://doi.org/10.1016/0304-4076(85)90158-7

Murphy, G. T., & Welch, T. Q. (2026). *Workers' compensation: Benefits, coverage, and costs (2023 data)*. National Academy of Social Insurance. https://www.nasi.org/

Open Knowledge Foundation. (2024). *Frictionless Data Package Specification (Version 2)*. https://datapackage.org/

Oregon Department of Consumer and Business Services. (2024). *2024 Oregon workers' compensation premium rate ranking summary (Report 440-2083)*. State of Oregon. https://www.oregon.gov/DCBS/DCBSPubs/reports/general/prem-rpt/24-2083.pdf

Ruser, J. W. (2008). Examining evidence on whether BLS undercounts workplace injuries and illnesses. *Monthly Labor Review*, *131*(8), 20–32. https://www.bls.gov/opub/mlr/2008/08/art2full.pdf

U.S. Bureau of Labor Statistics. (2026a). *Quarterly Census of Employment and Wages (QCEW) open data CSV API (2019–2026 Q2)*. U.S. Department of Labor. https://data.bls.gov/cew/data/api/

U.S. Bureau of Labor Statistics. (2026b). *Survey of Occupational Injuries and Illnesses (SOII) public data API v1 (2021–2025)*. U.S. Department of Labor. https://www.bls.gov/iif/

Wickham, H. (2014). Tidy data. *Journal of Statistical Software*, *59*(10), 1–23. https://doi.org/10.18637/jss.v059.i10

Wilkinson, M. D., Dumontier, M., Aalbersberg, I. J., Appleton, G., Axton, M., Baak, A., Blomberg, N., Boiten, J.-W., da Silva Santos, L. B., Bourne, P. E., Bouwman, J., Brookes, A. J., Clark, T., Crosas, M., Dillo, I., Dumon, O., Edmunds, S., Evelo, C. T., Finkers, R., ... Mons, B. (2016). The FAIR guiding principles for scientific data management and stewardship. *Scientific Data*, *3*(1), Article 160018. https://doi.org/10.1038/sdata.2016.18

Yang, S., & CompBond Research Desk. (2026). *CompBond 2026 US workers' compensation, surety bond, longitudinal BLS & Oregon DCBS open datasets* (Version 2026.12.7) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.24745495
