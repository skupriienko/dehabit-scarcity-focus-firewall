"""Mutation-style sensitivity tests for De-Habit and Pkm_syncer."""
from __future__ import annotations

from dehabit_scarcity_focus_firewall import (
    compute_note_hash,
    evaluate_context_switch_cooldown,
    plan_vault_sync,
)


def test_mutation_editing_note_changes_hash_and_triggers_conflict() -> None:
    h1 = compute_note_hash("---\ntitle: A\n---\nBody")
    h2 = compute_note_hash("---\ntitle: A\n---\nBody mutated")
    assert h1 != h2
    res = plan_vault_sync({"a.md": {"hash": h1}}, {"a.md": {"hash": h2}})
    assert res["status"] == "CONFLICT"
    assert res["conflicts"] == ["a.md"]


def test_mutation_advancing_clock_past_cooldown_allows_switch() -> None:
    before = evaluate_context_switch_cooldown(last_switch_epoch_s=100, now_epoch_s=999, cooldown_seconds=900)
    after = evaluate_context_switch_cooldown(last_switch_epoch_s=100, now_epoch_s=1000, cooldown_seconds=900)
    assert before["allowed"] is False
    assert after["allowed"] is True
