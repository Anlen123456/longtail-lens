"""Data collection: queries every source and normalises the results into
one dict consumed by analysis.py and report.py.

Sources, in order of authority for each field:
  * CoinGecko API (on-chain endpoints when a key is configured; keyless
    coin/contract endpoints otherwise) — price, market cap, FDV, volume,
    price history, categories.
  * GeckoTerminal API — pool-level liquidity, per-timeframe volume and
    price changes, new pools, GT score.
  * Solana public RPC — mint/freeze authority, live supply, largest
    token accounts (holder concentration).

Any source may fail or return nothing (rate limits, unlisted token); the
collector records which sources answered so the report can be transparent
about coverage instead of silently guessing.
"""

import time
from datetime import datetime, timezone

from . import analysis
from .coingecko import CoinGeckoClient
from .geckoterminal import GeckoTerminalClient
from .solana_rpc import SolanaRPC


def _f(value):
    try:
        if value is None:
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


def collect(address, cg=None, gt=None, rpc=None):
    cg = cg or CoinGeckoClient()
    gt = gt or GeckoTerminalClient()
    rpc = rpc or SolanaRPC()

    d = {
        "address": address,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "sources_ok": [],
        "sources_failed": [],
        "name": None,
        "symbol": None,
        "image_url": None,
        "description": None,
        "categories": [],
        "websites": [],
        "price_usd": None,
        "market_cap_usd": None,
        "fdv_usd": None,
        "volume_h24_usd": None,
        "total_liquidity_usd": None,
        "price_change_h1": None,
        "price_change_h24": None,
        "price_change_7d": None,
        "price_change_30d": None,
        "ath_usd": None,
        "ath_change_pct": None,
        "total_supply": None,
        "circulating_supply": None,
        "gt_score": None,
        "holders_count": None,
        "volume_vs_14d_avg": None,
        "coingecko_coin_id": None,
    }

    # --- Solana RPC (authoritative for mint security + concentration) ------
    mint, err = rpc.mint_info(address)
    if mint:
        d["mint"] = mint
        d["sources_ok"].append("Solana RPC (mint account)")
    else:
        d["mint"] = None
        d["sources_failed"].append(f"Solana RPC mint info: {err}")

    time.sleep(1)  # the public RPC rate-limits bursts; space the calls out
    supply, err = rpc.token_supply(address)
    supply_ui = supply.get("ui_amount") if supply else None
    if supply:
        d["onchain_supply"] = supply_ui
        d["sources_ok"].append("Solana RPC (token supply)")
    else:
        d["onchain_supply"] = None
        d["sources_failed"].append(f"Solana RPC supply: {err}")

    time.sleep(2)
    largest, err = rpc.largest_accounts(address)
    if largest is None:
        time.sleep(5)  # one slower retry — this call is the first to be rate-limited
        largest, err = rpc.largest_accounts(address)
    if largest is not None:
        d["concentration"] = analysis.holder_concentration(largest, supply_ui)
        d["sources_ok"].append("Solana RPC (largest accounts)")
    else:
        d["concentration"] = None
        d["sources_failed"].append(f"Solana RPC largest accounts: {err}")

    # --- GeckoTerminal (pools, timeframes, score) ---------------------------
    gt_token, err = gt.token(address)
    if gt_token:
        d["sources_ok"].append("GeckoTerminal (token)")
        d["name"] = d["name"] or gt_token.get("name")
        d["symbol"] = d["symbol"] or gt_token.get("symbol")
        d["image_url"] = d["image_url"] or gt_token.get("image_url")
        d["coingecko_coin_id"] = gt_token.get("coingecko_coin_id")
        d["price_usd"] = _f(gt_token.get("price_usd"))
        d["fdv_usd"] = _f(gt_token.get("fdv_usd"))
        d["market_cap_usd"] = _f(gt_token.get("market_cap_usd"))
        d["total_liquidity_usd"] = _f(gt_token.get("total_reserve_in_usd"))
        d["total_supply"] = _f(gt_token.get("normalized_total_supply"))
        vol = gt_token.get("volume_usd") or {}
        d["volume_h24_usd"] = _f(vol.get("h24"))
        d["volume_h1_usd"] = _f(vol.get("h1"))
        chg = gt_token.get("price_change_percentage") or {}
        d["price_change_h1"] = _f(chg.get("h1"))
        d["price_change_h24"] = _f(chg.get("h24"))
    else:
        d["sources_failed"].append(f"GeckoTerminal token: {err}")

    time.sleep(0.5)  # stay polite with the free GeckoTerminal rate limit
    gt_info, err = gt.token_info(address)
    if gt_info:
        d["sources_ok"].append("GeckoTerminal (token info)")
        d["description"] = d["description"] or gt_info.get("description")
        d["gt_score"] = _f(gt_info.get("gt_score"))
        holders = gt_info.get("holders")
        if isinstance(holders, dict):
            d["holders_count"] = holders.get("count")
        websites = gt_info.get("websites") or []
        d["websites"] = websites
    else:
        d["sources_failed"].append(f"GeckoTerminal token info: {err}")

    time.sleep(0.5)
    gt_pools, err = gt.token_pools(address)
    if gt_pools is not None:
        d["pools"] = analysis.pool_stats(gt_pools)
        d["sources_ok"].append("GeckoTerminal (pools)")
        # The token-level response sometimes omits the 1h change; fall back
        # to the deepest pool's 1h change so the report can still show it.
        if d["price_change_h1"] is None and d["pools"]["pools"]:
            d["price_change_h1"] = d["pools"]["pools"][0].get("price_change_h1")
        # The token-level liquidity aggregate can lag behind brand-new
        # pools; never report less liquidity than the pools we can see.
        pools_total = d["pools"]["total_reserve_usd"]
        if pools_total and (d["total_liquidity_usd"] is None or pools_total > d["total_liquidity_usd"]):
            d["total_liquidity_usd"] = pools_total
    else:
        d["pools"] = None
        d["sources_failed"].append(f"GeckoTerminal pools: {err}")

    # --- CoinGecko ----------------------------------------------------------
    if cg.api_key:
        cg_token, err = cg.onchain_token(address)
        if cg_token:
            d["sources_ok"].append("CoinGecko API (on-chain token, keyed)")
            d["name"] = cg_token.get("name") or d["name"]
            d["symbol"] = cg_token.get("symbol") or d["symbol"]
            # Keyed on-chain data is the freshest CoinGecko view; prefer it.
            d["price_usd"] = _f(cg_token.get("price_usd")) or d["price_usd"]
            d["market_cap_usd"] = _f(cg_token.get("market_cap_usd")) or d["market_cap_usd"]
            d["fdv_usd"] = _f(cg_token.get("fdv_usd")) or d["fdv_usd"]
            d["total_liquidity_usd"] = _f(cg_token.get("total_reserve_in_usd")) or d["total_liquidity_usd"]
            vol = cg_token.get("volume_usd") or {}
            d["volume_h24_usd"] = _f(vol.get("h24")) or d["volume_h24_usd"]
            chg = cg_token.get("price_change_percentage") or {}
            d["price_change_h24"] = _f(chg.get("h24")) or d["price_change_h24"]
        else:
            d["sources_failed"].append(f"CoinGecko on-chain token: {err}")

    coin, err = cg.coin_by_contract(address)
    if coin:
        d["sources_ok"].append("CoinGecko API (coin by contract)")
        d["coingecko_coin_id"] = coin.get("id") or d["coingecko_coin_id"]
        d["name"] = coin.get("name") or d["name"]
        d["symbol"] = (coin.get("symbol") or "").upper() or d["symbol"]
        d["categories"] = [c for c in (coin.get("categories") or []) if c]
        desc = ((coin.get("description") or {}).get("en") or "").strip()
        if desc and not d["description"]:
            d["description"] = desc[:600]
        md = coin.get("market_data") or {}
        d["price_usd"] = _f((md.get("current_price") or {}).get("usd")) or d["price_usd"]
        d["market_cap_usd"] = _f((md.get("market_cap") or {}).get("usd")) or d["market_cap_usd"]
        d["fdv_usd"] = _f((md.get("fully_diluted_valuation") or {}).get("usd")) or d["fdv_usd"]
        d["volume_h24_usd"] = _f((md.get("total_volume") or {}).get("usd")) or d["volume_h24_usd"]
        d["price_change_h24"] = _f(md.get("price_change_percentage_24h")) or d["price_change_h24"]
        d["price_change_7d"] = _f(md.get("price_change_percentage_7d"))
        d["price_change_30d"] = _f(md.get("price_change_percentage_30d"))
        d["ath_usd"] = _f((md.get("ath") or {}).get("usd"))
        d["ath_change_pct"] = _f((md.get("ath_change_percentage") or {}).get("usd"))
        d["total_supply"] = _f(md.get("total_supply")) or d["total_supply"]
        d["circulating_supply"] = _f(md.get("circulating_supply"))
    else:
        d["sources_failed"].append(f"CoinGecko coin by contract: {err}")

    # Holder concentration from CoinGecko top_holders (keyed Analyst
    # endpoint) when the RPC largest-accounts call was rate-limited.
    if cg.api_key and d.get("concentration") is None:
        holders, err = cg.onchain_top_holders(address)
        if holders:
            pcts = []
            for h in holders.get("holders") or []:
                p = _f(h.get("percentage"))
                if p is not None:
                    pcts.append(p)
            if pcts:
                pcts.sort(reverse=True)

                def _share(n):
                    return sum(pcts[:n])

                d["concentration"] = {
                    "accounts_seen": len(pcts),
                    "top1_pct": _share(1),
                    "top5_pct": _share(5),
                    "top10_pct": _share(10),
                    "top20_pct": _share(min(20, len(pcts))),
                    "top_accounts": [],
                }
                d["sources_ok"].append("CoinGecko API (top holders)")

    # Volume vs 14-day average (keyless-friendly, needs a CoinGecko coin id)
    if d["coingecko_coin_id"]:
        chart, err = cg.coin_market_chart(d["coingecko_coin_id"], days=14)
        if chart and chart.get("total_volumes"):
            vols = [v[1] for v in chart["total_volumes"] if len(v) == 2]
            if len(vols) >= 4:
                history = vols[:-1]  # last point is the current, partial day
                avg = sum(history) / len(history)
                if avg > 0 and d["volume_h24_usd"]:
                    d["volume_vs_14d_avg"] = d["volume_h24_usd"] / avg
                d["sources_ok"].append("CoinGecko API (14d market chart)")

    return d
