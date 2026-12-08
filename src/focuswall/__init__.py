"""Zero-dependency De-Habit Focus Firewall & PKM Vault Synchronizer."""
from __future__ import annotations

from .dehabit import evaluate_context_switch_cooldown, generate_focus_policy, normalize_domains
from .pkm_syncer import (
    apply_vault_sync,
    compute_note_hash,
    parse_frontmatter,
    plan_vault_sync,
    scan_vault_hashes,
)

__all__ = [
    "apply_vault_sync",
    "compute_note_hash",
    "evaluate_context_switch_cooldown",
    "generate_focus_policy",
    "normalize_domains",
    "parse_frontmatter",
    "plan_vault_sync",
    "scan_vault_hashes",
]
__version__ = "1.0.1"
