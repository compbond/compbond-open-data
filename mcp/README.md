# CompBond Read-Only MCP Server (`com.compbond/us-wc-surety`)

[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-compbond-compbond-open-data-b6b5e46d/badge.svg)](https://www.tensorblock.co/mcp/servers/github-compbond-compbond-open-data-b6b5e46d)

Zero-auth, read-only **Model Context Protocol (MCP)** server exposing CompBond's 2026 US Workers' Compensation, Commercial Surety Bond, BLS QCEW/SOII, Oregon DCBS, and 50-State Statutory Settlement datasets (**CC BY 4.0**, Zenodo Concept DOI [`10.5281/zenodo.24745495`](https://doi.org/10.5281/zenodo.24745495)).

Available both as a **hosted remote Streamable HTTP MCP endpoint** (zero install, zero API key) and a **zero-dependency local Node.js stdio server**.

## Option 1: Hosted Remote MCP Endpoint (Recommended — Zero Install)

- **Endpoint**: `https://compbond.com/api/mcp`
- **Transport**: Streamable HTTP (`2025-03-26` / `2024-11-05`)
- **Authentication**: None (public read-only, CORS enabled)
- **Official MCP Registry**: [`com.compbond/us-wc-surety`](https://registry.modelcontextprotocol.io/v0.1/servers?search=compbond)
- **Glama MCP Connector**: [View tools, quality score & test in Glama MCP Inspector](https://glama.ai/mcp/connectors/com.compbond/us-wc-surety)

[![CompBond MCP connector](https://glama.ai/mcp/connectors/com.compbond/us-wc-surety/badges/score.svg)](https://glama.ai/mcp/connectors/com.compbond/us-wc-surety)

Add to Cursor, Claude Desktop, VS Code, or any Streamable HTTP MCP client:

```json
{
  "mcpServers": {
    "compbond": {
      "type": "streamable-http",
      "url": "https://compbond.com/api/mcp"
    }
  }
}
```

## Capabilities (7 Read-Only Tools + 11 JSON Resources)

| Tool | Purpose |
| :--- | :--- |
| `lookup_class_code` | Query any of 50 US 4-digit workers' comp class codes (e.g., `5551`, `8810`) with optional state multiplier adjustment, bureau crosswalks (CA WCIRB / NY NYCIRB / PA PCRB), and audit traps. |
| `lookup_state_wc` | Query any of 50 US states for rating bureau type (NCCI / Independent / Monopolistic), relative cost index, Oregon DCBS CY 2024 rank, employer coverage threshold, ghost policy rules, and owner exemptions. |
| `lookup_state_bond` | Query 50-state statutory Contractor License Bond, Auto Dealer (DMV) Bond, DMV Bonded Title multiplier, and Notary Bond limits. |
| `lookup_state_settlement` | Query 50-state 2026 exact-cent TTD/PPD weekly benefit caps, wage replacement rates, scheduled body-part weeks, notice deadlines, and statutory attorney fee caps. |
| `lookup_bls_injury_rate` | Query official 2021–2025 BLS SOII TRC, DART, and DAFW injury incidence rates per 100 FTE by NAICS code or industry keyword (remote endpoint). |
| `lookup_bls_wage_adequacy` | Query official 2019–2026 Q2 BLS QCEW average weekly wages (SAWW) and statutory TTD adequacy ratios across 51 US jurisdictions (remote endpoint). |
| `list_open_datasets` | Enumerate all 11 CC BY 4.0 open tables, Zenodo DOIs, OpenAPI 3.1 spec (`https://compbond.com/openapi.json`), and Markdown mirror (`https://compbond.com/md`). |

## Option 2: Local Stdio Server (Offline-Capable)

Clone `compbond-open-data` (Node.js 18+ required; zero `npm install` needed):

```json
{
  "mcpServers": {
    "compbond": {
      "command": "node",
      "args": ["/path/to/compbond-open-data/mcp/index.mjs"]
    }
  }
}
```

When run inside `compbond-open-data`, the stdio server reads the local SHA-256 verified JSON files in `../data/` offline. When run standalone, it automatically reads from `https://compbond.com/data` (override via `COMPBOND_DATA_BASE_URL`).

## License, OpenAPI & Citation

- **License**: Creative Commons Attribution 4.0 International (CC BY 4.0)
- **Open Data Portal**: https://compbond.com/open-data
- **OpenAPI 3.1 Spec**: https://compbond.com/openapi.json
- **AI Markdown Mirror**: https://compbond.com/md
- **Zenodo Concept DOI**: https://doi.org/10.5281/zenodo.24745495
