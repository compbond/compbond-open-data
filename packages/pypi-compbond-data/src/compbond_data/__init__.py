"""CompBond Open Data Python Client (v2026.12.8).

Zero-dependency Python loader for CompBond's 11 FAIR-archived CC BY 4.0 US workers'
compensation, commercial surety bond, BLS QCEW/SOII, and Oregon DCBS open datasets
with SHA-256 verification and read-only Streamable HTTP MCP helpers.

Portal: https://compbond.com/open-data
API & MCP Docs: https://compbond.com/developers
Zenodo Concept DOI: https://doi.org/10.5281/zenodo.24745495
Zenodo Version DOI (v2026.12.8): https://doi.org/10.5281/zenodo.25237271
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

__version__ = "2026.12.8"
__all__ = [
    "__version__",
    "BASE_URL",
    "MCP_URL",
    "ZENODO_CONCEPT_DOI",
    "ZENODO_VERSION_DOI",
    "TABLES",
    "list_tables",
    "fetch_checksums",
    "load_table",
    "to_dataframe",
    "call_mcp_tool",
    "lookup_class_code",
    "lookup_state_wc",
    "lookup_state_bond",
    "lookup_state_settlement",
]

BASE_URL = "https://compbond.com/data"
MCP_URL = "https://compbond.com/api/mcp"
ZENODO_CONCEPT_DOI = "10.5281/zenodo.24745495"
ZENODO_VERSION_DOI = "10.5281/zenodo.25237271"
USER_AGENT = f"compbond-data-python/{__version__} (+https://compbond.com/open-data)"

TABLES: Dict[str, Dict[str, Any]] = {
    "state-wc-2026": {
        "rows": 50,
        "tier": "Tier 2 (Primary Statutory)",
        "description": "50-state workers' comp rating bureaus, cost index, mandate thresholds, ghost policy & exemptions",
    },
    "state-bonds-2026": {
        "rows": 50,
        "tier": "Tier 2 (Primary Statutory)",
        "description": "50-state contractor license, auto dealer, bonded title (15 non-bonded states + DC & MD § 13-109), and notary surety bond statutory limits",
    },
    "state-settlement-2026": {
        "rows": 50,
        "tier": "Tier 2 (Primary Statutory)",
        "description": "50-state exact-cent 2026 weekly TTD/PPD caps, ppd_regime_type taxonomy, exact WA RCW 51.32.080 arm cap ($158,599.41) & null-safe non-scheduled states (40 cols)",
    },
    "class-codes-2026": {
        "rows": 50,
        "tier": "Tier 4 (Author Benchmarks)",
        "description": "50 core NCCI & independent-bureau workers' comp class code rate ranges and audit notes",
    },
    "bls-saww-2026": {
        "rows": 51,
        "tier": "Tier 1 (Federal Official BLS)",
        "description": "BLS QCEW 2026 Q2 State Average Weekly Wage (51 jurisdictions incl. DC) joined with TTD adequacy",
    },
    "panel-bls-qcew-2019-2026": {
        "rows": 459,
        "tier": "Tier 1 (Federal Official BLS)",
        "description": "Balanced 2019-2026 Q2 51-jurisdiction BLS QCEW wage & construction employment longitudinal panel",
    },
    "oregon-dcbs-wc-rate-ranking-2024": {
        "rows": 51,
        "tier": "Tier 3 (Official State Study)",
        "description": "Oregon DCBS CY 2024 Workers' Compensation Premium Rate Ranking (Report 440-2083, 51 jurisdictions)",
    },
    "bls-soii-injury-rates-2021-2025": {
        "rows": 230,
        "tier": "Tier 1 (Federal Official BLS)",
        "description": "BLS SOII national occupational injury & illness incidence rates (46 NAICS industries x 5 years)",
    },
    "naics-class-code-bridge-2026": {
        "rows": 46,
        "tier": "Tier 4 (Crosswalk Bridge)",
        "description": "Atomic 1NF many-to-many crosswalk bridging NAICS industries to NCCI workers' comp class codes",
    },
    "federal-and-intl-statutes-2026": {
        "rows": 14,
        "tier": "Tier 2 (Primary Statutory)",
        "description": "US federal (ERISA 412, FMCSA BMC-84, Miller Act, CBP, FECA) and UK statutory insurance benchmarks",
    },
    "compliance-enforcement-2026": {
        "rows": 25,
        "tier": "Tier 2 (Primary Statutory)",
        "description": "2026 primary-source stop-work penalties, legislative effective dates & enforcement triggers",
    },
}


def _cache_dir() -> Path:
    custom = os.environ.get("COMPBOND_CACHE_DIR")
    if custom:
        return Path(custom)
    return Path.home() / ".cache" / "compbond-data" / __version__


def _http_get_bytes(url: str, timeout: float = 20.0) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def list_tables() -> List[str]:
    """Return the canonical names of all 11 CompBond Open Data tables."""
    return list(TABLES.keys())


def fetch_checksums(cache: bool = True, timeout: float = 20.0) -> Dict[str, str]:
    """Fetch and parse SHA-256 digests from https://compbond.com/data/CHECKSUMS.sha256."""
    cpath = _cache_dir() / "CHECKSUMS.sha256"
    if cache and cpath.exists():
        raw = cpath.read_text(encoding="utf-8")
    else:
        raw = _http_get_bytes(f"{BASE_URL}/CHECKSUMS.sha256", timeout=timeout).decode("utf-8")
        if cache:
            cpath.parent.mkdir(parents=True, exist_ok=True)
            cpath.write_text(raw, encoding="utf-8")
    out: Dict[str, str] = {}
    for line in raw.splitlines():
        parts = line.strip().split()
        if len(parts) >= 2:
            digest, fname = parts[0], parts[1].replace("data/", "", 1)
            out[fname] = digest.lower()
    return out


def load_table(
    table: str,
    fmt: str = "json",
    verify_sha256: bool = True,
    cache: bool = True,
    timeout: float = 20.0,
) -> Union[Dict[str, Any], List[Dict[str, str]]]:
    """Load one of CompBond's 11 CC BY 4.0 datasets with optional SHA-256 verification.

    Args:
        table: Table slug (see ``list_tables()``), e.g. ``"state-wc-2026"``.
        fmt: ``"json"`` (returns full metadata + ``records`` dict) or ``"csv"`` (returns list of row dicts).
        verify_sha256: Verify file integrity against ``CHECKSUMS.sha256``.
        cache: Cache downloaded files locally under ``~/.cache/compbond-data/<version>``.
        timeout: HTTP timeout in seconds.
    """
    if table not in TABLES:
        raise ValueError(f"Unknown CompBond table {table!r}. Valid tables: {', '.join(TABLES)}")
    if fmt not in ("json", "csv"):
        raise ValueError("fmt must be 'json' or 'csv'")

    filename = f"{table}.{fmt}"
    cpath = _cache_dir() / filename

    if cache and cpath.exists():
        raw_bytes = cpath.read_bytes()
    else:
        raw_bytes = _http_get_bytes(f"{BASE_URL}/{filename}", timeout=timeout)
        if cache:
            cpath.parent.mkdir(parents=True, exist_ok=True)
            cpath.write_bytes(raw_bytes)

    if verify_sha256:
        checksums = fetch_checksums(cache=cache, timeout=timeout)
        expected = checksums.get(filename)
        if expected:
            actual = hashlib.sha256(raw_bytes).hexdigest().lower()
            if actual != expected:
                raise RuntimeError(
                    f"SHA-256 mismatch for {filename}: expected {expected}, got {actual}"
                )

    text = raw_bytes.decode("utf-8")
    if fmt == "json":
        return json.loads(text)
    return list(csv.DictReader(io.StringIO(text)))


def to_dataframe(table: str, verify_sha256: bool = True, cache: bool = True):
    """Load a CompBond table directly into a ``pandas.DataFrame`` (requires ``pandas``)."""
    try:
        import pandas as pd  # type: ignore
    except ImportError as exc:
        raise ImportError(
            "pandas is required for to_dataframe(). Install with: pip install 'compbond-data[pandas]'"
        ) from exc
    payload = load_table(table, fmt="json", verify_sha256=verify_sha256, cache=cache)
    records = payload.get("records", payload) if isinstance(payload, dict) else payload
    return pd.DataFrame(records)


def call_mcp_tool(
    name: str,
    arguments: Optional[Dict[str, Any]] = None,
    timeout: float = 20.0,
) -> Dict[str, Any]:
    """Invoke a read-only tool on CompBond's zero-auth Streamable HTTP MCP server."""
    body = json.dumps(
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {"name": name, "arguments": arguments or {}},
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        MCP_URL,
        data=body,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "User-Agent": USER_AGENT,
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8")
    # Handle either direct JSON or SSE data: frame
    for line in raw.splitlines():
        if line.startswith("data:"):
            return json.loads(line[5:].strip())
    return json.loads(raw)


def lookup_class_code(query: str, state: Optional[str] = None) -> Dict[str, Any]:
    """Look up any of 70 US workers' comp class codes via CompBond's live MCP API."""
    args: Dict[str, Any] = {"query": query}
    if state:
        args["state"] = state
    return call_mcp_tool("lookup_class_code", args)


def lookup_state_wc(state: str) -> Dict[str, Any]:
    """Look up a US state's 2026 workers' compensation rules, bureau, and cost index."""
    return call_mcp_tool("lookup_state_wc", {"state": state})


def lookup_state_bond(state: str) -> Dict[str, Any]:
    """Look up a US state's 2026 contractor, auto dealer, bonded title, and notary bond rules."""
    return call_mcp_tool("lookup_state_bond", {"state": state})


def lookup_state_settlement(state: str) -> Dict[str, Any]:
    """Look up a US state's 2026 exact-cent TTD/PPD caps, PPD regime, and WA arm cap via CompBond MCP."""
    return call_mcp_tool("lookup_state_settlement", {"state": state})
