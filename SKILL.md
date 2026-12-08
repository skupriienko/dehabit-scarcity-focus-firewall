---
name: focuswall
description: Zero-dependency deep-work attention firewall combining De-Habit hosts/DNS-zone distraction blocklist generation and context-switch cooldowns with Pkm_syncer bidirectional Markdown vault & frontmatter hash synchronization.
---

# focuswall

Protect deep-work attention and synchronize Markdown knowledge vaults deterministically with zero runtime dependencies.

## CLI Usage

```bash
focuswall generate-policy policy.json
focuswall check-cooldown cooldown.json
focuswall sync-vaults left_dir/ right_dir/ --dry-run
focuswall-mcp
```

## Consolidated Capabilities

1. `#236 De-Habit`: Declarative distraction-domain blocklist (`/etc/hosts` + DNS RPZ zone) & context-switch cooldown gate.
2. `#219 Pkm_syncer.py`: Deterministic bidirectional Markdown vault & frontmatter SHA-256 hash synchronizer.

## MCP Tools (`2026-07-28`)

- `dehabit_generate_policy`
- `dehabit_check_cooldown`
- `pkm_plan_vault_sync`
- `pkm_apply_vault_sync`
- `check_license_status`
