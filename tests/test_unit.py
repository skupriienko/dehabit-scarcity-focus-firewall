"""Unit tests for De-Habit and Pkm_syncer."""
from __future__ import annotations

from pathlib import Path

from dehabit_scarcity_focus_firewall import (
    apply_vault_sync,
    compute_note_hash,
    evaluate_context_switch_cooldown,
    generate_focus_policy,
    parse_frontmatter,
    plan_vault_sync,
)


def test_dehabit_generate_policy_hosts_and_rpz() -> None:
    res = generate_focus_policy(["reddit.com", "news.ycombinator.com"])
    assert res["domain_count"] == 3
    assert "0.0.0.0 reddit.com" in res["hosts_block"]
    assert "0.0.0.0 www.reddit.com" in res["hosts_block"]
    assert "news.ycombinator.com CNAME ." in res["rpz_zone"]


def test_dehabit_cooldown_blocked_and_override() -> None:
    blocked = evaluate_context_switch_cooldown(
        last_switch_epoch_s=1000,
        now_epoch_s=1200,
        cooldown_seconds=900,
    )
    assert blocked["allowed"] is False
    assert blocked["remaining_seconds"] == 700

    overridden = evaluate_context_switch_cooldown(
        last_switch_epoch_s=1000,
        now_epoch_s=1200,
        cooldown_seconds=900,
        override_reason="production incident",
    )
    assert overridden["allowed"] is True
    assert overridden["override_applied"] is True


def test_pkm_frontmatter_and_hash_normalization() -> None:
    a = "---\ntags: work\ntitle: Note\n---\nHello world\n"
    b = "---\ntitle: Note\ntags: work\n---\r\nHello world"
    meta, body = parse_frontmatter(a)
    assert meta == {"tags": "work", "title": "Note"}
    assert body == "Hello world"
    assert compute_note_hash(a) == compute_note_hash(b)


def test_pkm_plan_and_apply_bidirectional_sync(tmp_path: Path) -> None:
    left = tmp_path / "left"
    right = tmp_path / "right"
    left.mkdir()
    right.mkdir()

    (left / "only_left.md").write_text("# Left\n", encoding="utf-8")
    (right / "only_right.md").write_text("# Right\n", encoding="utf-8")
    (left / "shared.md").write_text("# Same\n", encoding="utf-8")
    (right / "shared.md").write_text("# Same\n", encoding="utf-8")

    dry = apply_vault_sync(left, right, dry_run=True)
    assert dry["status"] == "CLEAN"
    assert dry["applied_count"] == 0
    assert not (right / "only_left.md").exists()

    applied = apply_vault_sync(left, right, dry_run=False)
    assert applied["applied_count"] == 2
    assert (right / "only_left.md").exists()
    assert (left / "only_right.md").exists()


def test_pkm_baseline_three_way_sync() -> None:
    base = {"note.md": "h0"}
    left = {"note.md": {"hash": "h1"}}
    right = {"note.md": {"hash": "h0"}}
    res = plan_vault_sync(left, right, baseline_hashes=base)
    assert res["status"] == "CLEAN"
    assert res["actions"][0]["action"] == "copy_left_to_right"
