#!/usr/bin/env python3
"""Tailwatch Contextmax: feed the full multi-asset hourly history to SubQ Savant
in ONE request (no chunking, no retrieval) and get a deep market brief."""
import json, os, time, urllib.request

SYMBOLS = """BTC ETH SOL BNB XRP DOGE ADA TRX LINK AVAX DOT LTC BCH NEAR UNI APT ARB OP INJ SUI SEI TIA FIL ATOM ETC XLM HBAR VET ICP RENDER PEPE WIF BONK FLOKI SHIB TON NOT ENA ONDO PYTH JUP STRK MANA SAND AXS GALA CHZ CRV LDO AAVE MKR SNX""".split()
GATEWAY = os.environ.get("MAGPIE_GATEWAY", "http://127.0.0.1:3425/v1/chat/completions")
MODEL = os.environ.get("SAVANT_MODEL", "subq/subq-savant-1.4")

def fetch(sym):
    url = f"https://api.binance.com/api/v3/klines?symbol={sym}USDT&interval=1h&limit=1000"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    rows = json.load(urllib.request.urlopen(req, timeout=30))
    # compact: close, volume per hour
    return ",".join(f"{float(r[4]):.6g}/{float(r[5]):.4g}" for r in rows)

def main():
    t0 = time.time()
    blocks, total_rows = [], 0
    for s in SYMBOLS:
        try:
            data = fetch(s); blocks.append(f"## {s}USDT hourly close/volume, oldest->newest\n{data}")
            total_rows += data.count(",") + 1
        except Exception as e:
            print("skip", s, e)
    corpus = "\n\n".join(blocks)
    prompt = f"""You are Tailwatch, a long-tail crypto market analyst. Below is the COMPLETE hourly close/volume history (~41 days, 1000 hours) for {len(blocks)} USDT pairs, given to you in one context. Do NOT ask for summaries; reason over the raw series directly.

Write a deep brief with these sections, citing specific symbols, approximate hour offsets (0=oldest, 999=newest) and numbers from the data:
1. Market regime timeline: when did the whole complex shift (risk-on/off), and which assets led vs lagged each shift?
2. Volume anomalies: the 10 most extreme single-hour volume spikes relative to each asset's own baseline; did price follow through or fade?
3. Hidden correlations: asset clusters that moved together in ways sector labels wouldn't predict; any decoupling events.
4. Tailwatch alerts: assets showing the classic long-tail setup (volume >3x rolling median with >5% move) in the last 72 hours.
5. What to watch next 48h: concrete levels/triggers per asset.

DATA:
{corpus}"""
    print(f"symbols={len(blocks)} rows={total_rows} corpus_chars={len(corpus)} prompt_chars={len(prompt)}")
    body = json.dumps({"model": MODEL, "messages": [{"role": "user", "content": prompt}], "max_tokens": 64000, "reasoning_effort": "low", "stream": True, "stream_options": {"include_usage": True}}).encode()
    headers = {"Content-Type": "application/json"}
    key_file = os.environ.get("SUBQ_KEY_FILE")
    if key_file:
        headers["Authorization"] = "Bearer " + open(key_file).read().strip()
    req = urllib.request.Request(GATEWAY, data=body, headers=headers)
    t1 = time.time()
    content_parts, usage, model_name, finish = [], None, MODEL, None
    with urllib.request.urlopen(req, timeout=1800) as r:
        for raw in r:
            line = raw.decode("utf-8", "ignore").strip()
            if not line.startswith("data:"):
                continue
            payload = line[5:].strip()
            if payload == "[DONE]":
                break
            chunk = json.loads(payload)
            model_name = chunk.get("model", model_name)
            if chunk.get("usage"):
                usage = chunk["usage"]
            for ch in chunk.get("choices", []):
                delta = ch.get("delta", {})
                if delta.get("content"):
                    content_parts.append(delta["content"])
                if ch.get("finish_reason"):
                    finish = ch["finish_reason"]
    brief = "".join(content_parts)
    resp = {"model": model_name, "usage": usage}
    open("output/raw_response.json", "w").write(json.dumps({"model": model_name, "usage": usage, "finish_reason": finish, "brief_chars": len(brief)}, indent=2))
    evidence = {"model": resp.get("model"), "usage": resp.get("usage"), "symbols": len(blocks),
                "rows": total_rows, "corpus_chars": len(corpus), "prompt_chars": len(prompt),
                "fetch_seconds": round(t1 - t0, 1), "savant_seconds": round(time.time() - t1, 1),
                "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    os.makedirs("output", exist_ok=True)
    open("output/brief.md", "w").write(brief)
    open("output/evidence.json", "w").write(json.dumps(evidence, indent=2))
    print(json.dumps(evidence, indent=2)); print(brief[:1500])

if __name__ == "__main__":
    main()
