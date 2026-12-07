# Solana Long Tail Agent

A **24/7 Solana market agent** powered by the CoinGecko API. It watches Solana
on-chain activity and market data around the clock — new pool listings, volume
spikes, and large-actor footprints — and turns them into structured research
briefings with a lightweight dashboard.

Built for the **Long Tail hackathon** (CoinGecko API × Superteam), **AI Agents
track**. Submission deadline: **15 Dec 2026, 23:59 UTC**.

## What it does

Three detectors, all computed from live CoinGecko data with rules we wrote
ourselves (not the official recipe's):

1. **Volume spike** — a token's 24h volume exceeds 3× its rolling median
   baseline *and* its 24h price move exceeds 5%.
2. **New listing** — a Solana pool younger than 24h with more than $10,000
   liquidity (from the onchain `new_pools` feed).
3. **Whale proxy** — a pool whose 24h volume is ≥ 10× its liquidity, a
   footprint consistent with large single-actor flow. The briefing labels
   this as a proxy, not proof of one whale.

Every scan produces a research briefing (market snapshot, top movers,
alerts, methodology) and updates the dashboard.

## Quickstart

Requires **Python 3.11+**. No third-party dependencies — standard library
only.

```bash
git clone https://github.com/xiaojiaxiaoce/solana-long-tail-agent.git
cd solana-long-tail-agent
cp .env.example .env
# paste your CoinGecko Analyst API key into .env
python cli.py smoke      # verify market + onchain endpoints
python cli.py scan       # one scan pass, print alerts
python cli.py briefing   # print a research briefing
python cli.py serve      # dashboard at http://127.0.0.1:8000
```

## Project layout

```
solana-long-tail-agent/
├── cli.py                 # CLI entry: smoke / scan / briefing / serve
├── smoke_test.py          # market + onchain endpoint check
├── dashboard.py           # stdlib HTTP server (dashboard + JSON API)
├── dashboard/
│   └── index.html         # lightweight dashboard (no build step)
├── agent/
│   ├── __init__.py
│   ├── config.py          # env loading, thresholds, paths
│   ├── coingecko.py       # CoinGecko Pro API client
│   ├── scanner.py         # anomaly detectors (our own rules)
│   ├── briefing.py        # briefing generator (deterministic template)
│   ├── alerts.py          # alert rendering helpers
│   └── store.py           # JSON state (rolling baselines, latest scan)
├── .env.example           # placeholder only — never put a real key here
└── data/                  # runtime state (git-ignored): state.json, latest.json
```

## How CoinGecko API is used

Base URL `https://pro-api.coingecko.com/api/v3` (Analyst plan), header
`x-cg-pro-api-key`. The key is read from the `COINGECKO_API_KEY`
environment variable (or `.env`); it is never committed.

| Purpose | Endpoint |
| --- | --- |
| SOL price + 24h volume/change | `GET /simple/price?ids=solana` |
| Solana-ecosystem movers by volume | `GET /coins/markets?category=solana-ecosystem` |
| Trending Solana pools (whale proxy) | `GET /onchain/networks/solana/trending_pools` |
| New Solana pools (listings) | `GET /onchain/networks/solana/new_pools` |
| Token prices by address | `GET /onchain/simple/networks/solana/token_price/{addresses}` |

All anomaly logic is computed from these responses. The client retries
once on HTTP 429 (Analyst plan: 500 calls/minute) and every scan stays
far below the limit. Market and on-chain data: **CoinGecko API**.

## How Solana is used

Solana is the chain being monitored, not just a price feed:

- The watchlist is the **Solana ecosystem** (`solana-ecosystem` market
  category) plus SOL itself.
- New-listing and whale detection run on **Solana onchain pools**
  (`/onchain/networks/solana/...`), i.e. real DEX pool data on Solana.
- Every alert names the Solana pool/token it came from, with its
  onchain address, so a reader can verify it on a Solana explorer.

## Stack

Python 3.11+, standard library only. No build step, no framework, no
third-party packages: the agent is a data pipeline (fetch → detect →
brief), and the stdlib covers HTTP, JSON, and the dashboard server. That
keeps `README`-from-zero reproduction to three commands.

## Roadmap (what is not done yet)

- **Dec 8–11:** LLM-written briefing paragraph on top of the deterministic
  template; push/scheduled alerting; dashboard polish.
- **Dec 12–13:** integration pass, ≤3-minute demo video, README screenshots.
- **Dec 14:** freeze, reproduce from zero as a reviewer would.
- **Dec 15:** submit (AI Agents track, one track only).

## License

MIT — see [LICENSE](LICENSE).
