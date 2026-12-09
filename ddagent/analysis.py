"""Analysis layer: merges raw API data, computes holder concentration,
raises risk flags, scores overall risk, and writes a data-driven
explanation of the token's latest price move.

Every statement produced here is derived from numbers fetched in the same
run — the "why did it move" section only cites figures that are printed in
the report itself, so a reader can verify each claim against the tables.
"""

from datetime import datetime, timezone


def _f(value):
    """Best-effort float conversion; returns None for missing/garbage."""
    try:
        if value is None:
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


def _pct_change_map(raw):
    if not isinstance(raw, dict):
        return {}
    return {k: _f(v) for k, v in raw.items()}


def _volume_map(raw):
    if not isinstance(raw, dict):
        return {}
    return {k: _f(v) for k, v in raw.items()}


def holder_concentration(largest_accounts, total_supply_ui):
    """Share of supply held by the top 1 / 5 / 10 / 20 token accounts.

    Note: the largest accounts include DEX pool vaults and exchange wallets,
    so this is an upper bound on *wallet* concentration — the report says so.
    """
    if not largest_accounts or not total_supply_ui:
        return None
    amounts = []
    for acct in largest_accounts:
        amt = _f(acct.get("uiAmount"))
        if amt is None:
            amt = _f(acct.get("uiAmountString"))
        if amt is not None:
            amounts.append(amt)
    if not amounts or total_supply_ui <= 0:
        return None
    amounts.sort(reverse=True)

    def share(n):
        return sum(amounts[:n]) / total_supply_ui * 100.0

    return {
        "accounts_seen": len(amounts),
        "top1_pct": share(1),
        "top5_pct": share(5),
        "top10_pct": share(10),
        "top20_pct": share(min(20, len(amounts))),
        "top_accounts": [
            {"address": a.get("address"), "ui_amount": _f(a.get("uiAmountString")) or _f(a.get("uiAmount"))}
            for a in largest_accounts[:10]
        ],
    }


def pool_stats(pools, now=None):
    """Summarise a token's top pools: total reserve, ages, new-pool count."""
    now = now or datetime.now(timezone.utc)
    if not pools:
        return None
    total_reserve = 0.0
    parsed = []
    new_7d = 0
    new_24h = 0
    for pool in pools:
        attrs = pool.get("attributes") or {}
        reserve = _f(attrs.get("reserve_in_usd")) or 0.0
        total_reserve += reserve
        created = attrs.get("pool_created_at")
        age_days = None
        if created:
            try:
                dt = datetime.fromisoformat(created.replace("Z", "+00:00"))
                age_days = (now - dt).total_seconds() / 86400.0
                if age_days <= 7:
                    new_7d += 1
                if age_days <= 1:
                    new_24h += 1
            except ValueError:
                pass
        parsed.append(
            {
                "name": attrs.get("name"),
                "address": attrs.get("address"),
                "reserve_usd": reserve,
                "volume_h24": _f((attrs.get("volume_usd") or {}).get("h24")),
                "created_at": created,
                "age_days": age_days,
                "price_change_h24": _f((attrs.get("price_change_percentage") or {}).get("h24")),
                "price_change_h1": _f((attrs.get("price_change_percentage") or {}).get("h1")),
            }
        )
    parsed.sort(key=lambda p: p["reserve_usd"], reverse=True)
    return {
        "count": len(parsed),
        "total_reserve_usd": total_reserve,
        "pools": parsed,
        "new_pools_7d": new_7d,
        "new_pools_24h": new_24h,
        "top_pool_share_pct": (
            parsed[0]["reserve_usd"] / total_reserve * 100.0 if total_reserve > 0 else None
        ),
    }


# ---------------------------------------------------------------------------
# Risk flags
# ---------------------------------------------------------------------------

SEVERITY_POINTS = {"critical": 30, "high": 20, "medium": 10, "low": 5}


def compute_risk(d):
    """Return (flags, score_0_to_100, level_label)."""
    flags = []

    def add(severity, title, detail):
        flags.append({"severity": severity, "title": title, "detail": detail})

    liquidity = d.get("total_liquidity_usd")
    if liquidity is not None:
        if liquidity < 10_000:
            add("critical", "Extremely thin liquidity",
                f"Total pool liquidity is only ${liquidity:,.0f}. Even small sells "
                "can crash the price, and exiting a position may be impossible at a fair price.")
        elif liquidity < 50_000:
            add("high", "Low liquidity",
                f"Total pool liquidity is ${liquidity:,.0f}. Slippage on modest trades will be severe.")
        elif liquidity < 250_000:
            add("medium", "Modest liquidity",
                f"Total pool liquidity is ${liquidity:,.0f}. Workable for small positions only.")

    conc = d.get("concentration")
    if conc:
        if conc["top10_pct"] >= 70:
            add("critical", "Holder concentration is extreme",
                f"The top 10 token accounts hold {conc['top10_pct']:.1f}% of supply "
                "(pool vaults and exchanges included). A single large holder can move or wreck the market.")
        elif conc["top10_pct"] >= 50:
            add("high", "Holder concentration is high",
                f"The top 10 token accounts hold {conc['top10_pct']:.1f}% of supply "
                "(pool vaults and exchanges included).")
        elif conc["top10_pct"] >= 35:
            add("medium", "Holder concentration is elevated",
                f"The top 10 token accounts hold {conc['top10_pct']:.1f}% of supply "
                "(pool vaults and exchanges included).")
        if conc["top1_pct"] >= 25:
            add("high", "Single account holds a dominant share",
                f"The largest token account alone holds {conc['top1_pct']:.1f}% of supply.")

    mint = d.get("mint") or {}
    if mint.get("mint_authority"):
        add("critical", "Mint authority is still active",
            f"Mint authority {mint['mint_authority']} can create new tokens at any time, "
            "diluting holders without warning.")
    if mint.get("freeze_authority"):
        add("high", "Freeze authority is still active",
            f"Freeze authority {mint['freeze_authority']} can freeze token accounts, "
            "which can be used to trap sellers (a classic honeypot pattern).")

    chg24 = d.get("price_change_h24")
    if chg24 is not None and abs(chg24) >= 50:
        add("high", "Extreme 24h price move",
            f"Price moved {chg24:+.1f}% in 24 hours. Moves of this size on long-tail tokens "
            "are frequently driven by a handful of wallets and often fully retrace.")
    elif chg24 is not None and abs(chg24) >= 25:
        add("medium", "Large 24h price move",
            f"Price moved {chg24:+.1f}% in 24 hours — well outside normal daily ranges.")

    vol = d.get("volume_h24_usd")
    if vol is not None and liquidity:
        ratio = vol / liquidity if liquidity > 0 else None
        if ratio is not None and ratio >= 5:
            add("medium", "Volume dwarfs on-chain liquidity",
                f"24h volume (${vol:,.0f}, all markets incl. centralised exchanges) is {ratio:.1f}× "
                f"the token's on-chain DEX liquidity (${liquidity:,.0f}). For DEX-only tokens this "
                "pattern suggests churn/wash trading or a short-lived frenzy; for CEX-listed tokens "
                "it mainly means the on-chain market is a small part of total trading, so on-chain "
                "prices can gap away from the global price.")

    pools = d.get("pools")
    if pools:
        if pools["count"] > 0 and pools["new_pools_7d"] == pools["count"] and pools["count"] <= 3:
            add("medium", "All visible pools are brand new",
                f"Every one of the top {pools['count']} pools was created within the last 7 days. "
                "There is no established market for this token yet.")
        if pools.get("top_pool_share_pct") and pools["top_pool_share_pct"] >= 90 and pools["count"] >= 2:
            add("low", "Liquidity sits in a single pool",
                f"{pools['top_pool_share_pct']:.0f}% of tracked liquidity is in one pool. "
                "If that pool's liquidity is pulled, the market effectively disappears.")

    score = d.get("gt_score")
    if score is not None and score < 30:
        add("medium", "Low GeckoTerminal safety score",
            f"GT Score is {score:.0f}/100, reflecting weak liquidity, holder and activity signals.")

    holders = d.get("holders_count")
    if holders is not None and holders < 200:
        add("medium", "Very few holders",
            f"Only {holders} holder accounts are reported. Thin holder bases amplify every other risk above.")

    total = sum(SEVERITY_POINTS[f["severity"]] for f in flags)
    total = min(total, 100)
    if total >= 60:
        level = "Extreme"
    elif total >= 40:
        level = "High"
    elif total >= 20:
        level = "Moderate"
    elif total > 0:
        level = "Low"
    else:
        level = "Minimal (no flags raised)"
    order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    flags.sort(key=lambda f: order[f["severity"]])
    return flags, total, level


# ---------------------------------------------------------------------------
# "Why did it move?" — grounded explanation
# ---------------------------------------------------------------------------

def why_it_moved(d):
    """Build bullet points explaining the latest move, citing only fetched data."""
    points = []
    chg1 = d.get("price_change_h1")
    chg24 = d.get("price_change_h24")
    chg7d = d.get("price_change_7d")
    vol = d.get("volume_h24_usd")
    vol_ratio = d.get("volume_vs_14d_avg")
    liquidity = d.get("total_liquidity_usd")

    if chg24 is not None:
        direction = "up" if chg24 >= 0 else "down"
        points.append(
            f"**Direction:** the token is {direction} {abs(chg24):.1f}% over the last 24 hours"
            + (f", with the last hour contributing {chg1:+.1f}%." if chg1 is not None else ".")
        )
    if chg7d is not None and chg24 is not None:
        if abs(chg24) >= abs(chg7d) * 0.8 and chg7d * chg24 > 0:
            points.append(
                f"**Timing:** most of the 7-day move ({chg7d:+.1f}%) happened in the last 24 hours "
                f"({chg24:+.1f}%), so this is a fresh move, not a slow trend."
            )
        elif chg7d * chg24 < 0:
            points.append(
                f"**Timing:** the 24h move ({chg24:+.1f}%) runs against the 7-day trend "
                f"({chg7d:+.1f}%), i.e. a reversal or a bounce/capitulation rather than trend continuation."
            )
    if vol_ratio is not None:
        if vol_ratio >= 2:
            points.append(
                f"**Volume confirms it:** 24h volume of ${vol:,.0f} is {vol_ratio:.1f}× the recent "
                "daily average, so the move is backed by an unusual burst of trading, not a stale quote."
            )
        elif vol_ratio <= 0.5:
            points.append(
                f"**Volume does not confirm it:** 24h volume of ${vol:,.0f} is only {vol_ratio:.1f}× the "
                "recent daily average. Price moved on thin trading, which makes the new level fragile."
            )
        else:
            points.append(
                f"**Volume is ordinary:** 24h volume of ${vol:,.0f} is {vol_ratio:.1f}× the recent daily "
                "average — no exceptional burst of activity behind the move."
            )
    elif vol is not None and liquidity:
        points.append(
            f"**Activity level:** 24h volume is ${vol:,.0f} against ${liquidity:,.0f} of liquidity "
            f"({vol / liquidity:.1f}× turnover)."
        )
    pools = d.get("pools")
    if pools and pools["new_pools_7d"] > 0:
        points.append(
            f"**New markets:** {pools['new_pools_7d']} of the top {pools['count']} pools were created in "
            "the last 7 days. Fresh pools (often from launchpads or new DEX listings) fragment liquidity "
            "and frequently coincide with speculative inflows."
        )
    conc = d.get("concentration")
    if conc and conc["top10_pct"] >= 50:
        points.append(
            f"**Structure warning:** with the top 10 accounts holding {conc['top10_pct']:.1f}% of supply, "
            "a move this size can be produced — or reversed — by very few wallets. Treat the price as "
            "low-information until volume broadens."
        )
    if not points:
        points.append(
            "Not enough live data was returned to explain the move; the metrics table above is the full picture."
        )
    return points
