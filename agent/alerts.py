"""Alert rendering helpers (plain text + one-line digests)."""
from __future__ import annotations


def format_alert(alert: dict) -> str:
    return f"[{alert['type']}] {alert['summary']}"


def digest(alerts, max_items=5) -> str:
    if not alerts:
        return "No alerts."
    lines = [format_alert(a) for a in alerts[:max_items]]
    if len(alerts) > max_items:
        lines.append(f"... and {len(alerts) - max_items} more")
    return "\n".join(lines)
