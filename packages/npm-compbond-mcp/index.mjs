/**
 * CompBond MCP & Open Data SDK (Zero Dependencies, Node >= 18)
 *
 * Official Portal: https://compbond.com/open-data
 * Developer & MCP Docs: https://compbond.com/developers
 * Zenodo Concept DOI: https://doi.org/10.5281/zenodo.24745495
 */

export const COMPBOND_MCP_URL = "https://compbond.com/api/mcp";
export const COMPBOND_DATA_BASE_URL = "https://compbond.com/data";
export const COMPBOND_ZENODO_DOI = "10.5281/zenodo.24745495";
export const COMPBOND_ZENODO_VERSION_DOI = "10.5281/zenodo.25237271";
export const COMPBOND_DATA_RELEASE = "v2026.12.8";

export const OPEN_DATA_TABLES = [
  "state-wc-2026",
  "state-bonds-2026",
  "state-settlement-2026",
  "class-codes-2026",
  "bls-saww-2026",
  "panel-bls-qcew-2019-2026",
  "oregon-dcbs-wc-rate-ranking-2024",
  "bls-soii-injury-rates-2021-2025",
  "naics-class-code-bridge-2026",
  "federal-and-intl-statutes-2026",
  "compliance-enforcement-2026",
];

const USER_AGENT = "compbond-mcp/1.0.2 (+https://compbond.com/developers)";

/**
 * Forward a raw JSON-RPC 2.0 payload to CompBond's Streamable HTTP MCP server.
 */
export async function sendMcpRequest(payload, { endpoint = COMPBOND_MCP_URL } = {}) {
  const res = await fetch(endpoint, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Accept: "application/json, text/event-stream",
      "User-Agent": USER_AGENT,
    },
    body: JSON.stringify(payload),
  });

  if (res.status === 202 || res.status === 204) {
    return null;
  }

  const text = await res.text();
  if (!res.ok) {
    throw new Error(`CompBond MCP HTTP ${res.status}: ${text.slice(0, 240)}`);
  }

  const trimmed = text.trim();
  if (!trimmed) return null;

  // Handle text/event-stream SSE framing if returned
  if (trimmed.startsWith("event:") || trimmed.startsWith("data:")) {
    const dataLines = trimmed
      .split(/\r?\n/)
      .filter((line) => line.startsWith("data:"))
      .map((line) => line.slice(5).trim())
      .filter(Boolean);
    if (dataLines.length > 0) {
      return JSON.parse(dataLines[dataLines.length - 1]);
    }
  }

  return JSON.parse(trimmed);
}

/**
 * List all available read-only tools exposed by https://compbond.com/api/mcp.
 */
export async function listMcpTools(options) {
  return sendMcpRequest({ jsonrpc: "2.0", id: 1, method: "tools/list", params: {} }, options);
}

/**
 * Call a read-only tool on CompBond's zero-auth MCP server.
 */
export async function callMcpTool(name, args = {}, options) {
  return sendMcpRequest(
    {
      jsonrpc: "2.0",
      id: 1,
      method: "tools/call",
      params: { name, arguments: args },
    },
    options,
  );
}

/**
 * Fetch one of CompBond's 11 CC BY 4.0 open datasets as parsed JSON.
 */
export async function fetchOpenDataTable(table) {
  if (!OPEN_DATA_TABLES.includes(table)) {
    throw new Error(`Unknown table "${table}". Valid tables: ${OPEN_DATA_TABLES.join(", ")}`);
  }
  const res = await fetch(`${COMPBOND_DATA_BASE_URL}/${table}.json`, {
    headers: { "User-Agent": USER_AGENT },
  });
  if (!res.ok) {
    throw new Error(`Failed to fetch ${table}.json: HTTP ${res.status}`);
  }
  return res.json();
}
