"""Solana public JSON-RPC client.

Reads the token mint directly from chain: mint/freeze authority status,
decimals, live supply, and the largest token accounts (used to compute
holder concentration). Defaults to the public mainnet endpoint; override
with SOLANA_RPC_URL.
"""

import os

from .http_util import post_json

DEFAULT_RPC = "https://api.mainnet-beta.solana.com"


class SolanaRPC:
    def __init__(self, url=None):
        raw = url or os.environ.get("SOLANA_RPC_URL", DEFAULT_RPC)
        # SOLANA_RPC_URL may list several endpoints separated by commas;
        # they are tried in order for the heavily rate-limited calls.
        self.urls = [u.strip() for u in raw.split(",") if u.strip()] or [DEFAULT_RPC]
        self.url = self.urls[0]
        self._id = 0

    def _call(self, method, params, try_all_endpoints=False):
        urls = self.urls if try_all_endpoints else [self.url]
        last_err = None
        for url in urls:
            self._id += 1
            payload = {"jsonrpc": "2.0", "id": self._id, "method": method, "params": params}
            data, err = post_json(url, payload)
            if err or not data:
                last_err = err or "empty response"
                continue
            if data.get("error"):
                last_err = f"RPC error from {url}: {data['error']}"
                continue
            return data.get("result"), None
        return None, last_err

    def mint_info(self, address):
        """Parsed mint account: decimals, mint authority, freeze authority."""
        result, err = self._call(
            "getAccountInfo", [address, {"encoding": "jsonParsed"}]
        )
        if err or not result or not result.get("value"):
            return None, err or "mint account not found"
        parsed = (((result["value"].get("data") or {}).get("parsed") or {}).get("info")) or {}
        return {
            "decimals": parsed.get("decimals"),
            "mint_authority": parsed.get("mintAuthority"),
            "freeze_authority": parsed.get("freezeAuthority"),
            "supply_raw": parsed.get("supply"),
            "is_initialized": parsed.get("isInitialized"),
            "owner_program": result["value"].get("owner"),
        }, None

    def token_supply(self, address):
        """Live total supply (UI amount) straight from the mint."""
        result, err = self._call("getTokenSupply", [address])
        if err or not result:
            return None, err
        value = result.get("value") or {}
        return {
            "amount_raw": value.get("amount"),
            "decimals": value.get("decimals"),
            "ui_amount": value.get("uiAmount"),
        }, None

    def largest_accounts(self, address):
        """Up to 20 largest token accounts for this mint, largest first.

        The free public endpoint rate-limits this specific method hard, so
        every configured endpoint is tried. A free Helius/QuickNode endpoint
        in SOLANA_RPC_URL makes this reliable.
        """
        result, err = self._call("getTokenLargestAccounts", [address], try_all_endpoints=True)
        if err or not result:
            return None, err
        return result.get("value") or [], None
