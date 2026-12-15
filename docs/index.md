# CompBond Open Data & Developer Documentation

**CompBond** ([compbond.com](https://compbond.com)) is an independent, paywall-free, non-broker open statutory reference platform published by **Prepflora Ltd** (UK Company No. [17274007](https://find-and-update.company-information.service.gov.uk/company/17274007)) and edited by **Shuo Yang** ([ORCID `0009-0006-5709-4716`](https://orcid.org/0009-0006-5709-4716)).

This documentation covers the **`v2026.12.8` (`Schema 2.3.0`)** FAIR-archived relational datasets (**11 tables · 1,075 observations · 22 SHA-256 verified files**), the official Python package (**`compbond-data`** on PyPI), the zero-auth Model Context Protocol bridge (**`compbond-mcp`** on npm), the live OpenAPI 3.1 / `.gov` proxy endpoints, and 3 empirical working papers with AEA-compliant replication packages.

---

## Core Portals & Permanent Archives

| Resource | URL / Identifier | Notes |
| :--- | :--- | :--- |
| **Web Portal & 74 Calculators** | [compbond.com](https://compbond.com) | Browser-local calculators, zero registration, zero lead forms |
| **Interactive Open Data Explorer** | [compbond.com/open-data](https://compbond.com/open-data) | Browse & download all 11 CSV/JSON tables with Schemas & SHA-256 |
| **API & MCP Developer Console** | [compbond.com/developers](https://compbond.com/developers) | Streamable HTTP MCP (`https://compbond.com/api/mcp`) & [OpenAPI 3.1](https://compbond.com/openapi.json) |
| **CC BY 4.0 50-State Maps** | [compbond.com/data/state-maps](https://compbond.com/data/state-maps) | Freely republishable vector SVG & high-res PNG choropleths |
| **Zenodo Community (6 DOIs)** | [zenodo.org/communities/compbond](https://zenodo.org/communities/compbond) | Permanent CERN/DataCite archive (Concept DOI [`10.5281/zenodo.24745495`](https://doi.org/10.5281/zenodo.24745495)) |
| **Hugging Face Datasets** | [compbond/us-workers-comp-surety-open-data](https://huggingface.co/datasets/compbond/us-workers-comp-surety-open-data) | 11-config Dataset Viewer & `datasets.load_dataset(...)` |
| **PyPI Python SDK** | [pypi.org/project/compbond-data](https://pypi.org/project/compbond-data/) | `pip install compbond-data` |
| **npm MCP Bridge & SDK** | [npmjs.com/package/compbond-mcp](https://www.npmjs.com/package/compbond-mcp) | `npx -y compbond-mcp` (Registry ID: `com.compbond/us-wc-surety`) |
| **SourceForge Mirror** | [sourceforge.net/projects/compbond-open-data](https://sourceforge.net/projects/compbond-open-data/) | Open-source code & data release mirror |
| **Kaggle Hub** | [kaggle.com/compbond](https://www.kaggle.com/compbond) | 5 vertical datasets & 4 econometric notebooks |

---

## 30-Second Quick Start

### Python (`compbond-data`)

```bash
pip install compbond-data
```

```python
import compbond_data as cb

# Load and SHA-256 verify the 50-state statutory settlement table
settlements = cb.load_table("state-settlement-2026")
print(len(settlements["records"]), settlements["records"][0]["state_name"])

# Query CompBond's hosted zero-auth MCP server
print(cb.lookup_state_wc("TX"))
```

### Hugging Face `datasets`

```python
from datasets import load_dataset

ds = load_dataset("compbond/us-workers-comp-surety-open-data", "panel-bls-qcew-2019-2026")
```

### Claude Desktop / Cursor / Windsurf (`compbond-mcp`)

```json
{
  "mcpServers": {
    "compbond": {
      "command": "npx",
      "args": ["-y", "compbond-mcp"]
    }
  }
}
```
