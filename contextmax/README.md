# Tailwatch Contextmax

**One request. 52 assets. 52,000 hours of market history. No chunking, no RAG.**

Tailwatch is a long-tail crypto market watcher (originally built for the Solana × CoinGecko Long Tail hackathon). This edition rebuilds its analyst brain on **SubQ Savant 1.4** and its 4M-token context window.

## How it uses Savant

Most market-brief tools summarize each asset separately, then stitch the summaries together — cross-asset structure (who led a regime shift, which "unrelated" tokens secretly move together, whether a volume spike in one tail asset preceded a move in another) is destroyed before the model ever sees it.

Tailwatch Contextmax does the opposite:

1. Fetches the complete hourly close/volume history (~41 days, 1,000 hours) for 52 USDT pairs from Binance's public API — 52,000 data points, ~852k characters (588,629 prompt tokens in the live run) of raw series.
2. Sends **all of it in a single Savant request** (`subq-savant-1.4` via the OpenAI-compatible SubQ API). No embeddings, no retrieval, no per-asset summarization.
3. Savant reasons over the raw series directly and returns a deep brief: market-regime timeline with leaders/laggards, the 10 most extreme volume anomalies vs each asset's own baseline, hidden correlation clusters and decouplings, live long-tail alerts (volume >3× rolling median with >5% move in the last 72h), and concrete watch triggers for the next 48h.

This only works because Savant can hold the entire multi-asset history in one context. A short-context model with retrieval cannot answer "which asset moved first, 600 hours ago, before the whole complex turned?" — the evidence would never be retrieved together.

## Run it

```bash
# Point at any OpenAI-compatible endpoint serving Savant
export MAGPIE_GATEWAY=https://api.subq.ai/v1/chat/completions
export SAVANT_MODEL=subq-savant-1.4
# add your SubQ API key as a Bearer header in your gateway/proxy of choice
python3 contextmax_brief.py
```

Output: `output/brief.md` (the brief) and `output/evidence.json` (model, token usage, corpus size, timings).

## Sample run

See `output/brief.md` and `output/evidence.json` from the live run on 2026-12-12.

Demo of the original Tailwatch: https://youtu.be/Tc8mCYHnuZY
Parent project: https://github.com/xiaojiaxiaoce/solana-long-tail-agent

Built for the SubQ Contextmaxxing Competition. #BuiltWithSavant
