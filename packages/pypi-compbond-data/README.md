# compbond-data

Zero-dependency Python client and CLI for **CompBond's 11 FAIR-archived CC BY 4.0 US Workers' Compensation, Commercial Surety Bond, BLS QCEW/SOII & Oregon DCBS Open Datasets** — with automatic **SHA-256 verification** and live **Streamable HTTP MCP** tool access.

- **Open Data Portal**: [https://compbond.com/open-data](https://compbond.com/open-data)
- **API & MCP Developer Docs**: [https://compbond.com/developers](https://compbond.com/developers)
- **Working Papers & Research**: [https://compbond.com/research](https://compbond.com/research)
- **Zenodo Concept DOI**: [`10.5281/zenodo.24745495`](https://doi.org/10.5281/zenodo.24745495)
- **GitHub Repository**: [https://github.com/compbond/compbond-open-data](https://github.com/compbond/compbond-open-data)

## Installation

```bash
pip install compbond-data
# Optional pandas support:
pip install "compbond-data[pandas]"
```

## Quick Start

```python
import compbond_data as cb

# 1. List all 11 FAIR-archived CC BY 4.0 tables (1,075 observations)
print(cb.list_tables())

# 2. Load & SHA-256 verify a dataset directly from compbond.com/data/
wc = cb.load_table("state-wc-2026")
print(len(wc["records"]), wc["records"][0]["state_name"])

# 3. Load directly into pandas (optional)
df = cb.to_dataframe("panel-bls-qcew-2019-2026")
print(df.head())

# 4. Query CompBond's zero-auth Streamable HTTP MCP server (/api/mcp)
print(cb.lookup_class_code("5551", state="CA"))
print(cb.lookup_state_wc("TX"))
print(cb.lookup_state_bond("FL"))
```

## CLI Usage

```bash
compbond-data list
compbond-data fetch oregon-dcbs-wc-rate-ranking-2024
compbond-data mcp lookup_class_code '{"query":"5551","state":"CA"}'
```

## Included Open Data Tables (Release `v2026.12.8`)

| Table | Rows | Provenance Tier |
| :--- | ---: | :--- |
| `panel-bls-qcew-2019-2026` | 459 | Tier 1 — Official US BLS QCEW longitudinal wage & employment panel (51 jurisdictions) |
| `bls-soii-injury-rates-2021-2025` | 230 | Tier 1 — Official US BLS SOII occupational injury rates (46 NAICS × 5 years) |
| `bls-saww-2026` | 51 | Tier 1 — BLS QCEW 2026 Q2 SAWW joined with statutory TTD benefit adequacy |
| `oregon-dcbs-wc-rate-ranking-2024` | 51 | Tier 3 — Verbatim Oregon DCBS CY 2024 Workers' Comp Premium Rate Ranking |
| `state-wc-2026` | 50 | Tier 2 — 50-state rating bureaus, mandate thresholds, ghost policies & exemptions |
| `state-bonds-2026` | 50 | Tier 2 — 50-state contractor, auto dealer, bonded title & notary surety bond limits |
| `state-settlement-2026` | 50 | Tier 2 — 50-state exact-cent 2026 TTD/PPD caps & scheduled body-part weeks |
| `class-codes-2026` | 50 | Tier 4 — 50 core US workers' comp class code rate priors & audit rules |
| `naics-class-code-bridge-2026` | 46 | Tier 4 — Atomic 1NF NAICS-to-NCCI class code crosswalk |
| `compliance-enforcement-2026` | 25 | Tier 2 — Primary-source 2026 statutory enforcement & penalty triggers |
| `federal-and-intl-statutes-2026` | 14 | Tier 2 — ERISA 412, FMCSA BMC-84, Miller Act, CBP & UK ELCI statutory rules |

## License & Citation

- **Python package code**: MIT License (`Prepflora Ltd / CompBond`).
- **Datasets**: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (underlying US federal & state government works are public domain).
- **Citation**: Yang, S., & CompBond Research Desk. (2026). *CompBond 2026 US Workers' Compensation, Surety Bond, Longitudinal BLS & Oregon DCBS Open Datasets (v2026.12.8)*. Zenodo. https://doi.org/10.5281/zenodo.24745495 (Version DOI: https://doi.org/10.5281/zenodo.25237271)
