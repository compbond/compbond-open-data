#!/usr/bin/env python3
"""
Builds two self-contained, FAIR-compliant Zenodo Dataset release .zip archives:
  1. compbond-us-surety-insurance-switching-rdd-panel-v1.0.0.zip (Dataset A / Paper A)
  2. compbond-us-construction-labor-border-county-panel-v1.0.0.zip (Dataset B / Paper B)

Output directory: ../../releases/zenodo/ (outside Git repositories to avoid binary bloat).

Each archive includes:
  - All SHA-256 verified CSV data tables (11 CSVs / 177,026 rows; 15 CSVs / 113,106 rows)
  - CHECKSUMS.sha256 (byte-identical cryptographic manifest)
  - README.md (standalone Zenodo archival edition with zero pending/dead links)
  - CODEBOOK.md (complete auto-generated variable dictionary: 158/158 & 186/186 cols)
  - LICENSE (CC BY 4.0 data & documentation / MIT code & scripts)
  - analyze_*.py (zero-dependency 8-point QA & empirical reproduction script)
  - notebook/*.ipynb (executable CAVS 2.0 Jupyter Notebook, clean without kernel-metadata.json)
  - dataset-cover.png (2400x1200 CAVS 2.0 overview plate)

Post-packaging audit automatically unzips both archives to a clean temp dir and runs:
  - Junk-file check (zero __MACOSX, .DS_Store, ._*, kernel-metadata.json)
  - Cryptographic SHA-256 verification against CHECKSUMS.sha256
  - Zero-dependency QA & empirical auditor script execution
"""

from __future__ import annotations

import csv
import hashlib
import importlib.util
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT.parent / "releases" / "zenodo"
LICENSE_PATH = ROOT / "LICENSE"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load module {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def count_csv_shape(csv_path: Path) -> tuple[int, int]:
    with csv_path.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.reader(fh)
        header = next(reader)
        rows = sum(1 for _ in reader)
    return rows, len(header)


def build_codebook(title: str, subtitle: str, pkg_dir: Path, column_schemas: dict) -> str:
    total_rows = 0
    total_cols = 0
    sections: list[str] = []

    for fname, (table_desc, cols) in column_schemas.items():
        csv_path = pkg_dir / fname
        n_rows, n_cols = count_csv_shape(csv_path)
        assert n_cols == len(cols), f"Column count mismatch on {fname}: {n_cols} vs {len(cols)}"
        total_rows += n_rows
        total_cols += n_cols

        lines = [
            f"## `{fname}`",
            "",
            f"- **Shape**: `{n_rows:,}` rows × `{n_cols}` columns",
            f"- **Description**: {table_desc}",
            "",
            "| # | Column | Type | Definition |",
            "| ---: | :--- | :--- | :--- |",
        ]
        for idx, (col_name, col_type, col_desc) in enumerate(cols, start=1):
            safe_desc = col_desc.replace("|", "\\|")
            lines.append(f"| {idx} | `{col_name}` | `{col_type}` | {safe_desc} |")
        lines.append("")
        sections.append("\n".join(lines))

    header = "\n".join(
        [
            f"# Variable Dictionary (CODEBOOK) — {title}",
            "",
            f"> {subtitle}",
            f"> **Coverage**: `{len(column_schemas)}` CSV tables · `{total_rows:,}` total rows · `{total_cols}` documented columns (`100%` schema coverage).",
            "> **License**: CC BY 4.0 (Data, Schemas & Documentation) · Public-domain U.S. federal/state government records under `17 U.S.C. § 105`.",
            "",
            "---",
            "",
        ]
    )
    return header + "\n".join(sections)


def build_readme_a(pkg_dir: Path) -> str:
    return """# Insurance Churn & Carrier Switching: 149K Natural Experiment RDD Panel (Zenodo Archival Release v1.0.0)

**Authors**: Shuo Yang (ORCID [`0009-0006-5709-4716`](https://orcid.org/0009-0006-5709-4716)) & CompBond Research Desk (Prepflora Ltd, UK Company No. `17274007`)  
**Companion Flagship Working Paper (Paper A)**: *Delegated Screening vs. Insurance Market Inertia: Evidence from Mandatory Commercial Surety Bonds* — Zenodo DOI [`10.5281/zenodo.25044367`](https://doi.org/10.5281/zenodo.25044367) · SSRN [`#7807658`](https://ssrn.com/abstract=7807658)  
**Kaggle Mirror & Executable Cloud Notebook**: [`compbond/us-surety-insurance-switching-rdd-panel`](https://www.kaggle.com/datasets/compbond/us-surety-insurance-switching-rdd-panel) · [`insurance-churn-switching-rdd-and-ml-baseline`](https://www.kaggle.com/code/compbond/insurance-churn-switching-rdd-and-ml-baseline)  
**GitHub Repository & Open Data Portal**: [`compbond/compbond-open-data`](https://github.com/compbond/compbond-open-data/tree/main/kaggle-verticals/us-surety-insurance-switching-rdd-panel) · [compbond.com/open-data](https://compbond.com/open-data) · [compbond.com/developers](https://compbond.com/developers)  
**License**: Dual License — **CC BY 4.0** (data compilation, documentation & schemas) / **MIT** (Python QA scripts & Jupyter notebook). See [`LICENSE`](LICENSE).

---

## Archive Contents (11 Clean CSVs · 177,026 Rows · 158 Documented Columns · Zero PII)

| File | Rows | Cols | Scope |
| --- | --: | --: | --- |
| `wa_li_rd_incumbent_renewals_2022_2025.csv` | 148,967 | 44 | De-identified 2021–2024 Washington L&I contractor renewal micro-panel around the July 1, 2024 2.5× bond shock (`2SHB 1534`) with daily running variable `days_from_jul1`, churn (`non_renewed`), switching (`switched_naic_at_renewal`), impairment, and 152 NAIC carrier codes |
| `wa_li_incumbent_carrier_switching.csv` | 12,011 | 9 | Directed `old_carrier -> new_carrier` transition matrix covering 157,563 incumbent firm transitions across 411 commercial surety carriers |
| `wa_li_new_entrants_carriers_2019_2026.csv` | 6,037 | 8 | Disjoint post- and pre-reform new entrant carrier market shares (`37,879` newly licensed contractors across `147` carriers) |
| `wa_li_license_cohorts_2019_2026.csv` | 5,525 | 8 | Monthly entry and expiration contractor license cohorts (`2019–2028`) by tier, entity structure, and status |
| `or_ccb_active_licenses_carriers_2023_2026.csv` | 3,628 | 7 | Neighboring Oregon CCB cross-state placebo registry (`56,605` active licensed contractors across `96` NAIC groups) |
| `wa_li_bonds_monthly_2019_2026.csv` | 573 | 6 | Monthly WA L&I surety bond filing counts by statutory penal sum (`$6k/$12k -> $15k/$30k` First-Stage compliance) |
| `wa_li_bond_rider_vs_rewrite_2024_2026.csv` | 174 | 13 | Bond-ID mechanism audit across 36 NAIC carriers decomposing same-carrier upgrades into exact same-ID riders (`95.2%`) vs. cancel-and-rewrite |
| `wa_li_monthly_entrants_detrended_2019_2026.csv` | 90 | 13 | Monthly WA new contractor entrants (`2019-01` to `2026-06`) alongside unshocked Electrical (`EC`) and Plumbing (`PC`) placebo controls |
| `surety_credit_tier_pricing_benchmarks.csv` | 11 | 19 | Commercial surety annual underwriting rates & incremental premium shock by FICO credit tier (`Preferred`, `Standard`, `Subprime`) |
| `gov_recovery_fund_severity_anchors.csv` | 5 | 13 | Audited state contractor & auto-dealer recovery fund claim frequencies and mean payouts (`MN`, `VA`, `MD`, `CA`) |
| `surety_reform_events_2022_2025.csv` | 5 | 18 | Statutory enactment/effective dates, penal-sum jumps, phase-in windows, and confounders for WA, OR, CA, MD, and NJ reforms |
| `CHECKSUMS.sha256` | — | — | Cryptographic SHA-256 verification digests for all 11 CSV files |
| `CODEBOOK.md` | — | — | Complete variable dictionary covering all 158 columns across all 11 CSVs |
| `analyze_surety_switching_panel.py` | — | — | Zero-dependency Python 8-point QA, zero-PII & empirical verification script |
| `notebook/insurance-churn-switching-rdd-and-ml-baseline.ipynb` | — | — | Standalone CAVS 2.0 Jupyter Notebook reproducing Fuzzy RDD, OOT churn/switching ML baselines & carrier migration flows |
| `dataset-cover.png` | — | — | 2400×1200 publication-grade CAVS 2.0 visual summary plate |

---

## Standalone Verification & Reproduction

After unzipping this archive, run directly inside the extracted folder:

```bash
# 1. Verify 11/11 SHA-256 cryptographic file digests (use sha256sum -c on Linux)
shasum -a 256 -c CHECKSUMS.sha256

# 2. Run zero-dependency 8-point QA, zero-PII & empirical benchmark auditor
python3 analyze_surety_switching_panel.py

# 3. Execute companion CAVS 2.0 Jupyter notebook (requires pandas, numpy, scipy, scikit-learn, matplotlib)
jupyter nbconvert --to notebook --execute notebook/insurance-churn-switching-rdd-and-ml-baseline.ipynb
```

## Primary Provenance & Privacy Notice

All contractor-level microdata are compiled exclusively from public Washington State Department of Labor & Industries open data registries (`m8qx-ubtq`, `bzff-4fmt`) and Oregon Construction Contractors Board public license registries, strictly de-identified prior to archival release (`0` names, `0` addresses, `0` phone numbers, `0` emails, `0` UBI/FEIN/SSN identifiers).

## Recommended Citation

```bibtex
@techreport{yang2026delegated_screening_inertia,
  author      = {Yang, Shuo},
  title       = {Delegated Screening vs. Insurance Market Inertia: Evidence from Mandatory Commercial Surety Bonds},
  institution = {CompBond Research Program (Prepflora Ltd)},
  year        = {2026},
  month       = dec,
  doi         = {10.5281/zenodo.25044367},
  url         = {https://doi.org/10.5281/zenodo.25044367}
}
```
"""


def build_readme_b(pkg_dir: Path) -> str:
    return """# US Construction, 1099 Gig Economy, LLC Legal-Form & Border-County Macro Panel (2000–2026, Zenodo Archival Release v1.0.0)

**Authors**: Shuo Yang (ORCID [`0009-0006-5709-4716`](https://orcid.org/0009-0006-5709-4716)) & CompBond Research Desk (Prepflora Ltd, UK Company No. `17274007`)  
**Companion Academic Working Papers**:
- **Sister Paper B (Political Economy & CA $100K LLC Lock-In)**: *The Political Economy and Optimal Architecture of Statutory Financial Responsibility: Contractors vs. Auto Dealers* — Zenodo DOI [`10.5281/zenodo.25046402`](https://doi.org/10.5281/zenodo.25046402) · SSRN [`#7807738`](https://ssrn.com/abstract=7807738)
- **Flagship Paper A (Macro & Border-County External Validity)**: *Delegated Screening vs. Insurance Market Inertia: Evidence from Mandatory Commercial Surety Bonds* — Zenodo DOI [`10.5281/zenodo.25044367`](https://doi.org/10.5281/zenodo.25044367) · SSRN [`#7807658`](https://ssrn.com/abstract=7807658)

**Kaggle Mirror & Executable Cloud Notebook**: [`compbond/us-construction-labor-border-county-panel`](https://www.kaggle.com/datasets/compbond/us-construction-labor-border-county-panel) · [`us-construction-1099-llc-and-border-county-did`](https://www.kaggle.com/code/compbond/us-construction-1099-llc-and-border-county-did)  
**GitHub Repository & Open Data Portal**: [`compbond/compbond-open-data`](https://github.com/compbond/compbond-open-data/tree/main/kaggle-verticals/us-construction-labor-border-county-panel) · [compbond.com/open-data](https://compbond.com/open-data) · [compbond.com/developers](https://compbond.com/developers)  
**License**: Dual License — **CC BY 4.0** (data compilation, documentation & schemas) / **MIT** (Python QA scripts & Jupyter notebook). See [`LICENSE`](LICENSE).

---

## Archive Contents (15 Clean CSVs · 113,106 Rows · 186 Documented Columns · Zero PII)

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
| `CODEBOOK.md` | — | — | Complete variable dictionary covering all 186 columns across all 15 CSVs |
| `analyze_construction_macro_panel.py` | — | — | Zero-dependency Python 8-point QA, zero-PII & empirical verification script |
| `notebook/us-construction-1099-llc-and-border-county-did.ipynb` | — | — | Standalone CAVS 2.0 Jupyter Notebook reproducing CA LLC lock-in, 103 border-county spatial DiD, 1099 economy & FHFA housing cycles |
| `dataset-cover.png` | — | — | 2400×1200 publication-grade CAVS 2.0 visual summary plate |

---

## Standalone Verification & Reproduction

After unzipping this archive, run directly inside the extracted folder:

```bash
# 1. Verify 15/15 SHA-256 cryptographic file digests (use sha256sum -c on Linux)
shasum -a 256 -c CHECKSUMS.sha256

# 2. Run zero-dependency 8-point QA, zero-PII & empirical benchmark auditor
python3 analyze_construction_macro_panel.py

# 3. Execute companion CAVS 2.0 Jupyter notebook (requires pandas, numpy, scipy, matplotlib)
jupyter nbconvert --to notebook --execute notebook/us-construction-1099-llc-and-border-county-did.ipynb
```

## Primary Provenance & Public-Domain Boundary

Underlying U.S. federal statistical series (U.S. Census CBP, NES, BFS, BPS, Population; U.S. Bureau of Labor Statistics QCEW & BED; FHFA House Price Index) originate from official public-domain government releases (`17 U.S.C. § 105`). CC BY 4.0 applies to CompBond's harmonized compilation, 50-state institutional audit, border-county lookup crosswalks, documentation, and schema metadata.

## Recommended Citation

```bibtex
@techreport{yang2026statutory_surety_architecture,
  author      = {Yang, Shuo},
  title       = {The Political Economy and Optimal Architecture of Statutory Financial Responsibility: Contractors vs. Auto Dealers},
  institution = {CompBond Research Program (Prepflora Ltd)},
  year        = {2026},
  month       = dec,
  doi         = {10.5281/zenodo.25046402},
  url         = {https://doi.org/10.5281/zenodo.25046402}
}
```
"""


def write_zip_file(zip_path: Path, top_dir_name: str, entries: list[tuple[str, bytes]]) -> None:
    """Writes a deterministic, clean ZIP archive with Unix permissions and zero macOS metadata."""
    fixed_dt = (2026, 12, 11, 12, 0, 0)
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for rel_path, payload in sorted(entries, key=lambda x: x[0]):
            arcname = f"{top_dir_name}/{rel_path}"
            zi = zipfile.ZipInfo(filename=arcname, date_time=fixed_dt)
            zi.compress_type = zipfile.ZIP_DEFLATED
            # Executable bit for .py scripts, standard 0644 for data/docs
            mode = 0o755 if rel_path.endswith(".py") else 0o644
            zi.external_attr = (mode & 0xFFFF) << 16
            zf.writestr(zi, payload)


def verify_zip_archive(zip_path: Path, top_dir_name: str, analyzer_name: str, expected_csvs: int) -> dict:
    """Extracts the zip into a fresh temp directory and runs full integrity + QA verification."""
    with zipfile.ZipFile(zip_path, "r") as zf:
        bad_zip_test = zf.testzip()
        if bad_zip_test is not None:
            raise AssertionError(f"Corrupted member in {zip_path.name}: {bad_zip_test}")
        names = zf.namelist()
        for n in names:
            if "__MACOSX" in n or ".DS_Store" in n or "/._" in n or n.endswith("kernel-metadata.json"):
                raise AssertionError(f"Junk file found inside {zip_path.name}: {n}")

        with tempfile.TemporaryDirectory(prefix="zenodo-zip-qa-") as tmp:
            zf.extractall(tmp)
            extracted = Path(tmp) / top_dir_name
            assert extracted.is_dir(), f"Missing top-level directory {top_dir_name}"

            # 1. Verify CHECKSUMS.sha256
            sha_proc = subprocess.run(
                ["shasum", "-a", "256", "-c", "CHECKSUMS.sha256"],
                cwd=extracted,
                capture_output=True,
                text=True,
                check=False,
            )
            if sha_proc.returncode != 0:
                raise AssertionError(f"SHA-256 check failed for {zip_path.name}:\n{sha_proc.stdout}\n{sha_proc.stderr}")
            ok_lines = [l for l in sha_proc.stdout.splitlines() if l.endswith(": OK")]
            assert len(ok_lines) == expected_csvs, f"Expected {expected_csvs} OK checksums, got {len(ok_lines)}"

            # 2. Verify standalone analyzer script
            qa_proc = subprocess.run(
                [sys.executable, analyzer_name],
                cwd=extracted,
                capture_output=True,
                text=True,
                check=False,
            )
            if qa_proc.returncode != 0:
                raise AssertionError(f"QA script failed for {zip_path.name}:\n{qa_proc.stdout}\n{qa_proc.stderr}")

            # 3. Verify CODEBOOK.md, README.md, LICENSE, notebook exist and contain zero pending SocArXiv links
            readme_txt = (extracted / "README.md").read_text(encoding="utf-8")
            assert "udezb_v1" not in readme_txt and "eapcn_v1" not in readme_txt, "Pending SocArXiv link leaked into Zenodo README!"
            assert (extracted / "CODEBOOK.md").stat().st_size > 2000
            assert (extracted / "LICENSE").stat().st_size > 1000
            nb_files = list((extracted / "notebook").glob("*.ipynb"))
            assert len(nb_files) == 1, f"Expected 1 notebook inside {zip_path.name}, found {nb_files}"

    raw = zip_path.read_bytes()
    return {
        "file": str(zip_path),
        "bytes": len(raw),
        "mb": round(len(raw) / (1024 * 1024), 2),
        "members": len(names),
        "csv_verified": expected_csvs,
        "md5": hashlib.md5(raw).hexdigest(),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "qa_stdout": qa_proc.stdout.strip(),
    }


def package_dataset(
    *,
    tag: str,
    top_dir_name: str,
    zip_name: str,
    pkg_dir: Path,
    publisher_script: Path,
    analyzer_name: str,
    notebook_name: str,
    readme_text: str,
) -> dict:
    mod = load_module(f"pub_{tag}", publisher_script)
    csv_files = [f for f in mod.DATA_FILES if f.endswith(".csv")]
    codebook_md = build_codebook(mod.TITLE, mod.SUBTITLE, pkg_dir, mod.COLUMN_SCHEMAS)

    entries: list[tuple[str, bytes]] = []
    # 1. All CSVs
    for fname in csv_files:
        entries.append((fname, (pkg_dir / fname).read_bytes()))
    # 2. CHECKSUMS.sha256
    entries.append(("CHECKSUMS.sha256", (pkg_dir / "CHECKSUMS.sha256").read_bytes()))
    # 3. Standalone README.md, CODEBOOK.md, LICENSE
    entries.append(("README.md", readme_text.encode("utf-8")))
    entries.append(("CODEBOOK.md", codebook_md.encode("utf-8")))
    entries.append(("LICENSE", LICENSE_PATH.read_bytes()))
    # 4. Zero-dependency QA & empirical script
    entries.append((analyzer_name, (pkg_dir / analyzer_name).read_bytes()))
    # 5. Clean executable Jupyter Notebook (exclude kernel-metadata.json)
    entries.append((f"notebook/{notebook_name}", (pkg_dir / "notebook" / notebook_name).read_bytes()))
    # 6. CAVS 2.0 overview cover PNG
    entries.append(("dataset-cover.png", (pkg_dir / "dataset-cover.png").read_bytes()))

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    zip_path = OUT_DIR / zip_name
    write_zip_file(zip_path, top_dir_name, entries)
    return verify_zip_archive(zip_path, top_dir_name, analyzer_name, len(csv_files))


def main() -> int:
    pkg_a_dir = ROOT / "kaggle-verticals" / "us-surety-insurance-switching-rdd-panel"
    pkg_b_dir = ROOT / "kaggle-verticals" / "us-construction-labor-border-county-panel"

    res_a = package_dataset(
        tag="v4",
        top_dir_name="compbond-us-surety-insurance-switching-rdd-panel-v1.0.0",
        zip_name="compbond-us-surety-insurance-switching-rdd-panel-v1.0.0.zip",
        pkg_dir=pkg_a_dir,
        publisher_script=ROOT / "scripts" / "publish_surety_switching_rdd_kaggle.py",
        analyzer_name="analyze_surety_switching_panel.py",
        notebook_name="insurance-churn-switching-rdd-and-ml-baseline.ipynb",
        readme_text=build_readme_a(pkg_a_dir),
    )

    res_b = package_dataset(
        tag="v5",
        top_dir_name="compbond-us-construction-labor-border-county-panel-v1.0.0",
        zip_name="compbond-us-construction-labor-border-county-panel-v1.0.0.zip",
        pkg_dir=pkg_b_dir,
        publisher_script=ROOT / "scripts" / "publish_construction_macro_kaggle.py",
        analyzer_name="analyze_construction_macro_panel.py",
        notebook_name="us-construction-1099-llc-and-border-county-did.ipynb",
        readme_text=build_readme_b(pkg_b_dir),
    )

    for label, res in [("ZENODO DATASET A (Vertical #4 / Paper A)", res_a), ("ZENODO DATASET B (Vertical #5 / Paper B)", res_b)]:
        print(f"\n=== {label} ===")
        print(f"  Archive  : {res['file']}")
        print(f"  Size     : {res['mb']:.2f} MB ({res['bytes']:,} bytes) | {res['members']} files | {res['csv_verified']}/{res['csv_verified']} CSV SHA-256 OK")
        print(f"  MD5      : {res['md5']}")
        print(f"  SHA-256  : {res['sha256']}")
        print("  Standalone QA output:")
        for line in res["qa_stdout"].splitlines():
            print(f"    {line}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
