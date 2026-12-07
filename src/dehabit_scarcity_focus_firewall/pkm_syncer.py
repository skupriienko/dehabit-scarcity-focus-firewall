"""#219 Pkm_syncer.py: deterministic bidirectional Markdown vault & frontmatter hash synchronizer."""
from __future__ import annotations

import hashlib
import shutil
from collections.abc import Mapping
from pathlib import Path
from typing import Any


def parse_frontmatter(markdown_text: str) -> tuple[dict[str, str], str]:
    """Parse simple YAML-like frontmatter (key: value) and return (metadata, body)."""
    lines = markdown_text.splitlines()
    if len(lines) >= 3 and lines[0].strip() == "---":
        for idx in range(1, len(lines)):
            if lines[idx].strip() == "---":
                meta: dict[str, str] = {}
                for raw_line in lines[1:idx]:
                    if ":" in raw_line:
                        k, v = raw_line.split(":", 1)
                        meta[k.strip()] = v.strip().strip('"').strip("'")
                body = "\n".join(lines[idx + 1 :])
                return meta, body
    return {}, markdown_text


def compute_note_hash(markdown_text: str) -> str:
    """Compute a canonical SHA-256 hash over normalized frontmatter + body."""
    meta, body = parse_frontmatter(markdown_text)
    canonical_meta = "\n".join(f"{k}:{meta[k]}" for k in sorted(meta))
    normalized_body = body.replace("\r\n", "\n").strip()
    payload = f"{canonical_meta}\n---\n{normalized_body}".encode()
    return hashlib.sha256(payload).hexdigest()


def scan_vault_hashes(vault_dir: Path) -> dict[str, dict[str, Any]]:
    """Scan all Markdown files in a vault directory and compute deterministic hashes."""
    if not vault_dir.exists():
        raise FileNotFoundError(f"Vault directory not found: {vault_dir}")
    records: dict[str, dict[str, Any]] = {}
    for md_path in sorted(vault_dir.rglob("*.md")):
        rel = md_path.relative_to(vault_dir).as_posix()
        text = md_path.read_text(encoding="utf-8")
        meta, _ = parse_frontmatter(text)
        records[rel] = {
            "hash": compute_note_hash(text),
            "mtime_ns": md_path.stat().st_mtime_ns,
            "frontmatter_keys": sorted(meta.keys()),
        }
    return records


def plan_vault_sync(
    left_records: Mapping[str, Mapping[str, Any]],
    right_records: Mapping[str, Mapping[str, Any]],
    baseline_hashes: Mapping[str, str] | None = None,
) -> dict[str, Any]:
    """Compute deterministic bidirectional sync actions between two Markdown vaults."""
    baseline = baseline_hashes or {}
    all_paths = sorted(set(left_records) | set(right_records))
    actions: list[dict[str, str]] = []

    for rel in all_paths:
        l_rec = left_records.get(rel)
        r_rec = right_records.get(rel)
        base_hash = baseline.get(rel)

        if l_rec and not r_rec:
            actions.append({"path": rel, "action": "copy_left_to_right", "reason": "new_on_left"})
        elif r_rec and not l_rec:
            actions.append({"path": rel, "action": "copy_right_to_left", "reason": "new_on_right"})
        elif l_rec and r_rec:
            l_hash = str(l_rec["hash"])
            r_hash = str(r_rec["hash"])
            if l_hash == r_hash:
                actions.append({"path": rel, "action": "noop", "reason": "identical"})
            elif base_hash is not None:
                if l_hash == base_hash and r_hash != base_hash:
                    actions.append({"path": rel, "action": "copy_right_to_left", "reason": "right_updated"})
                elif r_hash == base_hash and l_hash != base_hash:
                    actions.append({"path": rel, "action": "copy_left_to_right", "reason": "left_updated"})
                else:
                    actions.append({"path": rel, "action": "conflict", "reason": "both_modified"})
            else:
                actions.append({"path": rel, "action": "conflict", "reason": "diverged_without_baseline"})

    conflicts = [a["path"] for a in actions if a["action"] == "conflict"]
    return {
        "status": "CONFLICT" if conflicts else "CLEAN",
        "total_files": len(all_paths),
        "conflict_count": len(conflicts),
        "conflicts": conflicts,
        "actions": actions,
    }


def apply_vault_sync(
    left_dir: Path,
    right_dir: Path,
    *,
    baseline_hashes: Mapping[str, str] | None = None,
    dry_run: bool = True,
) -> dict[str, Any]:
    """Scan two vaults, plan bidirectional sync, and optionally apply non-conflicting copies."""
    left_rec = scan_vault_hashes(left_dir)
    right_rec = scan_vault_hashes(right_dir)
    plan = plan_vault_sync(left_rec, right_rec, baseline_hashes=baseline_hashes)

    applied: list[str] = []
    if not dry_run:
        for item in plan["actions"]:
            rel = item["path"]
            act = item["action"]
            if act == "copy_left_to_right":
                dest = right_dir / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(left_dir / rel, dest)
                applied.append(rel)
            elif act == "copy_right_to_left":
                dest = left_dir / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(right_dir / rel, dest)
                applied.append(rel)

    return {
        **plan,
        "dry_run": dry_run,
        "applied_count": len(applied),
        "applied_paths": applied,
    }
