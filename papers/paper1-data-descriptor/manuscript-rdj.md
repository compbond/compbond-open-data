# A Harmonized Relational Cross-State Dataset of U.S. Workers' Compensation Statutory Schedules, Commercial Surety Mandates, BLS QCEW Wages, and OSHA Injury Incidence (2019–2026)

**Author:** Shuo Yang (ORCID: [0009-0006-5709-4716](https://orcid.org/0009-0006-5709-4716))  
**Affiliation:** Independent Researcher & Managing Editor, CompBond Research Desk, Prepflora Ltd (UK Company No. 17274007), London, United Kingdom  
**Correspondence:** research@compbond.com  
**Date:** December 6, 2026  

---

## Abstract

Empirical research on U.S. workers' compensation and commercial surety regulation is impeded by extreme institutional fragmentation across 50 state statutory regimes, three rating-bureau models (35 NCCI, 11 independent bureaus, 4 monopolistic funds), and more than 150 licensing agencies. This paper documents **CompBond Open Data v2026.12.7** (CompBond Schema 2.3.0), a FAIR-compliant, harmonized relational dataset comprising 11 core CSV/JSON tables (1,075 observations, 239 typed fields, 9 foreign keys, 22 SHA-256 verified files) archived on Zenodo under a dual license (CC BY 4.0 data compilation; MIT code). Every table is assigned to an explicit four-tier epistemic taxonomy separating Tier 1 U.S. Bureau of Labor Statistics (BLS) QCEW (51 jurisdictions × 9 periods, 2019–2026 Q2) and unified 46-NAICS SOII (2021–2025) panels rebuilt via zero-key API collectors; Tier 2 primary statutory schedules with exact-cent 52/12 caps, 5 spendable versus 45 gross wage bases, and surety bounds; Tier 3 verbatim Oregon DCBS CY 2024 rankings (Report 440-2083); and Tier 4 heuristic class-code ranges plus an atomic 1NF NAICS-to-class-code bridge (46 pairs). Explicit `null` encoding of all 40 CIPSEA privacy-suppressed cells and 1 SOII RSE cell ensures transparent reuse.

**Keywords:** workers' compensation; commercial surety bonds; FAIR open data; BLS QCEW; occupational injury statistics; state regulatory panels  
**JEL Classification:** C81, G22, J28, K23

---

## Repository Overview

| Metadata Field | Specification |
| :--- | :--- |
| **Repository** | Zenodo Archive & GitHub (`compbond/compbond-open-data`) |
| **Persistent DOI** | Concept DOI: [10.5281/zenodo.24745495](https://doi.org/10.5281/zenodo.24745495) (prior v2026.12.6: `10.5281/zenodo.24890049`) |
| **Release & Schema** | December 6, 2026 · v2026.12.7 (Frictionless Data Package v2 · CompBond Schema 2.3.0) |
| **Format & Scale** | 11 core CSV/JSON pairs (22 files; 1,075 rows; 239 fields) + 11 Draft 2020-12 Schemas + 2 derived verticals (791×91, 168×106) |
| **Coverage** | 50 U.S. states + DC (FIPS 01–56), federal & UK statutes; 2019–2026 Q2 (QCEW), 2021–2025 (SOII) |
| **License & Code** | Data: CC BY 4.0 (government works public domain); Code: MIT · `CHECKSUMS.sha256`, `validate_datasets.py`, `replicate_paper1.py` |

---

## 1. Introduction and Research Context

Unlike federally centralized social insurance programs, U.S. workplace injury compensation and commercial surety bonding operate across highly decentralized jurisdictions. Workers' compensation benefit ceilings, waiting periods, permanent partial disability (PPD) schedules, and coverage rules vary across 50 states and the District of Columbia under three actuarial governance models: 35 NCCI states, 11 independent rating bureaus (CA, DE, IN, MA, MI, MN, NC, NJ, NY, PA, WI), and 4 monopolistic state funds (ND, OH, WA, WY). Commercial surety mandates—spanning contractor licensing, motor-vehicle dealerships, Department of Motor Vehicles (DMV) bonded titles, and notary commissions—are similarly dispersed across more than 150 licensing boards and agencies.

Classical empirical research in labor economics and occupational epidemiology has established how statutory benefit generosity affects claim incidence, wage pass-through, and adequacy (Bronchetti & McInerney, 2012; Gruber & Krueger, 1991; Guo & Burton, 2010; Krueger, 1990), and how survey design influences injury reporting (Boden & Ozonoff, 2008; Ruser, 2008). Yet researchers assembling contemporary interstate panels encounter persistent operational friction: state statutory bulletins appear as heterogeneous PDFs; raw federal wage files encode privacy suppressions as literal zeros and exhibit first-quarter bonus spikes; and public NAICS injury statistics lack open crosswalks to commercial workers' compensation class codes. Authoritative summaries such as National Academy of Social Insurance reports (Murphy & Welch, 2026) and the Oregon Workers' Compensation Premium Rate Ranking (Oregon Department of Consumer and Business Services, 2024) provide essential macro benchmarks, but are not distributed as unified relational packages linking federal wage and safety series to exact-cent 2026 statutory schedules and commercial surety mandates.

**CompBond Open Data v2026.12.7** (Yang & CompBond Research Desk, 2026) closes this gap with a FAIR-compliant (Wilkinson et al., 2016), harmonized relational dataset grounded in tidy-data architecture (Codd, 1970; Wickham, 2014) and structured datasheet provenance (Gebru et al., 2021), archived permanently on Zenodo with zero-dependency validation and replication scripts.

## 2. Four-Tier Epistemic Taxonomy and Compilation Methods

To prevent conflation of official federal statistics, primary legal texts, agency rankings, and heuristic benchmarks, release v2026.12.7 partitions all 11 core tables across an explicit **four-tier epistemic taxonomy** (Figure 1).

![Figure 1. Four-Tier Epistemic Taxonomy and Harmonized Relational Schema of CompBond Open Data v2026.12.7.](figures/fig1_relational_er_epistemic_architecture.png)

**Tier 1 (Official Federal Statistical APIs):** Rebuilt from scratch via standalone, zero-API-key Node.js collectors in `scripts/`. `fetch_bls_qcew_panel.mjs` queries the BLS QCEW CSV API (U.S. Bureau of Labor Statistics, 2026a) across all 51 jurisdictions and nine periods (2019–2025 annual averages plus 2026 Q1 Rev. 1 and bonus-free 2026 Q2) for Total Covered (`industry_code = 10`) and Private Construction (`industry_code = 23`), generating `panel-bls-qcew-2019-2026` (459 rows) and joining bonus-free 2026 Q2 SAWW against exact-cent caps in `bls-saww-2026` (50 rows). `fetch_bls_soii_rates.mjs` queries BLS SOII Public API v1 (U.S. Bureau of Labor Statistics, 2026b) for 2021–2025 TRC, DART, and DAFW rates per 100 FTE across 46 NAICS industries (230 rows), tagging 43 mutually exclusive leaf series (`is_leaf_industry = true`) separately from 3 nested parent aggregates (000000, 238, 2381).

**Tier 2 (Primary Statutory and Regulatory Codifications):** Compiled from enacted 2026 state workers' compensation bulletins, surety statutes, federal regulations (through 91 FR 45661), and UK legislation on a semi-annual verification cycle aligned with January 1, July 1, and October 1 resets. Four rules guarantee cross-state precision: (1) storing exact published cents (`max_weekly_ttd_exact_usd`, `max_weekly_ppd_exact_usd`), normalizing all four monthly-cap states (`is_monthly_converted = true`) via exact $\operatorname{round}_2(\text{Monthly} \div (52/12))$ (AZ $4,087.33 → $943.23/wk; NV $5,691.79 → $1,313.49/wk; WA $9,981.00 → $2,303.31/wk; WY $5,620.33 → $1,297.00/wk, PPD $864.67/wk), and deriving extremity maxima strictly from exact cents (e.g., NY 312-week arm equals $399,828.00 at $1,281.50/wk, eliminating a $156.00 drift); (2) coding `wage_base_type` for 5 active spendable after-tax states (AK, CT, IA, ME, MI; 75%–80% spendable) versus 45 gross-AWW states (including RI at 62% gross following its 2022 repeal of spendable wages under R.I. Gen. Laws § 28-33-17, plus 60% MA/NH/WA, 67% ID, and 70% NJ/OK/TX); (3) separating 49 fixed-USD contractor states (`min <= baseline <= max`, NC $175,000) from Delaware's 6% bond (`is_percentage_based_bond = true`, bounds `null`) and setting `contractor_board_url = null` across 7 purely municipal states (CO, IN, KY, MO, NY, OH, WY); and (4) separating `iso_3166_1` (US, GB) from nullable subdivision-only `iso_3166_2` (13 state vs. 12 federal/UK `null` rules) in `compliance-enforcement-2026`.

**Tier 3 (Official Agency Benchmark):** `oregon-dcbs-wc-rate-ranking-2024` transcribes Table 1 (pp. 11–12) of Oregon DCBS Report 440-2083 (Oregon Department of Consumer and Business Services, 2024), benchmarking 51 jurisdictions on a constant 50-class Oregon-weighted payroll mix ($0.50 ND to $2.52 HI; 51-jurisdiction median $1.09 per $100 payroll), joined 1:1 into `state-wc-2026`.

**Tier 4 (Heuristic Benchmarks and Atomic 1NF Bridge):** `class-codes-2026` (50 codes; median midpoint $5.13, range $0.22 for 8803 CPA to $22.15 for 5551 Roofing) and `state-wc-2026.rate_multiplier` summarize publicly observable intervals without scraping copyrighted NCCI manuals. `naics-class-code-bridge-2026` decomposes 46 atomic (`naics_code`, `class_code`) pairs linking 32 NAICS industries to 31 class codes (22 `direct_trade_match`, 24 `sector_alignment`).

## 3. Schema Architecture and Technical Validation

All 11 core tables ship as byte-synchronized UTF-8 CSV/JSON pairs (22 files), governed by 11 Draft 2020-12 JSON Schemas (`additionalProperties: false`, uniform `schema_version = "2.3.0"`), Frictionless Data Package v2 metadata (`datapackage.json`; Open Knowledge Foundation, 2024), and `CHECKSUMS.sha256`. State tables harmonize on 2-digit Census FIPS (`state_fips`), postal codes (`state_code`), and Census Regions/Divisions for direct joins with Census, ACS, and FRED series (Table 1). Two derived analytical verticals (`kaggle-verticals/`: 791×91 workplace safety and 168×106 surety/DMV) extend the same foundation.

| Table Name | Tier | Rows | Cols | Primary Key | FKs | Scope |
| :--- | :--- | ---: | ---: | :--- | ---: | :--- |
| `panel-bls-qcew-2019-2026` | T1 | 459 | 25 | `state_code`, `period_label` | 1 | 51 jur. × 9 periods QCEW |
| `bls-saww-2026` | T1 | 50 | 19 | `state_code` | 2 | 2026 Q2 SAWW & adequacy |
| `bls-soii-injury-rates-2021-2025` | T1 | 230 | 17 | `naics_code`, `year` | 0 | 46 NAICS × 5 yrs SOII |
| `state-settlement-2026` | T2 | 50 | 37 | `state_code` | 2 | Exact-cent 52/12 TTD/PPD |
| `state-bonds-2026` | T2 | 50 | 37 | `state_code` | 2 | Contractor, dealer, title, notary |
| `federal-and-intl-statutes-2026` | T2 | 14 | 15 | `statute_id` | 0 | U.S. federal & UK thresholds |
| `compliance-enforcement-2026` | T2 | 25 | 19 | `rule_id` | 0 | Deadlines & fines (ISO 3166) |
| `state-wc-2026` | T2–4 | 50 | 28 | `state_code` | 1 | Bureaus, DCBS & multiplier |
| `oregon-dcbs-wc-rate-ranking-2024` | T3 | 51 | 16 | `state_code` | 0 | Verbatim Oregon Report 440-2083 |
| `class-codes-2026` | T4 | 50 | 17 | `code` | 0 | Public class-code rate ranges |
| `naics-class-code-bridge-2026` | T4 | 46 | 9 | `naics_code`, `class_code` | 1 | Atomic 1NF NAICS↔Code bridge |
| **Core Total (11 Tables)** | **T1–4** | **1,075** | **239** | **100% Unique** | **9** | **22 SHA-256 Verified Files** |

*Table 1. Core relational inventory of CompBond Open Data v2026.12.7 (CompBond Schema 2.3.0).*

`scripts/validate_datasets.py` enforces six automated release gates: Draft 2020-12 JSON Schema verification, 100% CSV↔JSON cell/null parity, composite primary-key uniqueness (`["state_code", "period_label"]` preventing 2026 Q1/Q2 collisions) and 9-FK referential integrity, statutory/actuarial invariants (exact 52/12 monthly conversion, 5-state spendable set, `PPD <= TTD`, `min <= baseline <= max`, `DAFW <= DART <= TRC`, 35/11/4 bureau split), scholarly prose hygiene, and 22/22 SHA-256 verification (Table 2).

| Validation Metric | Scope | Verified Result (v2026.12.7) | Tier |
| :--- | :--- | :--- | :--- |
| Schema & SHA-256 Audit | 22 files · 9 FKs | 22/22 digests OK; 0 PK/FK/cell errors | All |
| Tier 4 vs. Tier 3 Concordance | $n = 50$ vs. DCBS 2024 | $r = 0.8269$ ($t_{\text{HC3}} = 7.15$, $p = 4.36\times 10^{-9}$); $\rho = 0.8472$ | T4–T3 |
| Exact-Cent Weekly TTD Caps | $n = 50$ states | $654.63 (MS) to $2,431.00 (IA); med $1,305.25 (3.71×) | T2 |
| 2026 Q2 SAWW Adequacy | $n = 50$ (bonus-free Q2) | Median 98.2% (mean 100.5%; GA 57.4% – IA 201.4%) | T2÷T1 |
| Spendable vs. Gross Base | 5 vs. 45 states | 125.6% vs. 97.7% (Mann–Whitney $U = 164.5$, $p_{\text{exact}} = 0.0947$, n.s.) | T2÷T1 |
| Actuarial Governance Split | 4 / 35 / 11 states | DCBS $0.99/$1.09/$1.30; Adeq. 111.6%/102.4%/90.5% | T1–T3 |
| QCEW Growth & Q1 Bonus | 51 jur. × 9 periods | 2019–25 +32.9% (4.85% CAGR); Q1 med +6.23% (NY +22.84%) | T1 |
| SOII 43-Leaf Safety Trend | 43 NAICS × 5 yrs | Panel FE $\beta = -0.1826$ TRC/yr ($p = 1.68\times 10^{-4}$; robust 2022–25) | T1 |
| Surety Mandate Asymmetry | 49 fixed-USD states | Dealer $50k vs. Contractor $15k (87.8% higher; $r = 0.1032$) | T2 |

*Table 2. Cross-table validation benchmarks reproduced directly via `replicate_paper1.py` (standard half-up rounding).*

Figure 2 visualizes two core diagnostics. Panel a audits concordance between Tier 4 `rate_multiplier` and Tier 3 Oregon DCBS CY 2024 rates ($n = 50$): Pearson $r = 0.8269$ ($R^2 = 0.6838$, MacKinnon–White HC3 $t = 7.15$, $p = 4.36\times 10^{-9}$; MacKinnon & White, 1985) and Spearman $\rho = 0.8472$, plotted with a 95% HC3 pointwise Student-$t$ band. This check is framed strictly as concordance rather than independent causal validation; econometric pricing models should use Tier 3 `oregon_dcbs_2024_index_usd`. Panel b joins Tier 2 exact-cent caps to bonus-free Tier 1 2026 Q2 SAWW: median adequacy is 98.2%, and while the 5 active spendable-earnings states average 125.6% (median 111.5%) versus 97.7% (median 98.0%) across 45 gross-AWW states (+27.9 pp), this descriptive difference does not reach 5% statistical significance given small $n = 5$ power and Iowa's 201.4% statutory outlier (two-sided Mann–Whitney $U = 164.5$, asymptotic $p = 0.0926$, exact permutation $p = 0.0947$; excluding Iowa: 106.7% vs. 97.7%, $p_{\text{exact}} = 0.2968$). Independent bureaus exhibit higher mean DCBS rates ($1.30, median $1.14) and lower adequacy (90.5%, median 94.1%) than NCCI ($1.09 / 102.4%) or monopolistic funds ($0.99 exact $0.9850 / 111.6%; Kruskal–Wallis $H = 3.391, p = 0.1835$).

![Figure 2. Tier 4–Tier 3 Pricing Concordance and 2026 Q2 Statutory Benefit Adequacy Across U.S. Regimes.](figures/fig2_cross_table_validation_adequacy_dcbs.png)

## 4. Missingness Transparency, Provenance Boundaries, and Limitations

Administrative panels require explicit missingness and nesting documentation (Figure 3). Under CIPSEA, BLS suppresses Private Construction (NAICS 23) wages and employment via `disclosure_code = "N"` whenever secondary disclosure threatens public-sector confidentiality, outputting literal `0` in raw CSV extracts. Our collector retains 100% All-Industry coverage (459/459) and 100% 2019–2024 Construction coverage (306/306), while coding all 40 suppressed cells (2025: 17; 2026 Q1: 14; 2026 Q2: 9) as explicit `null` with `construction_disclosure_suppressed = true` and preserving exact establishment counts. Similarly, `bls-soii-injury-rates-2021-2025` encodes its single BLS RSE-suppressed cell (NAICS 238320, 2022 DAFW) as `null`.

![Figure 3. Explicit CIPSEA Null Encoding (40 Cells) and Unified 46-NAICS BLS SOII Structure.](figures/fig3_missingness_cipsea_soii_coverage.png)

Analysts should note four boundaries: (1) **Documentation URIs:** 389 cells across 7 core tables store CompBond links (`canonical_url`, `contractor_url`, etc.) strictly as secondary documentation URIs alongside primary `.gov` sources; (2) **QCEW Seasonality:** 2019–2025 rows are annual averages whereas 2026 Q1/Q2 are quarterly (Q1 wages exceed 2025 means by +6.23% median and Q2 by +6.26%, depressing apparent adequacy by 8.5–19.4 pp in finance hubs); (3) **SOII Nesting & Leverage:** filter `is_leaf_industry = true` ($n = 43$) and join via `naics-class-code-bridge-2026` rather than the legacy display column `mapped_compbond_class_codes` (155/230 rows). While the 2021–2025 Panel FE injury decline ($\hat{\beta}_{\text{TRC}} = -0.1826$/yr, $p = 1.68\times 10^{-4}$) holds across 2022–2025 excluding healthcare ($\hat{\beta} = -0.1644$/yr, $p = 7.68\times 10^{-7}$), 2025 frequency–severity ($r = 0.3976, p_{\text{HC3}} = 0.0061, \rho = 0.3275$) is leverage-sensitive to Couriers (492: 8.5 TRC, 84.7% DART) and Air Transportation (481: 6.6 TRC, 84.8% DART)—falling to $r = 0.2068$ ($p_{\text{HC3}} = 0.2818$) without both—and warrants ratio-coupling caution (Kronmal, 1993); and (4) **Statutory Heterogeneity:** PPD caps interact with duration rules (e.g., CA $290/wk with life pensions at ≥70% PD), and contractor baselines span statewide-mandatory, optional net-worth alternative (NC $175,000), and municipal rules (within the 12 statewide-mandatory states, dealer-above-contractor asymmetry remains 83.3%, $50,000 vs. $15,000 median, $r = -0.1178$). Datasets serve research only, not legal or actuarial advice.

## 5. Reuse Potential and Reproducibility

Release v2026.12.7 enables four interdisciplinary research streams: (a) labor and social-insurance adequacy and Q1 seasonality bias; (b) occupational safety frequency–severity dynamics bridged to underwriting classes; (c) law-and-economics studies of commercial surety asymmetry (87.8% of fixed-USD states set dealer bonds above contractor bonds by 2.50× median, $r = 0.1032$); and (d) verifiable ground-truth benchmarks for regulatory NLP. Every statistic, table, and figure reproduces zero-dependency via `shasum -a 256 -c CHECKSUMS.sha256`, `python3 scripts/validate_datasets.py`, and `python3 papers/paper1-data-descriptor/replicate_paper1.py`; Tier 1 tables rebuild from live BLS servers via `node scripts/fetch_bls_*.mjs`.

## Declarations

**Data Availability & Licensing:** Permanently archived on Zenodo (Concept DOI [https://doi.org/10.5281/zenodo.24745495](https://doi.org/10.5281/zenodo.24745495)) and GitHub ([https://github.com/compbond/compbond-open-data](https://github.com/compbond/compbond-open-data)). Underlying U.S. federal statistics (17 U.S.C. § 105), enacted statutes (*Georgia v. Public.Resource.Org, Inc.*, 590 U.S. 255 [2020]), and Oregon agency reports reside in the public domain; CompBond's relational compilation, schemas, derived fields, documentation, and Tier 4 tables are licensed CC BY 4.0, and all code/scripts are dual-licensed MIT.

**Funding & Ethics:** No external funding or industry sponsorship was received. Only aggregated public statistics and enacted statutes were analyzed; no human-subjects data were collected.

**Competing Interests:** The author founded Prepflora Ltd (UK Company No. 17274007), operator of CompBond (`compbond.com`). All Tier 1–3 records derive exclusively from public `.gov`/`.gov.uk` sources and BLS APIs with zero proprietary carrier or NCCI manual data.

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
