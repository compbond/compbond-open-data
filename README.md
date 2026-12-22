# CompBond Open Data — 2026 US Workers' Compensation, Surety Bond, Longitudinal BLS & Oregon DCBS Datasets

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24745495.svg)](https://doi.org/10.5281/zenodo.24745495)
[![Zenodo Community](https://img.shields.io/badge/Zenodo-Community%20(6%20DOIs)-1682D4.svg)](https://zenodo.org/communities/compbond)
[![PyPI](https://img.shields.io/badge/PyPI-compbond--data-3775A9.svg)](https://pypi.org/project/compbond-data/)
[![npm](https://img.shields.io/badge/npm-compbond--mcp-CB3837.svg)](https://www.npmjs.com/package/compbond-mcp)
[![Wellknown](https://wellknown.network/agents/compbond-us-workers-comp-surety-data/badge.svg)](https://wellknown.network/agents/compbond-us-workers-comp-surety-data)
[![Hugging Face](https://img.shields.io/badge/Hugging%20Face-Datasets-FFD21E.svg)](https://huggingface.co/datasets/compbond/us-workers-comp-surety-open-data)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-emerald.svg)](https://creativecommons.org/licenses/by/4.0/)
[![Release](https://img.shields.io/badge/Release-v2026.12.8-0f2942.svg)](https://github.com/compbond/compbond-open-data/releases)
[![Schema](https://img.shields.io/badge/JSON%20Schema-Draft%202020--12-blue.svg)](schemas/)
[![Frictionless Data Package](https://img.shields.io/badge/Frictionless-Data%20Package-orange.svg)](datapackage.json)
[![SHA-256](https://img.shields.io/badge/SHA--256-22%20Files%20Verified-16a34a.svg)](CHECKSUMS.sha256)
[![FAIR Compliant](https://img.shields.io/badge/FAIR-Findable%20%7C%20Accessible%20%7C%20Interoperable%20%7C%20Reusable-teal.svg)](METHODOLOGY.md)

Open, FAIR-compliant **Relational** empirical datasets spanning **11 tables and 1075 observations** across US workers' compensation, commercial surety bonding, longitudinal labor-market payroll exposure (through **BLS QCEW 2026 Q2**), external government premium rate rankings, **46-NAICS** national occupational injury incidence, an atomic **1NF NAICS-to-class-code bridge table**, and 2026 statutory enforcement deadlines & penalty schedules — maintained by [**CompBond**](https://compbond.com) (published by Prepflora Ltd, UK Company No. [17274007](https://find-and-update.company-information.service.gov.uk/company/17274007)).

Every state and jurisdiction table includes **US Census 2-digit FIPS codes (`state_fips`)**, **ISO 3166-1 / ISO 3166-2 identifiers** (`iso_3166_2` strictly `null` on federal/UK-wide rows), and **US Census Regions & Divisions** (including District of Columbia `DC`, FIPS `"11"`, in our 51-jurisdiction panels) for direct econometric and geospatial joins with BLS, Census, ACS, NAIC, and FRED datasets. All **11 tables (22 CSV + JSON files)** enforce **100% CSV ↔ JSON column, type, null, and cell parity**, verified by our zero-dependency audit suite ([`scripts/validate_datasets.py`](scripts/validate_datasets.py)) and cryptographic manifest ([`CHECKSUMS.sha256`](CHECKSUMS.sha256)).

> **Permanent Archival DOI (Zenodo / DataCite):** [`10.5281/zenodo.24745495`](https://doi.org/10.5281/zenodo.24745495) (Concept DOI — always resolves to latest release; `v2026.12.8` Version DOI: [`10.5281/zenodo.25237271`](https://doi.org/10.5281/zenodo.25237271)) · **Figshare Mirror:** [`10.6084/m9.figshare.35316082`](https://doi.org/10.6084/m9.figshare.35316082) · **Zenodo Community (6 DOIs):** [zenodo.org/communities/compbond](https://zenodo.org/communities/compbond)  
> **Official Packages & Mirrors:** **PyPI** [`pip install compbond-data`](https://pypi.org/project/compbond-data/) · **npm** [`npx -y compbond-mcp`](https://www.npmjs.com/package/compbond-mcp) · **Hugging Face** [`compbond/us-workers-comp-surety-open-data`](https://huggingface.co/datasets/compbond/us-workers-comp-surety-open-data) · **SourceForge** [`compbond-open-data`](https://sourceforge.net/projects/compbond-open-data/) · **Kaggle** [`kaggle.com/compbond`](https://www.kaggle.com/compbond)  
> **Secondary Documentation Portal:** [https://compbond.com/open-data](https://compbond.com/open-data) · **Hosted Read-Only MCP:** `https://compbond.com/api/mcp` (`com.compbond/us-wc-surety` · [Glama Verified](https://glama.ai/mcp/connectors/com.compbond/us-wc-surety)) · **OpenAPI 3.1:** [`/openapi.json`](https://compbond.com/openapi.json)  
> **2026 50-State Cost Index Study:** [https://compbond.com/reports/2026-us-workers-comp-surety-index](https://compbond.com/reports/2026-us-workers-comp-surety-index)  
> **Variable Dictionary:** [`CODEBOOK.md`](CODEBOOK.md) · **Data Descriptor:** [`METHODOLOGY.md`](METHODOLOGY.md) · **Working Papers (3):** [`Paper 1`](papers/paper1-data-descriptor/) · [`Paper A (WA Surety IO)`](papers/paper4-surety-asymmetry/) · [`Paper B (50-State Architecture)`](papers/paper5-statutory-surety-architecture/) · **Version History:** [`CHANGELOG.md`](CHANGELOG.md)

---

## Dataset Inventory (`v2026.12.8` · Schema `2.3.0` · Verified `2026-12-15`)

| # | Dataset | Rows | Columns | Epistemic Tier & Provenance | CSV | JSON | JSON Schema |
| --- | --- | ---: | ---: | --- | --- | --- | --- |
| 1 | **50 Core Workers' Comp Class Codes** (`class-codes-2026`) | 50 | 17 | **Tier 4** (`public_benchmark_range`) | [`CSV`](data/class-codes-2026.csv) | [`JSON`](data/class-codes-2026.json) | [`Schema`](schemas/class-codes-2026.schema.json) |
| 2 | **50-State WC Bureaus, Statutes & Oregon DCBS Benchmarks** (`state-wc-2026`) | 50 | 28 | **Mixed Tier 2/3/4** (`statutory_exact` + `oregon_dcbs_official` + heuristic index) | [`CSV`](data/state-wc-2026.csv) | [`JSON`](data/state-wc-2026.json) | [`Schema`](schemas/state-wc-2026.schema.json) |
| 3 | **50-State Surety Bond Statutory Limits & Numeric Bounds** (`state-bonds-2026`) | 50 | 37 | **Tier 2** (`statutory_exact`, percentage flag & nullable municipal URLs) | [`CSV`](data/state-bonds-2026.csv) | [`JSON`](data/state-bonds-2026.json) | [`Schema`](schemas/state-bonds-2026.schema.json) |
| 4 | **50-State Active 2026 Exact-Cent TTD/PPD Caps & PPD Regimes** (`state-settlement-2026`) | 50 | 40 | **Tier 2** (`statutory_exact`, `ppd_regime_type`, `statutory_arm_cap_usd`, strict `null` scheduled weeks for 14 non-scheduled states) | [`CSV`](data/state-settlement-2026.csv) | [`JSON`](data/state-settlement-2026.json) | [`Schema`](schemas/state-settlement-2026.schema.json) |
| 5 | **US Federal & UK Statutory Thresholds** (`federal-and-intl-statutes-2026`) | 14 | 15 | **Tier 2** (`statutory_exact`, updated through `91 FR 45661`) | [`CSV`](data/federal-and-intl-statutes-2026.csv) | [`JSON`](data/federal-and-intl-statutes-2026.json) | [`Schema`](schemas/federal-and-intl-statutes-2026.schema.json) |
| 6 | **50-State Official BLS QCEW SAWW & TTD Adequacy** (`bls-saww-2026`) | 50 | 19 | **Tier 1** (`bls_official_qcew` `2026 Q2`, exact-cent TTD) | [`CSV`](data/bls-saww-2026.csv) | [`JSON`](data/bls-saww-2026.json) | [`Schema`](schemas/bls-saww-2026.schema.json) |
| 7 | **2019–2026 Q2 51-Jurisdiction BLS QCEW Longitudinal Panel** (`panel-bls-qcew-2019-2026`) | 459 | 25 | **Tier 1** (`bls_official_qcew`, 51 × 9 · CIPSEA-Clean) | [`CSV`](data/panel-bls-qcew-2019-2026.csv) | [`JSON`](data/panel-bls-qcew-2019-2026.json) | [`Schema`](schemas/panel-bls-qcew-2019-2026.schema.json) |
| 8 | **Oregon DCBS CY 2024 Official Premium Rate Ranking** (`oregon-dcbs-wc-rate-ranking-2024`) | 51 | 16 | **Tier 3** (`oregon_dcbs_official`, Report `440-2083`) | [`CSV`](data/oregon-dcbs-wc-rate-ranking-2024.csv) | [`JSON`](data/oregon-dcbs-wc-rate-ranking-2024.json) | [`Schema`](schemas/oregon-dcbs-wc-rate-ranking-2024.schema.json) |
| 9 | **BLS SOII 2021–2025 Occupational Injury Incidence Panel** (`bls-soii-injury-rates-2021-2025`) | 230 | 17 | **Tier 1** (`bls_official_soii`, **46 NAICS × 5 Yrs** · 43 Leaf) | [`CSV`](data/bls-soii-injury-rates-2021-2025.csv) | [`JSON`](data/bls-soii-injury-rates-2021-2025.json) | [`Schema`](schemas/bls-soii-injury-rates-2021-2025.schema.json) |
| 10 | **2026 Compliance Enforcement Deadlines & Penalty Rules** (`compliance-enforcement-2026`) | 25 | 19 | **Tier 2** (`statutory_exact` + `regulatory_rule`, ISO 3166-1/2) | [`CSV`](data/compliance-enforcement-2026.csv) | [`JSON`](data/compliance-enforcement-2026.json) | [`Schema`](schemas/compliance-enforcement-2026.schema.json) |
| 11 | **Atomic NAICS-to-Class-Code Crosswalk Bridge** (`naics-class-code-bridge-2026`) | 46 | 9 | **Tier 4** (`heuristic_crosswalk`, atomic 1NF dual-FK bridge) | [`CSV`](data/naics-class-code-bridge-2026.csv) | [`JSON`](data/naics-class-code-bridge-2026.json) | [`Schema`](schemas/naics-class-code-bridge-2026.schema.json) |

All **22 data files** (totaling **1075 observations**) are cryptographically fingerprinted in [`CHECKSUMS.sha256`](CHECKSUMS.sha256) and declared with verified primary keys and foreign keys in [`datapackage.json`](datapackage.json). Identical byte-for-byte mirrors and live official `.gov` API feeds (`/api/live/federal-pulse`, `/api/live/fmcsa-bond`, `/api/live/tx-wc-employer`, `/api/live/wa-contractor-bond`) are served at `https://compbond.com/data/`.

---

## Working Paper Series & AEA-Compliant Replication Packages (3 Papers)

All manuscripts below are authored by **Shuo Yang** (ORCID [`0009-0006-5709-4716`](https://orcid.org/0009-0006-5709-4716), CompBond Research Program) and ship with zero-third-party-dependency Python replication scripts, SHA-256 frozen inputs, publication vector figures, and tri-format compiled outputs (`.pdf`, 7-bit ASCII `.tex`, `.docx`, `.md`):

| Paper | Title | JEL Codes | Empirical Scope & Headline Result | Manuscript & Package |
| --- | --- | --- | --- | --- |
| **Paper 1**<br>*(Data Descriptor)* | *A Relational Dataset of U.S. State Workers' Compensation Statutes, Commercial Surety Mandates, BLS QCEW Wages, and National Industry Injury Rates (2019–2026)* | `C81, G22, J28, K23` | 11 harmonized relational tables (`1,075` rows, `22` SHA-256 files, OR DCBS external validity `r = 0.8269`). Archived at [Zenodo `10.5281/zenodo.24917898`](https://doi.org/10.5281/zenodo.24917898), [SocArXiv `uv9jm_v1`](https://osf.io/preprints/socarxiv/uv9jm_v1), [SSRN `7795358`](https://ssrn.com/abstract=7795358). | [`papers/paper1-data-descriptor/`](papers/paper1-data-descriptor/) |
| **Flagship Paper A**<br>*(Paper 4 · IO & Law/Econ)* | *Delegated Screening vs. Insurance Market Inertia: Evidence from Mandatory Commercial Surety Bonds* | `G22, L51, K23, D43, H42, C21` | WA HB 1534 `2.5×` bond hike (**161,602** WA contractors, **177,416** active bonds, **56,605** OR CCB cross-state placebo, `26/26` SHA-256 files): organic cross-carrier switching surges **`+5.21` to `+5.57 pp`** (`+9.71 pp` full cycle); **Fee-Shifting Asymmetry Theorem** proves WA court barrier destroys welfare even at 100% fee-shifting (`-$9.56/firm-yr` vs. `+$25–$30/firm-yr` admin). Archived at [Zenodo Paper `10.5281/zenodo.25044367`](https://doi.org/10.5281/zenodo.25044367), [Zenodo 177K Dataset `10.5281/zenodo.25090935`](https://doi.org/10.5281/zenodo.25090935), [SSRN `7807658`](https://ssrn.com/abstract=7807658), [Kaggle 149K RDD](https://www.kaggle.com/datasets/compbond/us-surety-insurance-switching-rdd-panel), & [RDD+ML Notebook](https://www.kaggle.com/code/compbond/insurance-churn-switching-rdd-and-ml-baseline). | [`PDF`](papers/paper4-surety-asymmetry/manuscript-paper4.pdf) · [`Package`](papers/paper4-surety-asymmetry/) |
| **Sister Paper B**<br>*(Paper 5 · Political Economy)* | *The Political Economy and Optimal Architecture of Statutory Financial Responsibility: Contractors vs. Auto Dealers* | `K23, L51, G22, H71, H21, D72` | 50-state statutory audit (`50/50` auto dealer bonds, median `$50k` vs. `9/50` universal contractor bonds, median `$0`), 2010–2023 Census CBP legal-form panels (CA `$100k` LLC `#1/50` lock-in), and audited recovery funds showing shared multi-obligee dealer caps crowd out **`66.0%`** of retail consumer recoveries. Archived at [Zenodo Paper `10.5281/zenodo.25046402`](https://doi.org/10.5281/zenodo.25046402), [Zenodo 113K Dataset `10.5281/zenodo.25092659`](https://doi.org/10.5281/zenodo.25092659), [SSRN `7807738`](https://ssrn.com/abstract=7807738), [Kaggle 113K Macro/Border Panel](https://www.kaggle.com/datasets/compbond/us-construction-labor-border-county-panel), & [Border-DiD/LLC Notebook](https://www.kaggle.com/code/compbond/us-construction-1099-llc-and-border-county-did). | [`PDF`](papers/paper5-statutory-surety-architecture/manuscript-paper5.pdf) · [`Package`](papers/paper5-statutory-surety-architecture/) |

---

## Reproducible Empirical Headline Findings

Every statistic below is reproduced directly from `data/*.csv` via [`python3 examples/analyze_2026_benchmarks.py`](examples/analyze_2026_benchmarks.py):

### 1. Tier 4–Tier 3 Concordance & Interstate Workers' Comp Pricing (`state-wc-2026` × `oregon-dcbs-wc-rate-ranking-2024`)
- **Internal Concordance Audit ($n = 50$ US states)**: CompBond's Tier 4 editorial market-range prior `rate_multiplier` correlates with official **Tier 3 Oregon DCBS Report `440-2083` CY 2024** constant-mix index rates at **Pearson $r = 0.8269$** and **midrank Spearman $\rho = 0.8472$** (internal consistency diagnostic only — use `oregon_dcbs_2024_index_usd` directly for causal econometrics).
- **Oregon DCBS CY 2024 51-Jurisdiction Spread (incl. DC)**: **`$0.50`** (`ND`, Rank `#51`, `45%` of median) to **`$2.52`** (`HI`, Rank `#1`, `231%` of median); 51-jurisdiction median **`$1.09`** per `$100` payroll (`NJ #2 $2.16`, `NY #3 $1.98`, `CA #4 $1.86`, `DC #43 $0.73`).
- **Actuarial Governance Split**: **35 NCCI** · **11 Independent Bureaus** (`CA, DE, IN, MA, MI, MN, NJ, NY, NC, PA, WI`) · **4 Monopolistic State Funds** (`ND, OH, WA, WY`).

### 2. Active 2026 Exact-Cent TTD/PPD Ceilings & Statutory Cap-to-SAWW Ratios (`state-settlement-2026` × `bls-saww-2026`)
- **Exact Cent-Precision Weekly TTD Spread**: **`3.71x`** — **`$654.63/wk`** (Mississippi) to **`$2,431.00/wk`** (Iowa, eff. Jul 1, 2026); 50-state exact median **`$1,305.25/wk`**.
- **Exact-Cent Scheduled Extremity Ceilings & Non-Scheduled Nullability (`v2026.12.8`)**: Across all **36 `scheduled_weeks` states**, `arm_scheduled_max_usd`, `leg_scheduled_max_usd`, and `hand_scheduled_max_usd` are derived directly from `max_weekly_ppd_exact_usd` (e.g., NY arm `312 × $1,281.50 = $399,828.00`) with `statutory_arm_cap_usd = arm_scheduled_max_usd`. Across all **14 non-scheduled-weeks jurisdictions** — **Washington** (`ppd_regime_type = "fixed_dollar_schedule"`, exact `statutory_arm_cap_usd = $158,599.41` under RCW 51.32.080) and **13 AMA WPI states** (`AK, CA, FL, KY, MN, MT, ND, NV, OR, TN, TX, WV, WY`, `ppd_regime_type = "wpi_impairment_rating"`, `statutory_arm_cap_usd = null`) — all 11 scheduled-week columns are strictly coded `null` (`""` in CSV) with per-state `provenance_notes`.
- **Statutory Regime Flags**:
  - **4 Monthly-Converted Jurisdictions (`is_monthly_converted = true`, exact `52/12` divisor)**: `AZ` (`$943.23`), `NV` (`$1,313.49`), `WA` (`$2,303.31`), `WY` (`$1,297.00`).
  - **5 Spendable / After-Tax Wage-Base States (`wage_base_type = spendable_after_tax`)**: `AK, CT, IA, ME, MI` (`RI` uses `62%` of gross AWW under `R.I. Gen. Laws § 28-33-17`, effective Jan. 1, 2022).
- **Statutory TTD Cap-to-SAWW Ratio (`statutory_max_ttd_usd ÷ BLS QCEW SAWW`)**: 50-state median is **`98.2%`** against `2026 Q2` (`57.4%` GA to `201.4%` IA; `21/50` states ≥100%), **`97.9%`** against `2025 Annual` (`20/50`), **`95.0%`** against trend-annualized `2026` (`15/50`), and **`91.8%`** against bonus-inflated `2026 Q1` (`14/50`). See `METHODOLOGY.md` for two-sided quarterly seasonality diagnostics.

### 3. Longitudinal Wage Growth & Construction Payroll Exposure (`panel-bls-qcew-2019-2026`, 459 Rows)
- **51-Jurisdiction Mean All-Industry SAWW (`2019 → 2025` Annual Averages)**: Grew from **`$1,059.9/wk`** to **`$1,408.1/wk`** (**`+32.9%`** cumulative; **`4.85%/yr`** 6-year CAGR). `2026 Q1` (Rev 1) mean SAWW: **`$1,512.9/wk`**; `2026 Q2` mean SAWW: **`$1,402.0/wk`** (US national `$1,500/wk`, `+4.5% YoY`; `30/51` jurisdictions lower in Q2 than 2025 annual due to omitted bonuses & seasonal hiring).
- **Private Construction (`NAICS 23`) Share of Total Covered Payroll**: **`6.22%`** across all `51/51` disclosed jurisdictions in `2024`, and **`6.44%`** across `34/51` disclosed jurisdictions in `2025` (all **40** BLS CIPSEA `disclosure_code = "N"` cells across `2025`, `2026 Q1 Rev 1`, and `2026 Q2` are cleanly coded `null` with `construction_disclosure_suppressed = true` — zero `$0` distortion).

### 4. Official 46-NAICS BLS SOII Injury Incidence & Atomic Bridge (`bls-soii-injury-rates-2021-2025`, 230 Rows)
- **Highest 2025 Leaf-Industry `TRC` Rates per 100 FTE (`is_leaf_industry = true`, $n = 43$)**: Couriers & Messengers `NAICS 492` (**`8.5`**), Air Transportation `NAICS 481` (**`6.6`**), Nursing Care Facilities `NAICS 6231` (**`5.0`**), Hospitals `NAICS 6221` (**`4.9`**), Continuing Care / Assisted Living `NAICS 6233` (**`4.9`**).
- **Lowest 2025 Leaf-Industry `TRC` Rates per 100 FTE**: Credit Intermediation `NAICS 522` (**`0.4`**), Professional/Scientific/Technical Office `NAICS 541` (**`0.7`**), Nonresidential Building Construction `NAICS 2362` (**`1.1`**).
- **Atomic NAICS↔Class Code Bridge (`naics-class-code-bridge-2026`, 46 Rows)**: Decomposes **46** validated `(naics_code, class_code)` pairs linking **32** NAICS industries directly to **31** core class codes (`22` `direct_trade_match`, `24` `sector_alignment`).

### 5. Core Class Codes & 50-State Commercial Surety Bonds (`class-codes-2026`, `state-bonds-2026`)
- **50 Core Class Codes (`per $100 payroll`, Tier 4)**: Median midpoint rate **`$5.13`** (exact `$5.125`) | Mean **`$5.81`** | Range **`$0.22`** (`8803` CPA & Accounting) to **`$22.15`** (`5551` Roofing Contractors).
- **50-State Surety Bonds (Tier 2)**: **49** fixed-USD contractor regimes (median baseline **`$15,000`**, `NC = $175,000` within `$175k–$1M`) + **1** percentage-based regime (`DE` `6%` contract ratio, `baseline = null`); **7** purely municipal jurisdictions with `contractor_board_url = null` (`CO, IN, KY, MO, NY, OH, WY`); mandatory notary surety bond in **`30 / 50` states** (median **`$10,000`**, max **`$50,000`** AL); auto dealer retail baseline median **`$50,000`** (`$10,000` NJ to `$100,000` AZ/HI/NV).

---

## Quick Start (Verification, Reproducible BLS Collectors, Python, R & DuckDB)

### Verify All 22 SHA-256 Digests, Primary/Foreign Keys & Run Automated Academic Audit Suite
```bash
shasum -a 256 -c CHECKSUMS.sha256       # macOS (use `sha256sum -c CHECKSUMS.sha256` on Linux)
python3 scripts/validate_datasets.py    # 11 JSON Schemas, PK/FK uniqueness, FIPS/ISO, CIPSEA & OSHA invariants
python3 examples/analyze_2026_benchmarks.py
```

### Reproduce Tier 1 Federal BLS Series Directly from Official Public APIs (Zero API Key)
```bash
node scripts/fetch_bls_qcew_panel.mjs   # Rebuilds panel-bls-qcew-2019-2026 (459 rows) + bls-saww-2026 (50 rows)
node scripts/fetch_bls_soii_rates.mjs   # Rebuilds bls-soii-injury-rates-2021-2025 (230 rows) + naics-class-code-bridge-2026 (46 rows)
```

### Python (`pandas`) — Longitudinal Panel + Oregon DCBS + Atomic NAICS↔Class Code Join
```python
import pandas as pd

BASE = "https://raw.githubusercontent.com/compbond/compbond-open-data/v2026.12.8/data"
soii = pd.read_csv(f"{BASE}/bls-soii-injury-rates-2021-2025.csv", dtype={"naics_code": str})
bridge = pd.read_csv(f"{BASE}/naics-class-code-bridge-2026.csv", dtype={"naics_code": str, "class_code": str})
codes = pd.read_csv(f"{BASE}/class-codes-2026.csv", dtype={"code": str})

# Direct trade subset (18/43 leaf industries; inner-join direct_trade_match drops 58.1% — use left join for economy-wide totals)
joined = (
    soii[(soii["year"] == 2025) & (soii["is_leaf_industry"])]
    .merge(bridge[bridge["mapping_basis"] == "direct_trade_match"], on="naics_code")
    .merge(codes[["code", "short_title", "benchmark_mid_per_100"]], left_on="class_code", right_on="code")
)
print(joined[["naics_code", "class_code", "short_title", "trc_rate_per_100_fte", "benchmark_mid_per_100"]].head(10))
```

### DuckDB (Zero-Download SQL Query Across Tables)
```sql
SELECT w.bureau_type,
       COUNT(*) AS states,
       ROUND(AVG(w.oregon_dcbs_2024_index_usd), 2) AS mean_oregon_index_usd,
       ROUND(AVG(s.max_weekly_ttd_exact_usd), 2) AS mean_exact_ttd_usd
FROM read_csv_auto('https://raw.githubusercontent.com/compbond/compbond-open-data/v2026.12.8/data/state-wc-2026.csv') w
JOIN read_csv_auto('https://raw.githubusercontent.com/compbond/compbond-open-data/v2026.12.8/data/state-settlement-2026.csv') s
  USING (state_fips)
GROUP BY w.bureau_type
ORDER BY mean_oregon_index_usd DESC;
```

---

## FAIR Data Principles & Repository Layout

```text
compbond-open-data/
├── data/                                    # 11 canonical datasets (CSV + JSON pairs, 22 files, 1075 rows)
├── schemas/                                 # 11 Draft 2020-12 JSON Schemas (additionalProperties: false)
├── style/                                   # Publication-style Matplotlib stylesheet & econometric helpers
│   ├── compbond_academic.mplstyle           # Journal-paper stylesheet (Booktabs, Okabe-Ito palette)
│   └── cavs2_mpl.py                         # 95% OLS CI ribbons, HC3 SEs, marginal rugs & Booktabs plates
├── assets/                                  # 2400x1200 @2x publication-style Kaggle flagship dataset cover
├── kaggle-verticals/                        # Standalone vertical Kaggle datasets + 4-plate econometric notebooks
│   ├── us-workplace-safety-wages-osha-panel/       # Vertical #2: BLS QCEW/SOII, Oregon DCBS & WC cap ratios (791 rows, 91 cols)
│   ├── us-commercial-surety-bond-dmv-rules-2026/   # Vertical #3: 50-state contractor, auto dealer, DMV bonded title & federal surety (168 rows, 106 cols)
│   ├── us-surety-insurance-switching-rdd-panel/    # Vertical #4: 149K WA contractor RDD + carrier switching & OR CCB placebo (177,026 rows, 158 cols)
│   └── us-construction-labor-border-county-panel/  # Vertical #5: 103 border-county pairs, 14-yr CBP LLCs, 1099 NES & 27-yr FHFA HPI (113,106 rows, 186 cols)
├── papers/                                  # Reproducible academic manuscripts & AEA replication packages
│   ├── paper1-data-descriptor/                     # Paper 1 (Data Descriptor: MD/LaTeX/DOCX/PDF, replicate_paper1.py)
│   ├── paper4-surety-asymmetry/                    # Flagship Paper A (WA HB 1534 IO & Welfare, 26 SHA-256 datasets)
│   └── paper5-statutory-surety-architecture/       # Sister Paper B (50-State Political Economy & Multi-Obligee Surety)
├── mcp/                                     # Read-only MCP server (hosted https://compbond.com/api/mcp + local stdio)
├── server.json                              # Official MCP Registry manifest (com.compbond/us-wc-surety)
├── glama.json                               # Glama MCP maintainer verification manifest
├── scripts/validate_datasets.py             # Zero-dependency QA, Frictionless PK/FK, CIPSEA & OSHA validator
├── scripts/fetch_bls_qcew_panel.mjs         # Pure public-API BLS QCEW longitudinal panel & SAWW collector
├── scripts/fetch_bls_soii_rates.mjs         # Pure public-API 46-NAICS BLS SOII & atomic bridge collector
├── scripts/generate_kaggle_covers.mjs       # Live CSV-driven publication-style Kaggle cover renderer (@2x Retina)
├── scripts/build_kaggle_notebook.py         # Reproducible builder for Vertical #2 4-plate (8-panel) Kaggle notebook
├── scripts/build_surety_kaggle_notebook.py  # Reproducible builder for Vertical #3 4-plate (8-panel) Kaggle notebook
├── scripts/build_surety_regulatory_vertical.mjs    # Compiler for Vertical #3 50-state surety & DMV tables
├── scripts/publish_surety_regulatory_kaggle.py     # Automated Kaggle publisher & 106-col schema sync for Vertical #3
├── examples/analyze_2026_benchmarks.py      # Reproducible econometric & external-validity analysis script
├── docs/github-actions-validate.yml         # Ready-to-enable GitHub Actions CI workflow definition
├── .zenodo.json                             # Zenodo/InvenioRDM dataset metadata descriptor (upload_type: dataset)
├── CHECKSUMS.sha256                         # SHA-256 cryptographic manifest for all 22 data files
├── CODEBOOK.md                              # Complete variable dictionary across all 11 tables
├── METHODOLOGY.md                           # Formal Data Descriptor (4-tier epistemic taxonomy, CIPSEA, formulas, caveats)
├── CHANGELOG.md                             # Semantic version history & verified statutory updates
├── datapackage.json                         # Frictionless Data Package v2 (CompBond Schema 2.3.0; 11 resources + PK/FKs)
├── CITATION.cff                             # Machine-readable academic citation metadata (CFF 1.2.0)
└── LICENSE                                  # Dual license: CC BY 4.0 (data/docs) & MIT (code/scripts)
```

---

## Non-Copyright Compliance & Legal Disclaimer

CompBond **does not scrape, reproduce, or distribute copyrighted NCCI Holdings, Inc. proprietary manuals or subscriber-only loss-cost tables**. All class code pricing ranges are broad, publicly observable benchmark ranges compiled from public State Department of Insurance filings, Independent Rating Bureaus, and Monopolistic State Funds. All BLS QCEW, BLS SOII, and Oregon DCBS series are compiled from official public U.S. government releases. Datasets are provided strictly for academic research, economic journalism, and educational benchmarking — not legal, tax, or actuarial advice. See [`METHODOLOGY.md`](METHODOLOGY.md) for complete provenance and caveats.

---

## License & Citation

Published under a **dual license** ([`LICENSE`](LICENSE)): **Creative Commons Attribution 4.0 International (CC BY 4.0)** for data compilation, schemas, derived fields, documentation, and Tier 4 tables (underlying U.S. government statistics and enacted statutes remain in the public domain under `17 U.S.C. § 105` and *Georgia v. Public.Resource.Org*, 2020), and **MIT License** for all collectors, validators, and replication scripts.

### BibTeX
```bibtex
@dataset{compbond_open_data_2026,
  author       = {Yang, Shuo and {CompBond Research Desk}},
  title        = {{CompBond 2026 US Workers' Compensation, Surety Bond, Longitudinal BLS \& Oregon DCBS Open Datasets}},
  year         = {2026},
  month        = dec,
  version      = {2026.12.8},
  publisher    = {Zenodo / Prepflora Ltd (CompBond)},
  doi          = {10.5281/zenodo.24745495},
  license      = {CC-BY-4.0},
  url          = {https://doi.org/10.5281/zenodo.24745495}
}
```

### APA
> Yang, S. (ORCID: [0009-0006-5709-4716](https://orcid.org/0009-0006-5709-4716)), & CompBond Research Desk (Prepflora Ltd). (2026). *CompBond 2026 US Workers' Compensation, Surety Bond, Longitudinal BLS & Oregon DCBS Open Datasets* (Version 2026.12.8) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.24745495

---

## Corrections & Contributions

Spotted a newly published state SAWW rate bulletin, statutory bond limit amendment, or agency form revision? Open a GitHub Issue with the official `.gov` / `.gov.uk` citation or submit via [compbond.com/contact](https://compbond.com/contact). Verified statutory corrections are audited and patched within **5 business days**.
