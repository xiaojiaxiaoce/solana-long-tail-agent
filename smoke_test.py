#!/usr/bin/env python3
"""Smoke test: prove the key and the endpoints work (market + onchain).

Calls one real market endpoint and one real onchain endpoint and prints
a short sample of each. Exit 0 only if both succeed. If the onchain
trending-pools endpoint is unavailable, it falls back to listing the
onchain networks (still proving onchain reachability).
"""
from __future__ import annotations

from agent.coingecko import CoinGeckoClient, CoinGeckoError


def main():
    client = CoinGeckoClient()
    print("== market: GET /simple/price (solana) ==")
    price = client.simple_price(["solana"])
    sol = price["solana"]
    print(f"SOL: ${sol['usd']:,.2f} | 24h vol ${sol.get('usd_24h_vol', 0):,.0f} "
          f"| 24h change {sol.get('usd_24h_change', 0):+.2f}%")
    print("== onchain: GET /onchain/networks/solana/trending_pools ==")
    try:
        pools = client.trending_pools()
        data = pools.get("data", [])
        print(f"trending pools returned: {len(data)}")
        for pool in data[:3]:
            attrs = pool.get("attributes", {})
            vol = (attrs.get("volume_usd") or {}).get("h24") or 0
            print(f"  - {attrs.get('name')} | liquidity "
                  f"${float(attrs.get('reserve_in_usd') or 0):,.0f} | "
                  f"24h vol ${float(vol):,.0f}")
    except CoinGeckoError as e:
        print(f"trending_pools unavailable ({e}); "
              f"falling back to /onchain/networks")
        nets = client.onchain_networks()
        names = [n.get("id") for n in nets.get("data", [])[:5]]
        print(f"onchain networks reachable, sample: {names}")
    print("SMOKE OK: market + onchain endpoints both responded.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
