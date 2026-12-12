## Tailwatch brief

Offsets are approximate hourly indices (0 = oldest, 999 = newest). Volume ratios are versus each asset’s own rough median over the window. Some final prints are thin/stale, so last price is not always a clean mark.

### 1. Market regime timeline

- **Offsets ~0–100: late risk-on / distribution into strength.** BTC pushed from ~77.6k to ~80.5k; ETH from ~2,254 to ~2,435; SOL from ~95.7 to ~96.7; XRP from ~1.25 to ~1.316. Leaders were high-beta majors and large-cap alts. TRX and BCH lagged, with TRX holding ~0.30–0.32 while the complex was still bid.
- **Offsets ~100–250: first risk-off leg.** BTC rolled from ~80k back through the 70s; ETH fell from ~2,435 toward ~2,065; SOL from ~96.7 toward ~89; DOGE from ~0.0776 toward ~0.0718. High-beta names led lower. TRX remained defensive around ~0.32.
- **Offsets ~250–520: capitulation / broad de-risking.** BTC cascaded from the ~70k area toward the low-40s; ETH from ~2,065 toward ~1,407; SOL from ~89 toward ~56; DOGE from ~0.0718 toward ~0.047. Leaders lower: SOL, DOGE, AVAX, SEI, OP-type beta. Laggards: TRX, BNB, BCH, which fell but held relative structure better.
- **Offsets ~520–650: reflex rally.** BTC recovered from the low-40s toward ~50k; ETH from ~1.407k toward ~1.655k; SOL from ~56 toward ~75; DOGE from ~0.047 toward ~0.058. Leaders were the most beaten-down high-beta alts.
- **Offsets ~650–800: second distribution leg.** BTC failed from ~50k and retested the low-40s; ETH fell back toward ~1.414k; SOL toward ~59; DOGE toward ~0.048. OP/ARB/TIA/AVAX showed heavy liquidation-style volume.
- **Offsets ~800–930: selective recovery / rotation.** BTC recovered toward ~47k, ETH toward ~1.46k, SOL toward ~58. Several long-tail names had independent volume spikes rather than clean sector moves.
- **Offsets ~930–999: majors range-bound, long-tail liquidation.** BTC is last ~47,671; ETH ~1,462; SOL ~58. Meanwhile WIF, OP, SAND, GALA, CRV, UNI and ICP show late idiosyncratic drawdowns. This is the key regime: **majors stable, tail risk still unwinding.**

### 2. Volume anomalies

The ten most defensible extremes, using rough own-median baselines:

| Symbol | Approx offset | Spike (price/volume) | Rough multiple | Price follow-through |
|---|---:|---|---:|---|
| OP | ~985 | 0.0682 / 9.438e7 | ~90x | Followed lower: 0.0683, then 0.0669, 0.0666, eventually ~0.0601. |
| SHIB | mid/late | 2.97e-06 / 4.389e11 | ~40x+ | Price fell from ~3.25e-06 to 2.97e-06, then 2.95e-06; partial follow-through, then bounce. |
| TIA | ~950 | 0.2353 / 6.909e6 | ~30x+ | Price only moved from ~0.2391 to 0.2353; next hour 0.2354. Mostly faded. |
| XRP | ~500 | 0.7356 / 1.031e8 | ~30x+ | Gapped from ~0.7706 to 0.7276/0.7356, next 0.72. Followed lower. |
| WIF | late | 0.1522 / 3.275e6 and 0.1156 / 5.592e6 | ~20–30x | Price broke from ~0.159 to 0.1522, and later ~0.1191 to ~0.1082. Followed lower. |
| SOL | ~100 | 57.61 / 2.27e6 | ~20x | Bounced from ~56.54 to 57.61, next 56.16. Faded. |
| UNI | ~950 | 6.776 / 4.148e6 | ~20x | Dropped from ~7.169 to 6.776 (~5.5%), next 6.828. Partial fade. |
| DOGE | ~300 | 0.04741 / 3.377e8 | ~15–20x | Fell from ~0.0527 to 0.04741 (~10%), next 0.04704. Followed lower, then stabilized. |
| ETH | ~300 | 1414.43 / 3.311e5 | ~15x | Fell from ~1,407.8 to 1,414.4, next 1,394.8. Followed lower. |
| BTC | mid-series | 76029.8 / 6691 | ~15x | Fell from ~78,288 to 76,030, next 76,388. Bounced; faded. |

Pattern: **liquidation spikes in high-beta alts followed through; BTC/ETH/SOL spikes often mean-reverted after the first hour.** OP is the clearest follow-through outlier.

### 3. Hidden correlations / decoupling

- **Meme/long-tail beta cluster:** DOGE, SHIB, PEPE, BONK, WIF, FLOKI, GALA and SAND moved together through the risk-off legs, far more tightly than their “meme” vs “gaming” labels imply. The late decoupling is notable: WIF broke from ~0.1191 to ~0.1082 while DOGE held ~0.0477 and SHIB ~3.24e-06. That is idiosyncratic liquidation, not broad meme risk-off.
- **L2/infra cluster:** OP, ARB, TIA, SEI and STRK correlate in drawdowns, but the late volume magnitude decoupled sharply. OP printed 9.438e7 at ~0.0682 while ARB’s late spike was ~1.85e7 and TIA’s ~6.9e6. OP is the stressed name, not the sector.
- **Exchange/defensive decoupling:** TRX held ~0.30–0.32 through much of the complex’s decline while BNB fell from ~704 to ~450. TRX later slid to ~0.2709, but its drawdown is far smaller than BNB’s. That is a real defensive decoupling, not a sector-label move.
- **AI/compute:** RENDER, NEAR, ICP and FIL did not move as one clean basket late. RENDER had a late ~1.525e6 volume hour at ~1.035 and recovered to ~1.055, while NEAR ended ~2.545 and ICP showed its own liquidation path. The “AI basket” label hides large timing differences.
- **Decoupling event:** AAVE’s crash to ~77.83 on ~48k volume followed by recovery to ~87.69 is an example of a violent single-name reset that did not map cleanly to BTC’s path.

### 4. Tailwatch alerts — last 72 hours

Classic setup = volume >3x rolling median **and** >5% move.

- **OP:** strongest alert. ~0.0682 on 9.438e7, then ~0.0683 on 3.894e7; price fell from ~0.073 to ~0.0601. Volume is extreme versus its ~1e6 baseline.
- **WIF:** ~0.1156 on 5.592e6 and ~0.1082 on 1.46e6; drawdown from ~0.1191. Volume multiple is well above 3x.
- **UNI:** ~3.668 on 2.267e6 after ~4.057; roughly a 9–10% break with a large volume expansion.
- **SAND:** ~0.02601 on 3.754e6 after ~0.03012; roughly a 13–14% break.
- **GALA:** ~0.00105 on 1.234e8 after ~0.001233; roughly a 15% break.
- **CRV:** ~0.129 on 6.479e6 after ~0.146; roughly an 11–12% break.
- **ICP:** ~1.506 on 2.202e6 and ~1.528 on 1.507e6; price fell from ~1.689 toward ~1.452.
- **RENDER:** ~1.035 on 1.525e6 and ~1.01 on 5.106e5; price fell from ~1.141 toward ~1.0 before recovering to ~1.055.

These are mostly **sell-side volume expansions**, not accumulation spikes. The exception is RENDER, where the late volume hit was followed by a partial recovery.

### 5. What to watch next 48h

Use volume confirmation: a level break without >3x median volume is lower quality.

| Asset | Last | Key trigger |
|---|---:|---|
| BTC | ~47,671 | Hold 47,000. Below 46,500 opens 45,500. Reclaim 48,000 targets 48,800. |
| ETH | ~1,462 | Hold 1,450. Below 1,430 opens 1,400. Above 1,500 targets 1,540. |
| SOL | ~58.00 | Hold 57.0. Below 56.0 opens 54.5. Above 60.0 targets 62.0. |
| XRP | ~0.7811 | Hold 0.78. Below 0.77 opens 0.75. Above 0.80 targets 0.82. |
| DOGE | ~0.04771 | Hold 0.0475. Below 0.0465 opens 0.0450. Above 0.0490 targets 0.0505. |
| OP | ~0.0601 | Critical 0.060. Below 0.0585 opens 0.056. Reclaim 0.063 targets 0.066. |
| WIF | ~0.1123 | Hold 0.112. Below 0.108 opens 0.105. Above 0.119 targets 0.124. |
| UNI | ~3.807 | Hold 3.80. Below 3.67 opens 3.56. Above 3.93 targets 4.02. |
| SAND | ~0.02784 | Hold 0.0280. Below 0.0270 opens 0.0260. Above 0.0295 targets 0.0305. |
| GALA | ~0.00112 | Hold 0.00112. Below 0.00110 opens 0.00105. Above 0.00118 targets 0.00122. |
| CRV | ~0.1176 | Hold 0.118. Below 0.114 opens 0.110. Above 0.123 targets 0.127. |
| TIA | ~0.2315 | Hold 0.2315. Below 0.225 opens 0.219. Above 0.240 targets 0.247. |
| RENDER | ~1.055 | Hold 1.055. Below 1.02 opens 0.99. Above 1.10 targets 1.14. |

**Tailwatch bias:** neutral-to-risk-off for the long tail. Majors are range-bound, but the late volume signature in OP, WIF, SAND, GALA, CRV and UNI says forced supply is still being absorbed. Watch for a **volume dry-up after a failed breakdown** as the first sign of a tradeable tail bounce; until then, rallies into prior support are suspect. Not investment advice.