# dehabit-scarcity-focus-firewall

[![CI](https://github.com/skupriienko/dehabit-scarcity-focus-firewall/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/dehabit-scarcity-focus-firewall/actions/workflows/ci.yml) ![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg) ![Zero Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-brightgreen.svg) ![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-purple.svg) ![License: MIT](https://img.shields.io/badge/license-MIT-green.svg) [![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-teal.svg)](https://skupriienko.github.io/#ai-lab)

Zero-dependency deep-work attention firewall: distraction-domain hosts/DNS-zone policy generator with context-switch cooldowns and deterministic Markdown vault hash synchronizer.

## Why It Exists

Context switching destroys deep engineering flow, while fragmented PKM notes drift across workspaces. `dehabit-scarcity-focus-firewall` pairs enforceable network focus policies with deterministic bidirectional Markdown synchronization.

## First-Principles Architecture

- **De-Habit Focus Policy Generator (`dehabit.py`)**: Normalizes distraction domains (`normalize_domains`) and emits `/etc/hosts` or DNS-zone block policies (`generate_focus_policy`).
- **Context-Switch Cooldown Guard**: Evaluates focus-session state and enforces cooldown windows (`evaluate_context_switch_cooldown`) before allowing domain unblocking.
- **PKM Vault Hash Synchronizer (`pkm_syncer.py`)**: Parses YAML frontmatter (`parse_frontmatter`), computes deterministic content hashes (`compute_note_hash`), and plans/applies conflict-safe bidirectional Markdown sync (`plan_vault_sync`, `apply_vault_sync`).

## Installation

```bash
pip install "git+https://github.com/skupriienko/dehabit-scarcity-focus-firewall.git"
```

## CLI Quickstart

Available subcommands: `check-cooldown`, `generate-policy`, `sync-vaults`

```bash
dehabit-scarcity-focus-firewall --help
dehabit-scarcity-focus-firewall generate-policy --help
```

## Python API Quickstart

```python
from dehabit_scarcity_focus_firewall import generate_focus_policy, evaluate_context_switch_cooldown

policy = generate_focus_policy(["news.ycombinator.com", "reddit.com"], format="hosts")
print(policy)
```

## MCP Server Configuration

Expose this toolkit over stdio JSON-RPC 2.0 (`MCP 2026-07-28`) via `dehabit-scarcity-focus-firewall-mcp`.

Available MCP tools: `dehabit_generate_policy`, `dehabit_check_cooldown`, `pkm_plan_vault_sync`, `pkm_apply_vault_sync`, `check_license_status`

```json
{
  "mcpServers": {
    "dehabit-scarcity-focus-firewall": {
      "command": "dehabit-scarcity-focus-firewall-mcp",
      "args": []
    }
  }
}
```

## License

Licensed under the **MIT** License. See [LICENSE](LICENSE) for full details.
