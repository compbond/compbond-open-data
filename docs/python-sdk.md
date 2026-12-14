# Python SDK (`compbond-data`)

The official **`compbond-data`** package on [PyPI](https://pypi.org/project/compbond-data/) provides a zero-dependency Python client and CLI for downloading, SHA-256 verifying, and analyzing CompBond's 11 CC BY 4.0 datasets — plus direct read-only queries against CompBond's hosted MCP server (`https://compbond.com/api/mcp`).

---

## Installation

```bash
pip install compbond-data

# Optional pandas DataFrame helper:
pip install "compbond-data[pandas]"
```

Requires **Python 3.9+**.

---

## Python API Examples

```python
import compbond_data as cb

# 1. Inspect all 11 available tables
tables = cb.list_tables()
print(tables)

# 2. Fetch and automatically verify SHA-256 against compbond.com/data/CHECKSUMS.sha256
wc = cb.load_table("state-wc-2026")
print(f"Loaded {len(wc['records'])} jurisdictions")

# 3. Convert directly into a pandas DataFrame (requires compbond-data[pandas])
df = cb.to_dataframe("panel-bls-qcew-2019-2026")
print(df[["state_abbr", "period_label", "avg_weekly_wage_usd"]].head())

# 4. Call live read-only MCP tools (zero API key required)
roofing = cb.lookup_class_code("5551", state="CA")
texas_wc = cb.lookup_state_wc("TX")
florida_bond = cb.lookup_state_bond("FL")
```

---

## Command-Line Interface (CLI)

```bash
# List all 11 open datasets
compbond-data list

# Fetch a verified table as JSON to stdout
compbond-data fetch oregon-dcbs-wc-rate-ranking-2024

# Invoke any of the 7 hosted read-only MCP tools
compbond-data mcp lookup_class_code '{"query":"5551","state":"CA"}'
compbond-data mcp lookup_state_settlement '{"state":"NY"}'
```

---

## Links

- **PyPI Package**: [pypi.org/project/compbond-data](https://pypi.org/project/compbond-data/)
- **Source Code**: [`packages/pypi-compbond-data/`](https://github.com/compbond/compbond-open-data/tree/main/packages/pypi-compbond-data)
- **Web Open Data Portal**: [compbond.com/open-data](https://compbond.com/open-data)
- **Developer & API Reference**: [compbond.com/developers](https://compbond.com/developers)
