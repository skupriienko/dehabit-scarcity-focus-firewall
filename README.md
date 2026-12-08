# focuswall

[![CI](https://github.com/skupriienko/focuswall/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/focuswall/actions/workflows/ci.yml) ![Version v1.0.1](https://img.shields.io/badge/version-v1.0.1-blue.svg) ![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB.svg) ![Zero Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-2ea44f.svg) ![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-6f42c1.svg) ![License: MIT](https://img.shields.io/badge/license-MIT-green.svg) [![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-ff69b4.svg)](https://skupriienko.github.io/#ai-lab)

Eliminate impulse context-switching and unguarded distraction leaks: deterministic `/etc/hosts` & DNS RPZ sinkhole policy generator, context-switch cooldown gate, and SHA-256 Markdown vault sync planner.

## Installation

```bash
pip install -e .
```

## Quickstart

Run the verified quickstart script:

```bash
python examples/quickstart.py
focuswall --help
```

```python
"""Quickstart example for focuswall."""
from focuswall import (
    compute_note_hash,
    evaluate_context_switch_cooldown,
    generate_focus_policy,
)

policy = generate_focus_policy(["news.ycombinator.com", "reddit.com"])
assert "0.0.0.0" in policy["hosts_block"]

cool = evaluate_context_switch_cooldown(last_switch_epoch_s=1000, now_epoch_s=1200, cooldown_seconds=900)
assert cool["allowed"] is False

h = compute_note_hash("---\ntitle: Test\n---\nBody text\n")
assert len(h) == 64
print("focuswall quickstart OK:", cool["remaining_seconds"])
```

## Technical Architecture & Specialist Reference

See [docs/spec.md](docs/spec.md) for the full specification.

| Component | Responsibility |
| :--- | :--- |
| `engine.py` / submodules | Focus policy generator (`generate_focus_policy`, `normalize_domains`), cooldown gate (`evaluate_context_switch_cooldown`), and Markdown vault sync (`scan_vault_hashes`, `plan_vault_sync`, `apply_vault_sync`). |
| `cli.py` & `mcp_server.py` | CLI (`generate-policy`, `check-cooldown`, `sync-vaults`) and MCP server. |

- **CLI subcommands:** `generate-policy`, `check-cooldown`, `sync-vaults`
- **MCP server:** `focuswall-mcp` (stdio JSON-RPC 2.0)

## When NOT to Use

- You need a kernel-level packet filter, OS daemon, or browser extension.
- You want real-time cloud-hosted note synchronization (use Syncthing/Git).
- You require OAuth/SSO user management.

## Maintainer

Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/
