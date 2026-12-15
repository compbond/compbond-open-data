# compbond-mcp

Zero-auth **STDIO-to-Streamable-HTTP MCP bridge** and lightweight JavaScript/TypeScript SDK for **CompBond** (`https://compbond.com/api/mcp`) — covering all 50 US states' workers' compensation class codes, EMR/payroll audit formulas, commercial surety bond limits, exact-cent statutory injury schedules, live `.gov` proxies (eCFR, FMCSA, WA L&I, TX TDI), and 11 FAIR-archived CC BY 4.0 open datasets.

- **Developer & MCP Console**: [https://compbond.com/developers](https://compbond.com/developers)
- **Open Data Portal (11 Tables · CC BY 4.0)**: [https://compbond.com/open-data](https://compbond.com/open-data)
- **Hosted Streamable HTTP Endpoint**: `https://compbond.com/api/mcp` (Zero Auth)
- **Official MCP Registry ID**: `com.compbond/us-wc-surety`
- **Open Data Release**: `v2026.12.8` (11 tables · 1,075 rows · SHA-256 verified)
- **Zenodo Concept DOI**: [`10.5281/zenodo.24745495`](https://doi.org/10.5281/zenodo.24745495) (Version `v2026.12.8`: [`10.5281/zenodo.25237271`](https://doi.org/10.5281/zenodo.25237271))

## Quick Start — Claude Desktop / Cursor / Windsurf

Add CompBond to your `claude_desktop_config.json` or `.cursor/mcp.json` with **zero API keys**:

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

Or connect directly via Streamable HTTP (no wrapper required for native HTTP MCP clients):

```json
{
  "mcpServers": {
    "compbond": {
      "url": "https://compbond.com/api/mcp"
    }
  }
}
```

## Programmatic SDK Usage (Node >= 18)

```js
import { listMcpTools, callMcpTool, fetchOpenDataTable } from "compbond-mcp";

// 1. Discover read-only MCP tools
const tools = await listMcpTools();

// 2. Look up a US workers' comp class code or state statute
const roofing = await callMcpTool("lookup_class_code", { query: "5551", state: "CA" });
const texasWc = await callMcpTool("lookup_state_wc", { state: "TX" });

// 3. Fetch any of the 11 CC BY 4.0 datasets directly
const oregonRanking = await fetchOpenDataTable("oregon-dcbs-wc-rate-ranking-2024");
```

## License

- Bridge & SDK code: **MIT License** (`Prepflora Ltd / CompBond`)
- Underlying open datasets: **[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)**
