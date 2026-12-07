"""Integration tests for CLI and MCP 2026-07-28 server."""
from __future__ import annotations

import io
import json
from pathlib import Path

from dehabit_scarcity_focus_firewall.cli import main as cli_main
from dehabit_scarcity_focus_firewall.mcp_server import PROTOCOL_VERSION, run_stdio_server


def test_integration_cli_subcommands(tmp_path: Path) -> None:
    pol_file = tmp_path / "pol.json"
    pol_file.write_text(json.dumps({"domains": ["x.com"]}), encoding="utf-8")
    assert cli_main(["generate-policy", str(pol_file)]) == 0

    cd_file = tmp_path / "cd.json"
    cd_file.write_text(
        json.dumps({"last_switch_epoch_s": 0, "now_epoch_s": 1000, "cooldown_seconds": 900}),
        encoding="utf-8",
    )
    assert cli_main(["check-cooldown", str(cd_file)]) == 0

    left = tmp_path / "l"
    right = tmp_path / "r"
    left.mkdir()
    right.mkdir()
    (left / "doc.md").write_text("# Doc\n", encoding="utf-8")
    assert cli_main(["sync-vaults", str(left), str(right)]) == 0
    assert (right / "doc.md").exists()


def test_integration_mcp_protocol_and_tools() -> None:
    reqs = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "dehabit_generate_policy",
                "arguments": {"domains": ["news.ycombinator.com"]},
            },
        },
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {"name": "check_license_status", "arguments": {}},
        },
    ]
    stdin = io.StringIO("\n".join(json.dumps(r) for r in reqs) + "\n")
    stdout = io.StringIO()
    run_stdio_server(stdin=stdin, stdout=stdout)
    resps = [json.loads(line) for line in stdout.getvalue().strip().splitlines()]
    assert len(resps) == 4
    assert resps[0]["result"]["protocolVersion"] == PROTOCOL_VERSION
    assert len(resps[1]["result"]["tools"]) == 5
    pol_out = json.loads(resps[2]["result"]["content"][0]["text"])
    assert pol_out["domain_count"] == 1
