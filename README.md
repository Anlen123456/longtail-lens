# Long-Tail Lens — Solana Token Due-Diligence Agent

**Paste any Solana token address. Get a due-diligence memo in under a minute** — live price, market cap and liquidity, pool-by-pool breakdown, on-chain mint-security checks, holder concentration, red flags with severities, and a data-backed explanation of *why the token is moving*. Every figure is fetched live from CoinGecko / GeckoTerminal / Solana RPC at run time and labelled with its source. Nothing is hard-coded; nothing is invented.

Built for the **Long Tail Hackathon — AI Agents track** (CoinGecko × Superteam). This is a brand-new project, created from scratch during the hackathon (December 2026).

![Running the agent on BONK](docs/screenshots/run-bonk.png)
![Running the agent on a minutes-old long-tail token](docs/screenshots/run-new-token.png)
![Excerpt of a generated report](docs/screenshots/report-excerpt.png)

## What it produces

A structured Markdown memo (see [`examples/bonk-report.md`](examples/bonk-report.md) and [`examples/new-token-report.md`](examples/new-token-report.md), both generated live by the agent):

1. **Key metrics** — price, market cap, FDV, 24h volume, total liquidity, price changes (1h/24h/7d/30d), distance from ATH, 24h volume vs its 14-day average, supply (reported *and* read directly from the mint), GT Score, holder count.
2. **Liquidity & pools** — top pools with liquidity, 24h volume, age; how many pools are brand new.
3. **Holder concentration** — share of supply held by the top 1/5/10/20 token accounts, read on-chain.
4. **Mint security** — is the mint authority still active (supply can be inflated)? Is the freeze authority still active (accounts can be frozen — a honeypot pattern)?
5. **Risk flags** — severity-ranked flags with the actual numbers behind each one, rolled into a 0–100 risk score.
6. **Why is it moving?** — a short, grounded explanation: direction and timing of the move, whether volume confirms it, new-pool activity, and structural warnings. It only cites numbers printed in the same report.
7. **Data sources & coverage** — exactly which APIs answered and which did not, so the memo never silently guesses.

## Quick start

Requires Python 3.10+. **No third-party dependencies** — standard library only.

```bash
git clone <this repo>
cd longtail-agent
cp .env.example .env        # optional: add your CoinGecko API key (see below)
python3 run.py DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263
# -> writes reports/<address>.md and prints a summary
```

Try it on a token that launched minutes ago (address from GeckoTerminal's new-pools list):

```bash
python3 run.py 5VfCasazMfZrh3yyvhGgnwtpfnjLcdV1jp2jPmcXbmDb --out examples/new-token-report.md
```

### Configuration (.env)

| Variable | Required | Purpose |
|---|---|---|
| `COINGECKO_API_KEY` | No | Unlocks CoinGecko's on-chain endpoints (long-tail tokens with no classic listing, top holders). Without a key the agent uses the keyless CoinGecko endpoints + GeckoTerminal and still produces a full report for listed tokens. Hackathon builders: claim the complimentary Analyst key via the access form in the hackathon listing (by 12 Dec 23:59 UTC). |
| `COINGECKO_API_PLAN` | No | `pro` (default; Analyst keys) or `demo` (free Demo keys). |
| `SOLANA_RPC_URL` | No | Solana RPC endpoint(s), comma-separated. Defaults to the public mainnet endpoint. A free Helius/QuickNode endpoint makes the holder-concentration call reliable (the public endpoint rate-limits `getTokenLargestAccounts` hard). |

Never commit a real key — `.env` is git-ignored.

## How CoinGecko API is used

CoinGecko data is the agent's market-data backbone; the memo cannot be produced without it:

- **On-chain token endpoints** (keyed): `/onchain/networks/solana/tokens/{address}` and `/info` — price, FDV, market cap, volume and liquidity for the long tail of Solana tokens that have no classic CoinGecko listing; `/top_holders` as a concentration fallback.
- **Keyless coin endpoints**: `/coins/solana/contract/{address}` resolves a mint address to a CoinGecko coin (categories, description, ATH, 7d/30d changes, circulating supply); `/coins/{id}/market_chart` provides the 14-day daily-volume baseline behind the "volume vs average" signal.
- **GeckoTerminal API** (CoinGecko's on-chain data network): token aggregates, per-pool liquidity/volume/age, new-pool detection and the GT Score.

Every metric in the report is labelled with the source it came from, and CoinGecko/GeckoTerminal are credited in every generated memo, per the CoinGecko attribution guide.

## How Solana is used

The agent reads the token's mint **directly from the Solana blockchain** via JSON-RPC — this is the ground truth the market data is checked against:

- `getAccountInfo` (parsed) — mint authority and freeze authority status, decimals, token program (SPL Token vs Token-2022). These two authorities decide whether supply can be inflated or holders frozen.
- `getTokenSupply` — live supply from the mint itself, printed next to the API-reported supply.
- `getTokenLargestAccounts` — the 20 largest token accounts, used to compute holder concentration (top 1/5/10/20 share of supply).

## Project structure

```
run.py                  CLI entry point
ddagent/
  coingecko.py          CoinGecko API client (keyed on-chain + keyless)
  geckoterminal.py      GeckoTerminal API client (pools, new pools, GT Score)
  solana_rpc.py         Solana JSON-RPC client (mint, supply, largest accounts)
  collect.py            Queries all sources, normalises into one dataset
  analysis.py           Risk flags, risk score, holder concentration, "why it moved"
  report.py             Renders the Markdown memo
examples/               Two real reports generated live by the agent
docs/video-script.md    3-minute demo video script
docs/screenshots/       Screenshots used in this README
submission-checklist.md Hackathon submission checklist
```

## Known limitations (stated honestly)

- The free public Solana RPC rate-limits `getTokenLargestAccounts`; without a dedicated RPC endpoint (or the CoinGecko key's top-holders endpoint) the concentration section may be marked unavailable rather than estimated. The report always discloses which sources answered.
- CoinGecko's on-chain endpoints require an API key (401 without one). With no key, unlisted long-tail tokens are covered by GeckoTerminal + Solana RPC, and CoinGecko coin-level data (categories, ATH, 7d/30d) is unavailable for them.
- Largest-account concentration includes DEX pool vaults and exchange wallets; the report flags this caveat inline.

## Disclaimer

Automated data summary for research purposes. Not financial advice.

Data by [CoinGecko](https://www.coingecko.com) and [GeckoTerminal](https://www.geckoterminal.com); on-chain data from the Solana public RPC.
