"""Runtime LLM narrative for briefings (standard library only).

Calls the local Magpie gateway (OpenAI-compatible) with the configured
model. The model is a runtime dependency, not a build step: every scan
asks the model for a fresh paragraph. If the model is unreachable,
slow, or returns nothing usable, this module returns None and the
caller falls back to the deterministic briefing — the briefing never
fails because of the LLM.

No API keys live here: the Magpie gateway on the operator's machine
holds the provider credentials; this client only talks to localhost.
"""
from __future__ import annotations

import json
import urllib.error
import urllib.request

from .config import LLM_MAX_TOKENS, LLM_MODEL, LLM_TIMEOUT_SECONDS, MAGPIE_GATEWAY_URL

SYSTEM_PROMPT = (
    "You are a concise Solana market analyst. Write one short paragraph "
    "(2-4 sentences, plain text, no headers, no bullet points) that "
    "interprets the scan numbers below for a reader. Only use the numbers "
    "given; do not invent prices, tokens, or events. Whale alerts are a "
    "proxy for large-actor flow, not proof of a single whale. Stay "
    "factual and neutral."
)


def _prompt_from_scan(scan: dict) -> str:
    sol = scan.get("sol_price") or {}
    lines = []
    lines.append(
        f"SOL: ${sol.get('usd', 0):,.2f} "
        f"({sol.get('usd_24h_change', 0):+.2f}% 24h, "
        f"24h vol ${sol.get('usd_24h_vol', 0):,.0f})."
    )
    movers = scan.get("markets", [])[:5]
    if movers:
        lines.append("Top movers by 24h volume:")
        for row in movers:
            lines.append(
                f"- {row.get('symbol', '').upper()}: "
                f"${row.get('current_price', 0):,.2f}, "
                f"24h vol ${row.get('total_volume', 0):,.0f}, "
                f"{row.get('price_change_percentage_24h', 0):+.2f}%"
            )
    alerts = scan.get("alerts", [])
    if alerts:
        lines.append(f"Alerts ({len(alerts)}):")
        for a in alerts[:8]:
            lines.append(f"- [{a.get('type')}] {a.get('summary')}")
    else:
        lines.append("Alerts: none — nothing crossed the thresholds.")
    return "\n".join(lines)


def write_narrative(scan: dict) -> str | None:
    """Ask the model for a narrative paragraph about this scan.

    Returns the paragraph text, or None if the model is unavailable
    or returns nothing usable. Never raises.
    """
    try:
        payload = json.dumps({
            "model": LLM_MODEL,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": _prompt_from_scan(scan)},
            ],
            "temperature": 0.3,
            "max_tokens": LLM_MAX_TOKENS,
        }).encode("utf-8")
        req = urllib.request.Request(
            MAGPIE_GATEWAY_URL.rstrip("/") + "/v1/chat/completions",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=LLM_TIMEOUT_SECONDS) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        content = (
            body.get("choices", [{}])[0]
            .get("message", {})
            .get("content", "")
        )
        text = (content or "").strip()
        return text or None
    except Exception:
        return None
