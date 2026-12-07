"""Property-based tests for De-Habit and Pkm_syncer."""
from __future__ import annotations

import random

from dehabit_scarcity_focus_firewall import (
    compute_note_hash,
    evaluate_context_switch_cooldown,
    normalize_domains,
    plan_vault_sync,
)


def test_property_domain_normalization_idempotent() -> None:
    domains = ["Example.COM.", "sub.domain.org", "  foo.io "]
    once = normalize_domains(domains)
    twice = normalize_domains(once)
    assert once == twice


def test_property_cooldown_remaining_never_negative() -> None:
    rng = random.Random(55)
    for _ in range(25):
        t0 = rng.randint(0, 100_000)
        t1 = t0 + rng.randint(-500, 5000)
        cd = rng.randint(0, 3600)
        res = evaluate_context_switch_cooldown(
            last_switch_epoch_s=t0,
            now_epoch_s=t1,
            cooldown_seconds=cd,
        )
        assert res["remaining_seconds"] >= 0
        assert res["elapsed_seconds"] >= 0


def test_property_symmetric_vaults_always_clean_noop() -> None:
    rng = random.Random(77)
    for _ in range(15):
        recs = {
            f"n{i}.md": {"hash": compute_note_hash(f"# Note {i} {rng.randint(1, 99)}")}
            for i in range(4)
        }
        res = plan_vault_sync(recs, recs)
        assert res["status"] == "CLEAN"
        assert all(a["action"] == "noop" for a in res["actions"])
