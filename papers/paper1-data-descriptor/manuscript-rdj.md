# A Relational Dataset of U.S. State Workers' Compensation Statutes, Commercial Surety Mandates, BLS QCEW Wages, and National Industry Injury Rates (2019–2026)

**Author:** Shuo Yang (ORCID: [0009-0006-5709-4716](https://orcid.org/0009-0006-5709-4716))  
**Affiliation:** Independent Researcher & Managing Editor, CompBond Research Desk, Prepflora Ltd (UK Company No. 17274007), London, United Kingdom  
**Correspondence:** research@compbond.com  
**Date:** December 6, 2026  

---

## Abstract

Empirical analysis of U.S. mandated financial-responsibility and statutory risk-transfer regimes—state workers' compensation schedules and commercial surety mandates—is constrained by pronounced subnational regulatory fragmentation across 50 states, three actuarial governance models (35 NCCI, 11 independent bureaus, 4 monopolistic funds), and over 150 licensing boards. This paper documents **CompBond Open Data v2026.12.7** (Schema 2.3.0), a FAIR-compliant relational dataset of 11 core CSV/JSON tables (1,075 rows, 239 fields, 9 foreign keys, 22 SHA-256 verified files) archived on Zenodo (CC BY 4.0 data compilation; MIT code). Tables are stratified across four epistemic tiers separating Tier 1 U.S. Bureau of Labor Statistics (BLS) QCEW (51 jurisdictions × 9 periods, 2019–2026 Q2) and national 46-NAICS SOII (2021–2025) panels rebuilt via zero-key API collectors; Tier 2 primary 2026 statutes (exact-cent 52/12 caps, 5 spendable vs. 45 gross wage bases, surety bounds); Tier 3 verbatim Oregon DCBS CY 2024 rankings (Report 440-2083); and Tier 4 author-curated editorial class-code priors plus an atomic 1NF bridge (46 pairs). Explicit `null` encoding of 40 CIPSEA cells, two-sided seasonality diagnostics, and bridge-attrition audits enable transparent reuse.

**Keywords:** workers' compensation; commercial surety bonds; financial responsibility; FAIR open data; BLS QCEW; occupational injury statistics  
**JEL Classification:** C81, G22, J28, K23

---

## Repository Overview

| Metadata Field | Specification |
| :--- | :--- |
| **Repository** | Zenodo Archive & GitHub (`compbond/compbond-open-data`) |
| **Persistent DOI** | Concept DOI: [10.5281/zenodo.24745495](https://doi.org/10.5281/zenodo.24745495) (v2026.12.7: [10.5281/zenodo.24917465](https://doi.org/10.5281/zenodo.24917465)) |
| **Release & Schema** | December 6, 2026 · v2026.12.7 (Frictionless Data Package v2 · CompBond Schema 2.3.0) |
| **Format & Scale** | 11 core CSV/JSON pairs (22 files; 1,075 rows; 239 fields) + 11 Draft 2020-12 Schemas + 2 verticals (791×91, 168×106) |
| **Coverage** | 50 U.S. states (Tier 2) + DC (Tiers 1/3), federal & UK statutes; 2019–2026 Q2 (QCEW), 2021–2025 national (SOII) |
| **License & Code** | Data: CC BY 4.0 (government works public domain); Code: MIT · `CHECKSUMS.sha256`, `validate_datasets.py`, `replicate_paper1.py` |

---

## 1. Introduction and Research Context

In decentralized markets, workers' compensation insurance and commercial surety bonds function as mandated financial-responsibility and statutory risk-transfer instruments mitigating asymmetric information and the judgment-proof problem (Shavell, 1986). U.S. workers' compensation ceilings, waiting periods, permanent partial disability (PPD) schedules, and coverage rules vary across 50 states under three actuarial regimes: 35 NCCI states, 11 independent bureaus, and 4 monopolistic funds (ND, OH, WA, WY). Commercial surety mandates—contractor licensing, auto dealerships, Department of Motor Vehicles (DMV) bonded titles, and notaries—span over 150 agencies.

Labor and law-and-economics scholarship documents how benefit ceilings shape claim incidence, injury duration, and wage pass-through (Bronchetti & McInerney, 2012; Gruber & Krueger, 1991; Guo & Burton, 2010; Krueger, 1990; Meyer et al., 1995), benchmarks state caps against the 1972 National Commission Recommendation R3.8 standard of ≥100% of the Statewide Average Weekly Wage (SAWW) (National Commission on State Workmen's Compensation Laws, 1972), evaluates occupational licensing barriers (Kleiner, 2000), and examines injury underreporting (Boden & Ozonoff, 2008; Ruser, 2008). Yet cross-state empirical work faces operational friction: statutory bulletins appear as unstructured PDFs; raw federal wage extracts encode privacy suppressions as zeros and display two-sided quarterly seasonality; and NAICS injury statistics lack open crosswalks to underwriting class codes. Authoritative benchmarks such as National Academy of Social Insurance reports (Murphy & Welch, 2026) and Oregon's rate ranking (Oregon Department of Consumer and Business Services, 2024) are not distributed as relational packages linking federal wage and safety panels to exact-cent 2026 statutes and surety mandates.

**CompBond Open Data v2026.12.7** (Yang & CompBond Research Desk, 2026) addresses these constraints via a FAIR-compliant (Wilkinson et al., 2016) relational dataset grounded in tidy normalization (Codd, 1970; Wickham, 2014) and datasheet provenance (Gebru et al., 2021), archived on Zenodo with zero-dependency verification code.

## 2. Four-Tier Epistemic Taxonomy and Compilation Methods

To prevent conflating federal statistics, primary legal texts, agency rankings, and editorial priors, v2026.12.7 partitions all 11 core tables across a **four-tier epistemic taxonomy** (Figure 1).

![Figure 1. Four-Tier Epistemic Taxonomy and Harmonized Relational Schema of CompBond Open Data v2026.12.7.](figures/fig1_relational_er_epistemic_architecture.png)

**Tier 1 (Official Federal APIs):** Rebuilt via zero-key Node.js collectors in `scripts/`. `fetch_bls_qcew_panel.mjs` queries the BLS QCEW CSV API (U.S. Bureau of Labor Statistics, 2026a) across 51 jurisdictions (50 states + DC) and nine periods (2019–2025 annual, 2026 Q1 Rev. 1, 2026 Q2) for Total Covered (`industry_code = 10`) and Private Construction (`23`), emitting `panel-bls-qcew-2019-2026` (459 rows) and joining 2026 Q2 SAWW to exact-cent caps in `bls-saww-2026` (50 rows; `canonical_url` is a secondary documentation URI, not a BLS field). `fetch_bls_soii_rates.mjs` queries BLS SOII API v1 (U.S. Bureau of Labor Statistics, 2026b) for 2021–2025 national private-industry TRC, DART, and DAFW rates per 100 FTE across 46 NAICS industries (230 rows), tagging 43 leaf series (`is_leaf_industry = true`) separately from 3 parent aggregates (000000, 238, 2381).

**Tier 2 (Primary Statutory Codifications):** Compiled from active 2026 state workers' compensation bulletins, surety statutes, federal rules (through 91 FR 45661), and UK statutes on a semi-annual reset cycle (Jan 1/Jul 1/Oct 1). Four rules govern standardization: (1) exact published cents (`max_weekly_ttd_exact_usd`, `max_weekly_ppd_exact_usd`), converting all four monthly-cap states (`is_monthly_converted = true`) via exact $\operatorname{round}_2(\text{Monthly} \div (52/12))$ (AZ $943.23, NV $1,313.49, WA $2,303.31, WY $1,297.00/wk; PPD $864.67) and computing extremity caps from exact cents (NY 312-week arm = $399,828.00); (2) `wage_base_type` separating 5 active spendable after-tax states (AK, CT, IA, ME, MI; 75%–80%) from 45 gross-AWW states (including RI at 62% gross post-2022 repeal under R.I. Gen. Laws § 28-33-17, 60% MA/NH/WA, 67% ID, 70% NJ/OK/TX); (3) separating 49 fixed-USD contractor states (`min <= baseline <= max`, NC $175,000) from Delaware's 6% bond (`is_percentage_based_bond = true`, bounds `null`) and coding `contractor_board_url = null` in 7 municipal-only states (CO, IN, KY, MO, NY, OH, WY); and (4) separating `iso_3166_1` (US, GB) from nullable subdivision `iso_3166_2` (13 state vs. 12 federal/UK `null`) in `compliance-enforcement-2026`.

**Tier 3 (Official Agency Benchmark):** `oregon-dcbs-wc-rate-ranking-2024` transcribes Table 1 (pp. 11–12) of Oregon DCBS Report 440-2083 (Oregon Department of Consumer and Business Services, 2024), benchmarking 51 jurisdictions on a constant 50-class Oregon payroll mix as of January 1, 2024 ($0.50 ND to $2.52 HI; median $1.09/$100 payroll), joined 1:1 into `state-wc-2026`.

**Tier 4 (Editorial Market-Range Priors and Atomic 1NF Bridge):** `class-codes-2026` (50 codes; median midpoint $5.13, range $0.22–$22.15) and `state-wc-2026.rate_multiplier` are author-curated editorial priors synthesized from public filings without copyrighted NCCI manuals; they are not algorithmically reproducible from raw filings and should not serve as causal pricing variables. `naics-class-code-bridge-2026` decomposes 46 atomic (`naics_code`, `class_code`) pairs linking 32 NAICS industries to 31 class codes (22 `direct_trade_match`, 24 `sector_alignment`).

## 3. Schema Architecture and Technical Validation

All 11 core tables ship as byte-synchronized UTF-8 CSV/JSON pairs (22 files), governed by 11 Draft 2020-12 JSON Schemas (`additionalProperties: false`, `schema_version = "2.3.0"`), Frictionless Data Package v2 metadata (`datapackage.json`; Open Knowledge Foundation, 2024), and `CHECKSUMS.sha256`. State tables join on 2-digit FIPS (`state_fips`), postal codes (`state_code`), and Census Regions/Divisions (Table 1). Two derived verticals (`kaggle-verticals/`: 791×91 safety; 168×106 surety/DMV) extend the same core.

| Table Name | Tier | Rows | Cols | Primary Key | FKs | Scope |
| :--- | :--- | ---: | ---: | :--- | ---: | :--- |
| `panel-bls-qcew-2019-2026` | T1 | 459 | 25 | `state_code`, `period_label` | 1 | 51 jur. × 9 periods QCEW |
| `bls-saww-2026` | T1 | 50 | 19 | `state_code` | 2 | 2026 Q2 SAWW & cap ratio |
| `bls-soii-injury-rates-2021-2025` | T1 | 230 | 17 | `naics_code`, `year` | 0 | 46 NAICS × 5 yrs national SOII |
| `state-settlement-2026` | T2 | 50 | 37 | `state_code` | 2 | Exact-cent 52/12 TTD/PPD |
| `state-bonds-2026` | T2 | 50 | 37 | `state_code` | 2 | Contractor, dealer, title, notary |
| `federal-and-intl-statutes-2026` | T2 | 14 | 15 | `statute_id` | 0 | U.S. federal & UK thresholds |
| `compliance-enforcement-2026` | T2 | 25 | 19 | `rule_id` | 0 | Deadlines & fines (ISO 3166) |
| `state-wc-2026` | T2–4 | 50 | 28 | `state_code` | 1 | Bureaus, DCBS & editorial prior |
| `oregon-dcbs-wc-rate-ranking-2024` | T3 | 51 | 16 | `state_code` | 0 | Verbatim Oregon Report 440-2083 |
| `class-codes-2026` | T4 | 50 | 17 | `code` | 0 | Editorial class-code priors |
| `naics-class-code-bridge-2026` | T4 | 46 | 9 | `naics_code`, `class_code` | 1 | Atomic 1NF NAICS↔Code bridge |
| **Core Total (11 Tables)** | **T1–4** | **1,075** | **239** | **100% Unique** | **9** | **22 SHA-256 Verified Files** |

*Table 1. Core relational inventory of CompBond Open Data v2026.12.7 (CompBond Schema 2.3.0).*

`scripts/validate_datasets.py` enforces six release gates: JSON Schema validation, 100% CSV↔JSON parity, composite PK uniqueness (`["state_code", "period_label"]`) and 9-FK integrity, statutory/actuarial invariants (52/12 conversion, 5-state spendable set, `PPD <= TTD`, `min <= baseline <= max`, `DAFW <= DART <= TRC`, 35/11/4 bureaus), prose hygiene, and 22/22 SHA-256 verification (Table 2).

| Validation Metric | Scope | Verified Result (v2026.12.7) | Tier |
| :--- | :--- | :--- | :--- |
| Schema & SHA-256 Audit | 22 files · 9 FKs | 22/22 digests OK; 0 PK/FK/cell errors | All |
| Tier 4 vs. Tier 3 Concordance | $n = 50$ vs. DCBS 2024 | $r = 0.8269$ ($t_{\text{HC3}} = 7.15$, $p = 4.36\times 10^{-9}$); $\rho = 0.8472$ | T4–T3 |
| Exact-Cent Weekly TTD Caps | $n = 50$ states | $654.63 (MS) to $2,431.00 (IA); med $1,305.25 (3.71×) | T2 |
| Cap-to-SAWW (4 Denominators) | $n = 50$ states | Med: Q1 91.8%, 2025 97.9%, Q2 98.2%, Ann26 95.0% (R3.8: 14/20/21/15) | T2÷T1 |
| Spendable vs. Gross Base (Q2) | 5 vs. 45 states | 125.6% vs. 97.7% (Mann–Whitney $U = 164.5$, $p_{\text{exact}} = 0.0947$, n.s.) | T2÷T1 |
| Actuarial Governance Split | 4 / 35 / 11 states | DCBS $0.99/$1.09/$1.30; Q2 Cap/SAWW 111.6%/102.4%/90.5% | T1–T3 |
| QCEW Two-Sided Seasonality | 51 jur. × 9 periods | Q1 +6.23% vs. 2025; Q2 −0.30% (30/51 lower); Q2 +4.08 pp vs. Ann26 | T1 |
| SOII 43-Leaf Safety Trend | 43 NAICS × 5 yrs | Panel FE $\beta = -0.1826$ TRC/yr ($p = 1.68\times 10^{-4}$; robust 2022–25) | T1 |
| Surety Mandate Asymmetry | 49 fixed-USD states | Dealer $50k vs. Contractor $15k (87.8% higher; $r = 0.1032$) | T2 |

*Table 2. Cross-table validation benchmarks reproduced via `replicate_paper1.py` (standard half-up rounding).*

Figure 2 shows two diagnostics. Panel a evaluates concordance between Tier 4 `rate_multiplier` and Tier 3 Oregon DCBS CY 2024 rates ($n = 50$): $r = 0.8269$ ($R^2 = 0.6838$, HC3 $t = 7.15$, $p = 4.36\times 10^{-9}$; MacKinnon & White, 1985), $\rho = 0.8472$, with a 95% HC3 pointwise Student-$t$ band; causal pricing models should use Tier 3 `oregon_dcbs_2024_index_usd`. Panel b plots **statutory TTD cap-to-SAWW ratios** (2026 Q2) against the 1972 R3.8 100% benchmark (median 98.2%, GA 57.4%–IA 201.4%). This ratio measures *ceiling headroom*, not median-worker replacement: at 66.67% gross AWW, the cap binds a 1.00× SAWW earner in only three gross states vs. 2025 annual SAWW (GA 0.855×, MS 0.959×, DE 0.992×; NY 1.000×; GA/MS/AZ vs. Q2). Because IRC § 104(a)(1) exempts indemnity from income tax, 66.67% gross approximates 80%–85% after-tax earnings—comparable to spendable rates (75%–80%). The non-significant gap between 5 spendable states (mean 125.6%, median 111.5%, $p_{\text{exact}} = 0.0947$) and 45 gross states (97.7%, median 98.0%) reflects Iowa's 200% SAWW statutory ceiling rather than spendable mechanics (excl. IA: 106.7%, median 108.2%, $p_{\text{exact}} = 0.2968$; MI caps at 90%). Independent bureaus show higher mean DCBS rates ($1.30) and lower Q2 cap ratios (90.5%) than NCCI ($1.09 / 102.4%) or monopolistic funds ($0.99 / 111.6%; Kruskal–Wallis $H = 3.391, p = 0.1835$).

![Figure 2. Tier 4–Tier 3 Pricing Concordance and 2026 Q2 Statutory TTD Cap-to-SAWW Ratios Across U.S. Regimes.](figures/fig2_cross_table_validation_adequacy_dcbs.png)

## 4. Missingness, Seasonality, Coverage Boundaries, and Limitations

Under CIPSEA, BLS suppresses Private Construction (NAICS 23) cells via `disclosure_code = "N"`, outputting literal `0` in raw extracts (Figure 3). Our collector preserves 100% All-Industry (459/459) and 2019–2024 Construction (306/306) disclosure while coding all 40 suppressed cells (2025: 17; 2026 Q1: 14; 2026 Q2: 9) as `null` (`construction_disclosure_suppressed = true`). Suppression reflects strong **size selection (non-MCAR)**: the 7 jurisdictions suppressed across all three periods (AK, DC, DE, MA, RI, SD, VT) have 2024 median covered employment of 477,336 vs. 2,381,354 across 30 never-suppressed states (~5× larger), warning against unweighted complete-case regressions. In SOII, 1 RSE-suppressed cell (NAICS 238320, 2022 DAFW) is coded `null`.

![Figure 3. Explicit CIPSEA Null Encoding (40 Cells) and Unified 46-NAICS National BLS SOII Structure.](figures/fig3_missingness_cipsea_soii_coverage.png)

Five boundaries govern reuse: (1) **Two-Sided Quarterly Seasonality:** Single-quarter denominators introduce opposite biases. While 2026 Q1 bonus spikes (+6.23% median vs. 2025; NY +22.84%) depress cap-to-SAWW ratios (median 91.8%; 14/50 ≥100%), 2026 Q2 omits Q1/Q4 bonuses and reflects seasonal hiring, falling below 2025 annual SAWW in 30/51 jurisdictions (median −0.30%; NY −4.58%, DC −3.63%, CT −3.14%) despite +4.00% YoY growth. Relative to trend-annualized 2026 SAWW ($\text{2025 Annual} \times [1 + \text{Q2 YoY}]$), 2026 Q2 **overstates** ratios in 49/50 states (median +4.08 pp; IA +10.88, CT +7.85, IL +7.69 pp), inflating R3.8 compliance from 15/50 to 21/50 states (CT, MA, MD, MO, UT, WY cross 100% solely from Q2 seasonality). Prefer annual or four-quarter rolling SAWW; (2) **SOII Nesting, Leverage, and Bridge Attrition:** Filter `is_leaf_industry = true` ($n = 43$) and join via `naics-class-code-bridge-2026`, noting inner-join attrition: 13/43 (30.2%) leaf industries lack bridge entries (all 8 manufacturing series 311–336, plus 221, 481, 485, 562, 6221), 19/50 (38.0%) class codes lack SOII links, and filtering to `direct_trade_match` drops 25/43 (58.1%) leaf industries. The 2021–2025 Panel FE decline ($\hat{\beta}_{\text{TRC}} = -0.1826$/yr, $p = 1.68\times 10^{-4}$) holds for 2022–2025 excl. healthcare ($\hat{\beta} = -0.1644$, $p = 7.68\times 10^{-7}$), whereas 2025 frequency–severity ($r = 0.3976, p_{\text{HC3}} = 0.0061$) depends on NAICS 492/481 ($r = 0.2068, p_{\text{HC3}} = 0.2818$ without both) and requires ratio-coupling caution (Kronmal, 1993); (3) **Scope & Timing:** DC appears in Tiers 1/3 ($n = 51$) but not Tier 2 ($n = 50$); reference windows span Jan 1, 2024 (DCBS), 2021–2025 (SOII), and 8 effective periods in `state-settlement-2026` (29 states effective ≥July 1, 2026); (4) **Institutional Heterogeneity:** Private workers' compensation is optional in TX/SD, 13 states exempt firms under 3–5 workers, PPD caps interact with duration/life-pension rules, and descriptive dealer-over-contractor surety asymmetry (87.8% across 49 fixed-USD states; 83.3% within 12 `Statewide` states) requires controlling for substitute instruments (CGL insurance, AZ/MN/NV recovery funds, mechanics' liens, statutory vintage) and intentional-fraud risk before causal claims; and (5) **URIs & Non-Advisory Scope:** 389 cells across 7 core tables store CompBond documentation URIs alongside `.gov` links; data serve research only.

## 5. Reuse Potential and Reproducibility

Release v2026.12.7 supports research on (a) statutory cap-to-SAWW measurement and two-sided quarterly seasonality; (b) national occupational injury dynamics linked to underwriting classes; (c) law-and-economics analyses of commercial surety and financial-responsibility mandates; and (d) regulatory-NLP benchmarks. All statistics, tables, and figures reproduce zero-dependency via `shasum -a 256 -c CHECKSUMS.sha256`, `python3 scripts/validate_datasets.py`, and `python3 papers/paper1-data-descriptor/replicate_paper1.py`; Tier 1 tables rebuild live via `node scripts/fetch_bls_*.mjs`.

## Declarations

**Data Availability & Licensing:** Archived on Zenodo (Concept DOI [https://doi.org/10.5281/zenodo.24745495](https://doi.org/10.5281/zenodo.24745495)) and GitHub ([https://github.com/compbond/compbond-open-data](https://github.com/compbond/compbond-open-data)). U.S. federal statistics (17 U.S.C. § 105), enacted statutes (*Georgia v. Public.Resource.Org, Inc.*, 590 U.S. 255 [2020]), and Oregon agency reports reside in the public domain; CompBond's compilation, schemas, derived fields, documentation, and Tier 4 tables are licensed CC BY 4.0, and all code/scripts are licensed MIT.

**Funding & Ethics:** No external funding or industry sponsorship was received. Only aggregated public statistics and enacted statutes were analyzed; no human-subjects data were collected.

**Competing Interests:** The author founded Prepflora Ltd (UK Company No. 17274007), operator of CompBond (`compbond.com`). All Tier 1–3 records derive exclusively from public `.gov`/`.gov.uk` sources and BLS APIs with zero proprietary carrier or NCCI manual data.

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
