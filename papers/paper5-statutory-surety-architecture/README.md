# Replication Package — Sister Paper B

**Title:** *The Political Economy and Optimal Architecture of Statutory Financial Responsibility: Contractors vs. Auto Dealers*
**Author:** Shuo Yang (CompBond Research Program)
**Format:** AEA Data Editor Compliant Replication Package (Zero Third-Party Python Dependencies)

---

## 1. Overview & Shared Replication Architecture

This directory contains the standalone manuscript, zero-drift table generator, vector figure renderer, and tri-format compiler (`.pdf`, 100% 7-bit ASCII APA 7 `.tex`, ISO/IEC 29500-1 `.docx`) for **Sister Paper B**. All empirical inputs are read directly from the SHA-256-locked econometric master output `../paper4-surety-asymmetry/outputs/paper4_metrics.json` produced by the shared CompBond pipeline (`../paper4-surety-asymmetry/replicate_paper4.py` and `../paper4-surety-asymmetry/run_paper_a_b_upgrades.py`).

Micro industrial-organization evidence on Washington's 2024 contractor bond reform and insurer back-book pricing inertia resides separately in Companion Paper A ([`../paper4-surety-asymmetry/`](../paper4-surety-asymmetry/)).

---

## 2. End-to-End Replication Commands

```bash
# 1. Verify upstream 26-file SHA-256 dataset lock & recompute master metrics (optional if already run)
(cd ../paper4-surety-asymmetry/data && shasum -a 256 -c CHECKSUMS.sha256)
(cd ../paper4-surety-asymmetry && python3 replicate_paper4.py)

# 2. Generate Paper B's 4 zero-drift Booktabs tables (T1-T4)
python3 generate_tables_paper5.py

# 3. Render Paper B's 3 publication vector figures (.svg, .pdf, 366-DPI .png)
python3 render_figures_paper5.py

# 4. Inject tables, pass Zero-Drift + De-Jargonization Gate, and compile PDF / LaTeX / DOCX
python3 build_pdfs_paper5.py
```

---

## 3. Mapping of Tables & Figures to Source Code

| Deliverable | Output File / Anchor | Source Module |
|---|---|---|
| Table 1 (50-State Taxonomy, Fisher Exact & Freedman–Lane) | `AUTO_TABLE:T1` | `econ_core_paper4.py::fisher_exact_2x2` + `replicate_paper4.py` |
| Table 2 (Cross-Sector 50/50 vs. 9/50 & Zero-Tax States) | `AUTO_TABLE:T2` | `replicate_paper4.py` (Module 1–2) |
| Table 3 (CA `$100k` LLC Steady-State & True 2010–23 Ranks) | `AUTO_TABLE:T3` | `run_paper_a_b_upgrades.py::compute_paper_b_exact_fixes` |
| Table 4 (Zero-Hardcode Dealer Break-Even Frontier & `CVC § 11711`) | `AUTO_TABLE:T4` | `econ_core_paper4.py::compute_sufficient_statistics_frontier` |
| Figures 1–3 | `figures/fig{1..3}_*.{svg,pdf,png}` | `render_figures_paper5.py::build_fig{1..3}` |

---

## 4. License

Code is released under the MIT License and derived data/documentation under CC-BY-4.0; see [`LICENSE`](LICENSE).
