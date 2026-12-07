"""Zero-dependency Stdio JSON-RPC 2.0 MCP Server (protocolVersion 2026-07-28)."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, TextIO

from .dehabit import evaluate_context_switch_cooldown, generate_focus_policy
from .pkm_syncer import apply_vault_sync, plan_vault_sync

SERVER_NAME = "dehabit-scarcity-focus-firewall-mcp"
SERVER_VERSION = "1.0.0"
PROTOCOL_VERSION = "2026-07-28"
MAX_STDIN_LINE_BYTES = 4_194_304

TOOLS: list[dict[str, Any]] = [
    {
        "name": "dehabit_generate_policy",
        "description": "Generate deterministic /etc/hosts and DNS RPZ zone blocklists for distraction domains.",
        "inputSchema": {
            "type": "object",
            "required": ["domains"],
            "properties": {
                "domains": {"type": "array"},
                "sinkhole_ip": {"type": "string"},
                "zone_name": {"type": "string"},
                "include_www": {"type": "boolean"},
            },
        },
    },
    {
        "name": "dehabit_check_cooldown",
        "description": "Evaluate whether a context switch is permitted by the zen cooldown timer.",
        "inputSchema": {
            "type": "object",
            "required": ["last_switch_epoch_s", "now_epoch_s"],
            "properties": {
                "last_switch_epoch_s": {"type": "integer"},
                "now_epoch_s": {"type": "integer"},
                "cooldown_seconds": {"type": "integer"},
                "override_reason": {"type": "string"},
            },
        },
    },
    {
        "name": "pkm_plan_vault_sync",
        "description": "Compute deterministic bidirectional sync actions from two vault hash maps.",
        "inputSchema": {
            "type": "object",
            "required": ["left_records", "right_records"],
            "properties": {
                "left_records": {"type": "object"},
                "right_records": {"type": "object"},
                "baseline_hashes": {"type": "object"},
            },
        },
    },
    {
        "name": "pkm_apply_vault_sync",
        "description": "Scan two Markdown vault directories and run bidirectional sync (dry-run by default).",
        "inputSchema": {
            "type": "object",
            "required": ["left_dir", "right_dir"],
            "properties": {
                "left_dir": {"type": "string"},
                "right_dir": {"type": "string"},
                "dry_run": {"type": "boolean"},
            },
        },
    },
    {
        "name": "check_license_status",
        "description": "Return OSS MIT license status.",
        "inputSchema": {"type": "object", "properties": {}},
    },
]


def _call_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    if name == "dehabit_generate_policy":
        return generate_focus_policy(
            args["domains"],
            sinkhole_ip=str(args.get("sinkhole_ip", "0.0.0.0")),
            zone_name=str(args.get("zone_name", "dehabit.rpz.local")),
            include_www=bool(args.get("include_www", True)),
        )
    if name == "dehabit_check_cooldown":
        return evaluate_context_switch_cooldown(
            last_switch_epoch_s=int(args["last_switch_epoch_s"]),
            now_epoch_s=int(args["now_epoch_s"]),
            cooldown_seconds=int(args.get("cooldown_seconds", 900)),
            override_reason=str(args.get("override_reason", "")),
        )
    if name == "pkm_plan_vault_sync":
        return plan_vault_sync(
            args["left_records"],
            args["right_records"],
            baseline_hashes=args.get("baseline_hashes"),
        )
    if name == "pkm_apply_vault_sync":
        return apply_vault_sync(
            Path(str(args["left_dir"])),
            Path(str(args["right_dir"])),
            dry_run=bool(args.get("dry_run", True)),
        )
    if name == "check_license_status":
        return {"license": "MIT", "oss": True}
    raise KeyError(f"Unknown tool {name!r}")


def handle_rpc_request(req: dict[str, Any]) -> dict[str, Any] | None:
    req_id = req.get("id")
    method = req.get("method")
    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = req.get("params") or {}
        try:
            payload = _call_tool(str(params.get("name", "")), dict(params.get("arguments") or {}))
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": json.dumps(payload)}], "isError": False},
            }
        except (KeyError, TypeError, ValueError, OSError) as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": json.dumps({"error": str(exc)})}], "isError": True},
            }
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}


def run_stdio_server(stdin: TextIO | None = None, stdout: TextIO | None = None) -> None:
    in_stream = stdin or sys.stdin
    out_stream = stdout or sys.stdout
    for line in in_stream:
        if len(line.encode("utf-8")) > MAX_STDIN_LINE_BYTES:
            resp: dict[str, Any] | None = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32600, "message": "Request line exceeds 4 MiB guard"},
            }
        else:
            raw = line.strip()
            if not raw:
                continue
            try:
                req = json.loads(raw)
                resp = handle_rpc_request(req)
            except json.JSONDecodeError as exc:
                resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}}
        if resp is not None:
            out_stream.write(json.dumps(resp) + "\n")
            out_stream.flush()


def main() -> None:
    run_stdio_server()


if __name__ == "__main__":
    main()
