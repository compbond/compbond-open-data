#!/usr/bin/env python3
"""
CompBond Open Data — Publication-Grade Automated Academic Quality & Integrity Validator
=======================================================================================

Zero-dependency Python 3.9+ verification suite enforcing:
  1. JSON Schema Draft 2020-12 structural compliance for all 11 datasets (1,075 records).
  2. Exact 100% CSV <-> JSON parity (columns, order, row count, and cell values).
  3. 50-state & 51-jurisdiction (incl. DC FIPS 11) cross-table referential integrity.
  4. Strict actuarial, statutory, and econometric invariants:
     - Bureau governance split (35 NCCI / 11 Independent / 4 Monopolistic = 50).
     - Settlement exact cents rounding, PPD <= TTD, and exact-cent scheduled maxes.
     - BLS SAWW exact-cent statutory_max_ttd_usd parity & adequacy ratio arithmetic.
     - Bond min <= baseline <= max, percentage-based flag (DE), municipal-null URLs,
       and notary boolean/integer nullability consistency.
     - Compliance enforcement ISO 3166-1 / strictly nullable ISO 3166-2 consistency.
     - Oregon DCBS 51-jurisdiction rank monotonicity & 1:1 parity with state-wc-2026.
     - BLS QCEW balanced panel (51 x 9 = 459), CIPSEA null coding, and 2026 Q2 parity.
     - BLS SOII 46-NAICS x 5-yr panel (230 rows, 43 leaf), 1-decimal CSV formatting,
       OSHA subset identity (DAFW <= DART <= TRC), and dual-FK bridge parity (46 rows).
  5. Scholarly prose hygiene (zero exclamation marks, no leading/trailing whitespace).
  6. Cryptographic SHA-256 verification for all 22 data files against CHECKSUMS.sha256.
  7. Frictionless Data Package (datapackage.json) 11-resource schema parity, FULL
     primaryKey uniqueness (single & composite keys), field uniqueness/required/enum/
     pattern constraints, and FULL foreignKeys referential integrity.
  8. Cross-document metadata parity (README.md, CITATION.cff, .zenodo.json,
     datapackage.json, METHODOLOGY.md, CODEBOOK.md) — version, row counts, ORCID,
     canonical github.com/compbond/compbond-open-data URLs, and zero "strictly 1NF".
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import re
import sys
from decimal import Decimal, ROUND_HALF_UP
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
    "naics-class-code-bridge-2026",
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
MUNICIPAL_ONLY_BOND_STATES = {"CO", "IN", "KY", "MO", "NY", "OH", "WY"}
EXPECTED_SPENDABLE_STATES = {"AK", "CT", "IA", "ME", "MI"}
NON_SCHEDULED_WEEKS_STATES = {
    "AK", "CA", "FL", "KY", "MN", "MT", "ND", "NV", "OR", "TN", "TX", "WA", "WV", "WY"
}
NULLABLE_SCHEDULED_COLS = (
    "arm_weeks",
    "leg_weeks",
    "hand_weeks",
    "foot_weeks",
    "eye_weeks",
    "thumb_weeks",
    "index_finger_weeks",
    "hearing_both_ears_weeks",
    "arm_scheduled_max_usd",
    "leg_scheduled_max_usd",
    "hand_scheduled_max_usd",
)
WA_FIXED_ARM_CAP_USD = 158599.41
EXACT_MONTHLY_STATUTORY_CAPS = {
    "AZ": Decimal("4087.33"),
    "NV": Decimal("5691.79"),
    "WA": Decimal("9981.00"),
    "WY": Decimal("5620.33"),
}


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
) -> list[dict[str, str]]:
    csv_path = DATA_DIR / f"{dataset_id}.csv"
    ec.check(csv_path.exists(), f"{dataset_id}: missing CSV file {csv_path}")
    if not csv_path.exists():
        return []

    raw_bytes = csv_path.read_bytes()
    ec.check(b"\r\n" not in raw_bytes, f"{dataset_id}: CRLF line endings detected (expected LF)")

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
    return csv_rows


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


def validate_domain_invariants(
    loaded: dict[str, dict[str, Any]],
    csv_tables: dict[str, list[dict[str, str]]],
    ec: ValidationErrorCollector,
) -> None:
    # 1. Class codes invariants
    cc_recs = loaded["class-codes-2026"]["records"]
    cc_by_code = {r["code"]: r for r in cc_recs}
    ec.check(len(cc_by_code) == 50, "class-codes-2026: expected 50 unique codes")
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

    # 5. State bonds parsed numeric invariants (min <= baseline <= max, percentage flag, municipal null URLs)
    for r in loaded["state-bonds-2026"]["records"]:
        sc = r["state_code"]
        cmin, cbase, cmax = r["contractor_bond_min_usd"], r["contractor_bond_baseline_usd"], r["contractor_bond_max_usd"]
        is_pct = r["is_percentage_based_bond"]
        ec.check(
            (cbase is None) == is_pct,
            f"state-bonds[{sc}]: contractor_bond_baseline_usd nullability != is_percentage_based_bond",
        )
        if is_pct:
            ec.check(cmin is None and cmax is None, f"state-bonds[{sc}]: percentage bond must have min/max=null")
        else:
            ec.check(
                cmin is not None and cmax is not None and cmin <= cbase <= cmax,
                f"state-bonds[{sc}]: expected min ({cmin}) <= baseline ({cbase}) <= max ({cmax})",
            )
        ec.check(
            r["dealer_bond_min_usd"] <= r["dealer_bond_baseline_usd"] <= r["dealer_bond_max_usd"],
            f"state-bonds[{sc}]: expected dealer min <= baseline <= max",
        )
        ec.check(
            (r["notary_bond_usd"] is not None) == r["notary_bond_required"],
            f"state-bonds[{sc}]: notary_bond_usd nullability != notary_bond_required",
        )
        if sc in MUNICIPAL_ONLY_BOND_STATES:
            ec.check(
                r["contractor_board_url"] is None,
                f"state-bonds[{sc}]: municipal-only jurisdiction must have contractor_board_url=null",
            )
        else:
            ec.check(
                isinstance(r["contractor_board_url"], str) and r["contractor_board_url"].startswith("https://"),
                f"state-bonds[{sc}]: statewide jurisdiction missing HTTPS contractor_board_url",
            )

    # 6. State settlement exact cents, exact 52/12 monthly conversion, RI wage base & derived scheduled caps
    settle_ttd_exact: dict[str, float] = {}
    spendable_found: set[str] = set()
    for r in loaded["state-settlement-2026"]["records"]:
        sc = r["state_code"]
        settle_ttd_exact[sc] = r["max_weekly_ttd_exact_usd"]
        if r["wage_base_type"] == "spendable_after_tax":
            spendable_found.add(sc)
        if sc == "RI":
            ec.check(
                r["wage_base_type"] == "gross_aww" and math.isclose(r["wage_replacement_rate"], 0.62, abs_tol=1e-6),
                f"state-settlement[RI]: R.I. Gen. Laws § 28-33-17 (eff. Jan 1, 2022) requires gross_aww at 0.6200",
            )
        if sc in EXACT_MONTHLY_STATUTORY_CAPS:
            expected_wk = float(
                (EXACT_MONTHLY_STATUTORY_CAPS[sc] * Decimal(12) / Decimal(52)).quantize(
                    Decimal("0.01"), rounding=ROUND_HALF_UP
                )
            )
            ec.check(
                r["is_monthly_converted"] is True and math.isclose(r["max_weekly_ttd_exact_usd"], expected_wk, abs_tol=1e-6),
                f"state-settlement[{sc}]: monthly cap / (52/12) expected ${expected_wk:.2f}, got ${r['max_weekly_ttd_exact_usd']:.2f}",
            )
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
        ec.check(
            isinstance(r.get("provenance_notes"), str) and len(r["provenance_notes"]) >= 10,
            f"state-settlement[{sc}]: missing or empty provenance_notes",
        )
        if sc in NON_SCHEDULED_WEEKS_STATES:
            for col in NULLABLE_SCHEDULED_COLS:
                ec.check(
                    r[col] is None,
                    f"state-settlement[{sc}]: non-scheduled-weeks state must have {col}=null, got {r[col]!r}",
                )
            if sc == "WA":
                ec.check(
                    r["ppd_regime_type"] == "fixed_dollar_schedule",
                    f"state-settlement[WA]: expected ppd_regime_type='fixed_dollar_schedule', got {r['ppd_regime_type']!r}",
                )
                ec.check(
                    r["statutory_arm_cap_usd"] is not None
                    and math.isclose(r["statutory_arm_cap_usd"], WA_FIXED_ARM_CAP_USD, abs_tol=1e-6),
                    f"state-settlement[WA]: expected statutory_arm_cap_usd={WA_FIXED_ARM_CAP_USD}, got {r['statutory_arm_cap_usd']!r}",
                )
            else:
                ec.check(
                    r["ppd_regime_type"] == "wpi_impairment_rating",
                    f"state-settlement[{sc}]: expected ppd_regime_type='wpi_impairment_rating', got {r['ppd_regime_type']!r}",
                )
                ec.check(
                    r["statutory_arm_cap_usd"] is None,
                    f"state-settlement[{sc}]: expected statutory_arm_cap_usd=null for WPI regime, got {r['statutory_arm_cap_usd']!r}",
                )
        else:
            ec.check(
                r["ppd_regime_type"] == "scheduled_weeks",
                f"state-settlement[{sc}]: expected ppd_regime_type='scheduled_weeks', got {r['ppd_regime_type']!r}",
            )
            for col in NULLABLE_SCHEDULED_COLS:
                ec.check(
                    r[col] is not None,
                    f"state-settlement[{sc}]: scheduled-weeks state missing non-null {col}",
                )
            if r["arm_weeks"] is not None and r["arm_scheduled_max_usd"] is not None:
                ec.check(
                    math.isclose(r["arm_scheduled_max_usd"], round(r["arm_weeks"] * r["max_weekly_ppd_exact_usd"], 2), abs_tol=1e-6),
                    f"state-settlement[{sc}]: arm exact-cent max mismatch",
                )
            if r["leg_weeks"] is not None and r["leg_scheduled_max_usd"] is not None:
                ec.check(
                    math.isclose(r["leg_scheduled_max_usd"], round(r["leg_weeks"] * r["max_weekly_ppd_exact_usd"], 2), abs_tol=1e-6),
                    f"state-settlement[{sc}]: leg exact-cent max mismatch",
                )
            if r["hand_weeks"] is not None and r["hand_scheduled_max_usd"] is not None:
                ec.check(
                    math.isclose(r["hand_scheduled_max_usd"], round(r["hand_weeks"] * r["max_weekly_ppd_exact_usd"], 2), abs_tol=1e-6),
                    f"state-settlement[{sc}]: hand exact-cent max mismatch",
                )
            ec.check(
                r["statutory_arm_cap_usd"] is not None
                and r["arm_scheduled_max_usd"] is not None
                and math.isclose(r["statutory_arm_cap_usd"], r["arm_scheduled_max_usd"], abs_tol=1e-6),
                f"state-settlement[{sc}]: statutory_arm_cap_usd must equal arm_scheduled_max_usd for scheduled_weeks state",
            )
    ec.check(
        spendable_found == EXPECTED_SPENDABLE_STATES,
        f"state-settlement: expected 5 spendable states {sorted(EXPECTED_SPENDABLE_STATES)}, got {sorted(spendable_found)}",
    )

    # 7. BLS SAWW exact-cent TTD parity with settlement & 2019-2026 Q2 panel
    bls_2026 = {r["state_code"]: r for r in loaded["bls-saww-2026"]["records"]}
    for sc, r in bls_2026.items():
        ec.check(
            math.isclose(r["statutory_max_ttd_usd"], settle_ttd_exact[sc], abs_tol=1e-6),
            f"bls-saww[{sc}]: statutory_max_ttd_usd ({r['statutory_max_ttd_usd']}) != exact TTD ({settle_ttd_exact[sc]})",
        )
        expected_ratio = round((r["statutory_max_ttd_usd"] / r["bls_avg_weekly_wage_usd"]) * 100.0, 1)
        ec.check(math.isclose(r["ttd_cap_to_bls_saww_pct"], expected_ratio, abs_tol=1e-6), f"bls-saww[{sc}]: ratio mismatch")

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
                    f"panel-bls-qcew[{sc},{r['period_label']}]: CIPSEA-suppressed row must have {col}=null",
                )
        else:
            ec.check(
                r["construction_employment"] is not None and r["construction_employment"] < r["total_covered_employment"],
                f"panel-bls-qcew[{sc},{r['period_label']}]: disclosed con emp invalid or >= total",
            )
            ec.check(
                r["construction_wages_usd"] is not None and r["construction_wages_usd"] < r["total_covered_wages_usd"],
                f"panel-bls-qcew[{sc},{r['period_label']}]: disclosed con wages invalid or >= total",
            )
            ec.check(
                r["construction_avg_weekly_wage_usd"] is not None and r["construction_avg_weekly_wage_usd"] >= 500,
                f"panel-bls-qcew[{sc},{r['period_label']}]: disclosed con avg weekly wage missing or < 500",
            )
        if r["period_label"] == latest_saww_period and sc in bls_2026:
            ec.check(
                r["total_covered_avg_weekly_wage_usd"] == bls_2026[sc]["bls_avg_weekly_wage_usd"],
                f"panel-bls-qcew[{sc},{latest_saww_period}]: SAWW mismatch vs bls-saww-2026",
            )

    # 8. BLS SOII 46-NAICS x 5-yr panel + uniform 1-decimal CSV formatting + OSHA hierarchy
    soii_recs = loaded["bls-soii-injury-rates-2021-2025"]["records"]
    soii_naics_set = {r["naics_code"] for r in soii_recs}
    soii_leaf_naics = {r["naics_code"] for r in soii_recs if r["is_leaf_industry"]}
    ec.check(len(soii_naics_set) == 46, f"bls-soii: expected 46 unique NAICS, got {len(soii_naics_set)}")
    ec.check(len(soii_leaf_naics) == 43, f"bls-soii: expected 43 leaf NAICS, got {len(soii_leaf_naics)}")
    for r in soii_recs:
        trc, dart, dafw = r["trc_rate_per_100_fte"], r["dart_rate_per_100_fte"], r["dafw_rate_per_100_fte"]
        if trc is not None and dart is not None:
            ec.check(dart <= trc + 1e-6, f"bls-soii[{r['naics_code']},{r['year']}]: DART ({dart}) > TRC ({trc})")
        if dart is not None and dafw is not None:
            ec.check(dafw <= dart + 1e-6, f"bls-soii[{r['naics_code']},{r['year']}]: DAFW ({dafw}) > DART ({dart})")
    for idx, crow in enumerate(csv_tables.get("bls-soii-injury-rates-2021-2025", [])):
        for col in ("trc_rate_per_100_fte", "dart_rate_per_100_fte", "dafw_rate_per_100_fte"):
            v = crow[col]
            if v != "":
                ec.check(
                    bool(re.fullmatch(r"\d+\.\d", v)),
                    f"bls-soii.csv[{idx}].{col}: expected uniform 1-decimal format, got {v!r}",
                )

    # 9. Federal & Intl invariants
    fed_recs = loaded["federal-and-intl-statutes-2026"]["records"]
    ec.check(len({r["statute_id"] for r in fed_recs}) == 14, "federal-and-intl: expected 14 unique statute_ids")
    for r in fed_recs:
        if r["statutory_ceiling_amount"] is not None:
            ec.check(r["statutory_ceiling_amount"] >= r["statutory_floor_amount"], f"federal[{r['statute_id']}]: ceiling < floor")

    # 10. Compliance enforcement 2026 invariants (25 rules, ISO 3166-1 & strictly nullable ISO 3166-2)
    comp_recs = loaded["compliance-enforcement-2026"]["records"]
    ec.check(len({r["rule_id"] for r in comp_recs}) == 25, "compliance-enforcement-2026: expected 25 unique rule_ids")
    for r in comp_recs:
        jc = r["jurisdiction_code"]
        if jc in EXPECTED_50_STATES:
            ec.check(r["state_fips"] == EXPECTED_50_STATES[jc], f"compliance[{r['rule_id']}]: FIPS mismatch for {jc}")
            ec.check(r["iso_3166_1"] == "US", f"compliance[{r['rule_id']}]: state rule must have iso_3166_1='US'")
            ec.check(r["iso_3166_2"] == f"US-{jc}", f"compliance[{r['rule_id']}]: ISO 3166-2 mismatch for {jc}")
        else:
            ec.check(jc in {"US", "GB"}, f"compliance[{r['rule_id']}]: unexpected jurisdiction_code {jc!r}")
            ec.check(r["state_fips"] is None, f"compliance[{r['rule_id']}]: non-state rule must have state_fips=null")
            ec.check(r["iso_3166_1"] == jc, f"compliance[{r['rule_id']}]: iso_3166_1 mismatch for {jc}")
            ec.check(r["iso_3166_2"] is None, f"compliance[{r['rule_id']}]: non-state rule must have iso_3166_2=null")
        fl, cl = r["penalty_or_threshold_floor"], r["penalty_or_threshold_ceiling"]
        if fl is not None and cl is not None:
            ec.check(cl >= fl, f"compliance[{r['rule_id']}]: ceiling ({cl}) < floor ({fl})")

    # 11. Atomic NAICS <-> Class Code Bridge dual referential integrity
    bridge_recs = loaded["naics-class-code-bridge-2026"]["records"]
    ec.check(len(bridge_recs) == 46, f"naics-class-code-bridge-2026: expected 46 rows, got {len(bridge_recs)}")
    soii_meta = {r["naics_code"]: r for r in soii_recs}
    for r in bridge_recs:
        nc, cc_code = r["naics_code"], r["class_code"]
        ec.check(nc in soii_meta, f"bridge[{nc},{cc_code}]: naics_code missing from bls-soii-injury-rates-2021-2025")
        ec.check(cc_code in cc_by_code, f"bridge[{nc},{cc_code}]: class_code missing from class-codes-2026")
        if nc in soii_meta:
            ec.check(r["industry_name"] == soii_meta[nc]["industry_name"], f"bridge[{nc},{cc_code}]: industry_name drift")
            ec.check(r["is_leaf_industry"] == soii_meta[nc]["is_leaf_industry"], f"bridge[{nc},{cc_code}]: is_leaf_industry drift")
            ec.check(r["bls_supersector_code"] == soii_meta[nc]["bls_supersector_code"], f"bridge[{nc},{cc_code}]: supersector drift")
        if cc_code in cc_by_code:
            ec.check(r["class_short_title"] == cc_by_code[cc_code]["short_title"], f"bridge[{nc},{cc_code}]: class_short_title drift")
            ec.check(r["class_category"] == cc_by_code[cc_code]["category"], f"bridge[{nc},{cc_code}]: class_category drift")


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


def _as_key_list(val: str | list[str]) -> list[str]:
    return [val] if isinstance(val, str) else list(val)


def validate_datapackage(
    loaded: dict[str, dict[str, Any]],
    csv_tables: dict[str, list[dict[str, str]]],
    ec: ValidationErrorCollector,
) -> None:
    """Enforce full Frictionless Tabular Data Package validation: resource parity,
    field list parity, primaryKey non-null & uniqueness, field constraints (required,
    unique, enum, pattern), and foreignKeys referential integrity."""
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
        schema = res.get("schema", {})
        fields = schema.get("fields", [])
        dp_fields = [f["name"] for f in fields]
        ec.check(
            dp_fields == loaded[ds_id]["fields"],
            f"datapackage.json[{ds_id}]: schema fields mismatch ({len(dp_fields)} vs {len(loaded[ds_id]['fields'])})",
        )

        # 1. Primary Key uniqueness & non-nullability (prevents duplicate PK bugs like panel-bls-qcew)
        pk_spec = schema.get("primaryKey")
        if pk_spec:
            pk_cols = _as_key_list(pk_spec)
            seen_pk: set[tuple[Any, ...]] = set()
            dup_count = 0
            null_count = 0
            for idx, rec in enumerate(loaded[ds_id]["records"]):
                tup = tuple(rec.get(c) for c in pk_cols)
                if any(v is None or v == "" for v in tup):
                    null_count += 1
                elif tup in seen_pk:
                    dup_count += 1
                else:
                    seen_pk.add(tup)
            ec.check(null_count == 0, f"datapackage.json[{ds_id}]: {null_count} null primaryKey {pk_cols} value(s)")
            ec.check(dup_count == 0, f"datapackage.json[{ds_id}]: {dup_count} duplicate primaryKey {pk_cols} tuple(s)")

            # Also verify on CSV strings
            csv_seen = {tuple(row[c] for c in pk_cols) for row in csv_tables.get(ds_id, [])}
            ec.check(
                len(csv_seen) == len(csv_tables.get(ds_id, [])),
                f"datapackage.json[{ds_id}]: CSV primaryKey {pk_cols} uniqueness failed",
            )

        # 2. Field constraints (required, unique, enum, pattern)
        for fspec in fields:
            fname = fspec["name"]
            cons = fspec.get("constraints", {})
            vals = [rec.get(fname) for rec in loaded[ds_id]["records"]]
            if cons.get("required"):
                missing = sum(1 for v in vals if v is None or v == "")
                ec.check(missing == 0, f"datapackage.json[{ds_id}].{fname}: required field has {missing} null/empty value(s)")
            if cons.get("unique"):
                non_null = [v for v in vals if v is not None]
                ec.check(len(non_null) == len(set(non_null)), f"datapackage.json[{ds_id}].{fname}: unique constraint violated")
            if "enum" in cons:
                bad_enum = [v for v in vals if v is not None and v not in cons["enum"]]
                ec.check(not bad_enum, f"datapackage.json[{ds_id}].{fname}: enum constraint failed on {bad_enum[:3]}")
            if "pattern" in cons:
                pat = re.compile(cons["pattern"])
                bad_pat = [v for v in vals if isinstance(v, str) and not pat.search(v)]
                ec.check(not bad_pat, f"datapackage.json[{ds_id}].{fname}: pattern {cons['pattern']} failed on {bad_pat[:3]}")

        # 3. Foreign Keys referential integrity
        for fk in schema.get("foreignKeys", []):
            src_cols = _as_key_list(fk["fields"])
            ref_ds = fk["reference"]["resource"]
            ref_cols = _as_key_list(fk["reference"]["fields"])
            ec.check(ref_ds in loaded, f"datapackage.json[{ds_id}]: foreignKey target resource {ref_ds!r} not found")
            if ref_ds not in loaded:
                continue
            ref_keys = {tuple(r.get(c) for c in ref_cols) for r in loaded[ref_ds]["records"]}
            orphans = 0
            for rec in loaded[ds_id]["records"]:
                tup = tuple(rec.get(c) for c in src_cols)
                if all(v is None for v in tup):
                    continue
                if tup not in ref_keys:
                    orphans += 1
            ec.check(
                orphans == 0,
                f"datapackage.json[{ds_id}]: {orphans} foreignKey orphan(s) for {src_cols} -> {ref_ds}.{ref_cols}",
            )


def validate_metadata_sync(loaded: dict[str, dict[str, Any]], ec: ValidationErrorCollector) -> None:
    """Enforce cross-document parity so README, CITATION.cff, .zenodo.json, datapackage.json,
    METHODOLOGY.md, and CODEBOOK.md can never drift on version, row counts, ORCID, repo URL,
    or legacy 'strictly 1NF' / private-script claims."""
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
    ec.check("strictly 1nf" not in dp.get("description", "").lower(), "datapackage.json: legacy 'strictly 1NF' claim found")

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
        ec.check("strictly first normal form" not in cff.lower(), "CITATION.cff: legacy 'strictly First Normal Form' claim found")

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
        ec.check("strictly first normal form" not in desc.lower(), ".zenodo.json: legacy 'strictly First Normal Form' claim found")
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
        ec.check("strictly **first normal form" not in readme.lower(), "README.md: legacy 'strictly First Normal Form' claim found")

    # METHODOLOGY.md & CODEBOOK.md parity + open-source collector existence
    for doc_name in ("METHODOLOGY.md", "CODEBOOK.md"):
        doc_path = ROOT / doc_name
        if doc_path.exists():
            txt = doc_path.read_text(encoding="utf-8")
            ec.check(f"v{version}" in txt, f"{doc_name}: missing version v{version}")
            ec.check(f"{total_rows} observations" in txt, f"{doc_name}: missing '{total_rows} observations'")
            ec.check("Re-Min/compbond-open-data" not in txt, f"{doc_name}: legacy Re-Min URL found")
            ec.check("compbond/scripts/build-bls-panel.mjs" not in txt, f"{doc_name}: private repo script reference found")
            ec.check("strictly **first normal form" not in txt.lower(), f"{doc_name}: legacy 'strictly First Normal Form' claim found")

    for collector in ("scripts/fetch_bls_qcew_panel.mjs", "scripts/fetch_bls_soii_rates.mjs"):
        ec.check((ROOT / collector).exists(), f"Missing standalone public BLS collector: {collector}")

    # Canonical repository_url, schema_version & schema $id check
    for ds_id in DATASETS:
        ec.check(
            loaded[ds_id].get("schema_version") == "2.3.0",
            f"data/{ds_id}.json: missing or drifted schema_version (expected '2.3.0', got {loaded[ds_id].get('schema_version')!r})",
        )
        ec.check(
            loaded[ds_id].get("release_version") == version,
            f"data/{ds_id}.json: release_version {loaded[ds_id].get('release_version')!r} != datapackage version {version!r}",
        )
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
    csv_tables: dict[str, list[dict[str, str]]] = {}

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
        csv_tables[ds_id] = validate_csv_json_parity(ds_id, payload, ec)
        validate_prose_hygiene(ds_id, payload.get("records", []), ec)

    if len(loaded) == len(DATASETS):
        validate_domain_invariants(loaded, csv_tables, ec)
        validate_datapackage(loaded, csv_tables, ec)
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
        f"100% CSV<->JSON parity, Frictionless PK/FK uniqueness & referential integrity, "
        f"50-state & 51-jurisdiction FIPS/ISO integrity, exact-cent arithmetic, "
        f"Oregon DCBS & BLS QCEW/SOII (46 NAICS) invariants, Draft 2020-12 JSON Schemas, "
        f"cross-doc metadata parity, and {checksum_count} SHA-256 digests verified."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
