# MCP Server (`compbond-mcp`) & Live `.gov` APIs

CompBond exposes a **zero-authentication, read-only Streamable HTTP Model Context Protocol (MCP) server** listed in the Anthropic / Linux Foundation Official MCP Registry (`com.compbond/us-wc-surety`) and verified on [Glama](https://glama.ai/mcp/connectors/com.compbond/us-wc-surety), alongside an [OpenAPI 3.1.0 specification](https://compbond.com/openapi.json) and 4 live official `.gov` API proxies.

---

## Connecting via `compbond-mcp` (npm)

For desktop and IDE clients that expect a local STDIO server (**Claude Desktop**, **Cursor**, **Windsurf**, **Cline**), use the official [`compbond-mcp`](https://www.npmjs.com/package/compbond-mcp) bridge:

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

For clients with native Streamable HTTP support, connect directly to the hosted endpoint:

```json
{
  "mcpServers": {
    "compbond": {
      "url": "https://compbond.com/api/mcp"
    }
  }
}
```

---

## Programmatic JavaScript / TypeScript SDK (Node >= 18)

```js
import { listMcpTools, callMcpTool, fetchOpenDataTable } from "compbond-mcp";

const tools = await listMcpTools();
const roofing = await callMcpTool("lookup_class_code", { query: "5551", state: "CA" });
const oregon = await fetchOpenDataTable("oregon-dcbs-wc-rate-ranking-2024");
```

---

## Read-Only MCP Tools (`7` Tools)

| Tool Name | Purpose |
| :--- | :--- |
| `lookup_class_code` | Look up any of 70 4-digit U.S. workers' comp class codes (50 Zenodo core + 20 extended bureau codes) or search by trade keyword with state adjustment |
| `lookup_state_wc` | Retrieve a U.S. state's rating bureau (NCCI / Independent / Monopolistic), Oregon DCBS rank, mandate threshold, ghost policy & exemption rules |
| `lookup_state_bond` | Retrieve 50-state statutory surety bond minimums for contractor license, auto dealer, bonded vehicle title, notary (30 states) & probate (Top 15) |
| `lookup_state_settlement` | Retrieve exact-cent 2026 TTD/PPD benefit ceilings, `ppd_regime_type`, `statutory_arm_cap_usd` (incl. WA RCW 51.32.080 `$158,599.41`), and scheduled body-part payout weeks (`null` for the 14 non-scheduled-weeks jurisdictions in `v2026.12.8`) |
| `lookup_bls_injury_rate` | Query 2021–2025 BLS SOII occupational injury incidence rates (TRC, DART, DAFW) across 46 NAICS industries |
| `lookup_bls_wage_adequacy` | Query 2026 Q2 BLS QCEW Statewide Average Weekly Wages (SAWW) and statutory TTD wage-replacement ratios |
| `list_open_datasets` | Return metadata, schema URLs, row counts, and Zenodo DOI references for all 11 CC BY 4.0 datasets |

---

## Live Official `.gov` Proxies & AI-Native Mirrors

- **OpenAPI 3.1 Spec**: `https://compbond.com/openapi.json`
- **Live Federal Pulse (eCFR / Federal Register)**: `https://compbond.com/api/live/federal-pulse`
- **FMCSA Freight Broker Bond Lookup (BMC-84/85)**: `https://compbond.com/api/live/fmcsa-bond`
- **Texas TDI Workers' Comp Employer Coverage**: `https://compbond.com/api/live/tx-wc-employer`
- **Washington L&I Contractor Bond Verification**: `https://compbond.com/api/live/wa-contractor-bond`
- **AI-Native Markdown Index**: [compbond.com/llms.txt](https://compbond.com/llms.txt) (558 clean `/md/*` mirrors)
- **Full Developer Console**: [compbond.com/developers](https://compbond.com/developers)
