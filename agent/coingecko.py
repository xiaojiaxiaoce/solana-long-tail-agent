"""Minimal CoinGecko Pro API client (standard library only).

Endpoints used (Analyst plan, base https://pro-api.coingecko.com/api/v3):
- market:  /simple/price, /coins/markets
- onchain: /onchain/networks, /onchain/networks/solana/trending_pools,
           /onchain/networks/solana/new_pools,
           /onchain/simple/networks/solana/token_price/{addresses}
"""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request

from .config import BASE_URL, DEFAULT_TIMEOUT, api_key


class CoinGeckoError(RuntimeError):
    pass


class CoinGeckoClient:
    def __init__(self, key: str | None = None, timeout: int = DEFAULT_TIMEOUT):
        self.key = key or api_key()
        self.timeout = timeout

    def _get(self, path: str, params: dict | None = None):
        url = BASE_URL + path
        if params:
            url += "?" + urllib.parse.urlencode(params)
        req = urllib.request.Request(url, headers={
            "x-cg-pro-api-key": self.key,
            "Accept": "application/json",
        })
        last_error: CoinGeckoError | None = None
        for attempt in range(3):
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    return json.loads(resp.read().decode("utf-8"))
            except urllib.error.HTTPError as e:
                detail = e.read().decode("utf-8", "replace")[:300]
                last_error = CoinGeckoError(f"HTTP {e.code} on {path}: {detail}")
                if e.code == 429:
                    time.sleep(2 ** attempt)
                    continue
                raise last_error
            except urllib.error.URLError as e:
                last_error = CoinGeckoError(f"network error on {path}: {e.reason}")
                time.sleep(1)
        raise last_error  # pragma: no cover - only reached after 3 failures

    # -- market data --
    def simple_price(self, ids, vs_currencies="usd",
                     include_24hr_vol=True, include_24hr_change=True):
        return self._get("/simple/price", {
            "ids": ",".join(ids),
            "vs_currencies": vs_currencies,
            "include_24hr_vol": str(include_24hr_vol).lower(),
            "include_24hr_change": str(include_24hr_change).lower(),
        })

    def solana_markets(self, per_page=20):
        return self._get("/coins/markets", {
            "vs_currency": "usd",
            "category": "solana-ecosystem",
            "order": "volume_desc",
            "per_page": per_page,
            "page": 1,
            "sparkline": "false",
            "price_change_percentage": "24h",
        })

    # -- onchain data (Solana) --
    def onchain_networks(self):
        return self._get("/onchain/networks")

    def trending_pools(self, network="solana"):
        return self._get(f"/onchain/networks/{network}/trending_pools")

    def new_pools(self, network="solana"):
        return self._get(f"/onchain/networks/{network}/new_pools")

    def token_price(self, network, addresses):
        joined = ",".join(addresses)
        return self._get(f"/onchain/simple/networks/{network}/token_price/{joined}")
