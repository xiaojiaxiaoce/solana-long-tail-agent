"""Configuration: environment variables and constants.

Standard library only. The real API key lives in the ``.env`` file on
the operator's machine and is never committed; the repo only ships
``.env.example`` with a placeholder.
"""
from __future__ import annotations

import os
from pathlib import Path

BASE_URL = "https://pro-api.coingecko.com/api/v3"
DEFAULT_TIMEOUT = 15  # seconds
# Analyst plan: 500 calls/minute. We stay far below it.
RATE_LIMIT_PER_MINUTE = 500

# Watchlist: CoinGecko token ids we track in market scans.
WATCHLIST_IDS = ["solana", "bonk", "jupiter", "raydium", "pyth-network"]

# Anomaly thresholds (tunable; these are our own rules).
VOLUME_SPIKE_MULTIPLE = 3.0   # 24h volume vs rolling baseline
PRICE_MOVE_PCT = 5.0          # |24h price change| in percent
NEW_POOL_MIN_LIQUIDITY_USD = 10_000.0
NEW_POOL_MAX_AGE_HOURS = 24.0
WHALE_VOLUME_LIQUIDITY_RATIO = 10.0

# LLM narrative (runtime model line via the local Magpie gateway).
# The gateway holds the provider credentials; this repo stores no keys.
MAGPIE_GATEWAY_URL = os.environ.get(
    "MAGPIE_GATEWAY_URL", "http://127.0.0.1:3425")
LLM_MODEL = os.environ.get(
    "LLM_MODEL", "workbuddy-ai/deepseek-v4.1-flash")


def _env_float(name, default):
    try:
        return float(os.environ.get(name, default))
    except (TypeError, ValueError):
        return float(default)


def _env_int(name, default):
    try:
        return int(os.environ.get(name, default))
    except (TypeError, ValueError):
        return int(default)


LLM_TIMEOUT_SECONDS = _env_float("LLM_TIMEOUT_SECONDS", "30")
LLM_MAX_TOKENS = _env_int("LLM_MAX_TOKENS", "300")

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
STATE_FILE = DATA_DIR / "state.json"
LATEST_FILE = DATA_DIR / "latest.json"
ALERTS_FILE = DATA_DIR / "alerts.json"


def load_env_file(path: Path | None = None) -> None:
    """Load KEY=VALUE pairs from a .env file into os.environ (no override)."""
    env_path = path or Path(__file__).resolve().parent.parent / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


def api_key() -> str:
    load_env_file()
    key = os.environ.get("COINGECKO_API_KEY", "").strip()
    if not key:
        raise RuntimeError(
            "COINGECKO_API_KEY is not set. Copy .env.example to .env and "
            "paste your CoinGecko Analyst key."
        )
    return key
