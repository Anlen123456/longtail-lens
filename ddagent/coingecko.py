"""CoinGecko API client.

Two modes:

* With an API key (``COINGECKO_API_KEY``): uses the on-chain endpoints
  (``/onchain/networks/solana/tokens/...``) which cover the long tail of
  Solana tokens that have no classic CoinGecko listing. ``COINGECKO_API_PLAN``
  selects the key type: ``pro`` (Analyst and above, base
  ``pro-api.coingecko.com``, header ``x-cg-pro-api-key``) or ``demo``
  (base ``api.coingecko.com``, header ``x-cg-demo-api-key``). The hackathon's
  complimentary Analyst key is a Pro key.
* Without a key: falls back to the keyless public endpoints
  (``/coins/solana/contract/{address}`` and ``/coins/{id}/market_chart``),
  which work for tokens that do have a CoinGecko listing.

Either way, GeckoTerminal (see geckoterminal.py) supplies pool-level data,
so the agent still produces a full report with no key at all.
"""

import os
import urllib.parse

PUBLIC_BASE = "https://api.coingecko.com/api/v3"
PRO_BASE = "https://pro-api.coingecko.com/api/v3"


class CoinGeckoClient:
    def __init__(self, api_key=None, plan=None):
        self.api_key = api_key if api_key is not None else os.environ.get("COINGECKO_API_KEY", "")
        self.plan = (plan or os.environ.get("COINGECKO_API_PLAN", "pro")).lower()
        if self.api_key:
            if self.plan == "demo":
                self.base = PUBLIC_BASE
                self.headers = {"x-cg-demo-api-key": self.api_key}
            else:
                self.base = PRO_BASE
                self.headers = {"x-cg-pro-api-key": self.api_key}
        else:
            self.base = PUBLIC_BASE
            self.headers = {}

    # -- on-chain endpoints (require a key) ---------------------------------

    def onchain_token(self, address):
        """Core on-chain token data: price, FDV, market cap, volume, supply."""
        from .http_util import get_json

        url = f"{self.base}/onchain/networks/solana/tokens/{address}"
        data, err = get_json(url, headers=self.headers)
        if err or not data:
            return None, err or "empty response"
        return (data.get("data") or {}).get("attributes"), None

    def onchain_token_info(self, address):
        """Token info: description, links, GT score, holder count (if any)."""
        from .http_util import get_json

        url = f"{self.base}/onchain/networks/solana/tokens/{address}/info"
        data, err = get_json(url, headers=self.headers)
        if err or not data:
            return None, err or "empty response"
        return (data.get("data") or {}).get("attributes"), None

    def onchain_top_holders(self, address):
        """Top holders from CoinGecko (Analyst-plan endpoint). Optional."""
        from .http_util import get_json

        url = f"{self.base}/onchain/networks/solana/tokens/{address}/top_holders"
        data, err = get_json(url, headers=self.headers)
        if err or not data:
            return None, err or "empty response"
        return (data.get("data") or {}).get("attributes"), None

    # -- keyless public endpoints -------------------------------------------

    def coin_by_contract(self, address):
        """Resolve a Solana contract address to a CoinGecko coin + market data."""
        from .http_util import get_json

        qs = urllib.parse.urlencode(
            {
                "localization": "false",
                "tickers": "false",
                "market_data": "true",
                "community_data": "false",
                "developer_data": "false",
            }
        )
        url = f"{PUBLIC_BASE}/coins/solana/contract/{address}?{qs}"
        data, err = get_json(url)
        if err or not data:
            return None, err or "empty response"
        return data, None

    def coin_market_chart(self, coin_id, days=14):
        """Daily prices / market caps / total volumes for the last N days."""
        from .http_util import get_json

        qs = urllib.parse.urlencode(
            {"vs_currency": "usd", "days": str(days), "interval": "daily"}
        )
        url = f"{self.base}/coins/{coin_id}/market_chart?{qs}"
        data, err = get_json(url, headers=self.headers)
        if err or not data:
            return None, err or "empty response"
        return data, None
