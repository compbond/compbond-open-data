---
license: cc-by-4.0
language:
  - en
pretty_name: "CompBond 2026 US Workers' Compensation, Surety Bond, BLS QCEW/SOII & Oregon DCBS Open Datasets"
size_categories:
  - 1K<n<10K
task_categories:
  - tabular-regression
  - tabular-classification
tags:
  - workers-compensation
  - surety-bonds
  - insurance
  - labor-economics
  - actuarial
  - bls-qcew
  - bls-soii
  - oregon-dcbs
  - us-states
  - open-data
  - public-policy
  - legal-compliance
configs:
  - config_name: state_wc_2026
    data_files: "data/state-wc-2026.csv"
  - config_name: state_bonds_2026
    data_files: "data/state-bonds-2026.csv"
  - config_name: state_settlement_2026
    data_files: "data/state-settlement-2026.csv"
  - config_name: class_codes_2026
    data_files: "data/class-codes-2026.csv"
  - config_name: bls_saww_2026
    data_files: "data/bls-saww-2026.csv"
  - config_name: panel_bls_qcew_2019_2026
    data_files: "data/panel-bls-qcew-2019-2026.csv"
  - config_name: oregon_dcbs_wc_rate_ranking_2024
    data_files: "data/oregon-dcbs-wc-rate-ranking-2024.csv"
  - config_name: bls_soii_injury_rates_2021_2025
    data_files: "data/bls-soii-injury-rates-2021-2025.csv"
  - config_name: naics_class_code_bridge_2026
    data_files: "data/naics-class-code-bridge-2026.csv"
  - config_name: federal_and_intl_statutes_2026
    data_files: "data/federal-and-intl-statutes-2026.csv"
  - config_name: compliance_enforcement_2026
    data_files: "data/compliance-enforcement-2026.csv"
---

# CompBond 2026 US Workers' Compensation, Commercial Surety Bond, BLS QCEW/SOII & Oregon DCBS Open Datasets (`v2026.12.7`)

**FAIR-compliant, SHA-256 verified relational empirical dataset suite** comprising **11 tables and 1,075 observations** across all 50 U.S. states (plus District of Columbia in federal wage & Oregon DCBS panels), standardized with U.S. Census 2-digit FIPS codes, ISO 3166-1/2 identifiers, Draft 2020-12 JSON Schemas, and Frictionless Data Package v2 metadata (`CompBond Schema 2.3.0`).

- **Official Open Data Portal**: [https://compbond.com/open-data](https://compbond.com/open-data)
- **Working Papers & Empirical Research**: [https://compbond.com/research](https://compbond.com/research)
- **Live Zero-Auth REST & MCP API**: [https://compbond.com/developers](https://compbond.com/developers) (`https://compbond.com/api/mcp`)
- **Zenodo Concept DOI (Permanent Archive)**: [`10.5281/zenodo.24745495`](https://doi.org/10.5281/zenodo.24745495) (Version `v2026.12.7`: [`10.5281/zenodo.24917465`](https://doi.org/10.5281/zenodo.24917465))
- **GitHub Replication Repository**: [https://github.com/compbond/compbond-open-data](https://github.com/compbond/compbond-open-data)
- **Python Client (PyPI)**: `pip install compbond-data`
- **MCP Bridge (npm)**: `npx -y compbond-mcp`

## Dataset Overview (11 Tables · 1,075 Observations)

Organized across a transparent **four-tier epistemic provenance taxonomy**:

| Config Name | File | Rows | Epistemic Provenance Tier |
| :--- | :--- | ---: | :--- |
| `panel_bls_qcew_2019_2026` | `data/panel-bls-qcew-2019-2026.csv` | 459 | **Tier 1** — Official U.S. BLS QCEW balanced 51-jurisdiction panel (2019–2026 Q2; 40 CIPSEA-suppressed cells explicitly coded `null`) |
| `bls_soii_injury_rates_2021_2025` | `data/bls-soii-injury-rates-2021-2025.csv` | 230 | **Tier 1** — Official U.S. BLS SOII national occupational injury & illness incidence rates (46 NAICS × 5 years) |
| `bls_saww_2026` | `data/bls-saww-2026.csv` | 51 | **Tier 1** — Official BLS QCEW 2026 Q2 State Average Weekly Wage joined with 2026 exact-cent TTD caps |
| `oregon_dcbs_wc_rate_ranking_2024` | `data/oregon-dcbs-wc-rate-ranking-2024.csv` | 51 | **Tier 3** — Verbatim Oregon DCBS CY 2024 Workers' Comp Premium Rate Ranking (Report 440-2083) |
| `state_wc_2026` | `data/state-wc-2026.csv` | 50 | **Tier 2** — 50-state rating bureaus (NCCI / Independent / Monopolistic), cost index, mandate thresholds, ghost policies & exemptions |
| `state_bonds_2026` | `data/state-bonds-2026.csv` | 50 | **Tier 2** — 50-state contractor license, auto dealer, bonded title & notary surety bond statutory limits with numeric bounds |
| `state_settlement_2026` | `data/state-settlement-2026.csv` | 50 | **Tier 2** — Active 2026 exact-cent weekly TTD/PPD benefit ceilings & scheduled body-part impairment schedules |
| `class_codes_2026` | `data/class-codes-2026.csv` | 50 | **Tier 4** — 50 core U.S. workers' comp class code rate priors & bureau classification rules |
| `naics_class_code_bridge_2026` | `data/naics-class-code-bridge-2026.csv` | 46 | **Tier 4** — Atomic 1NF many-to-many crosswalk bridging NAICS codes to NCCI workers' comp class codes |
| `compliance_enforcement_2026` | `data/compliance-enforcement-2026.csv` | 25 | **Tier 2** — Primary-source 2026 statutory enforcement penalties & legislative effective dates |
| `federal_and_intl_statutes_2026` | `data/federal-and-intl-statutes-2026.csv` | 14 | **Tier 2** — U.S. federal (ERISA 412, FMCSA BMC-84, Miller Act, CBP, FECA) & UK ELCI statutory rules |

## Loading in Python (`datasets`)

```python
from datasets import load_dataset

# Load any of the 11 tables by config name
wc = load_dataset("Hooollyshit/us-workers-comp-surety-open-data", "state_wc_2026", split="train")
panel = load_dataset("Hooollyshit/us-workers-comp-surety-open-data", "panel_bls_qcew_2019_2026", split="train")
print(wc[0])
```

## Companion Empirical Working Papers

1. **Data Descriptor**: *A Relational Dataset of U.S. State Workers' Compensation Statutes, Commercial Surety Mandates, BLS QCEW Wages, and National Industry Injury Rates (2019–2026)* — [compbond.com/research/us-workers-comp-surety-open-dataset](https://compbond.com/research/us-workers-comp-surety-open-dataset)
2. **Working Paper A**: *Delegated Screening and Insurance Market Inertia: Evidence from Mandatory Surety & Coverage Thresholds* — [compbond.com/research/delegated-screening-insurance-market-inertia](https://compbond.com/research/delegated-screening-insurance-market-inertia) (`DOI: 10.5281/zenodo.25044367`)
3. **Working Paper B**: *The Political Economy of Statutory Financial Responsibility: Border-County Evidence from U.S. Construction* — [compbond.com/research/political-economy-statutory-financial-responsibility](https://compbond.com/research/political-economy-statutory-financial-responsibility) (`DOI: 10.5281/zenodo.25046402`)

## License & Citation

- **Data License**: [CC BY 4.0 International](https://creativecommons.org/licenses/by/4.0/) (underlying U.S. federal and state government data and statutes are public domain).
- **Publisher**: Prepflora Ltd (CompBond Research Desk, UK Company No. 17274007).

```bibtex
@dataset{yang2026compbond,
  author       = {Yang, Shuo and {CompBond Research Desk}},
  title        = {CompBond 2026 US Workers' Compensation, Surety Bond, Longitudinal BLS \& Oregon DCBS Open Datasets},
  year         = 2026,
  publisher    = {Zenodo},
  version      = {v2026.12.7},
  doi          = {10.5281/zenodo.24745495},
  url          = {https://compbond.com/open-data}
}
```
