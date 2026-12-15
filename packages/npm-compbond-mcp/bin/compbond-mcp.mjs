#!/usr/bin/env node
/**
 * CompBond MCP STDIO-to-Streamable-HTTP Bridge
 *
 * Bridges any STDIO-only MCP client (Claude Desktop, Cursor, Windsurf, Cline, Zed)
 * to CompBond's zero-auth hosted Streamable HTTP MCP server at https://compbond.com/api/mcp.
 *
 * Docs: https://compbond.com/developers
 */

import readline from "node:readline";
import { COMPBOND_MCP_URL, sendMcpRequest } from "../index.mjs";

const endpoint = process.env.COMPBOND_MCP_URL || COMPBOND_MCP_URL;

if (process.argv.includes("--help") || process.argv.includes("-h")) {
  process.stderr.write(
    [
      "compbond-mcp — Zero-auth STDIO bridge for CompBond MCP (https://compbond.com/api/mcp)",
      "",
      "Usage:",
      "  npx -y compbond-mcp            # Starts JSON-RPC 2.0 STDIO bridge",
      "  npx -y compbond-mcp --version  # Prints package version",
      "",
      "Docs: https://compbond.com/developers | Open Data: https://compbond.com/open-data",
      "",
    ].join("\n"),
  );
  process.exit(0);
}

if (process.argv.includes("--version") || process.argv.includes("-v")) {
  process.stdout.write("compbond-mcp 1.0.2\n");
  process.exit(0);
}

const rl = readline.createInterface({
  input: process.stdin,
  crlfDelay: Infinity,
});

rl.on("line", async (line) => {
  const trimmed = line.trim();
  if (!trimmed) return;

  let msg;
  try {
    msg = JSON.parse(trimmed);
  } catch (err) {
    process.stdout.write(
      JSON.stringify({
        jsonrpc: "2.0",
        id: null,
        error: { code: -32700, message: `Parse error: ${String(err?.message || err)}` },
      }) + "\n",
    );
    return;
  }

  const isNotification = msg.id === undefined || msg.id === null;

  try {
    const response = await sendMcpRequest(msg, { endpoint });
    if (!isNotification && response) {
      process.stdout.write(JSON.stringify(response) + "\n");
    }
  } catch (err) {
    if (!isNotification) {
      process.stdout.write(
        JSON.stringify({
          jsonrpc: "2.0",
          id: msg.id,
          error: {
            code: -32603,
            message: String(err?.message || err),
          },
        }) + "\n",
      );
    }
  }
});
