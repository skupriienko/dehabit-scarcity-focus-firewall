"""Fuzz tests for invalid domains, negative cooldowns, and MCP 4 MiB guard."""
from __future__ import annotations

import io

import pytest

from dehabit_scarcity_focus_firewall import (
    evaluate_context_switch_cooldown,
    normalize_domains,
    parse_frontmatter,
)
from dehabit_scarcity_focus_firewall.mcp_server import MAX_STDIN_LINE_BYTES, run_stdio_server


@pytest.mark.parametrize("bad_domain", ["not a domain", "localhost", "-bad.com", "http://x.com"])
def test_fuzz_invalid_domains_rejected(bad_domain: str) -> None:
    with pytest.raises(ValueError):
        normalize_domains([bad_domain])


def test_fuzz_negative_cooldown_rejected() -> None:
    with pytest.raises(ValueError):
        evaluate_context_switch_cooldown(last_switch_epoch_s=0, now_epoch_s=10, cooldown_seconds=-1)


def test_fuzz_unclosed_frontmatter_treated_as_body() -> None:
    meta, body = parse_frontmatter("---\nunclosed: true\nno closing fence")
    assert meta == {}
    assert "unclosed" in body


def test_fuzz_mcp_4mib_guard_and_bad_json() -> None:
    oversized = "{" + ("q" * (MAX_STDIN_LINE_BYTES + 10)) + "}\n"
    stdin = io.StringIO(oversized + "{bad-json\n")
    stdout = io.StringIO()
    run_stdio_server(stdin=stdin, stdout=stdout)
    lines = stdout.getvalue().strip().splitlines()
    assert len(lines) == 2
    assert "4 MiB guard" in lines[0]
    assert "-32700" in lines[1]
