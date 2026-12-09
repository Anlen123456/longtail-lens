"""GeckoTerminal API client (CoinGecko's on-chain data network).

The public GeckoTerminal API is free and needs no key. It provides the
pool-level view of a Solana token: per-pool liquidity, volume, age and
price changes, plus the network-wide list of brand-new pools.
"""

from .http_util import get_json

BASE = "https://api.geckoterminal.com/api/v2"
HEADERS = {"Accept": "application/json;version=20230302"}


class GeckoTerminalClient:
    def token(self, address):
        """Token-level aggregates: price, FDV, market cap, volume, liquidity."""
        data, err = get_json(f"{BASE}/networks/solana/tokens/{address}", headers=HEADERS)
        if err or not data:
            return None, err or "empty response"
        return (data.get("data") or {}).get("attributes"), None

    def token_info(self, address):
        """Token info: description, websites, socials, GT score, holders."""
        data, err = get_json(f"{BASE}/networks/solana/tokens/{address}/info", headers=HEADERS)
        if err or not data:
            return None, err or "empty response"
        return (data.get("data") or {}).get("attributes"), None

    def token_pools(self, address, page=1):
        """Top pools for the token, ordered by liquidity (reserve in USD)."""
        data, err = get_json(
            f"{BASE}/networks/solana/tokens/{address}/pools?page={page}", headers=HEADERS
        )
        if err or not data:
            return None, err or "empty response"
        return data.get("data") or [], None

    def new_pools(self, page=1):
        """Most recently created pools on Solana (network-wide)."""
        data, err = get_json(f"{BASE}/networks/solana/new_pools?page={page}", headers=HEADERS)
        if err or not data:
            return None, err or "empty response"
        return data.get("data") or [], None
