"""CLI entry point for compbond-data."""

from __future__ import annotations

import argparse
import json
import sys

from compbond_data import TABLES, __version__, call_mcp_tool, load_table


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="compbond-data",
        description="CompBond Open Data (CC BY 4.0) & zero-auth MCP CLI — https://compbond.com/open-data",
    )
    parser.add_argument("--version", action="version", version=f"compbond-data {__version__}")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("list", help="List all 11 FAIR-archived CC BY 4.0 datasets")

    p_fetch = sub.add_parser("fetch", help="Download, SHA-256 verify, and print a table")
    p_fetch.add_argument("table", choices=list(TABLES.keys()))
    p_fetch.add_argument("--format", choices=["json", "csv"], default="json")
    p_fetch.add_argument("--no-verify", action="store_true")

    p_mcp = sub.add_parser("mcp", help="Call a read-only tool on https://compbond.com/api/mcp")
    p_mcp.add_argument("tool", help="MCP tool name (e.g. lookup_state_wc, lookup_class_code)")
    p_mcp.add_argument("args_json", nargs="?", default="{}", help="JSON object of arguments")

    args = parser.parse_args(argv)

    if args.cmd == "list":
        for name, meta in TABLES.items():
            print(f"{name:34s} | {meta['rows']:3d} rows | {meta['tier']} — {meta['description']}")
        return 0

    if args.cmd == "fetch":
        data = load_table(args.table, fmt=args.format, verify_sha256=not args.no_verify)
        print(json.dumps(data, indent=2))
        return 0

    if args.cmd == "mcp":
        tool_args = json.loads(args.args_json)
        res = call_mcp_tool(args.tool, tool_args)
        print(json.dumps(res, indent=2))
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
