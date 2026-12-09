# Due-Diligence Report: Bonk (BONK)

- **Token address (Solana):** `DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263`
- **Generated:** 2026-12-09 06:08 UTC — all figures fetched live at generation time
- **Overall risk:** **Moderate** (score 20/100, 2 flag(s) raised)
- **CoinGecko page:** https://www.coingecko.com/en/coins/bonk
- **GeckoTerminal page:** https://www.geckoterminal.com/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263

> Bonk is a dog-themed memecoin on the Solana blockchain, launched on Christmas Day 2022 to revitalize the Solana community following the FTX collapse. Created by an anonymous team of 22 Solana developers and builders, Bonk distributed 50% of its total 100 trillion token supply via airdrop to community members including NFT collectors, developers, and artists. The project positions itself as "the fi

**Categories (CoinGecko):** BNB Chain Ecosystem, Solana Ecosystem, Polygon Ecosystem, Meme, Arbitrum Ecosystem, Ethereum Ecosystem

## Key metrics

| Metric | Value | Source |
|---|---|---|
| Price | $0.00000188 | CoinGecko / GeckoTerminal |
| Market cap | $165,758,685 | CoinGecko / GeckoTerminal |
| Fully diluted valuation | $165,758,685 | CoinGecko / GeckoTerminal |
| 24h trading volume | $16,413,914 | CoinGecko / GeckoTerminal |
| Total liquidity (all pools, aggregate) | $1,304,707 | GeckoTerminal |
| Price change 1h / 24h | +0.5% / -3.5% | GeckoTerminal |
| Price change 7d / 30d | -12.2% / -30.5% | CoinGecko |
| All-time high | $0.00005825 (-96.8% from ATH) | CoinGecko |
| 24h volume vs 14-day average | 0.7× | CoinGecko market chart |
| Total supply | 87,994,262,088,019 | CoinGecko / GeckoTerminal |
| Circulating supply | 87,994,262,088,018 | CoinGecko |
| Supply read directly from the mint | 87,994,262,088,018 | Solana RPC |
| GT Score | 57/100 | GeckoTerminal |
| Holders | 1015297 | GeckoTerminal |

## Liquidity & pools

Top 20 pools hold $651,016.13 in total. 7 pool(s) were created in the last 7 days (7 in the last 24 hours).

| Pool | Liquidity | 24h volume | Pool age | Created |
|---|---|---|---|---|
| Bonk / USDC | $184,891.60 | $225,843.22 | 222.2 days | 2026-05-01 |
| Bonk / SOL | $184,036.06 | $246,462.01 | 222.3 days | 2026-05-01 |
| Bonk / SOL | $79,478.67 | $366.92 | 1252.6 days | 2023-07-05 |
| Bonk / SOL | $47,322.77 | $6,551.49 | 1252.7 days | 2023-07-05 |
| Bonk / SOL | $30,342.36 | $11,136.40 | 995.1 days | 2024-03-19 |

## Holder concentration (on-chain)

Largest token accounts as a share of total supply (Solana RPC `getTokenLargestAccounts`, or CoinGecko top-holder data when the RPC call is rate-limited). These accounts include DEX pool vaults and exchange wallets, so treat the figures as an upper bound on individual wallet concentration.

| Accounts | Share of supply |
|---|---|
| Largest 1 | 10.6% |
| Largest 5 | 32.2% |
| Largest 10 | 41.0% |
| Largest 10 (all returned) | 41.0% |

## Mint security (on-chain)

- **Decimals:** 5
- **Mint authority:** ✅ Revoked (supply cannot be inflated by minting)
- **Freeze authority:** ✅ Revoked (accounts cannot be frozen)
- **Token program:** `TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA`

## Risk flags

- 🟡 **[MEDIUM] Holder concentration is elevated** — The top 10 token accounts hold 41.0% of supply (pool vaults and exchanges included).
- 🟡 **[MEDIUM] Volume dwarfs on-chain liquidity** — 24h volume ($16,413,914, all markets incl. centralised exchanges) is 12.6× the token's on-chain DEX liquidity ($1,304,707). For DEX-only tokens this pattern suggests churn/wash trading or a short-lived frenzy; for CEX-listed tokens it mainly means the on-chain market is a small part of total trading, so on-chain prices can gap away from the global price.

## Why is it moving?

- **Direction:** the token is down 3.5% over the last 24 hours, with the last hour contributing +0.5%.
- **Volume is ordinary:** 24h volume of $16,413,914 is 0.7× the recent daily average — no exceptional burst of activity behind the move.
- **New markets:** 7 of the top 20 pools were created in the last 7 days. Fresh pools (often from launchpads or new DEX listings) fragment liquidity and frequently coincide with speculative inflows.

## Data sources & coverage

Sources that answered in this run:
- ✅ Solana RPC (mint account)
- ✅ Solana RPC (token supply)
- ✅ GeckoTerminal (token)
- ✅ GeckoTerminal (token info)
- ✅ GeckoTerminal (pools)
- ✅ CoinGecko API (on-chain token, keyed)
- ✅ CoinGecko API (coin by contract)
- ✅ CoinGecko API (top holders)
- ✅ CoinGecko API (14d market chart)

Sources that did not answer (report above relies on the remaining sources):
- ⚠️ Solana RPC largest accounts: HTTP 429 for https://api.mainnet-beta.solana.com

Market and pool data by [CoinGecko](https://www.coingecko.com) and [GeckoTerminal](https://www.geckoterminal.com); on-chain data from the Solana public RPC. This report is an automated data summary, not financial advice.
