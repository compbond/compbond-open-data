#!/usr/bin/env python3
"""
CompBond Open Data — Automated Kaggle Sync & New Dataset Publisher
==================================================================
Supports:
  1. Updating the flagship CompBond Open Data mirror on Kaggle (default):
       python3 scripts/publish_kaggle.py -m "Release v2026.12.4 (Schema 2.2.0): 10 tables, 828 rows"
  2. Creating a brand-new standalone public Kaggle dataset from a subset of tables:
       python3 scripts/publish_kaggle.py --create \\
         --slug us-wc-surety-compliance-rules-2026 \\
         --title "2026 US & UK WC & Surety Compliance Enforcement Rules" \\
         --subtitle "25 statutory deadlines, stop-work penalties & 14 federal/UK statutes" \\
         --tables compliance-enforcement-2026,federal-and-intl-statutes-2026
  3. Dry run (validates & inspects staging bundle without uploading):
       python3 scripts/publish_kaggle.py --dry-run

Requires:
  - Kaggle CLI >= 2.x (`~/.local/bin/kaggle`) authenticated via `~/.kaggle/access_token`
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DATAPACKAGE_PATH = ROOT / "datapackage.json"
CITATION_PATH = ROOT / "CITATION.cff"
CHECKSUMS_PATH = ROOT / "CHECKSUMS.sha256"

DEFAULT_OWNER = "compbond"
DEFAULT_SLUG = "us-workers-comp-surety-bls-open-data"
DEFAULT_TITLE = "US Workers' Comp, Surety & BLS Data (2019-2026)"


def find_kaggle_bin() -> str:
    for candidate in (
        shutil.which("kaggle"),
        str(Path.home() / ".local" / "bin" / "kaggle"),
    ):
        if candidate and Path(candidate).exists():
            return candidate
    raise RuntimeError("kaggle CLI not found. Install via: uv tool install --python 3.12 --with six kaggle")


def read_citation_meta() -> dict[str, str]:
    text = CITATION_PATH.read_text(encoding="utf-8")
    ver_m = re.search(r'^version:\s*"([^"]+)"', text, re.M)
    date_m = re.search(r'^date-released:\s*"([^"]+)"', text, re.M)
    concept_m = re.search(r'^doi:\s*"([^"]+)"', text, re.M)
    ver_doi_m = re.search(
        r'value:\s*"(10\.5281/zenodo\.\d+)"\s*\n\s*description:\s*"Zenodo Version DOI for release v',
        text,
    )
    version = ver_m.group(1) if ver_m else "2026.12.7"
    version_doi = ver_doi_m.group(1) if ver_doi_m else "10.5281/zenodo.24917465"
    version_id = version_doi.split(".")[-1]
    return {
        "version": version,
        "release_tag": f"v{version}",
        "date_released": date_m.group(1) if date_m else "2026-12-04",
        "concept_doi": concept_m.group(1) if concept_m else "10.5281/zenodo.24745495",
        "version_doi": version_doi,
        "zenodo_record_url": f"https://zenodo.org/records/{version_id}",
    }


def count_csv_rows(csv_path: Path) -> int:
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        return max(0, sum(1 for _ in csv.reader(f)) - 1)


def map_kaggle_field_type(dp_type: str) -> str:
    return {
        "string": "string",
        "integer": "integer",
        "number": "number",
        "boolean": "boolean",
        "date": "date",
    }.get(dp_type, "string")


def build_flagship_description(dp: dict, cite: dict, selected_resources: list[dict]) -> str:
    table_lines = []
    total_rows = 0
    for idx, res in enumerate(selected_resources, 1):
        fname = Path(res["path"]).name
        rows = count_csv_rows(DATA_DIR / fname)
        total_rows += rows
        desc = res.get("title", fname)
        table_lines.append(f"| {idx} | `{fname}` | {rows} | {desc} |")

    num_tables = len(selected_resources)
    schema_ver = "2.2.0"
    table_md = "\n".join(table_lines)

    return f"""# US Workers' Compensation, Surety Bonds, BLS QCEW/SOII, Oregon DCBS & 2026 Compliance Open Data (2019–2026)

- **Interactive Web Explorer & Live .gov APIs**: [https://compbond.com/open-data](https://compbond.com/open-data)
- **Permanent Zenodo Concept DOI**: `{cite['concept_doi']}` ([https://doi.org/{cite['concept_doi']}](https://doi.org/{cite['concept_doi']}))
- **Versioned Zenodo Archive (`{cite['release_tag']}`)**: `{cite['version_doi']}` ([{cite['zenodo_record_url']}]({cite['zenodo_record_url']}))
- **GitHub Repository (JSON Schemas, Codebook & Validator)**: [https://github.com/compbond/compbond-open-data](https://github.com/compbond/compbond-open-data)
- **License**: Creative Commons Attribution 4.0 International (**CC BY 4.0**)

---

## Dataset Summary

**CompBond Open Data (`{cite['release_tag']}`, Schema `{schema_ver}`)** is a harmonized relational, SHA-256 verified open dataset suite covering **{num_tables} CSV tables ({total_rows} observations)** across US workers' compensation actuarial benchmarks, 50-state statutory disability ceilings, commercial surety bond limits, official federal/state government panels, an atomic 1NF NAICS-to-class-code bridge table, and 2026 statutory enforcement deadlines & penalty schedules.

Every jurisdiction row includes standardized **2-digit US Census FIPS (`01`–`56`)**, **ISO 3166-2 (`US-AL`–`US-WY`)**, and **Census Region/Division** keys so researchers can join any table cleanly in SQL, DuckDB, Python (`pandas` / `polars`), or R (`tidyverse`).

### Relational Table Inventory ({num_tables} Tables · {total_rows} Rows)

| # | File | Rows | Key Empirical / Statutory Coverage |
| :-: | --- | --: | --- |
{table_md}

---

## Key Empirical Highlights

1. **External Convergent Validity (Oregon DCBS CY 2024, `n = 50`)**: CompBond's 2026 state rate index correlates with official Oregon DCBS Report 440-2083 index rates at **Pearson `r = 0.8269`**, **midrank Spearman `ρ = 0.8472`**, **OLS `R² = 0.6838`** ([2026 50-State Cost Index 2.0](https://compbond.com/reports/2026-us-workers-comp-surety-index)).
2. **Six-Year Wage Inflation vs. TTD Cap Lag (`2019–2026 Q2`)**: Across 51 jurisdictions in the 9-period BLS QCEW panel (`459` rows, including live `2026 Q1 Rev 1` & bonus-free `2026 Q2`), mean annual SAWW rose **+32.9%** (`$1,059.9` → `$1,408.1`, `+4.85%/yr` CAGR; `2026 Q2` mean `$1,402.0`), while active 2026 exact-cent statutory TTD ceilings span a **3.71x** national spread (`$654.63/wk` in MS to `$2,431.00/wk` in IA; median `$1,305.25/wk`) and `2026 Q2` adequacy ratios span **57.4%** (GA) to **201.4%** (IA; median **98.2%**) ([2026 Benefit Adequacy Study](https://compbond.com/reports/workers-comp-benefit-adequacy-2026)).
3. **Companion Vertical Dataset on Kaggle**: For a deeper 46-NAICS OSHA safety & econometric cross-section with a 6-chart replication notebook, see [compbond/us-workplace-safety-wages-osha-panel](https://www.kaggle.com/datasets/compbond/us-workplace-safety-wages-osha-panel).
3. **Frequency vs. Severity in Occupational Safety (`2021–2025 BLS SOII`)**: Crosswalking 16 private NAICS sectors against WC class codes reveals how OSHA injury frequency (`TRC`/`DART`) diverges from catastrophic severity loss costs (`DAFW ≤ DART ≤ TRC` verified 100%) ([2021–2025 Workplace Injury Study](https://compbond.com/reports/us-workplace-injury-rates-bls-soii)).
4. **2026 Statutory Enforcement & Penalty Matrix (`compliance-enforcement-2026.csv`)**: Machine-readable federal and state compliance rules verified against live eCFR (`49 CFR § 387.307` through `91 FR 45661`, `29 CFR § 2520.104-46` 5% NQA waiver, `19 CFR § 113.13` 15-day cure), California CSLB SB 216/1455/291, FL/CA/NY stop-work penalties, and UK HSE mandates.

---

## Quick Start (Python)

```python
import pandas as pd

BASE = "/kaggle/input/us-workers-comp-surety-bls-open-data"
wc = pd.read_csv(f"{{BASE}}/state-wc-2026.csv", dtype={{"state_fips": str}})
saww = pd.read_csv(f"{{BASE}}/bls-saww-2026.csv", dtype={{"state_fips": str}})
rules = pd.read_csv(f"{{BASE}}/compliance-enforcement-2026.csv", dtype={{"state_fips": str}})

merged = wc.merge(
    saww[["state_fips", "bls_avg_weekly_wage_usd", "ttd_cap_to_bls_saww_pct"]],
    on="state_fips",
)
print("External validity Pearson r:", merged["rate_multiplier"].corr(merged["oregon_dcbs_2024_index_usd"]).round(4))
print(merged.nsmallest(5, "ttd_cap_to_bls_saww_pct")[["state_code", "bls_avg_weekly_wage_usd", "ttd_cap_to_bls_saww_pct"]])
print("2026 compliance rules by domain:\n", rules["domain"].value_counts())
```

---

## Citation (CC BY 4.0)

> Yang, S. (ORCID: [0009-0006-5709-4716](https://orcid.org/0009-0006-5709-4716)), & CompBond Research Desk (Prepflora Ltd). (2026). *CompBond Open Data ({cite['release_tag']}): US Workers' Compensation, Surety Bonds, Longitudinal BLS QCEW/SOII, Oregon DCBS & 2026 Compliance Enforcement Benchmarks* [Data set]. Zenodo. https://doi.org/{cite['concept_doi']} (Version DOI: https://doi.org/{cite['version_doi']})
"""


def build_resources_meta(selected_resources: list[dict]) -> list[dict]:
    out = []
    for res in selected_resources:
        fname = Path(res["path"]).name
        fields = []
        for f in res.get("schema", {}).get("fields", []):
            fields.append({
                "name": f["name"],
                "type": map_kaggle_field_type(f.get("type", "string")),
                "description": f"1NF column `{f['name']}` ({f.get('type', 'string')}) from {res.get('name', fname)}.",
            })
        out.append({
            "path": fname,
            "description": res.get("description") or res.get("title") or fname,
            "schema": {"fields": fields},
        })
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate & publish CompBond Open Data to Kaggle.")
    parser.add_argument("-m", "--message", default="", help="Version notes message (required for version updates).")
    parser.add_argument("--create", action="store_true", help="Create a brand-new public Kaggle dataset instead of updating.")
    parser.add_argument("--owner", default=DEFAULT_OWNER, help=f"Kaggle username/org (default: {DEFAULT_OWNER}).")
    parser.add_argument("--slug", default=DEFAULT_SLUG, help=f"Dataset slug (default: {DEFAULT_SLUG}).")
    parser.add_argument("--title", default=DEFAULT_TITLE, help="Dataset title.")
    parser.add_argument("--subtitle", default="", help="Dataset subtitle (20-80 chars).")
    parser.add_argument("--tables", default="", help="Comma-separated subset of dataset names (default: all tables in datapackage.json).")
    parser.add_argument("--metadata-only", action="store_true", help="Only push updated dataset-metadata.json without creating a new file version.")
    parser.add_argument("--dry-run", action="store_true", help="Validate and build staging metadata without uploading.")
    args = parser.parse_args()

    # 1. Run mandatory academic validator first
    print("[1/4] Running academic validation suite (scripts/validate_datasets.py)...")
    val = subprocess.run([sys.executable, str(ROOT / "scripts" / "validate_datasets.py")], cwd=ROOT)
    if val.returncode != 0:
        print("ABORTING: validate_datasets.py failed.", file=sys.stderr)
        return val.returncode

    dp = json.loads(DATAPACKAGE_PATH.read_text(encoding="utf-8"))
    cite = read_citation_meta()
    all_resources = dp.get("resources", [])

    if args.tables:
        wanted = {t.strip() for t in args.tables.split(",") if t.strip()}
        selected = [r for r in all_resources if r["name"] in wanted]
        missing = wanted - {r["name"] for r in selected}
        if missing:
            print(f"ERROR: unknown table name(s): {sorted(missing)}", file=sys.stderr)
            return 1
    else:
        selected = all_resources

    num_tables = len(selected)
    subtitle = args.subtitle or f"50-state WC, surety bonds, TTD caps, BLS QCEW/SOII & 2026 rules ({num_tables} CSVs)"
    if not (20 <= len(subtitle) <= 80):
        print(f"ERROR: Kaggle subtitle must be 20-80 chars (got {len(subtitle)}): {subtitle!r}", file=sys.stderr)
        return 1

    description = build_flagship_description(dp, cite, selected)
    metadata = {
        "title": args.title,
        "subtitle": subtitle,
        "id": f"{args.owner}/{args.slug}",
        # Kaggle's dataset-update API supports CC-BY-SA-4.0 (while underlying canonical files remain CC BY 4.0 on Zenodo/GitHub)
        "licenses": [{"name": "CC-BY-SA-4.0"}],
        "keywords": ["business", "government", "economics", "tabular", "insurance"],
        "description": description,
        "resources": build_resources_meta(selected),
    }

    with tempfile.TemporaryDirectory(prefix="compbond-kaggle-") as tmp:
        stage = Path(tmp) / "data_upload"
        stage_meta = Path(tmp) / "meta_upload"
        stage.mkdir()
        stage_meta.mkdir()
        print(f"[2/4] Staging {num_tables} CSVs + CHECKSUMS.sha256 + dataset-metadata.json in {stage}...")
        for res in selected:
            src_csv = ROOT / res["path"]
            shutil.copy2(src_csv, stage / src_csv.name)
        shutil.copy2(CHECKSUMS_PATH, stage / "CHECKSUMS.sha256")
        meta_path = stage / "dataset-metadata.json"
        meta_path.write_text(json.dumps(metadata, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

        rich_metadata = dict(metadata)
        flagship_cover = ROOT / "assets" / "dataset-cover-flagship.png"
        if not args.tables and flagship_cover.exists():
            shutil.copy2(flagship_cover, stage_meta / flagship_cover.name)
            rich_metadata["image"] = flagship_cover.name
        (stage_meta / "dataset-metadata.json").write_text(
            json.dumps(rich_metadata, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )

        staged_files = sorted(p.name for p in stage.iterdir())
        print(f"  Staged {len(staged_files)} files: {', '.join(staged_files)}")
        print(f"  Dataset ID : {metadata['id']}")
        print(f"  Subtitle   : {metadata['subtitle']} ({len(metadata['subtitle'])} chars)")
        print(f"  License    : {metadata['licenses'][0]['name']}")
        print(f"  Resources  : {len(metadata['resources'])} annotated CSV schemas")
        if "image" in rich_metadata:
            print(f"  Cover Image: {rich_metadata['image']} ({flagship_cover.stat().st_size:,} bytes)")

        if args.dry_run:
            print("[3/4] --dry-run enabled: skipping Kaggle upload.")
            print("[4/4] DRY RUN PASSED.")
            return 0

        kaggle_bin = find_kaggle_bin()
        env = os.environ.copy()
        env["PATH"] = f"{Path.home() / '.local' / 'bin'}:{env.get('PATH', '')}"

        if args.metadata_only:
            print(f"[3/4] Pushing metadata-only update for {metadata['id']}...")
            meta_proc = subprocess.run(
                [kaggle_bin, "datasets", "metadata", "--update", "-p", str(stage_meta), metadata["id"]],
                env=env,
            )
            if meta_proc.returncode != 0:
                return meta_proc.returncode
            print(f"[4/4] DONE: Metadata synced at https://www.kaggle.com/datasets/{metadata['id']}")
            return 0

        if args.create:
            print(f"[3/4] Creating new public Kaggle dataset {metadata['id']}...")
            cmd = [kaggle_bin, "datasets", "create", "-p", str(stage), "-u"]
        else:
            version_msg = args.message or (
                f"Release {cite['release_tag']} (Schema 2.2.0): {num_tables} CSV tables, "
                f"Zenodo v2 DOI {cite['version_doi']}"
            )
            print(f"[3/4] Publishing new version to Kaggle dataset {metadata['id']}...")
            cmd = [kaggle_bin, "datasets", "version", "-p", str(stage), "-m", version_msg]

        res_proc = subprocess.run(cmd, env=env)
        if res_proc.returncode != 0:
            return res_proc.returncode

        # Sync rich metadata (subtitle, description, license, cover image, resource schemas) onto the dataset
        if not args.create:
            import time

            print("[4/4] Waiting for new Kaggle version to become ready, then pushing metadata...")
            for _ in range(20):
                st = subprocess.run(
                    [kaggle_bin, "datasets", "status", metadata["id"]],
                    env=env,
                    capture_output=True,
                    text=True,
                )
                if "ready" in (st.stdout or "").lower():
                    break
                time.sleep(3)
            meta_proc = subprocess.run(
                [kaggle_bin, "datasets", "metadata", "--update", "-p", str(stage_meta), metadata["id"]],
                env=env,
            )
            if meta_proc.returncode != 0:
                print("WARNING: metadata --update returned non-zero exit code.", file=sys.stderr)
                return meta_proc.returncode
        print(f"DONE: Kaggle dataset ready at https://www.kaggle.com/datasets/{metadata['id']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
