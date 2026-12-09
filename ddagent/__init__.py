"""Solana Token Due-Diligence Agent.

Gathers live market, pool and on-chain data for a Solana token from the
CoinGecko API, GeckoTerminal (CoinGecko's on-chain data network) and the
Solana public RPC, then produces a structured, data-grounded due-diligence
report in Markdown. Every figure in the report is fetched live at run time;
nothing is hard-coded.
"""

__version__ = "1.0.0"
