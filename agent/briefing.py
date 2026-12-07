"""Research briefing generator — deterministic template, our own structure.

Sections: snapshot, analyst take (LLM, when available), top movers,
alerts, methodology. The LLM paragraph is written at runtime by the
configured model; when the model is unavailable the briefing omits it
and stays fully deterministic.
"""
from __future__ import annotations

from datetime import datetime, timezone


def _usd(value):
    return f"${value:,.0f}"


def generate_briefing(scan):
    """scan: dict with keys sol_price, markets, alerts, generated_at."""
    now = scan.get("generated_at") or datetime.now(timezone.utc).isoformat()
    lines = []
    lines.append("# Solana Market Briefing")
    lines.append(f"Generated: {now} (UTC)")
    lines.append("")
    lines.append("## Market snapshot")
    sol = scan.get("sol_price") or {}
    if sol:
        lines.append(
            f"- SOL: {_usd(sol.get('usd', 0))} "
            f"(24h vol {_usd(sol.get('usd_24h_vol', 0))}, "
            f"24h change {sol.get('usd_24h_change', 0):+.2f}%)"
        )
    else:
        lines.append("- SOL price: unavailable in this run")
    lines.append("")
    narrative = scan.get("narrative")
    if narrative:
        lines.append("## Analyst take (LLM)")
        lines.append(narrative)
        lines.append("")
    lines.append("## Top Solana-ecosystem movers (by 24h volume)")
    for row in scan.get("markets", [])[:10]:
        lines.append(
            f"- {row.get('symbol', '').upper()} ({row.get('name', '')}): "
            f"{_usd(row.get('current_price', 0))}, "
            f"24h {_usd(row.get('total_volume', 0))} vol, "
            f"{row.get('price_change_percentage_24h', 0):+.2f}%"
        )
    lines.append("")
    lines.append("## Alerts")
    alerts = scan.get("alerts", [])
    if not alerts:
        lines.append("No anomalies crossed the thresholds in this run.")
    for a in alerts:
        lines.append(f"- [{a['type']}] {a['summary']}")
    lines.append("")
    lines.append("## Methodology")
    lines.append(
        "Volume-spike alerts fire when 24h volume exceeds 3x the rolling "
        "median baseline and the 24h price move exceeds 5%. New-listing "
        "alerts fire for Solana pools < 24h old with > $10,000 liquidity. "
        "Whale alerts are a proxy: 24h volume >= 10x pool liquidity. "
        "Data: CoinGecko API (market + onchain). The Analyst take paragraph "
        "is written at runtime by the configured LLM; when the model is "
        "unavailable the briefing omits it and stays deterministic."
    )
    return "\n".join(lines) + "\n"
