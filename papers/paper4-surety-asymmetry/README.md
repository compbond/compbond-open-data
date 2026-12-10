# Replication Package — Flagship Paper A

**Title:** *Delegated Screening vs. Insurance Market Inertia: Evidence from Mandatory Commercial Surety Bonds*
**Author:** Shuo Yang (CompBond Research Program)
**Format:** AEA Data Editor Compliant Replication Package (Zero Third-Party Python Dependencies)

---

## 1. Overview & Companion Manuscript Structure

This directory contains the complete data, zero-dependency Python 3.9+ econometric scripts, vector figure renderer, and tri-format academic compiler (`.pdf`, 100% 7-bit ASCII APA 7 `.tex` with `\eqref` cross-references, ISO/IEC 29500-1 `.docx`) for **Flagship Paper A**, targeted to *AEJ: Economic Policy*, *Journal of Law and Economics*, *Journal of Risk and Insurance*, and *Review of Economics and Statistics*.

Macro political-economy and cross-sector licensing analyses (50-state Shavell Fisher Exact sorting, 50/50 auto-dealer vs. 9/50 contractor political economy, and California `$100,000` LLC steady-state lock-in) reside separately in the companion manuscript directory [`../paper5-statutory-surety-architecture/`](../paper5-statutory-surety-architecture/).

---

## 2. Data Availability, Provenance & SHA-256 Integrity (26 Frozen CSVs)

All 26 empirical datasets in `data/` are public-domain federal or state administrative files verified via `data/CHECKSUMS.sha256` (`26/26 OK` via `shasum -a 256 -c CHECKSUMS.sha256`):

| File in `data/` | Source & Vintage | Key Paper A Usage |
|---|---|---|
| `wa_li_rd_incumbent_renewals_2022_2025.csv` | WA L&I `m8qx-ubtq` + `bzff-4fmt` (frozen **Dec 8, 2026 22:24 PST**; live `bzff-4fmt` audit: `166,500 A + 10,732 R + 184 other`, `0 E / 0 S`) | `148,967` renewals; Active-Renewer Full-Cycle Wald Exit (All & Zero-Drift 2-Yr Cohort, symmetric `p=1` Pure 2024), Odd-Year Expiration Drift, Active-Renewer Alignment (`42.6%`), Dec 2026 Echo, True 4-Book Run-Off Exclusion (`0091`, `0158-CF`, `0084`, `2538`), Co-Primary Pure 2024 & RD-DiD Switching, Drop-Liberty Robustness (`+4.83**`), Donuts, Unconditional 2SLS, Bootstrap Lee Bounds (`B=1,000`), Unbroken-Cycle Audit (`Table A1C`), Strictly OOS Blanket Riders (`Table A1D`), One-Step `12×12` PPML Gravity (`CV_3J`), Captive State Farm, & All-3 Conduct Specs |
| `wa_li_bond_rider_vs_rewrite_2024_2026.csv` | WA L&I `bzff-4fmt` live `bondaccountid` audit (frozen **Dec 8, 2026 06:56 PST**) | `30,276` staying upgrades across 12 carriers (`95.42%` same-ID Rider test & `GEN/SPEC` switch rates) |
| `wa_li_incumbent_carrier_switching.csv` | WA L&I `m8qx-ubtq` + `bzff-4fmt` (frozen **Dec 8, 2026 22:24 PST**) | Balanced 2-year pre-2022 veteran switching panel across all 8 surviving national NAIC groups (`Figure 3a`, mean `+10.22***`, Wilcoxon `p=0.0078`) |
| `wa_li_new_entrants_carriers_2019_2026.csv` | WA L&I `m8qx-ubtq` + `bzff-4fmt` (frozen **Dec 8, 2026 22:24 PST**) | Disjoint post-reform new-entrant shares (`N=7,166`) for one-step `12×12` PPML gravity & `2025Q4` Crum & Forster MGA exit isolation |
| `wa_li_bonds_monthly_2019_2026.csv`, `wa_li_license_cohorts_2019_2026.csv`, `wa_li_monthly_entrants_detrended_2019_2026.csv` | WA L&I `m8qx-ubtq` + `bzff-4fmt` (frozen **Dec 7–8, 2026**, `161,602` cohort universe) | First-stage compliance, `SB 6170` statutory separation, 60m/48m new-entrant volume & specialty shares (`Table 3`, `Fig. 4b`) |
| `or_ccb_active_licenses_carriers_2023_2026.csv` | Oregon CCB Open Data `g77e-6bhs` (`56,605` active firms) | Apples-to-apples `2022Q1–2026Q2` Cross-State Entrant Placebo (`Table 3 Panel B`, `Fig. 4b`) & `25Q3–26Q3` Crum & Forster MGA exit benchmark |
| `qcew_surety_did_panel_2019_2026.csv` & `qcew_state_4digit_2361_2362_2019_2026.csv` | BLS QCEW API (`2019 Q1–2026 Q2`) | Auxiliary 4-state SDID (`Section 5.4`, `Table A2A–B`, explicit per-state W-2 payroll & establishments), CS-DiD, WA SDID `1×–10×` ridge regularization (`Fig. A2a`), Polyhedral HonestDiD |
| `qcew_border_counties_2019_2026.csv` & `census_border_county_pairs.csv` | BLS QCEW County API (`76` border pairs) | Contiguous cross-border county pair FE regressions (`Table A2A`, `Fig. 4a`) |
| `bls_bed_construction_flows_2019_2026.csv` | BLS BED (`2019 Q1–2026 Q1`) | Construction establishment openings, closings, and net flows (`Table A2B`) |
| `census_nes_nonemployers_2019_2024.csv` | U.S. Census Bureau Nonemployer Statistics (`2019–2024`) | Online Appendix C `1099` nonemployers DDD, `Table A2B`, & `Figure A1` pre-trend falsification |
| `gov_recovery_fund_severity_anchors.csv` & `gov_consumer_enforcement_claims_panel.csv` | MD MHIC, VA DPOR, MN DLI, OR CCB, CA CSLB official reports | Audited claim frequencies (`MN 0.34%`, `VA 0.07%`) & payout schedules (`Table 6`, `Fig. 5`) |
| `surety_institutional_controls_50states.csv`, `surety_reform_events_2022_2025.csv`, `surety_credit_tier_pricing_benchmarks.csv` | CompBond 50-state statutory audit (`v2026.12.7`) | 50-state context summary (`Online Appendix Table A2 Panel C`) & credit-tier pass-through |
| Remaining 7 auxiliary panel CSVs | Census CBP/BFS/BPS/POP, QCEW size classes, FHFA HPI | Auxiliary controls, robustness checks, and Companion Paper B inputs |

---

## 3. Computational Requirements & End-to-End Replication

- **Runtime:** Python 3.9+ standard library only (zero `pip` packages required; Headless Chrome / Chromium + macOS `swift` PDFKit or `rsvg-convert` for vector PDF/PNG rendering).
- **Expected Runtime:** ~35 seconds end-to-end from frozen CSVs (including 1,000-draw day-clustered Lee bootstrap and exact `12×12` PPML MLE).

### Step-by-Step Verification Commands

```bash
# 1. Verify cryptographic integrity of all 26 frozen datasets
(cd data && shasum -a 256 -c CHECKSUMS.sha256)

# 2. Run complete econometric pipeline (core + Paper A/B upgrades)
python3 replicate_paper4.py && python3 run_paper_a_b_upgrades.py

# 3. Generate and byte-verify all 9 zero-drift tables (T1-T6, TA1-TA3) + Zero-Hardcoded-Stars & Prose/De-Armoring Gate
python3 generate_tables_paper4.py

# 4. Render all 7 publication vector figures (Fig 1-5 + Online Appendix Fig A1-A2; .svg, .pdf, 366-DPI .png; 0 hardcoded stars)
python3 render_figures_paper4.py

# 5. Compile tri-format outputs (manuscript-paper4.pdf, pure-ASCII .tex, ISO .docx)
python3 build_pdfs_paper4.py
```

---

## 4. Mapping of Tables & Figures to Source Code

| Deliverable | Output File / Anchor | Generating Function |
|---|---|---|
| Table 1 (Washington 2SHB 1534 Institutional Parameters, Sample Audit, Active-Renewer Alignment `42.6%`, Odd-Year Drift, & Dec 2026 Echo) | `AUTO_TABLE:T1` | `generate_tables_paper4.py::build_all_tables` |
| Table 2 (Pure 6-Column Main Regression Table: Panel A Active-Renewer Full-Cycle Wald Exit across All & Zero-Drift 2-Yr Cohort with symmetric `p=1` Pure 2024; Panel B Organic Switching Excluding All 4 Run-Off Books, Co-Primary Pure 2024 & RD-DiD, Donut ±15d, Full Cycle, All Carriers Pure 2024, Unconditional 2SLS, & Bootstrap Lee Bounds) | `AUTO_TABLE:T2` | `run_paper_a_b_upgrades.py` + `econ_core_paper4.py::fuzzy_cct_and_kr_late` |
| Table 3 (Washington Monthly New Entrants & Apples-to-Apples 18-Quarter Oregon CCB Cross-State Placebo DiD) | `AUTO_TABLE:T3` | `run_paper_a_b_upgrades.py` |
| Table 4 (Clean Columnar Mechanism Tests: Tenure ITT / FS / LATE / +Carrier FE w/ `10+ vs 2-yr p=0.76`; Credit-Cliff General vs. Specialty; 30,276-Bond Rider Audit; Captive State Farm; Drop Liberty + All Run-Off Books `+4.83**`; All-3 Conduct Specs) | `AUTO_TABLE:T4` | `run_paper_a_b_upgrades.py` + `replicate_paper4.py` |
| Table 5 (Clean 3-Column Structural Carrier Gravity: One-Step 132-Cell, 90-Cell Double-LOO, & Pre-Reform PPML MLE with Exact $CV_{3J}$ Jackknife & Finite-Sample $F(2, G-1)$ Joint Test + Origin Outflow Closure) | `AUTO_TABLE:T5` | `run_paper_a_b_upgrades.py` |
| Table 6 (Sufficient-Statistics Welfare Calibration & Fee-Shifting Asymmetry Theorem: Panel A WA `$12k→$30k` Intensive Break-Even; Panel B Centerpiece `RCW 18.27.040(3)/(6)` Pretrial Settlement vs. Pure Fee-Shifting with exact `$15.30/firm-yr` wedge; Panel C Extensive Hurdles, Symmetric Servicing, Deconvolution, Kleiner–Soltas Type-I False-Exclusion, & Flow-Aligned IO Switching-Friction Bridge `$0.56–$1.94/firm-yr` amortized / `$2.79–$9.71` one-time) | `AUTO_TABLE:T6` | `econ_core_paper4.py::compute_sufficient_statistics_frontier` + `run_paper_a_b_upgrades.py` |
| Online Appendix Table A1 (All-12 WA Carriers, Corridors `358→599`, Synced Uncensored Covariates `N=599 vs. 4,379`, Great American `0084` / AmTrust `2538` Run-Off Audit, Unbroken-Cycle Tight vs. Wide Audit in Panel C, & Strictly OOS July 1 Blanket Riders in Panel D) | `AUTO_TABLE:TA1` | `run_paper_a_b_upgrades.py` + `replicate_paper4.py` |
| Online Appendix Table A2 (Auxiliary Four-State QCEW & 76 Border-County Consistency in Panel A, Macro Robustness / BLS BED / NES Pre-Trend Falsification in Panel B, & 50-State Regime Summary + Administrative API Crosswalk in Panel C) | `AUTO_TABLE:TA2` | `replicate_paper4.py` + `generate_tables_paper4.py` |
| Online Appendix Table A3 (Bandwidth × Kernel Matrix w/ Tight-FS Exit Cross-Checks & Zero-Overlap `Donut ±15d` Switching Column `6/6` sig., Quadratic `p=2/p=2` Cross-Checks, 2-Yr Pure 2024 `p=2`, Year-FE CCT / AR Honest CIs, Subgroups, Electrical Placebo, & 2021–2023 Curvature / 2-Yr Yearly Baseline Jumps / Odd-Year Drift Audit) | `AUTO_TABLE:TA3` | `run_paper_a_b_upgrades.py` |
| Main Figures 1–5 (`Fig 3a`: Paired Dumbbell Chart of All 8 Surviving National NAIC Groups; `Fig 4b`: WA vs. Oregon CCB Placebo; `Fig 5b`: `RCW 18.27.040(6)` Settlement vs. Fee-Shifting) & Online Appendix Figures A1–A2 | `figures/fig{1..5,A1,A2}_*.{svg,pdf,png}` | `render_figures_paper4.py::build_fig{1..5,A1,A2}` |

---

## 5. License

Code is released under the MIT License and derived data/documentation under CC-BY-4.0; see [`LICENSE`](LICENSE).
