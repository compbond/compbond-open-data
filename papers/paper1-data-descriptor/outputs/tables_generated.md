# Reproducible Tables for Paper 1 (v2026.12.7)

## Table 1. Core Relational Dataset Inventory (v2026.12.7, CompBond Schema 2.3.0)

| Table Name | Epistemic Tier | Rows | Cols | Primary Key | FKs | Primary Provenance |
| :--- | :--- | ---: | ---: | :--- | ---: | :--- |
| `class-codes-2026` | Tier 4 | 50 | 17 | `code` | 0 | Heuristic Public Benchmark Ranges |
| `state-wc-2026` | Mixed Tier 2/3/4 | 50 | 28 | `state_code` | 1 | Statutes (T2) + Oregon DCBS (T3) + Multiplier (T4) |
| `state-bonds-2026` | Tier 2 | 50 | 37 | `state_code` | 2 | Primary Statutory Codification (Surety/DMV) |
| `state-settlement-2026` | Tier 2 | 50 | 37 | `state_code` | 2 | Primary Statutory Codification (Exact-Cent) |
| `federal-and-intl-statutes-2026` | Tier 2 | 14 | 15 | `statute_id` | 0 | Primary Federal & UK Statutes (91 FR 45661) |
| `bls-saww-2026` | Tier 1 | 50 | 19 | `state_code` | 2 | Official Federal API (BLS QCEW 2026 Q2) |
| `panel-bls-qcew-2019-2026` | Tier 1 | 459 | 25 | `state_code, period_label` | 1 | Official Federal API (BLS QCEW) |
| `oregon-dcbs-wc-rate-ranking-2024` | Tier 3 | 51 | 16 | `state_code` | 0 | Verbatim Official Agency Report (440-2083) |
| `bls-soii-injury-rates-2021-2025` | Tier 1 | 230 | 17 | `naics_code, year` | 0 | Official Federal API (BLS SOII 46-NAICS) |
| `compliance-enforcement-2026` | Tier 2 | 25 | 19 | `rule_id` | 0 | Primary Statutory & Regulatory Deadlines |
| `naics-class-code-bridge-2026` | Tier 4 | 46 | 9 | `naics_code, class_code` | 1 | Atomic 1NF Many-to-Many Crosswalk Bridge |
| **Total (11 Core Tables)** | **Tiers 1–4** | **1,075** | **239** | **100% Unique** | **9** | **22 SHA-256 Verified CSV + JSON Files** |

## Table 2. Technical Validation & Cross-Table Empirical Benchmarks (v2026.12.7)

| Validation Dimension | Sample / Scope | Live Verified Result | Epistemic Tier |
| :--- | :--- | :--- | :--- |
| SHA-256 & Schema Audit | 22 files / 11 JSON Schemas | 22/22 digests OK; 0 PK/FK/type errors | All Tiers |
| Tier 4 vs. Tier 3 Concordance | $n = 50$ states (vs. Oregon DCBS 2024) | $r = 0.8269$, $\rho = 0.8472$ ($t_{\text{HC3}} = 7.15$) | Tier 4 vs. Tier 3 |
| Exact-Cent Weekly TTD Cap | $n = 50$ states (active 2026) | $654.63 (MS) to $2,431.00 (IA); median $1,305.25 (3.71×) | Tier 2 |
| 2026 Q2 SAWW Benefit Adequacy | $n = 50$ states (bonus-free Q2) | Median 98.2% (mean 100.5%; range 57.4% GA – 201.4% IA) | Tier 2 ÷ Tier 1 |
| Spendable vs. Gross Wage Base | 5 Spendable vs. 45 Gross states | 125.6% vs. 97.7% (Mann–Whitney $U = 164.5$, $p_{\text{exact}} = 0.0947$) | Tier 2 ÷ Tier 1 |
| Bureau Cost vs. Adequacy Split | 35 NCCI / 11 Indep. / 4 Monop. | DCBS $1.09/$1.30/$0.99; Adeq. 102.4%/90.5%/111.6% | Tier 2 + Tier 3 + Tier 1 |
| BLS QCEW Panel & CIPSEA Nulls | 51 jur. × 9 periods (459 rows) | 2019–2025 CAGR 4.85%/yr (+32.9%); 40 CIPSEA cells coded `null` | Tier 1 |
| BLS Q1 Bonus Distortion | 51 jur. (2026 Q1 vs. 2025 / Q2) | Median +6.23% vs. 2025 (+6.26% vs. Q2); peak NY +22.84% | Tier 1 |
| BLS SOII 43-Leaf Injury Trend | 43 leaf NAICS × 5 yrs (215 rows) | Panel FE $\beta = -0.1826$ TRC/yr ($p = 1.68e-04$); 1 RSE cell `null` | Tier 1 |
| BLS SOII 2025 Freq–Severity | 43 leaf industries (2025) | $r = 0.3976$ ($p_{\text{HC3}} = 0.0061$, $\rho = 0.3275$; leverage-sensitive) | Tier 1 |
| Commercial Surety Asymmetry | 49 fixed-USD states (DE = 6% pct) | Dealer med $50,000 vs. Contractor $15,000 (87.8% higher; $r = 0.1032$) | Tier 2 |

## Table 3. Statutory Actuarial Governance Comparison ($n = 50$ U.S. States)

| Actuarial Governance Regime | States | Mean Oregon DCBS 2024 ($/$100) | Median DCBS ($/$100) | Mean 2026 Exact TTD ($/wk) | Mean 2026 Q2 Adequacy (%) | Median Q2 Adequacy (%) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Monopolistic State Fund | 4 | $0.99 | $1.02 | $1,623.83 | 111.6% | 112.1% |
| NCCI | 35 | $1.09 | $1.09 | $1,371.67 | 102.4% | 98.3% |
| Independent Bureau | 11 | $1.30 | $1.14 | $1,372.96 | 90.5% | 94.1% |
| **All 50 U.S. States** | **50** | **$1.13** | **$1.10** | **$1,392.13** | **100.5%** | **98.2%** |

## Table 4. Complete BLS QCEW CIPSEA Complementary Disclosure Suppression Ledger (40 Cells)

| Period | Disclosed Jur. | Suppressed Jur. | Suppressed Jurisdictions (`disclosure_code = "N"`) |
| :--- | ---: | ---: | :--- |
| `2019` | 51 / 51 | 0 | None (100% disclosed) |
| `2020` | 51 / 51 | 0 | None (100% disclosed) |
| `2021` | 51 / 51 | 0 | None (100% disclosed) |
| `2022` | 51 / 51 | 0 | None (100% disclosed) |
| `2023` | 51 / 51 | 0 | None (100% disclosed) |
| `2024` | 51 / 51 | 0 | None (100% disclosed) |
| `2025` | 34 / 51 | 17 | AK, AR, CT, DC, DE, IN, LA, MA, ME, MO, NC, RI, SC, SD, UT, VT, WI |
| `2026 Q1` | 37 / 51 | 14 | AK, AL, CT, DC, DE, IN, KS, MA, NC, PA, RI, SD, UT, VT |
| `2026 Q2` | 42 / 51 | 9 | AK, AR, DC, DE, MA, RI, SD, VT, WA |
