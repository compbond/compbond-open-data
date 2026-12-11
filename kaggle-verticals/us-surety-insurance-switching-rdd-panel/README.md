# Insurance Churn & Carrier Switching: 149K Natural Experiment RDD Panel

- **Permanent Zenodo Dataset DOI (DataCite)**: [`10.5281/zenodo.25090935`](https://doi.org/10.5281/zenodo.25090935) (Concept DOI: [`10.5281/zenodo.25090934`](https://doi.org/10.5281/zenodo.25090934))
- **Kaggle Dataset**: [`compbond/us-surety-insurance-switching-rdd-panel`](https://www.kaggle.com/datasets/compbond/us-surety-insurance-switching-rdd-panel)
- **Companion Executable Notebook (Causal RDD + LightGBM Churn/Switching Baseline + Carrier Flows)**: [`compbond/insurance-churn-switching-rdd-and-ml-baseline`](https://www.kaggle.com/code/compbond/insurance-churn-switching-rdd-and-ml-baseline)
- **Flagship Working Paper (Paper A)**: *Delegated Screening vs. Insurance Market Inertia: Evidence from Mandatory Commercial Surety Bonds* — Zenodo DOI [`10.5281/zenodo.25044367`](https://doi.org/10.5281/zenodo.25044367) · SSRN [`#7807658`](https://ssrn.com/abstract=7807658)
- **Interactive Tools & Public API**: [compbond.com/bonds/contractor-license/washington](https://compbond.com/bonds/contractor-license/washington) · [compbond.com/developers](https://compbond.com/developers) · [compbond.com/open-data](https://compbond.com/open-data)
- **License**: CC BY-SA 4.0 (Kaggle) / CC BY 4.0 (upstream CompBond Open Data & Zenodo archive)

## Table Inventory (11 Clean CSVs · 177,026 Rows · 158 Documented Columns · 19.85 MB · Zero PII)

| File | Rows | Cols | Scope |
| --- | --: | --: | --- |
| `wa_li_rd_incumbent_renewals_2022_2025.csv` | 148,967 | 44 | De-identified 2021–2024 Washington L&I contractor renewal micro-panel around the July 1, 2024 2.5× bond shock (`2SHB 1534`) with daily running variable `days_from_jul1`, churn (`non_renewed`), switching (`switched_naic_at_renewal`), impairment, and 152 NAIC carrier codes |
| `wa_li_incumbent_carrier_switching.csv` | 12,011 | 9 | Directed `old_carrier → new_carrier` transition matrix covering 157,563 incumbent firm transitions across 411 commercial surety carriers |
| `wa_li_new_entrants_carriers_2019_2026.csv` | 6,037 | 8 | Disjoint post- and pre-reform new entrant carrier market shares (`37,879` newly licensed contractors across `147` carriers) |
| `wa_li_license_cohorts_2019_2026.csv` | 5,525 | 8 | Monthly entry and expiration contractor license cohorts (`2019–2028`) by tier, entity structure, and status |
| `or_ccb_active_licenses_carriers_2023_2026.csv` | 3,628 | 7 | Neighboring Oregon CCB cross-state placebo registry (`56,605` active licensed contractors across `96` NAIC groups) |
| `wa_li_bonds_monthly_2019_2026.csv` | 573 | 6 | Monthly WA L&I surety bond filing counts by statutory penal sum (`$6k/$12k → $15k/$30k` First-Stage compliance) |
| `wa_li_bond_rider_vs_rewrite_2024_2026.csv` | 174 | 13 | Bond-ID mechanism audit across 36 NAIC carriers decomposing same-carrier upgrades into exact same-ID riders (`95.2%`) vs. cancel-and-rewrite |
| `wa_li_monthly_entrants_detrended_2019_2026.csv` | 90 | 13 | Monthly WA new contractor entrants (`2019-01` to `2026-06`) alongside unshocked Electrical (`EC`) and Plumbing (`PC`) placebo controls |
| `surety_credit_tier_pricing_benchmarks.csv` | 11 | 19 | Commercial surety annual underwriting rates & incremental premium shock by FICO credit tier (`Preferred`, `Standard`, `Subprime`) |
| `gov_recovery_fund_severity_anchors.csv` | 5 | 13 | Audited state contractor & auto-dealer recovery fund claim frequencies and mean payouts (`MN`, `VA`, `MD`, `CA`) |
| `surety_reform_events_2022_2025.csv` | 5 | 18 | Statutory enactment/effective dates, penal-sum jumps, phase-in windows, and confounders for WA, OR, CA, MD, and NJ reforms |
| `CHECKSUMS.sha256` | — | — | Cryptographic SHA-256 verification digests for all 11 CSV files |

## Local Verification & Reproduction

```bash
# Recompile all 11 Kaggle CSVs from frozen Paper 4 microdata
python3 scripts/build_surety_switching_rdd_vertical.py

# Run zero-dependency 8-point QA & empirical auditor
python3 kaggle-verticals/us-surety-insurance-switching-rdd-panel/analyze_surety_switching_panel.py

# Render CAVS 2.0 2400x1200 Retina cover PNG
node scripts/generate_kaggle_covers.mjs
```
