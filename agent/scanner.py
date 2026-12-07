"""Anomaly detection — our own rules, computed from CoinGecko data.

Three detectors (each returns a list of alert dicts):
1. volume_spike: 24h volume > N x rolling baseline AND |24h price move|
   > M%. The baseline is the median of the last stored daily volumes.
2. new_listing: a pool on Solana new_pools younger than 24h with
   liquidity above a threshold.
3. whale_proxy: a low-liquidity pool whose 24h volume dwarfs its
   liquidity (volume/liquidity ratio) — a footprint consistent with
   large single-actor flow. It is a proxy, and the briefing says so.
"""
from __future__ import annotations

import statistics
from datetime import datetime, timezone

from .config import (
    NEW_POOL_MAX_AGE_HOURS,
    NEW_POOL_MIN_LIQUIDITY_USD,
    PRICE_MOVE_PCT,
    VOLUME_SPIKE_MULTIPLE,
    WHALE_VOLUME_LIQUIDITY_RATIO,
)


def _to_float(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def volume_spikes(markets, state):
    """markets: /coins/markets rows. state: persisted baselines."""
    alerts = []
    baselines = state.setdefault("volume_baselines", {})
    for row in markets:
        token_id = row.get("id", "")
        vol = _to_float(row.get("total_volume"))
        change = _to_float(row.get("price_change_percentage_24h"))
        history = baselines.get(token_id, [])
        baseline = statistics.median(history) if history else vol
        # Update the rolling window (keep the last 7 observations).
        history.append(vol)
        baselines[token_id] = history[-7:]
        if baseline > 0 and vol > VOLUME_SPIKE_MULTIPLE * baseline and abs(change) > PRICE_MOVE_PCT:
            alerts.append({
                "type": "volume_spike",
                "token": token_id,
                "symbol": row.get("symbol", "").upper(),
                "price_usd": _to_float(row.get("current_price")),
                "volume_24h_usd": vol,
                "baseline_volume_usd": baseline,
                "multiple": round(vol / baseline, 2),
                "price_change_24h_pct": round(change, 2),
                "summary": (
                    f"{row.get('symbol', '').upper()} 24h volume ${vol:,.0f} "
                    f"is {vol / baseline:.1f}x its baseline (${baseline:,.0f}) "
                    f"with a {change:+.1f}% price move."
                ),
            })
    return alerts


def _pool_age_hours(pool):
    created = pool.get("attributes", {}).get("pool_created_at")
    if not created:
        return None
    try:
        dt = datetime.fromisoformat(created.replace("Z", "+00:00"))
    except ValueError:
        return None
    return (datetime.now(timezone.utc) - dt).total_seconds() / 3600.0


def new_listings(pools):
    """pools: /onchain/networks/solana/new_pools data array."""
    alerts = []
    for pool in pools:
        attrs = pool.get("attributes", {})
        liquidity = _to_float(attrs.get("reserve_in_usd"))
        age = _pool_age_hours(pool)
        if age is None or age > NEW_POOL_MAX_AGE_HOURS:
            continue
        if liquidity < NEW_POOL_MIN_LIQUIDITY_USD:
            continue
        name = attrs.get("name", "unknown pool")
        alerts.append({
            "type": "new_listing",
            "pool": name,
            "address": pool.get("id", ""),
            "liquidity_usd": liquidity,
            "age_hours": round(age, 1),
            "volume_24h_usd": _to_float((attrs.get("volume_usd") or {}).get("h24")),
            "summary": (
                f"New Solana pool {name} ({age:.1f}h old) with "
                f"${liquidity:,.0f} liquidity."
            ),
        })
    return alerts


def whale_proxy(pools):
    """Flag pools where 24h volume is extreme relative to liquidity.

    This is a proxy for large-actor flow, not proof of a single whale:
    a pool with $50k liquidity doing $2M of daily volume is being moved
    by somebody big. The briefing labels it as a proxy.
    """
    alerts = []
    for pool in pools:
        attrs = pool.get("attributes", {})
        liquidity = _to_float(attrs.get("reserve_in_usd"))
        vol24 = _to_float((attrs.get("volume_usd") or {}).get("h24"))
        if liquidity <= 0 or vol24 <= 0:
            continue
        ratio = vol24 / liquidity
        if ratio >= WHALE_VOLUME_LIQUIDITY_RATIO:
            alerts.append({
                "type": "whale_proxy",
                "pool": attrs.get("name", "unknown pool"),
                "address": pool.get("id", ""),
                "liquidity_usd": liquidity,
                "volume_24h_usd": vol24,
                "volume_liquidity_ratio": round(ratio, 1),
                "summary": (
                    f"Pool {attrs.get('name', '')} did ${vol24:,.0f} in 24h "
                    f"against ${liquidity:,.0f} liquidity "
                    f"({ratio:.1f}x) — large-actor footprint (proxy)."
                ),
            })
    return alerts
