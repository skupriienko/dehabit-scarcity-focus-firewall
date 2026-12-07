"""Zero-dependency CLI for dehabit-scarcity-focus-firewall."""
from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from .dehabit import evaluate_context_switch_cooldown, generate_focus_policy
from .pkm_syncer import apply_vault_sync


def _load_json(source: str) -> Any:
    if source == "-":
        return json.loads(sys.stdin.read())
    return json.loads(Path(source).read_text(encoding="utf-8"))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dehabit-scarcity-focus-firewall",
        description="De-Habit focus firewall & Pkm_syncer bidirectional Markdown vault synchronizer.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_pol = sub.add_parser("generate-policy", help="Generate hosts/RPZ distraction-domain blocklist.")
    p_pol.add_argument("input", help="JSON file or '-' for stdin.")

    p_cd = sub.add_parser("check-cooldown", help="Evaluate context-switch cooldown timer.")
    p_cd.add_argument("input", help="JSON file or '-' for stdin.")

    p_sync = sub.add_parser("sync-vaults", help="Synchronize two Markdown vaults bidirectionally.")
    p_sync.add_argument("left_dir", help="Left vault directory.")
    p_sync.add_argument("right_dir", help="Right vault directory.")
    p_sync.add_argument("--dry-run", action="store_true", help="Plan sync without writing files.")

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "sync-vaults":
        res = apply_vault_sync(
            Path(str(args.left_dir)),
            Path(str(args.right_dir)),
            dry_run=bool(args.dry_run),
        )
        print(json.dumps(res, indent=2))
        return 0 if res["status"] == "CLEAN" else 2

    data = _load_json(str(args.input))
    if not isinstance(data, dict):
        raise TypeError("CLI JSON input must be an object.")

    if args.command == "generate-policy":
        res = generate_focus_policy(
            data.get("domains", ()),
            sinkhole_ip=str(data.get("sinkhole_ip", "0.0.0.0")),
            zone_name=str(data.get("zone_name", "dehabit.rpz.local")),
            include_www=bool(data.get("include_www", True)),
        )
        print(json.dumps(res, indent=2))
        return 0

    if args.command == "check-cooldown":
        res = evaluate_context_switch_cooldown(
            last_switch_epoch_s=int(data["last_switch_epoch_s"]),
            now_epoch_s=int(data["now_epoch_s"]),
            cooldown_seconds=int(data.get("cooldown_seconds", 900)),
            override_reason=str(data.get("override_reason", "")),
        )
        print(json.dumps(res, indent=2))
        return 0 if res["allowed"] else 2

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
