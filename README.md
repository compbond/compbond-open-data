# CompBond Open Data — 2026 US Workers' Compensation, Surety Bond, Longitudinal BLS & Oregon DCBS Datasets

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24745495.svg)](https://doi.org/10.5281/zenodo.24745495)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-emerald.svg)](https://creativecommons.org/licenses/by/4.0/)
[![Release](https://img.shields.io/badge/Release-v2026.12.5-0f2942.svg)](https://github.com/compbond/compbond-open-data/releases)
[![Schema](https://img.shields.io/badge/JSON%20Schema-Draft%202020--12-blue.svg)](schemas/)
[![Frictionless Data Package](https://img.shields.io/badge/Frictionless-Data%20Package-orange.svg)](datapackage.json)
[![SHA-256](https://img.shields.io/badge/SHA--256-20%20Files%20Verified-16a34a.svg)](CHECKSUMS.sha256)
[![FAIR Compliant](https://img.shields.io/badge/FAIR-Findable%20%7C%20Accessible%20%7C%20Interoperable%20%7C%20Reusable-teal.svg)](METHODOLOGY.md)

Publication-grade, strictly **First Normal Form (`1NF`)** open empirical datasets spanning **10 relational tables and 879 observations** across US workers' compensation, commercial surety bonding, longitudinal labor-market payroll exposure (through **BLS QCEW 2026 Q2**), external government premium rate rankings, federal occupational injury incidence, and 2026 statutory enforcement deadlines & penalty schedules — maintained by [**CompBond**](https://compbond.com) (published by Prepflora Ltd, UK Company No. [17274007](https://find-and-update.company-information.service.gov.uk/company/17274007)).

Every state and jurisdiction table includes **US Census 2-digit FIPS codes (`state_fips`)**, **ISO 3166-2 codes (`iso_3166_2`)**, and **US Census Regions & Divisions** (including District of Columbia `DC`, FIPS `"11"`, in our 51-jurisdiction panels) for zero-friction econometric and geospatial joins with BLS, Census, ACS, NAIC, and FRED datasets. All **10 tables (20 CSV + JSON files)** enforce **100% CSV ↔ JSON column, type, null, and cell parity**, verified by our zero-dependency audit suite ([`scripts/validate_datasets.py`](scripts/validate_datasets.py)) and cryptographic manifest ([`CHECKSUMS.sha256`](CHECKSUMS.sha256)).

> **Permanent Archival DOI (Zenodo / DataCite):** [`10.5281/zenodo.24745495`](https://doi.org/10.5281/zenodo.24745495) (Concept DOI — always resolves to latest release; `v2026.12.4` Version DOI: [`10.5281/zenodo.24822180`](https://doi.org/10.5281/zenodo.24822180))  
> **Canonical Reference & Interactive Calculators:** [https://compbond.com](https://compbond.com)  
> **2026 50-State Cost Index Study:** [https://compbond.com/reports/2026-us-workers-comp-surety-index](https://compbond.com/reports/2026-us-workers-comp-surety-index)  
> **Variable Dictionary:** [`CODEBOOK.md`](CODEBOOK.md) · **Data Descriptor:** [`METHODOLOGY.md`](METHODOLOGY.md) · **Version History:** [`CHANGELOG.md`](CHANGELOG.md)

---

## Dataset Inventory (`v2026.12.5` · Schema `2.2.0` · Verified `2026-12-05`)

| # | Dataset | Rows | Columns | Epistemic Provenance | CSV | JSON | JSON Schema |
| --- | --- | ---: | ---: | --- | --- | --- | --- |
| 1 | **50 Core Workers' Comp Class Codes** (`class-codes-2026`) | 50 | 17 | `public_benchmark_range` | [`CSV`](data/class-codes-2026.csv) | [`JSON`](data/class-codes-2026.json) | [`Schema`](schemas/class-codes-2026.schema.json) |
| 2 | **50-State WC Bureaus, Statutes & Oregon DCBS Benchmarks** (`state-wc-2026`) | 50 | 28 | `statutory_exact` + `oregon_dcbs_official` + `composite_public_benchmark` | [`CSV`](data/state-wc-2026.csv) | [`JSON`](data/state-wc-2026.json) | [`Schema`](schemas/state-wc-2026.schema.json) |
| 3 | **50-State Surety Bond Statutory Limits & Numeric Bounds** (`state-bonds-2026`) | 50 | 36 | `statutory_exact` | [`CSV`](data/state-bonds-2026.csv) | [`JSON`](data/state-bonds-2026.json) | [`Schema`](schemas/state-bonds-2026.schema.json) |
| 4 | **50-State Active 2026 Exact-Cent TTD/PPD Caps & PPD Weeks** (`state-settlement-2026`) | 50 | 37 | `statutory_exact` | [`CSV`](data/state-settlement-2026.csv) | [`JSON`](data/state-settlement-2026.json) | [`Schema`](schemas/state-settlement-2026.schema.json) |
| 5 | **US Federal & UK Statutory Thresholds** (`federal-and-intl-statutes-2026`) | 14 | 15 | `statutory_exact` | [`CSV`](data/federal-and-intl-statutes-2026.csv) | [`JSON`](data/federal-and-intl-statutes-2026.json) | [`Schema`](schemas/federal-and-intl-statutes-2026.schema.json) |
| 6 | **50-State Official BLS QCEW SAWW & TTD Adequacy** (`bls-saww-2026`) | 50 | 19 | `bls_official_qcew` (Quarterly Sync) | [`CSV`](data/bls-saww-2026.csv) | [`JSON`](data/bls-saww-2026.json) | [`Schema`](schemas/bls-saww-2026.schema.json) |
| 7 | **2019–2026 Q2 51-Jurisdiction BLS QCEW Longitudinal Panel** (`panel-bls-qcew-2019-2026`) | 459 | 25 | `bls_official_qcew` (51 × 9 · CIPSEA-Clean) | [`CSV`](data/panel-bls-qcew-2019-2026.csv) | [`JSON`](data/panel-bls-qcew-2019-2026.json) | [`Schema`](schemas/panel-bls-qcew-2019-2026.schema.json) |
| 8 | **Oregon DCBS CY 2024 Official Premium Rate Ranking** (`oregon-dcbs-wc-rate-ranking-2024`) | 51 | 16 | `oregon_dcbs_official` (Report `440-2083`) | [`CSV`](data/oregon-dcbs-wc-rate-ranking-2024.csv) | [`JSON`](data/oregon-dcbs-wc-rate-ranking-2024.json) | [`Schema`](schemas/oregon-dcbs-wc-rate-ranking-2024.schema.json) |
| 9 | **BLS SOII 2021–2025 Occupational Injury Incidence Panel** (`bls-soii-injury-rates-2021-2025`) | 80 | 15 | `bls_official_soii` (16 NAICS × 5 Yrs) | [`CSV`](data/bls-soii-injury-rates-2021-2025.csv) | [`JSON`](data/bls-soii-injury-rates-2021-2025.json) | [`Schema`](schemas/bls-soii-injury-rates-2021-2025.schema.json) |
| 10 | **2026 Compliance Enforcement Deadlines & Penalty Rules** (`compliance-enforcement-2026`) | 25 | 18 | `statutory_exact` + `regulatory_rule` | [`CSV`](data/compliance-enforcement-2026.csv) | [`JSON`](data/compliance-enforcement-2026.json) | [`Schema`](schemas/compliance-enforcement-2026.schema.json) |

All **20 data files** (totaling **879 observations**) are cryptographically fingerprinted in [`CHECKSUMS.sha256`](CHECKSUMS.sha256) and declared in [`datapackage.json`](datapackage.json). Identical byte-for-byte mirrors and live official `.gov` API feeds (`/api/live/federal-pulse`, `/api/live/fmcsa-bond`, `/api/live/tx-wc-employer`, `/api/live/wa-contractor-bond`) are served at `https://compbond.com/data/`.

---

## Reproducible Empirical Headline Findings

Every statistic below is reproduced directly from `data/*.csv` via [`python3 examples/analyze_2026_benchmarks.py`](examples/analyze_2026_benchmarks.py):

### 1. External Validity & Interstate Workers' Comp Pricing (`state-wc-2026` × `oregon-dcbs-wc-rate-ranking-2024`)
- **External Validity Audit ($n = 50$ US states)**: CompBond's `rate_multiplier` correlates with official **Oregon DCBS Report `440-2083` CY 2024** constant-mix index rates at **Pearson $r = 0.8269$** and **midrank Spearman $\rho = 0.8472$**.
- **Oregon DCBS CY 2024 51-Jurisdiction Spread (incl. DC)**: **`$0.50`** (`ND`, Rank `#51`, `45%` of median) to **`$2.52`** (`HI`, Rank `#1`, `231%` of median); 51-jurisdiction median **`$1.09`** per `$100` payroll (`NJ #2 $2.16`, `NY #3 $1.98`, `CA #4 $1.86`, `DC #43 $0.73`).
- **Actuarial Governance Split**: **35 NCCI** · **11 Independent Bureaus** (`CA, DE, IN, MA, MI, MN, NJ, NY, NC, PA, WI`) · **4 Monopolistic State Funds** (`ND, OH, WA, WY`).

### 2. Active 2026 Statutory TTD/PPD Benefit Ceilings & BLS SAWW Adequacy (`state-settlement-2026` × `bls-saww-2026`)
- **Exact Cent-Precision Weekly TTD Spread**: **`3.71x`** — **`$654.63/wk`** (Mississippi) to **`$2,431.00/wk`** (Iowa, eff. Jul 1, 2026); 50-state exact median **`$1,305.25/wk`**.
- **Statutory Regime Flags**:
  - **4 Monthly-Converted Jurisdictions (`is_monthly_converted = true`)**: `AZ` (`$943.24`), `NV` (`$1,313.49`), `WA` (`$2,303.32`), `WY` (`$1,297.01`).
  - **6 Spendable / After-Tax Wage-Base States (`wage_base_type = spendable_after_tax`)**: `AK, CT, IA, ME, MI, RI`.
- **Statutory Benefit Adequacy (`max_weekly_ttd_exact_usd ÷ BLS QCEW 2026 Q2 SAWW`)**: 50-state median **`98.2%`** — ranging from **`57.4%`** (Georgia) to **`201.4%`** (Iowa), removing Q1 bonus distortion.

### 3. Longitudinal Wage Growth & Construction Payroll Exposure (`panel-bls-qcew-2019-2026`, 459 Rows)
- **51-Jurisdiction Mean All-Industry SAWW (`2019 → 2025` Annual Averages)**: Grew from **`$1,059.9/wk`** to **`$1,408.1/wk`** (**`+32.9%`** cumulative; **`4.85%/yr`** 6-year CAGR). `2026 Q1` (Rev 1) mean SAWW: **`$1,512.9/wk`**; bonus-free `2026 Q2` mean SAWW: **`$1,402.0/wk`** (US national `$1,500/wk`, `+4.5% YoY`).
- **Private Construction (`NAICS 23`) Share of Total Covered Payroll**: **`6.22%`** across all `51/51` disclosed jurisdictions in `2024`, and **`6.44%`** across `34/51` disclosed jurisdictions in `2025` (all **40** BLS CIPSEA `disclosure_code = "N"` cells across `2025`, `2026 Q1 Rev 1`, and `2026 Q2` are cleanly coded `null` with `construction_disclosure_suppressed = true` — zero `$0` distortion).

### 4. Official BLS SOII Nonfatal Occupational Injury Incidence (`bls-soii-injury-rates-2021-2025`, 80 Rows)
- **Highest 2025 Total Recordable Case (`TRC`) Rates per 100 FTE**: Nursing Care Facilities `NAICS 6231` (**`5.0`**), Hospitals `NAICS 6221` (**`4.9`**), Warehousing & Storage `NAICS 493` (**`4.5`**), Roofing Contractors `NAICS 238160` (**`3.1`**), Plumbing/HVAC `NAICS 238220` (**`2.9`**).
- **Lowest 2025 `TRC` Rates per 100 FTE**: Professional/Scientific/Technical Office `NAICS 541` (**`0.7`**), Nonresidential Building Construction `NAICS 2362` (**`1.1`**), Electrical Contractors `NAICS 238210` (**`1.6`**).

### 5. Core Class Codes & 50-State Commercial Surety Bonds (`class-codes-2026`, `state-bonds-2026`)
- **50 Core Class Codes (`per $100 payroll`)**: Median midpoint rate **`$5.12`** | Mean **`$5.81`** | Range **`$0.22`** (`8803` CPA & Accounting) to **`$22.15`** (`5551` Roofing Contractors).
- **50-State Surety Bonds**: Mandatory notary surety bond in **`30 / 50` states** (median **`$10,000`**, max **`$50,000`** AL); tiered contractor bond schedules in **`40 / 50` states**; auto dealer retail baseline median **`$50,000`** (`$10,000` NJ to `$100,000` AZ/HI/NV).

---

## Quick Start (Verification, Python Panel Econometrics, R & DuckDB)

### Verify All 20 SHA-256 Digests & Run Automated Academic Audit Suite
```bash
shasum -a 256 -c CHECKSUMS.sha256       # macOS (use `sha256sum -c CHECKSUMS.sha256` on Linux)
python3 scripts/validate_datasets.py    # 10 JSON Schemas, 1NF parity, FIPS, CIPSEA & OSHA invariants
python3 examples/analyze_2026_benchmarks.py
```

### Python (`pandas`) — Longitudinal Panel + Oregon DCBS + Statutory Caps Join via `state_fips`
```python
import pandas as pd

BASE = "https://raw.githubusercontent.com/compbond/compbond-open-data/main/data"
panel = pd.read_csv(f"{BASE}/panel-bls-qcew-2019-2026.csv", dtype={"state_fips": str})
oregon = pd.read_csv(f"{BASE}/oregon-dcbs-wc-rate-ranking-2024.csv", dtype={"state_fips": str})
settle = pd.read_csv(f"{BASE}/state-settlement-2026.csv", dtype={"state_fips": str})

# Merge 2024 annual BLS QCEW payroll exposure with Oregon DCBS CY 2024 rates & 2026 exact TTD caps
df_2024 = (
    panel[panel["period_label"] == "2024"]
    .merge(oregon[["state_fips", "rank_2024", "index_rate_per_100_payroll_usd"]], on="state_fips")
    .merge(settle[["state_fips", "max_weekly_ttd_exact_usd", "wage_base_type"]], on="state_fips", how="left")
)
print(df_2024[["state_code", "rank_2024", "index_rate_per_100_payroll_usd", "total_covered_avg_weekly_wage_usd", "construction_payroll_share_pct"]].head(10))
```

### R (`readr` / `dplyr`) — 2019–2025 Regional SAWW Growth & SOII Injury Trends
```r
library(readr)
library(dplyr)

panel <- read_csv(
  "https://raw.githubusercontent.com/compbond/compbond-open-data/main/data/panel-bls-qcew-2019-2026.csv",
  col_types = cols(state_fips = col_character())
)
panel |>
  filter(period_type == "annual", year %in% c(2019, 2025)) |>
  group_by(census_region, year) |>
  summarise(mean_saww = mean(total_covered_avg_weekly_wage_usd), .groups = "drop")
```

### DuckDB (Zero-Download SQL Query Across Tables)
```sql
SELECT w.bureau_type,
       COUNT(*) AS states,
       ROUND(AVG(w.oregon_dcbs_2024_index_usd), 2) AS mean_oregon_index_usd,
       ROUND(AVG(s.max_weekly_ttd_exact_usd), 2) AS mean_exact_ttd_usd
FROM read_csv_auto('https://raw.githubusercontent.com/compbond/compbond-open-data/main/data/state-wc-2026.csv') w
JOIN read_csv_auto('https://raw.githubusercontent.com/compbond/compbond-open-data/main/data/state-settlement-2026.csv') s
  USING (state_fips)
GROUP BY w.bureau_type
ORDER BY mean_oregon_index_usd DESC;
```

---

## FAIR Data Principles & Repository Layout

```text
compbond-open-data/
├── data/                                    # 10 canonical 1NF datasets (CSV + JSON pairs, 20 files, 879 rows)
├── schemas/                                 # 10 Draft 2020-12 JSON Schemas (additionalProperties: false)
├── style/                                   # CompBond CAVS 2.0 Matplotlib stylesheet & econometric helpers
│   ├── compbond_academic.mplstyle           # Hybrid Journal Paper (#FAF9F6/#FFFFFF, Booktabs, Okabe-Ito)
│   └── cavs2_mpl.py                         # 95% OLS CI ribbons, HC3 SEs, marginal rugs & Booktabs plates
├── assets/                                  # 2400x1200 @2x CAVS 2.0 Kaggle flagship dataset cover
├── kaggle-verticals/                        # Standalone vertical Kaggle datasets + 4-plate CAVS 2.0 notebooks
│   ├── us-workplace-safety-wages-osha-panel/       # Vertical #2: BLS QCEW/SOII, Oregon DCBS & WC adequacy (791 rows, 91 cols)
│   └── us-commercial-surety-bond-dmv-rules-2026/   # Vertical #3: 50-state contractor, auto dealer, DMV bonded title & federal surety (168 rows, 106 cols)
├── scripts/validate_datasets.py             # Zero-dependency automated QA, parity, CIPSEA & OSHA validator
├── scripts/generate_kaggle_covers.mjs       # Live CSV-driven CAVS 2.0 Kaggle cover renderer (@2x Retina)
├── scripts/build_kaggle_notebook.py         # Reproducible builder for Vertical #2 4-plate (8-panel) Kaggle notebook
├── scripts/build_surety_kaggle_notebook.py  # Reproducible builder for Vertical #3 4-plate (8-panel) Kaggle notebook
├── scripts/build_surety_regulatory_vertical.mjs    # 1NF compiler for Vertical #3 50-state surety & DMV tables
├── scripts/publish_surety_regulatory_kaggle.py     # Automated Kaggle publisher & 106-col schema sync for Vertical #3
├── examples/analyze_2026_benchmarks.py      # Reproducible econometric & external-validity analysis script
├── docs/github-actions-validate.yml         # Ready-to-enable GitHub Actions CI workflow definition
├── .zenodo.json                             # Zenodo/InvenioRDM dataset metadata descriptor (upload_type: dataset)
├── CHECKSUMS.sha256                         # SHA-256 cryptographic manifest for all 20 data files
├── CODEBOOK.md                              # Complete variable dictionary across all 10 tables
├── METHODOLOGY.md                           # Formal Data Descriptor (external validity, CIPSEA, formulas, caveats)
├── CHANGELOG.md                             # Semantic version history & verified statutory updates
├── datapackage.json                         # Frictionless Data Package v2.2.0 (10 resources + foreign keys)
├── CITATION.cff                             # Machine-readable academic citation metadata (CFF 1.2.0)
└── LICENSE                                  # Creative Commons Attribution 4.0 International (CC BY 4.0)
```

### Academic Publication Figures (`CAVS 2.0` Python Stylesheet)
```python
import matplotlib.pyplot as plt
from style.cavs2_mpl import apply_cavs2_style, add_ols_with_ci, format_booktabs_plate

apply_cavs2_style()  # or: plt.style.use("style/compbond_academic.mplstyle")
```

---

## Non-Copyright Compliance & Legal Disclaimer

CompBond **does not scrape, reproduce, or distribute copyrighted NCCI Holdings, Inc. proprietary manuals or subscriber-only loss-cost tables**. All class code pricing ranges are broad, publicly observable benchmark ranges compiled from public State Department of Insurance filings, Independent Rating Bureaus, and Monopolistic State Funds. All BLS QCEW, BLS SOII, and Oregon DCBS series are compiled from official public U.S. government releases. Datasets are provided strictly for academic research, economic journalism, and educational benchmarking — not legal, tax, or actuarial advice. See [`METHODOLOGY.md`](METHODOLOGY.md) for complete provenance and caveats.

---

## License & Citation

Published under [**Creative Commons Attribution 4.0 International (CC BY 4.0)**](LICENSE).

### BibTeX
```bibtex
@dataset{compbond_open_data_2026,
  author       = {Yang, Shuo and {CompBond Research Desk}},
  title        = {{CompBond 2026 US Workers' Compensation, Surety Bond, Longitudinal BLS \& Oregon DCBS Open Datasets}},
  year         = {2026},
  month        = dec,
  version      = {2026.12.5},
  publisher    = {Zenodo / Prepflora Ltd (CompBond)},
  doi          = {10.5281/zenodo.24745495},
  license      = {CC-BY-4.0},
  url          = {https://doi.org/10.5281/zenodo.24745495}
}
```

### APA
> Yang, S. (ORCID: [0009-0006-5709-4716](https://orcid.org/0009-0006-5709-4716)), & CompBond Research Desk (Prepflora Ltd). (2026). *CompBond 2026 US Workers' Compensation, Surety Bond, Longitudinal BLS & Oregon DCBS Open Datasets* (Version 2026.12.5) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.24745495 (Canonical reference: https://compbond.com/methodology)

---

## Corrections & Contributions

Spotted a newly published state SAWW rate bulletin, statutory bond limit amendment, or agency form revision? Open a GitHub Issue with the official `.gov` / `.gov.uk` citation or submit via [compbond.com/contact](https://compbond.com/contact). Verified statutory corrections are audited and patched within **5 business days**.
