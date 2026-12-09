# Due-Diligence Report: NEW (NEW)

- **Token address (Solana):** `5VfCasazMfZrh3yyvhGgnwtpfnjLcdV1jp2jPmcXbmDb`
- **Generated:** 2026-12-09 06:13 UTC — all figures fetched live at generation time
- **Overall risk:** **High** (score 40/100, 3 flag(s) raised)
- **GeckoTerminal page:** https://www.geckoterminal.com/solana/tokens/5VfCasazMfZrh3yyvhGgnwtpfnjLcdV1jp2jPmcXbmDb

> At something NEW 🎀

## Key metrics

| Metric | Value | Source |
|---|---|---|
| Price | $0.00007645 | CoinGecko / GeckoTerminal |
| Market cap | n/a | CoinGecko / GeckoTerminal |
| Fully diluted valuation | $76,452.47 | CoinGecko / GeckoTerminal |
| 24h trading volume | $152,008.77 | CoinGecko / GeckoTerminal |
| Total liquidity (all pools, aggregate) | $20,198.39 | GeckoTerminal |
| Price change 1h / 24h | +52.8% / n/a | GeckoTerminal |
| Price change 7d / 30d | n/a / n/a | CoinGecko |
| Total supply | 1,000,000,000 | CoinGecko / GeckoTerminal |
| Circulating supply | n/a | CoinGecko |
| Supply read directly from the mint | 1,000,000,000 | Solana RPC |
| GT Score | 66/100 | GeckoTerminal |
| Holders | 218 | GeckoTerminal |

## Liquidity & pools

Top 1 pools hold $40,779.57 in total. 1 pool(s) were created in the last 7 days (1 in the last 24 hours).

| Pool | Liquidity | 24h volume | Pool age | Created |
|---|---|---|---|---|
| NEW / SOL | $40,779.57 | $156,233.12 | 0.1 days | 2026-12-09 |

## Holder concentration (on-chain)

Largest token accounts as a share of total supply (Solana RPC `getTokenLargestAccounts`, or CoinGecko top-holder data when the RPC call is rate-limited). These accounts include DEX pool vaults and exchange wallets, so treat the figures as an upper bound on individual wallet concentration.

| Accounts | Share of supply |
|---|---|
| Largest 1 | 24.6% |
| Largest 5 | 29.0% |
| Largest 10 | 32.4% |
| Largest 10 (all returned) | 32.4% |

## Mint security (on-chain)

- **Decimals:** 6
- **Mint authority:** ✅ Revoked (supply cannot be inflated by minting)
- **Freeze authority:** ✅ Revoked (accounts cannot be frozen)
- **Token program:** `TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb`

## Risk flags

- 🟠 **[HIGH] Low liquidity** — Total pool liquidity is $20,198. Slippage on modest trades will be severe.
- 🟡 **[MEDIUM] Volume dwarfs on-chain liquidity** — 24h volume ($152,009, all markets incl. centralised exchanges) is 7.5× the token's on-chain DEX liquidity ($20,198). For DEX-only tokens this pattern suggests churn/wash trading or a short-lived frenzy; for CEX-listed tokens it mainly means the on-chain market is a small part of total trading, so on-chain prices can gap away from the global price.
- 🟡 **[MEDIUM] All visible pools are brand new** — Every one of the top 1 pools was created within the last 7 days. There is no established market for this token yet.

## Why is it moving?

- **Activity level:** 24h volume is $152,009 against $20,198 of liquidity (7.5× turnover).
- **New markets:** 1 of the top 1 pools were created in the last 7 days. Fresh pools (often from launchpads or new DEX listings) fragment liquidity and frequently coincide with speculative inflows.

## Data sources & coverage

Sources that answered in this run:
- ✅ Solana RPC (mint account)
- ✅ Solana RPC (token supply)
- ✅ GeckoTerminal (token)
- ✅ GeckoTerminal (token info)
- ✅ GeckoTerminal (pools)
- ✅ CoinGecko API (on-chain token, keyed)
- ✅ CoinGecko API (top holders)

Sources that did not answer (report above relies on the remaining sources):
- ⚠️ Solana RPC largest accounts: HTTP 429 for https://api.mainnet-beta.solana.com
- ⚠️ CoinGecko coin by contract: HTTP 404 for https://api.coingecko.com/api/v3/coins/solana/contract/5VfCasazMfZrh3yyvhGgnwtpfnjLcdV1jp2jPmcXbmDb?localization=false&tickers=false&market_data=true&community_data=false&developer_data=false

Market and pool data by [CoinGecko](https://www.coingecko.com) and [GeckoTerminal](https://www.geckoterminal.com); on-chain data from the Solana public RPC. This report is an automated data summary, not financial advice.
