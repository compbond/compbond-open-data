# US Construction, 1099 Gig Economy, LLC Legal-Form & Border-County Macro Panel (2000–2026)

- **Permanent Zenodo Dataset DOI (DataCite)**: [`10.5281/zenodo.25092659`](https://doi.org/10.5281/zenodo.25092659) (Concept DOI: [`10.5281/zenodo.25092658`](https://doi.org/10.5281/zenodo.25092658))
- **Kaggle Dataset**: [`compbond/us-construction-labor-border-county-panel`](https://www.kaggle.com/datasets/compbond/us-construction-labor-border-county-panel)
- **Companion Executable Notebook (Border-County DiD + CA $100K LLC Lock-In + 1099/HPI Macro)**: [`compbond/us-construction-1099-llc-and-border-county-did`](https://www.kaggle.com/code/compbond/us-construction-1099-llc-and-border-county-did)
- **Companion Academic Working Papers**:
  - **Sister Paper B (Political Economy & LLC Lock-In)**: *The Political Economy and Optimal Architecture of Statutory Financial Responsibility: Contractors vs. Auto Dealers* — Zenodo DOI [`10.5281/zenodo.25046402`](https://doi.org/10.5281/zenodo.25046402) · SSRN [`#7807738`](https://ssrn.com/abstract=7807738)
  - **Flagship Paper A (Macro & Border-County External Validity)**: *Delegated Screening vs. Insurance Market Inertia* — Zenodo DOI [`10.5281/zenodo.25044367`](https://doi.org/10.5281/zenodo.25044367) · SSRN [`#7807658`](https://ssrn.com/abstract=7807658)
- **Interactive Tools & Public API**: [compbond.com/developers](https://compbond.com/developers) · [compbond.com/open-data](https://compbond.com/open-data) · [compbond.com/bonds](https://compbond.com/bonds)
- **License**: CC BY-SA 4.0 (Kaggle) / CC BY 4.0 (upstream CompBond Open Data & Zenodo archive)

## Table Inventory (15 Clean CSVs · 113,106 Rows · 186 Documented Columns · 5.36 MB · Zero PII)

| File | Rows | Cols | Scope |
| --- | --: | --: | --- |
| `census_nes_nonemployers_2019_2024.csv` | 18,198 | 9 | 51-jurisdiction U.S. Census Nonemployer Statistics (1099 independent contractors & solo businesses) by NAICS & legal form (2019–2024) |
| `qcew_border_counties_2019_2026.csv` | 15,058 | 12 | Quarterly BLS QCEW establishments, employment & wages across contiguous state-border counties (2019 Q1 – 2026 Q2) |
| `bls_bed_construction_flows_2019_2026.csv` | 14,674 | 10 | Quarterly BLS Business Employment Dynamics establishment births, deaths, openings & closings (2019 Q1 – 2026 Q1) |
| `census_cbp_longitudinal_2010_2023.csv` | 14,261 | 13 | 14-year Census County Business Patterns panel by Legal Form of Organization (`C`, `S`, `P`/LLC, `Z` Sole Prop) across construction, auto dealers, retail, wholesale & services |
| `census_cbp_size_and_payroll_2019_2023.csv` | 12,725 | 12 | 5-year Census CBP firm-size distributions (`<5`, `5–9`, `10–19`, `20+` employees) & annual payroll across 10 NAICS codes |
| `qcew_surety_did_panel_2019_2026.csv` | 10,710 | 17 | 51-jurisdiction × 30-quarter BLS QCEW DiD panel covering Construction (`23`, `236`, `237`, `238`), Auto Dealers (`4411`), Professional Services (`541`) & Total Private (`10`) |
| `qcew_size_class_q1_2019_2026.csv` | 10,503 | 10 | First-quarter BLS QCEW establishment size-class panel (`size_code` 1–9) for small-firm vs. large-firm decomposition |
| `qcew_state_4digit_2361_2362_2019_2026.csv` | 7,650 | 12 | 4-digit NAICS construction subsector QCEW panel (`2361` Residential, `2362` Commercial, `2381`/`2382`/`2383` Specialty Trades) |
| `fhfa_state_hpi_quarterly_2000_2026.csv` | 5,457 | 5 | 27-year quarterly FHFA All-Transactions House Price Index (`2000 Q1 – 2026 Q3`, 51 jurisdictions × 107 quarters) |
| `bfs_state_quarterly_2019_2026.csv` | 3,162 | 11 | Quarterly U.S. Census Business Formation Statistics (`BA`, `HBA`, `WBA`, `CBA` new business applications, 2019 Q1 – 2026 Q3) |
| `census_bps_state_annual_2019_2025.csv` | 469 | 9 | Annual Census Building Permits Survey residential units & valuation (2019–2025) |
| `census_border_county_pairs.csv` | 103 | 9 | Lookup table of 103 contiguous cross-state border county pairs across 10 U.S. state-border segments (`OR-WA`, `ID-WA`, `CA-OR`, `CA-NV`, `AZ-CA`, `NJ-NY`, `NJ-PA`, `DE-NJ`, `ID-OR`, `NV-OR`) |
| `census_state_population_2020_2025.csv` | 51 | 11 | Official U.S. Census Vintage 2025 state resident population estimates (2020–2025) |
| `surety_institutional_controls_50states.csv` | 50 | 37 | 50-state statutory audit of Shavell financial-responsibility regimes, recovery funds, CGL mandates, deposit caps, vehicle taxes, direct-sales bans & NCSL tiers |
| `gov_consumer_enforcement_claims_panel.csv` | 35 | 9 | Audited state agency enforcement & consumer claim records (WA L&I, OR CCB, CA CSLB, CA CMVRC) |
| `CHECKSUMS.sha256` | — | — | Cryptographic SHA-256 verification digests for all 15 CSV files |

## Local Verification & Reproduction

```bash
python3 scripts/build_construction_macro_vertical.py
python3 kaggle-verticals/us-construction-labor-border-county-panel/analyze_construction_macro_panel.py
node scripts/generate_kaggle_covers.mjs
```
