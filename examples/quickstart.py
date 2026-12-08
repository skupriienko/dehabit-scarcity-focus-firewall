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
