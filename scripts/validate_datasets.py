#!/usr/bin/env python3
"""
CompBond Open Data — Publication-Grade Automated Academic Quality & Integrity Validator
=======================================================================================

Zero-dependency Python 3 verification suite enforcing:
  1. JSON Schema Draft 2020-12 structural compliance for all 10 datasets (879 records).
  2. Exact 100% 1NF CSV <-> JSON parity (columns, order, row count, and cell values).
  3. 50-state & 51-jurisdiction (incl. DC FIPS 11) cross-table referential integrity.
  4. Strict actuarial, statutory, and econometric invariants:
     - Bureau governance split (35 NCCI / 11 Independent / 4 Monopolistic = 50).
     - Settlement exact cents rounding, PPD <= TTD, and scheduled max arithmetic.
     - Bond min <= max & notary boolean/integer nullability consistency.
     - Oregon DCBS 51-jurisdiction rank monotonicity & 1:1 parity with state-wc-2026.
     - BLS QCEW balanced panel (51 x 9 = 459) & latest-quarter parity with bls-saww-2026.
     - BLS SOII OSHA recordkeeping subset identity (DAFW <= DART <= TRC).
  5. Scholarly prose hygiene (zero exclamation marks, no leading/trailing whitespace).
  6. Cryptographic SHA-256 verification for all 20 data files against CHECKSUMS.sha256.
  7. Frictionless Data Package (datapackage.json) 10-resource schema parity.
  8. Cross-document metadata parity (README.md, CITATION.cff, .zenodo.json,
     datapackage.json, METHODOLOGY.md, CODEBOOK.md) — version, row counts,
     ORCID attribution, and canonical github.com/compbond/compbond-open-data URLs.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
SCHEMA_DIR = ROOT / "schemas"
CHECKSUMS_PATH = ROOT / "CHECKSUMS.sha256"
DATAPACKAGE_PATH = ROOT / "datapackage.json"

DATASETS = [
    "class-codes-2026",
    "state-wc-2026",
    "state-bonds-2026",
    "state-settlement-2026",
    "federal-and-intl-statutes-2026",
    "bls-saww-2026",
    "panel-bls-qcew-2019-2026",
    "oregon-dcbs-wc-rate-ranking-2024",
    "bls-soii-injury-rates-2021-2025",
    "compliance-enforcement-2026",
]

STATE_50_DATASETS = [
    "state-wc-2026",
    "state-bonds-2026",
    "state-settlement-2026",
    "bls-saww-2026",
]

EXPECTED_50_STATES = {
    "AL": "01", "AK": "02", "AZ": "04", "AR": "05", "CA": "06",
    "CO": "08", "CT": "09", "DE": "10", "FL": "12", "GA": "13",
    "HI": "15", "ID": "16", "IL": "17", "IN": "18", "IA": "19",
    "KS": "20", "KY": "21", "LA": "22", "ME": "23", "MD": "24",
    "MA": "25", "MI": "26", "MN": "27", "MS": "28", "MO": "29",
    "MT": "30", "NE": "31", "NV": "32", "NH": "33", "NJ": "34",
    "NM": "35", "NY": "36", "NC": "37", "ND": "38", "OH": "39",
    "OK": "40", "OR": "41", "PA": "42", "RI": "44", "SC": "45",
    "SD": "46", "TN": "47", "TX": "48", "UT": "49", "VT": "50",
    "VA": "51", "WA": "53", "WV": "54", "WI": "55", "WY": "56",
}

EXPECTED_51_JURISDICTIONS = {**EXPECTED_50_STATES, "DC": "11"}


class ValidationErrorCollector:
    def __init__(self) -> None:
        self.errors: list[str] = []

    def add(self, msg: str) -> None:
        self.errors.append(msg)

    def check(self, cond: bool, msg: str) -> None:
        if not cond:
            self.errors.append(msg)


def _check_type(value: Any, expected_type: str | list[str]) -> bool:
    allowed = [expected_type] if isinstance(expected_type, str) else expected_type
    for t in allowed:
        if t == "null" and value is None:
            return True
        if t == "boolean" and isinstance(value, bool):
            return True
        if t == "integer" and isinstance(value, int) and not isinstance(value, bool):
            return True
        if t == "number" and isinstance(value, (int, float)) and not isinstance(value, bool):
            return True
        if t == "string" and isinstance(value, str):
            return True
        if t == "array" and isinstance(value, list):
            return True
        if t == "object" and isinstance(value, dict):
            return True
    return False


def validate_against_schema(
    instance: Any, schema: dict[str, Any], path: str, ec: ValidationErrorCollector
) -> None:
    if "const" in schema:
        ec.check(instance == schema["const"], f"{path}: expected const {schema['const']!r}, got {instance!r}")
        return

    if "type" in schema:
        if not _check_type(instance, schema["type"]):
            ec.add(f"{path}: expected type {schema['type']}, got {type(instance).__name__} ({instance!r})")
            return

    if "enum" in schema:
        ec.check(instance in schema["enum"], f"{path}: value {instance!r} not in enum {schema['enum']}")

    if isinstance(instance, str):
        if "minLength" in schema:
            ec.check(len(instance) >= schema["minLength"], f"{path}: string shorter than {schema['minLength']}")
        if "pattern" in schema:
            ec.check(
                re.search(schema["pattern"], instance) is not None,
                f"{path}: string {instance!r} failed regex {schema['pattern']!r}",
            )

    if isinstance(instance, (int, float)) and not isinstance(instance, bool):
        if "minimum" in schema:
            ec.check(instance >= schema["minimum"], f"{path}: {instance} < minimum {schema['minimum']}")
        if "maximum" in schema:
            ec.check(instance <= schema["maximum"], f"{path}: {instance} > maximum {schema['maximum']}")

    if isinstance(instance, list):
        if "minItems" in schema:
            ec.check(len(instance) >= schema["minItems"], f"{path}: length {len(instance)} < minItems {schema['minItems']}")
        if "maxItems" in schema:
            ec.check(len(instance) <= schema["maxItems"], f"{path}: length {len(instance)} > maxItems {schema['maxItems']}")
        if "items" in schema:
            for idx, item in enumerate(instance):
                validate_against_schema(item, schema["items"], f"{path}[{idx}]", ec)

    if isinstance(instance, dict):
        props = schema.get("properties", {})
        for req_key in schema.get("required", []):
            ec.check(req_key in instance, f"{path}: missing required key {req_key!r}")
        if schema.get("additionalProperties") is False:
            extra = set(instance.keys()) - set(props.keys())
            ec.check(not extra, f"{path}: unexpected additional properties {sorted(extra)}")
        for k, v in instance.items():
            if k in props:
                validate_against_schema(v, props[k], f"{path}.{k}", ec)


def values_match(json_val: Any, csv_str: str) -> bool:
    if json_val is None:
        return csv_str == ""
    if isinstance(json_val, bool):
        return csv_str == ("true" if json_val else "false")
    if isinstance(json_val, (int, float)):
        try:
            return math.isclose(float(csv_str), float(json_val), rel_tol=1e-9, abs_tol=1e-9)
        except ValueError:
            return False
    return str(json_val) == csv_str


def validate_csv_json_parity(
    dataset_id: str, json_payload: dict[str, Any], ec: ValidationErrorCollector
) -> None:
    csv_path = DATA_DIR / f"{dataset_id}.csv"
    ec.check(csv_path.exists(), f"{dataset_id}: missing CSV file {csv_path}")
    if not csv_path.exists():
        return

    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        csv_fields = list(reader.fieldnames or [])
        csv_rows = list(reader)

    json_fields = json_payload["fields"]
    json_records = json_payload["records"]

    ec.check(
        csv_fields == json_fields,
        f"{dataset_id}: CSV headers != JSON fields ({len(csv_fields)} vs {len(json_fields)})",
    )
    ec.check(
        len(csv_rows) == len(json_records) == json_payload["record_count"],
        f"{dataset_id}: row count mismatch (csv={len(csv_rows)}, json={len(json_records)}, count={json_payload['record_count']})",
    )

    for idx, (jrec, crow) in enumerate(zip(json_records, csv_rows)):
        ec.check(list(jrec.keys()) == json_fields, f"{dataset_id}[{idx}]: record key order mismatch")
        for col in json_fields:
            if not values_match(jrec.get(col), crow.get(col, "")):
                ec.add(
                    f"{dataset_id}[{idx}].{col}: CSV/JSON mismatch (json={jrec.get(col)!r} vs csv={crow.get(col)!r})"
                )


def validate_prose_hygiene(dataset_id: str, records: list[dict[str, Any]], ec: ValidationErrorCollector) -> None:
    for idx, rec in enumerate(records):
        for col, val in rec.items():
            if isinstance(val, str):
                ec.check(val == val.strip(), f"{dataset_id}[{idx}].{col}: leading/trailing whitespace")
                ec.check("!" not in val, f"{dataset_id}[{idx}].{col}: informal exclamation mark found: {val!r}")
                ec.check(
                    val.lower() not in {"undefined", "nan", "null", "none"},
                    f"{dataset_id}[{idx}].{col}: sentinel null/NaN string found: {val!r}",
                )


def validate_domain_invariants(loaded: dict[str, dict[str, Any]], ec: ValidationErrorCollector) -> None:
    # 1. Class codes invariants
    cc_recs = loaded["class-codes-2026"]["records"]
    ec.check(len({r["code"] for r in cc_recs}) == 50, "class-codes-2026: expected 50 unique codes")
    for r in cc_recs:
        ec.check(
            r["rate_low_per_100"] <= r["benchmark_mid_per_100"] <= r["rate_high_per_100"],
            f"class-codes-2026[{r['code']}]: invalid rate ordering",
        )

    # 2. Cross-table 50-state referential integrity
    geo_snapshots: dict[str, dict[str, tuple[str, str, str, str, str, str]]] = {}
    for ds_id in STATE_50_DATASETS:
        state_map: dict[str, tuple[str, str, str, str, str, str]] = {}
        for r in loaded[ds_id]["records"]:
            sc = r["state_code"]
            ec.check(sc in EXPECTED_50_STATES, f"{ds_id}: unexpected state_code {sc!r}")
            ec.check(r["state_fips"] == EXPECTED_50_STATES.get(sc), f"{ds_id}[{sc}]: FIPS mismatch")
            ec.check(r["iso_3166_2"] == f"US-{sc}", f"{ds_id}[{sc}]: ISO 3166-2 mismatch")
            state_map[sc] = (
                r["state_fips"], r["iso_3166_2"], r["state_name"],
                r["slug"], r["census_region"], r["census_division"],
            )
        ec.check(set(state_map.keys()) == set(EXPECTED_50_STATES.keys()), f"{ds_id}: missing states")
        geo_snapshots[ds_id] = state_map

    base_geo = geo_snapshots["state-wc-2026"]
    for ds_id in STATE_50_DATASETS[1:]:
        ec.check(geo_snapshots[ds_id] == base_geo, f"{ds_id}: geographic keys != state-wc-2026")

    # 3. Bureau counts (35 NCCI, 11 Independent, 4 Monopolistic)
    wc_recs = loaded["state-wc-2026"]["records"]
    b_counts = (
        sum(1 for r in wc_recs if r["bureau_type"] == "NCCI"),
        sum(1 for r in wc_recs if r["bureau_type"] == "Independent Bureau"),
        sum(1 for r in wc_recs if r["bureau_type"] == "Monopolistic State Fund"),
    )
    ec.check(b_counts == (35, 11, 4), f"state-wc-2026: bureau split {b_counts} != (35, 11, 4)")

    # 4. Oregon DCBS CY 2024 (51 jurisdictions incl. DC) + 1:1 parity with state-wc-2026
    or_recs = loaded["oregon-dcbs-wc-rate-ranking-2024"]["records"]
    or_by_code = {r["state_code"]: r for r in or_recs}
    ec.check(set(or_by_code.keys()) == set(EXPECTED_51_JURISDICTIONS.keys()), "oregon-dcbs: expected 51 jurisdictions")
    ec.check([r["rank_2024"] for r in or_recs] == list(range(1, 52)), "oregon-dcbs: rank_2024 must be 1..51")
    for prev, curr in zip(or_recs, or_recs[1:]):
        ec.check(
            prev["index_rate_per_100_payroll_usd"] >= curr["index_rate_per_100_payroll_usd"],
            f"oregon-dcbs: index rate not monotonically non-increasing between {prev['state_code']} and {curr['state_code']}",
        )
    for r in wc_recs:
        sc = r["state_code"]
        or_row = or_by_code.get(sc)
        if or_row:
            ec.check(r["oregon_dcbs_2024_rank"] == or_row["rank_2024"], f"state-wc[{sc}]: Oregon rank drift")
            ec.check(
                math.isclose(r["oregon_dcbs_2024_index_usd"], or_row["index_rate_per_100_payroll_usd"], abs_tol=1e-6),
                f"state-wc[{sc}]: Oregon index drift",
            )

    # 5. State bonds parsed numeric invariants
    for r in loaded["state-bonds-2026"]["records"]:
        sc = r["state_code"]
        cmin, cmax = r["contractor_bond_min_usd"], r["contractor_bond_max_usd"]
        if cmin is not None and cmax is not None:
            ec.check(cmin <= cmax, f"state-bonds[{sc}]: contractor min > max")
        ec.check(r["dealer_bond_min_usd"] <= r["dealer_bond_max_usd"], f"state-bonds[{sc}]: dealer min > max")
        ec.check(
            (r["notary_bond_usd"] is not None) == r["notary_bond_required"],
            f"state-bonds[{sc}]: notary_bond_usd nullability != notary_bond_required",
        )

    # 6. State settlement exact cents & derived scheduled caps
    settle_ttd: dict[str, int] = {}
    for r in loaded["state-settlement-2026"]["records"]:
        sc = r["state_code"]
        settle_ttd[sc] = r["max_weekly_ttd_usd"]
        ec.check(r["max_weekly_ppd_usd"] <= r["max_weekly_ttd_usd"], f"state-settlement[{sc}]: PPD > TTD")
        ec.check(r["max_weekly_ppd_exact_usd"] <= r["max_weekly_ttd_exact_usd"], f"state-settlement[{sc}]: exact PPD > TTD")
        ec.check(
            abs(r["max_weekly_ttd_exact_usd"] - r["max_weekly_ttd_usd"]) <= 0.51,
            f"state-settlement[{sc}]: exact TTD diverges from rounded integer by >$0.51",
        )
        ec.check(
            abs(r["max_weekly_ppd_exact_usd"] - r["max_weekly_ppd_usd"]) <= 0.51,
            f"state-settlement[{sc}]: exact PPD diverges from rounded integer by >$0.51",
        )
        ec.check(r["arm_scheduled_max_usd"] == r["arm_weeks"] * r["max_weekly_ppd_usd"], f"state-settlement[{sc}]: arm max mismatch")
        ec.check(r["leg_scheduled_max_usd"] == r["leg_weeks"] * r["max_weekly_ppd_usd"], f"state-settlement[{sc}]: leg max mismatch")
        ec.check(r["hand_scheduled_max_usd"] == r["hand_weeks"] * r["max_weekly_ppd_usd"], f"state-settlement[{sc}]: hand max mismatch")

    # 7. BLS SAWW 2026 Q1 parity with settlement & 2019-2026 panel
    bls_2026 = {r["state_code"]: r for r in loaded["bls-saww-2026"]["records"]}
    for sc, r in bls_2026.items():
        ec.check(r["statutory_max_ttd_usd"] == settle_ttd[sc], f"bls-saww[{sc}]: TTD mismatch vs state-settlement-2026")
        expected_ratio = round((r["statutory_max_ttd_usd"] / r["bls_avg_weekly_wage_usd"]) * 100.0, 1)
        ec.check(math.isclose(r["ttd_cap_to_bls_saww_pct"], expected_ratio, abs_tol=0.11), f"bls-saww[{sc}]: ratio mismatch")

    panel_recs = loaded["panel-bls-qcew-2019-2026"]["records"]
    panel_keys = {(r["state_code"], r["period_label"]) for r in panel_recs}
    ec.check(len(panel_keys) == 51 * 9, f"panel-bls-qcew: expected 459 unique (state, period_label) cells, got {len(panel_keys)}")
    latest_saww_period = loaded["bls-saww-2026"]["bls_period"]
    for r in panel_recs:
        sc = r["state_code"]
        ec.check(r["state_fips"] == EXPECTED_51_JURISDICTIONS.get(sc), f"panel-bls-qcew[{sc}]: FIPS mismatch")
        if r["construction_disclosure_suppressed"]:
            for col in (
                "construction_avg_weekly_wage_usd",
                "construction_yoy_wage_chg_pct",
                "construction_employment",
                "construction_wages_usd",
                "construction_payroll_share_pct",
                "construction_employment_share_pct",
            ):
                ec.check(
                    r[col] is None,
                    f"panel-bls-qcew[{sc},{r['year']}]: CIPSEA-suppressed row must have {col}=null",
                )
        else:
            ec.check(
                r["construction_employment"] is not None and r["construction_employment"] < r["total_covered_employment"],
                f"panel-bls-qcew[{sc},{r['year']}]: disclosed con emp invalid or >= total",
            )
            ec.check(
                r["construction_wages_usd"] is not None and r["construction_wages_usd"] < r["total_covered_wages_usd"],
                f"panel-bls-qcew[{sc},{r['year']}]: disclosed con wages invalid or >= total",
            )
            ec.check(
                r["construction_avg_weekly_wage_usd"] is not None and r["construction_avg_weekly_wage_usd"] >= 500,
                f"panel-bls-qcew[{sc},{r['year']}]: disclosed con avg weekly wage missing or < 500",
            )
        if r["period_label"] == latest_saww_period and sc in bls_2026:
            ec.check(
                r["total_covered_avg_weekly_wage_usd"] == bls_2026[sc]["bls_avg_weekly_wage_usd"],
                f"panel-bls-qcew[{sc},{latest_saww_period}]: SAWW mismatch vs bls-saww-2026",
            )

    # 8. BLS SOII OSHA recordkeeping hierarchy invariant: DAFW <= DART <= TRC
    for r in loaded["bls-soii-injury-rates-2021-2025"]["records"]:
        trc, dart, dafw = r["trc_rate_per_100_fte"], r["dart_rate_per_100_fte"], r["dafw_rate_per_100_fte"]
        if trc is not None and dart is not None:
            ec.check(dart <= trc + 1e-6, f"bls-soii[{r['naics_code']},{r['year']}]: DART ({dart}) > TRC ({trc})")
        if dart is not None and dafw is not None:
            ec.check(dafw <= dart + 1e-6, f"bls-soii[{r['naics_code']},{r['year']}]: DAFW ({dafw}) > DART ({dart})")

    # 9. Federal & Intl invariants
    fed_recs = loaded["federal-and-intl-statutes-2026"]["records"]
    ec.check(len({r["statute_id"] for r in fed_recs}) == 14, "federal-and-intl: expected 14 unique statute_ids")
    for r in fed_recs:
        if r["statutory_ceiling_amount"] is not None:
            ec.check(r["statutory_ceiling_amount"] >= r["statutory_floor_amount"], f"federal[{r['statute_id']}]: ceiling < floor")

    # 10. Compliance enforcement 2026 invariants (25 rules, FIPS/ISO parity, floor <= ceiling)
    comp_recs = loaded["compliance-enforcement-2026"]["records"]
    ec.check(len({r["rule_id"] for r in comp_recs}) == 25, "compliance-enforcement-2026: expected 25 unique rule_ids")
    for r in comp_recs:
        jc = r["jurisdiction_code"]
        if jc in EXPECTED_50_STATES:
            ec.check(r["state_fips"] == EXPECTED_50_STATES[jc], f"compliance[{r['rule_id']}]: FIPS mismatch for {jc}")
            ec.check(r["iso_3166_2"] == f"US-{jc}", f"compliance[{r['rule_id']}]: ISO 3166-2 mismatch for {jc}")
        else:
            ec.check(jc in {"US", "GB"}, f"compliance[{r['rule_id']}]: unexpected jurisdiction_code {jc!r}")
            ec.check(r["state_fips"] is None, f"compliance[{r['rule_id']}]: non-state rule must have state_fips=null")
            ec.check(r["iso_3166_2"] == jc, f"compliance[{r['rule_id']}]: ISO code mismatch for {jc}")
        fl, cl = r["penalty_or_threshold_floor"], r["penalty_or_threshold_ceiling"]
        if fl is not None and cl is not None:
            ec.check(cl >= fl, f"compliance[{r['rule_id']}]: ceiling ({cl}) < floor ({fl})")


def validate_checksums(ec: ValidationErrorCollector) -> int:
    ec.check(CHECKSUMS_PATH.exists(), "Missing CHECKSUMS.sha256")
    if not CHECKSUMS_PATH.exists():
        return 0
    lines = [ln.strip() for ln in CHECKSUMS_PATH.read_text(encoding="utf-8").splitlines() if ln.strip()]
    ec.check(len(lines) == len(DATASETS) * 2, f"CHECKSUMS.sha256: expected {len(DATASETS)*2} entries, got {len(lines)}")
    for line in lines:
        parts = line.split()
        if len(parts) != 2:
            ec.add(f"CHECKSUMS.sha256: malformed line {line!r}")
            continue
        expected_hash, rel_path = parts
        target = ROOT / rel_path
        if not target.exists():
            ec.add(f"CHECKSUMS.sha256: missing file {rel_path}")
            continue
        actual_hash = hashlib.sha256(target.read_bytes()).hexdigest()
        ec.check(actual_hash == expected_hash, f"CHECKSUMS.sha256: digest mismatch for {rel_path}")
    return len(lines)


def validate_datapackage(loaded: dict[str, dict[str, Any]], ec: ValidationErrorCollector) -> None:
    ec.check(DATAPACKAGE_PATH.exists(), "Missing datapackage.json")
    if not DATAPACKAGE_PATH.exists():
        return
    dp = json.loads(DATAPACKAGE_PATH.read_text(encoding="utf-8"))
    resources = dp.get("resources", [])
    ec.check(len(resources) == len(DATASETS), f"datapackage.json: expected {len(DATASETS)} resources, got {len(resources)}")
    by_name = {res["name"]: res for res in resources}
    for ds_id in DATASETS:
        res = by_name.get(ds_id)
        ec.check(res is not None, f"datapackage.json: missing resource {ds_id}")
        if not res:
            continue
        ec.check((ROOT / res["path"]).exists(), f"datapackage.json: missing file {res['path']}")
        dp_fields = [f["name"] for f in res.get("schema", {}).get("fields", [])]
        ec.check(
            dp_fields == loaded[ds_id]["fields"],
            f"datapackage.json[{ds_id}]: schema fields mismatch ({len(dp_fields)} vs {len(loaded[ds_id]['fields'])})",
        )


def validate_metadata_sync(loaded: dict[str, dict[str, Any]], ec: ValidationErrorCollector) -> None:
    """Enforce cross-document parity so README, CITATION.cff, .zenodo.json, datapackage.json,
    METHODOLOGY.md, and CODEBOOK.md can never drift on version, row counts, ORCID, or repo URL."""
    dp = json.loads(DATAPACKAGE_PATH.read_text(encoding="utf-8"))
    version = dp.get("version", "")
    total_rows = sum(loaded[d]["record_count"] for d in DATASETS)
    panel_rows = loaded["panel-bls-qcew-2019-2026"]["record_count"]
    suppressed_count = sum(
        1 for r in loaded["panel-bls-qcew-2019-2026"]["records"]
        if r["construction_disclosure_suppressed"]
    )
    latest_saww_period = loaded["bls-saww-2026"]["bls_period"]

    ec.check(bool(re.fullmatch(r"20\d{2}\.\d{2}\.\d+", version)), f"datapackage.json: invalid version {version!r}")
    ec.check(f"{total_rows} observations" in dp.get("description", ""), f"datapackage.json: description missing '{total_rows} observations'")
    ec.check(f"{panel_rows} rows" in dp.get("description", ""), f"datapackage.json: description missing '{panel_rows} rows'")

    # CITATION.cff parity
    cff_path = ROOT / "CITATION.cff"
    ec.check(cff_path.exists(), "Missing CITATION.cff")
    if cff_path.exists():
        cff = cff_path.read_text(encoding="utf-8")
        ec.check(f'version: "{version}"' in cff, f"CITATION.cff: version != {version}")
        ec.check(f"{total_rows} observations" in cff, f"CITATION.cff: abstract missing '{total_rows} observations'")
        ec.check(f"{panel_rows} rows" in cff, f"CITATION.cff: abstract missing '{panel_rows} rows'")
        ec.check("https://orcid.org/0009-0006-5709-4716" in cff, "CITATION.cff: missing author ORCID URL")
        ec.check("https://github.com/compbond/compbond-open-data" in cff, "CITATION.cff: missing canonical org URL")
        ec.check("Re-Min/compbond-open-data" not in cff, "CITATION.cff: legacy Re-Min URL found")

    # .zenodo.json parity
    zen_path = ROOT / ".zenodo.json"
    ec.check(zen_path.exists(), "Missing .zenodo.json")
    if zen_path.exists():
        zen = json.loads(zen_path.read_text(encoding="utf-8"))
        desc = zen.get("description", "")
        notes = zen.get("notes", "")
        ec.check(f"{total_rows} observations" in desc, f".zenodo.json: description missing '{total_rows} observations'")
        ec.check(f"{total_rows} observations" in notes, f".zenodo.json: notes missing '{total_rows} observations'")
        ec.check(f"{panel_rows} rows" in desc, f".zenodo.json: description missing '{panel_rows} rows'")
        ec.check(f"{suppressed_count} suppressed cells" in desc, f".zenodo.json: description missing '{suppressed_count} suppressed cells'")
        ec.check(latest_saww_period in desc, f".zenodo.json: description missing latest BLS period '{latest_saww_period}'")
        creators = zen.get("creators", [])
        ec.check(
            bool(creators) and bool(re.fullmatch(r"\d{4}-\d{4}-\d{4}-\d{3}[\dX]", creators[0].get("orcid", ""))),
            ".zenodo.json: primary creator missing valid bare 19-char ORCID",
        )

    # README.md parity
    readme_path = ROOT / "README.md"
    if readme_path.exists():
        readme = readme_path.read_text(encoding="utf-8")
        ec.check(f"Release-v{version}" in readme, f"README.md: release badge != v{version}")
        ec.check(f"version      = {{{version}}}" in readme, f"README.md: BibTeX version != {version}")
        ec.check(f"(Version {version})" in readme, f"README.md: APA version != {version}")
        ec.check(f"{total_rows} observations" in readme, f"README.md: missing '{total_rows} observations'")
        ec.check(f"({panel_rows} Rows)" in readme or f", {panel_rows} Rows)" in readme, f"README.md: missing panel row count {panel_rows}")
        ec.check("Re-Min/compbond-open-data" not in readme, "README.md: legacy Re-Min URL found")

    # METHODOLOGY.md & CODEBOOK.md parity
    for doc_name in ("METHODOLOGY.md", "CODEBOOK.md"):
        doc_path = ROOT / doc_name
        if doc_path.exists():
            txt = doc_path.read_text(encoding="utf-8")
            ec.check(f"v{version}" in txt, f"{doc_name}: missing version v{version}")
            ec.check(f"{total_rows} observations" in txt, f"{doc_name}: missing '{total_rows} observations'")
            ec.check("Re-Min/compbond-open-data" not in txt, f"{doc_name}: legacy Re-Min URL found")

    # Canonical repository_url & schema $id check
    for ds_id in DATASETS:
        repo_url = loaded[ds_id].get("repository_url")
        if repo_url is not None:
            ec.check(
                repo_url == "https://github.com/compbond/compbond-open-data",
                f"data/{ds_id}.json: repository_url != https://github.com/compbond/compbond-open-data",
            )
        schema_txt = (SCHEMA_DIR / f"{ds_id}.schema.json").read_text(encoding="utf-8")
        ec.check("Re-Min/compbond-open-data" not in schema_txt, f"schemas/{ds_id}.schema.json: legacy Re-Min URL found")


def main() -> int:
    ec = ValidationErrorCollector()
    loaded: dict[str, dict[str, Any]] = {}

    for ds_id in DATASETS:
        json_path = DATA_DIR / f"{ds_id}.json"
        schema_path = SCHEMA_DIR / f"{ds_id}.schema.json"
        ec.check(json_path.exists(), f"Missing dataset JSON: {json_path}")
        ec.check(schema_path.exists(), f"Missing JSON Schema: {schema_path}")
        if not (json_path.exists() and schema_path.exists()):
            continue

        payload = json.loads(json_path.read_text(encoding="utf-8"))
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        loaded[ds_id] = payload

        validate_against_schema(payload, schema, ds_id, ec)
        validate_csv_json_parity(ds_id, payload, ec)
        validate_prose_hygiene(ds_id, payload.get("records", []), ec)

    if len(loaded) == len(DATASETS):
        validate_domain_invariants(loaded, ec)
        validate_datapackage(loaded, ec)
        validate_metadata_sync(loaded, ec)

    checksum_count = validate_checksums(ec)

    if ec.errors:
        print(f"VALIDATION FAILED ({len(ec.errors)} error(s)):", file=sys.stderr)
        for err in ec.errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    total_rows = sum(loaded[d]["record_count"] for d in DATASETS)
    print(
        f"ALL CHECKS PASSED: {len(DATASETS)} datasets ({total_rows} records), "
        f"100% CSV<->JSON 1NF parity, 50-state & 51-jurisdiction FIPS referential integrity, "
        f"Oregon DCBS & BLS QCEW/SOII empirical invariants, Draft 2020-12 JSON Schema compliance, "
        f"datapackage.json + cross-doc metadata parity, and {checksum_count} SHA-256 digests verified."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
