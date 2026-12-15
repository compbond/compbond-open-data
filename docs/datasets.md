# Datasets & Schema (`v2026.12.8` · Schema `2.3.0`)

All **11 harmonized relational tables (`1,075` observations across `22` CSV + JSON files)** are validated against Draft 2020-12 JSON Schemas (`additionalProperties: false`), linked via Frictionless Data Package primary/foreign keys (`datapackage.json`), and cryptographically verified via `CHECKSUMS.sha256`.

Every U.S. state table carries **US Census 2-digit FIPS codes (`state_fips`)**, **ISO 3166-1 / ISO 3166-2 codes**, and **US Census Regions & Divisions** for clean econometric joins with BLS, Census, ACS, NAIC, and FRED datasets.

---

## Complete 11-Table Inventory

| # | Table Slug | Rows | Cols | Epistemic Tier & Provenance | Direct Portal Mirror |
| :-: | :--- | ---: | ---: | :--- | :--- |
| 1 | `class-codes-2026` | 50 | 17 | **Tier 4** (`public_benchmark_range`) | [JSON](https://compbond.com/data/class-codes-2026.json) · [CSV](https://compbond.com/data/class-codes-2026.csv) |
| 2 | `state-wc-2026` | 50 | 28 | **Mixed Tier 2/3/4** (`statutory_exact` + Oregon DCBS + cost index) | [JSON](https://compbond.com/data/state-wc-2026.json) · [CSV](https://compbond.com/data/state-wc-2026.csv) |
| 3 | `state-bonds-2026` | 50 | 37 | **Tier 2** (`statutory_exact`, 50-state contractor/dealer/title/notary limits) | [JSON](https://compbond.com/data/state-bonds-2026.json) · [CSV](https://compbond.com/data/state-bonds-2026.csv) |
| 4 | `state-settlement-2026` | 50 | 40 | **Tier 2** (`statutory_exact`, exact-cent 2026 TTD/PPD caps, `ppd_regime_type`, `statutory_arm_cap_usd`, strict `null` scheduled weeks for 14 non-scheduled states) | [JSON](https://compbond.com/data/state-settlement-2026.json) · [CSV](https://compbond.com/data/state-settlement-2026.csv) |
| 5 | `federal-and-intl-statutes-2026` | 14 | 15 | **Tier 2** (`statutory_exact`, ERISA 412, FMCSA BMC-84, Miller Act, UK ELCI) | [JSON](https://compbond.com/data/federal-and-intl-statutes-2026.json) · [CSV](https://compbond.com/data/federal-and-intl-statutes-2026.csv) |
| 6 | `bls-saww-2026` | 50 | 19 | **Tier 1** (`bls_official_qcew` `2026 Q2` SAWW & TTD adequacy) | [JSON](https://compbond.com/data/bls-saww-2026.json) · [CSV](https://compbond.com/data/bls-saww-2026.csv) |
| 7 | `panel-bls-qcew-2019-2026` | 459 | 25 | **Tier 1** (`bls_official_qcew`, 51 jurisdictions × 9 periods, CIPSEA-clean) | [JSON](https://compbond.com/data/panel-bls-qcew-2019-2026.json) · [CSV](https://compbond.com/data/panel-bls-qcew-2019-2026.csv) |
| 8 | `oregon-dcbs-wc-rate-ranking-2024` | 51 | 16 | **Tier 3** (`oregon_dcbs_official`, Report `440-2083`) | [JSON](https://compbond.com/data/oregon-dcbs-wc-rate-ranking-2024.json) · [CSV](https://compbond.com/data/oregon-dcbs-wc-rate-ranking-2024.csv) |
| 9 | `bls-soii-injury-rates-2021-2025` | 230 | 17 | **Tier 1** (`bls_official_soii`, 46 NAICS × 5 years, 43 leaf industries) | [JSON](https://compbond.com/data/bls-soii-injury-rates-2021-2025.json) · [CSV](https://compbond.com/data/bls-soii-injury-rates-2021-2025.csv) |
| 10 | `compliance-enforcement-2026` | 25 | 19 | **Tier 2** (`statutory_exact` + `regulatory_rule`, ISO 3166-1/2) | [JSON](https://compbond.com/data/compliance-enforcement-2026.json) · [CSV](https://compbond.com/data/compliance-enforcement-2026.csv) |
| 11 | `naics-class-code-bridge-2026` | 46 | 9 | **Tier 4** (`heuristic_crosswalk`, atomic 1NF dual-FK bridge) | [JSON](https://compbond.com/data/naics-class-code-bridge-2026.json) · [CSV](https://compbond.com/data/naics-class-code-bridge-2026.csv) |

Full variable definitions and methodology notes are maintained in [`CODEBOOK.md`](https://github.com/compbond/compbond-open-data/blob/main/CODEBOOK.md) and [`METHODOLOGY.md`](https://github.com/compbond/compbond-open-data/blob/main/METHODOLOGY.md), and interactively explored at [compbond.com/open-data](https://compbond.com/open-data).

---

## Epistemic 4-Tier Provenance Taxonomy

CompBond explicitly separates raw government statistics and enacted statutes from derived analytical indicators:

1. **Tier 1 — Official Federal Statistics**: Verbatim U.S. Bureau of Labor Statistics QCEW & SOII series with strict CIPSEA disclosure-suppression preservation (`null`, never imputed).
2. **Tier 2 — Primary State & Federal Statutes**: Exact-cent TTD/PPD benefit caps, surety bond minimums, and enforcement rules traced to state `.gov` agencies, state codes, eCFR, and UK `.gov.uk`.
3. **Tier 3 — Independent Government Benchmark Studies**: Verbatim Oregon DCBS CY 2024 51-jurisdiction Workers' Compensation Premium Rate Ranking (Report `440-2083`).
4. **Tier 4 — Transparent Heuristic Priors & Crosswalks**: Broad public class-code benchmark ranges, heuristic cost multipliers (externally validated against Oregon DCBS at Pearson `r = 0.8269`), and atomic NAICS-to-class-code mappings.

---

## Cryptographic Verification

```bash
git clone https://github.com/compbond/compbond-open-data.git
cd compbond-open-data
shasum -a 256 -c CHECKSUMS.sha256
python3 scripts/validate_datasets.py
```
