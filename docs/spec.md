# focuswall Technical Specification

**Version:** `1.0.1`  
**License:** `MIT`  
**Package:** `focuswall`

## 1. Problem & Scope

Eliminate impulse context-switching and unguarded distraction leaks: deterministic `/etc/hosts` & DNS RPZ sinkhole policy generator, context-switch cooldown gate, and SHA-256 Markdown vault sync planner.

## 2. Module Architecture

- **`engine.py` / submodules**: Focus policy generator (`generate_focus_policy`, `normalize_domains`), cooldown gate (`evaluate_context_switch_cooldown`), and Markdown vault sync (`scan_vault_hashes`, `plan_vault_sync`, `apply_vault_sync`).
- **`cli.py` & `mcp_server.py`**: CLI (`generate-policy`, `check-cooldown`, `sync-vaults`) and MCP server.

## 3. CLI & MCP Interface

- **CLI binary:** `focuswall` (subcommands: `generate-policy`, `check-cooldown`, `sync-vaults`)
- **MCP server:** `focuswall-mcp` (stdio JSON-RPC 2.0, protocol `2026-07-28`)

## 4. Invariants

- Zero third-party runtime dependencies (`dependencies = []`).
- Deterministic outputs for identical inputs.
- Strict type checking (`mypy --strict`) and zero-warning test suite (`pytest -q`).
