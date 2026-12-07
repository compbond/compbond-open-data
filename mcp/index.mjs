#!/usr/bin/env node
/**
 * CompBond Read-Only Model Context Protocol (MCP) Server
 * ======================================================
 * Pure Node.js (>=18) zero-dependency JSON-RPC 2.0 stdio server exposing
 * 5 read-only statutory lookup tools powered by CompBond's CC BY 4.0 open datasets
 * (Zenodo Concept DOI: 10.5281/zenodo.24745495).
 *
 * Reads local ../data/*.json when run inside compbond-open-data, or fetches from
 * COMPBOND_DATA_BASE_URL (default https://compbond.com/data) when installed standalone.
 */

import fs from "node:fs";
import path from "node:path";
import readline from "node:readline";

const PROTOCOL_VERSION = "2024-11-05";
const SERVER_INFO = {
  name: "compbond-mcp",
  version: "1.0.0",
};

const LOCAL_DATA_DIR = path.resolve(import.meta.dirname, "..", "data");
const REMOTE_DATA_BASE = (process.env.COMPBOND_DATA_BASE_URL || "https://compbond.com/data").replace(/\/$/, "");

const DATASET_CATALOG = [
  { id: "class-codes-2026", file: "class-codes-2026.json", desc: "50 US Workers' Comp Class Codes & Benchmark Rates" },
  { id: "state-wc-2026", file: "state-wc-2026.json", desc: "50-State WC Bureaus, Rate Indices, Exemptions & Ghost Policies" },
  { id: "state-bonds-2026", file: "state-bonds-2026.json", desc: "50-State Contractor, Auto Dealer, Bonded Title & Notary Limits" },
  { id: "state-settlement-2026", file: "state-settlement-2026.json", desc: "50-State 2026 Exact-Cent TTD/PPD Caps & Body-Part Schedules" },
  { id: "federal-and-intl-statutes-2026", file: "federal-and-intl-statutes-2026.json", desc: "US Federal & UK Statutory Bond, ERISA & EL Thresholds" },
  { id: "bls-saww-2026", file: "bls-saww-2026.json", desc: "51-Jurisdiction BLS QCEW 2026 Q2 SAWW & TTD Adequacy" },
  { id: "panel-bls-qcew-2019-2026", file: "panel-bls-qcew-2019-2026.json", desc: "2019-2026 Q2 BLS QCEW Longitudinal Wage Panel (459 rows)" },
  { id: "oregon-dcbs-wc-rate-ranking-2024", file: "oregon-dcbs-wc-rate-ranking-2024.json", desc: "Oregon DCBS CY 2024 Official 51-Jurisdiction Rate Ranking" },
  { id: "bls-soii-injury-rates-2021-2025", file: "bls-soii-injury-rates-2021-2025.json", desc: "2021-2025 BLS SOII 46-NAICS Injury Incidence Rates (230 rows)" },
  { id: "compliance-enforcement-2026", file: "compliance-enforcement-2026.json", desc: "2026 US Federal, State & UK Compliance Deadlines & Penalties" },
  { id: "naics-class-code-bridge-2026", file: "naics-class-code-bridge-2026.json", desc: "Atomic NAICS-to-4-Digit WC Class Code Crosswalk (46 pairs)" },
];

const cache = new Map();

async function loadDataset(filename) {
  if (cache.has(filename)) return cache.get(filename);
  const localPath = path.join(LOCAL_DATA_DIR, filename);
  let data;
  if (fs.existsSync(localPath)) {
    data = JSON.parse(fs.readFileSync(localPath, "utf8"));
  } else {
    const res = await fetch(`${REMOTE_DATA_BASE}/${filename}`, {
      headers: { "User-Agent": "compbond-mcp/1.0.0 (+https://compbond.com/open-data)" },
    });
    if (!res.ok) throw new Error(`Failed to fetch ${filename}: HTTP ${res.status}`);
    data = await res.json();
  }
  cache.set(filename, data);
  return data;
}

function normalizeStateQuery(input) {
  return String(input || "").trim().toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
}

function matchState(record, query) {
  const q = normalizeStateQuery(query);
  if (!q) return false;
  return (
    String(record.state_code || "").toLowerCase() === q ||
    String(record.slug || "").toLowerCase() === q.replace(/\s+/g, "-") ||
    String(record.state_name || "").toLowerCase() === q
  );
}

const TOOLS = [
  {
    name: "lookup_class_code",
    description:
      "Look up a 4-digit US workers' compensation class code (e.g. 5551, 8810, 5645) or search by trade keyword to get 2026 benchmark rates, CA WCIRB / NY NYCIRB / PA PCRB equivalents, split eligibility, and audit traps.",
    inputSchema: {
      type: "object",
      properties: {
        query: {
          type: "string",
          description: "4-digit class code (e.g. '5551') or keyword (e.g. 'roofing', 'clerical', 'trucking').",
        },
        state: {
          type: "string",
          description: "Optional US state code or name (e.g. 'CA', 'Texas') to compute a state-adjusted rate estimate.",
        },
      },
      required: ["query"],
    },
  },
  {
    name: "lookup_state_wc",
    description:
      "Look up a US state's 2026 workers' compensation rating bureau (NCCI / Independent / Monopolistic), relative cost index, Oregon DCBS rank, employer mandate threshold, ghost policy status, and owner exemption rules.",
    inputSchema: {
      type: "object",
      properties: {
        state: {
          type: "string",
          description: "US state 2-letter code, name, or slug (e.g. 'TX', 'California', 'new-york').",
        },
      },
      required: ["state"],
    },
  },
  {
    name: "lookup_state_bond",
    description:
      "Look up a US state's 2026 statutory surety bond limits and agencies for Contractor License Bonds, Auto Dealer (DMV) Bonds, DMV Bonded Vehicle Titles, and Notary Bonds.",
    inputSchema: {
      type: "object",
      properties: {
        state: {
          type: "string",
          description: "US state 2-letter code, name, or slug (e.g. 'CA', 'Washington', 'texas').",
        },
      },
      required: ["state"],
    },
  },
  {
    name: "lookup_state_settlement",
    description:
      "Look up a US state's 2026 statutory workers' compensation TTD and PPD weekly maximum caps, wage replacement rate, scheduled body-part weeks (arm, leg, hand, foot, eye), notice deadlines, and attorney fee caps.",
    inputSchema: {
      type: "object",
      properties: {
        state: {
          type: "string",
          description: "US state 2-letter code, name, or slug (e.g. 'FL', 'Illinois', 'new-jersey').",
        },
      },
      required: ["state"],
    },
  },
  {
    name: "list_open_datasets",
    description:
      "List all 11 CC BY 4.0 CompBond open reference datasets with Zenodo Concept DOI (10.5281/zenodo.24745495), OpenAPI spec URL, and direct JSON/CSV download URLs.",
    inputSchema: {
      type: "object",
      properties: {},
    },
  },
];

async function handleToolCall(name, args = {}) {
  if (name === "list_open_datasets") {
    return {
      license: "CC BY 4.0",
      zenodo_concept_doi: "10.5281/zenodo.24745495",
      openapi_spec: "https://compbond.com/openapi.json",
      markdown_mirror: "https://compbond.com/md",
      datasets: DATASET_CATALOG.map((d) => ({
        ...d,
        json_url: `https://compbond.com/data/${d.file}`,
        csv_url: `https://compbond.com/data/${d.file.replace(/\.json$/, ".csv")}`,
      })),
    };
  }

  if (name === "lookup_class_code") {
    const q = String(args.query || "").trim().toLowerCase();
    const ds = await loadDataset("class-codes-2026.json");
    const exact = ds.records.find((r) => String(r.code).toLowerCase() === q);
    const matches = exact
      ? [exact]
      : ds.records.filter(
          (r) =>
            String(r.code).includes(q) ||
            String(r.title || "").toLowerCase().includes(q) ||
            String(r.short_title || "").toLowerCase().includes(q) ||
            String(r.category || "").toLowerCase().includes(q)
        );
    let stateMultiplier = null;
    if (args.state) {
      const wcDs = await loadDataset("state-wc-2026.json");
      const st = wcDs.records.find((r) => matchState(r, args.state));
      if (st) {
        stateMultiplier = {
          state_code: st.state_code,
          state_name: st.state_name,
          rate_multiplier: st.rate_multiplier,
          bureau_name: st.bureau_name,
        };
      }
    }
    return {
      source: "CompBond Open Data v2026.12.7 (CC BY 4.0 · DOI 10.5281/zenodo.24745495)",
      match_count: matches.length,
      state_adjustment: stateMultiplier,
      records: matches.slice(0, 8).map((r) => ({
        ...r,
        ...(stateMultiplier
          ? {
              estimated_state_mid_per_100: Number(
                (r.benchmark_mid_per_100 * stateMultiplier.rate_multiplier).toFixed(2)
              ),
              estimated_annual_per_100k_payroll_usd: Math.round(
                r.benchmark_mid_per_100 * stateMultiplier.rate_multiplier * 1000
              ),
            }
          : {}),
      })),
    };
  }

  if (name === "lookup_state_wc") {
    const ds = await loadDataset("state-wc-2026.json");
    const st = ds.records.find((r) => matchState(r, args.state));
    if (!st) return { error: `State not found: ${args.state}` };
    return {
      source: "CompBond Open Data v2026.12.7 (CC BY 4.0 · DOI 10.5281/zenodo.24745495)",
      markdown_url: `https://compbond.com/md/ghost-policy/${st.slug}`,
      record: st,
    };
  }

  if (name === "lookup_state_bond") {
    const ds = await loadDataset("state-bonds-2026.json");
    const st = ds.records.find((r) => matchState(r, args.state));
    if (!st) return { error: `State not found: ${args.state}` };
    return {
      source: "CompBond Open Data v2026.12.7 (CC BY 4.0 · DOI 10.5281/zenodo.24745495)",
      markdown_urls: {
        contractor_license: `https://compbond.com/md/bonds/contractor-license/${st.slug}`,
        auto_dealer: `https://compbond.com/md/bonds/auto-dealer/${st.slug}`,
        bonded_title: `https://compbond.com/md/bonds/bonded-title/${st.slug}`,
      },
      record: st,
    };
  }

  if (name === "lookup_state_settlement") {
    const ds = await loadDataset("state-settlement-2026.json");
    const st = ds.records.find((r) => matchState(r, args.state));
    if (!st) return { error: `State not found: ${args.state}` };
    return {
      source: "CompBond Open Data v2026.12.7 (CC BY 4.0 · DOI 10.5281/zenodo.24745495)",
      markdown_url: `https://compbond.com/md/settlement-chart/${st.slug}`,
      record: st,
    };
  }

  throw new Error(`Unknown tool: ${name}`);
}

function send(msg) {
  process.stdout.write(`${JSON.stringify(msg)}\n`);
}

async function handleRequest(req) {
  const { id, method, params } = req;

  if (method === "notifications/initialized") {
    return;
  }

  try {
    if (method === "initialize") {
      return send({
        jsonrpc: "2.0",
        id,
        result: {
          protocolVersion: PROTOCOL_VERSION,
          capabilities: { tools: {}, resources: {} },
          serverInfo: SERVER_INFO,
        },
      });
    }
    if (method === "ping") {
      return send({ jsonrpc: "2.0", id, result: {} });
    }
    if (method === "tools/list") {
      return send({ jsonrpc: "2.0", id, result: { tools: TOOLS } });
    }
    if (method === "tools/call") {
      const payload = await handleToolCall(params?.name, params?.arguments);
      return send({
        jsonrpc: "2.0",
        id,
        result: {
          content: [{ type: "text", text: JSON.stringify(payload, null, 2) }],
          isError: Boolean(payload?.error),
        },
      });
    }
    if (method === "resources/list") {
      return send({
        jsonrpc: "2.0",
        id,
        result: {
          resources: DATASET_CATALOG.map((d) => ({
            uri: `compbond://data/${d.file}`,
            name: d.id,
            description: d.desc,
            mimeType: "application/json",
          })),
        },
      });
    }
    if (method === "resources/read") {
      const uri = String(params?.uri || "");
      const m = uri.match(/^compbond:\/\/data\/([a-z0-9-]+\.json)$/);
      if (!m || !DATASET_CATALOG.some((d) => d.file === m[1])) {
        throw new Error(`Unknown resource URI: ${uri}`);
      }
      const data = await loadDataset(m[1]);
      return send({
        jsonrpc: "2.0",
        id,
        result: {
          contents: [
            {
              uri,
              mimeType: "application/json",
              text: JSON.stringify(data),
            },
          ],
        },
      });
    }

    if (id !== undefined) {
      send({
        jsonrpc: "2.0",
        id,
        error: { code: -32601, message: `Method not found: ${method}` },
      });
    }
  } catch (err) {
    if (id !== undefined) {
      send({
        jsonrpc: "2.0",
        id,
        error: { code: -32603, message: err instanceof Error ? err.message : String(err) },
      });
    }
  }
}

const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
rl.on("line", (line) => {
  const trimmed = line.trim();
  if (!trimmed) return;
  try {
    const parsed = JSON.parse(trimmed);
    void handleRequest(parsed);
  } catch {
    send({
      jsonrpc: "2.0",
      id: null,
      error: { code: -32700, message: "Parse error" },
    });
  }
});
