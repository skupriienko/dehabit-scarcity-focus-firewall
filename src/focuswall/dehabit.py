"""#236 De-Habit: distraction-domain hosts/DNS-zone policy generator & cooldown timer."""
from __future__ import annotations

import re
from collections.abc import Sequence
from typing import Any

_DOMAIN_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?)+$")


def normalize_domains(domains: Sequence[str], *, include_www: bool = True) -> list[str]:
    """Validate and normalize distraction domains deterministically."""
    normalized: set[str] = set()
    for raw in domains:
        cleaned = raw.strip().lower().rstrip(".")
        if not cleaned:
            continue
        if not _DOMAIN_RE.match(cleaned):
            raise ValueError(f"Invalid domain name: {raw!r}")
        normalized.add(cleaned)
        if include_www and not cleaned.startswith("www.") and cleaned.count(".") == 1:
            normalized.add(f"www.{cleaned}")
    return sorted(normalized)


def generate_focus_policy(
    domains: Sequence[str],
    *,
    sinkhole_ip: str = "0.0.0.0",
    zone_name: str = "dehabit.rpz.local",
    include_www: bool = True,
) -> dict[str, Any]:
    """Generate /etc/hosts and DNS RPZ zone policy blocks for distraction domains."""
    clean_domains = normalize_domains(domains, include_www=include_www)
    hosts_lines = [
        "# BEGIN DE-HABIT FOCUS FIREWALL",
        *(f"{sinkhole_ip} {dom}" for dom in clean_domains),
        "# END DE-HABIT FOCUS FIREWALL",
    ]
    rpz_lines = [
        f"; RPZ zone {zone_name}",
        "@ IN SOA localhost. root.localhost. 1 3600 600 86400 60",
        "@ IN NS localhost.",
        *(f"{dom} CNAME ." for dom in clean_domains),
    ]
    return {
        "domain_count": len(clean_domains),
        "domains": clean_domains,
        "hosts_block": "\n".join(hosts_lines),
        "rpz_zone": "\n".join(rpz_lines),
    }


def evaluate_context_switch_cooldown(
    *,
    last_switch_epoch_s: int,
    now_epoch_s: int,
    cooldown_seconds: int = 900,
    override_reason: str = "",
) -> dict[str, Any]:
    """Evaluate whether a context switch is allowed or blocked by the zen cooldown timer."""
    if cooldown_seconds < 0:
        raise ValueError("cooldown_seconds must be non-negative.")
    elapsed = max(0, now_epoch_s - last_switch_epoch_s)
    remaining = max(0, cooldown_seconds - elapsed)
    allowed = remaining == 0 or bool(override_reason.strip())
    return {
        "allowed": allowed,
        "elapsed_seconds": elapsed,
        "remaining_seconds": remaining,
        "cooldown_seconds": cooldown_seconds,
        "override_applied": remaining > 0 and bool(override_reason.strip()),
    }
