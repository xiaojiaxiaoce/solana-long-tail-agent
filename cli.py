#!/usr/bin/env python3
"""CLI entry point for the Solana Long Tail agent.

Usage:
    python cli.py smoke       # verify market + onchain endpoints
    python cli.py scan        # one scan pass, print alerts
    python cli.py briefing    # print a research briefing
    python cli.py serve       # dashboard on http://127.0.0.1:8000
"""
from __future__ import annotations

import sys
from datetime import datetime, timezone

from agent import __version__
from agent.alerts import digest
from agent.briefing import generate_briefing
from agent.coingecko import CoinGeckoClient, CoinGeckoError
from agent.scanner import new_listings, volume_spikes, whale_proxy
from agent.store import load_state, save_latest, save_state


def _safe(fn, default, label):
    """Run an API call; on failure warn and continue with `default`."""
    try:
        return fn()
    except Exception as e:  # noqa: BLE001 - skeleton must not die on one endpoint
        print(f"warning: {label} failed ({e}); continuing with empty data",
              file=sys.stderr)
        return default


def run_scan(client):
    state = load_state()
    markets = _safe(lambda: client.solana_markets(per_page=20), [],
                    "solana markets")
    sol = _safe(lambda: client.simple_price(["solana"])["solana"], {},
                "SOL price")
    pools = _safe(lambda: client.trending_pools().get("data", []), [],
                  "trending pools")
    new = _safe(lambda: client.new_pools().get("data", []), [],
                "new pools")
    alerts = []
    alerts += volume_spikes(markets, state)
    alerts += new_listings(new)
    alerts += whale_proxy(pools)
    save_state(state)
    scan = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "sol_price": sol,
        "markets": markets,
        "alerts": alerts,
        "pool_count_checked": len(pools) + len(new),
    }
    save_latest({
        "generated_at": scan["generated_at"],
        "sol_price": sol,
        "alerts": alerts,
        "top_markets": [
            {
                "symbol": r.get("symbol"),
                "name": r.get("name"),
                "current_price": r.get("current_price"),
                "total_volume": r.get("total_volume"),
                "price_change_percentage_24h": r.get("price_change_percentage_24h"),
            }
            for r in markets[:10]
        ],
    })
    return scan


def cmd_smoke():
    from smoke_test import main as smoke_main
    return smoke_main()


def cmd_scan():
    client = CoinGeckoClient()
    scan = run_scan(client)
    print(f"solana-long-tail-agent v{__version__} — scan {scan['generated_at']}")
    print(f"SOL: ${scan['sol_price'].get('usd')} "
          f"({scan['sol_price'].get('usd_24h_change', 0):+.2f}% 24h)")
    print(f"Markets checked: {len(scan['markets'])}, "
          f"pools checked: {scan['pool_count_checked']}")
    print("Alerts:")
    print(digest(scan["alerts"]))
    return 0


def cmd_briefing():
    client = CoinGeckoClient()
    scan = run_scan(client)
    print(generate_briefing(scan))
    return 0


def cmd_serve():
    from dashboard import main as serve_main
    return serve_main()


COMMANDS = {"smoke": cmd_smoke, "scan": cmd_scan,
            "briefing": cmd_briefing, "serve": cmd_serve}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] not in COMMANDS:
        print(__doc__)
        print("commands: " + ", ".join(COMMANDS))
        return 2
    try:
        return COMMANDS[argv[0]]()
    except CoinGeckoError as e:
        print(f"CoinGecko API error: {e}", file=sys.stderr)
        return 1
    except RuntimeError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
