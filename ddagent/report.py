"""Renders the collected data + analysis into a Markdown due-diligence
report. Every number in the report comes from the same run's API calls;
fields a source did not return are shown as "n/a" rather than invented.
"""

from . import analysis


def _usd(value, decimals=2):
    if value is None:
        return "n/a"
    if value != 0 and abs(value) < 0.0001:
        return f"${value:,.8f}"
    if value != 0 and abs(value) < 0.01:
        return f"${value:,.6f}"
    if abs(value) >= 1_000_000:
        return f"${value:,.0f}"
    return f"${value:,.{decimals}f}"


def _num(value):
    if value is None:
        return "n/a"
    if abs(value) >= 1_000_000:
        return f"{value:,.0f}"
    if abs(value) >= 1:
        return f"{value:,.2f}"
    return f"{value:,.6f}"


def _pct(value, signed=True):
    if value is None:
        return "n/a"
    return f"{value:+.1f}%" if signed else f"{value:.1f}%"


def render(d):
    flags, score, level = analysis.compute_risk(d)
    why = analysis.why_it_moved(d)
    name = d.get("name") or "Unknown token"
    symbol = (d.get("symbol") or "?").upper()

    lines = []
    lines.append(f"# Due-Diligence Report: {name} ({symbol})")
    lines.append("")
    lines.append(f"- **Token address (Solana):** `{d['address']}`")
    lines.append(f"- **Generated:** {d['generated_at']} — all figures fetched live at generation time")
    lines.append(f"- **Overall risk:** **{level}** (score {score}/100, {len(flags)} flag(s) raised)")
    if d.get("coingecko_coin_id"):
        lines.append(
            f"- **CoinGecko page:** https://www.coingecko.com/en/coins/{d['coingecko_coin_id']}"
        )
    lines.append(
        f"- **GeckoTerminal page:** https://www.geckoterminal.com/solana/tokens/{d['address']}"
    )
    lines.append("")

    if d.get("description"):
        desc = " ".join(d["description"].split())
        lines.append(f"> {desc[:400]}")
        lines.append("")
    if d.get("categories"):
        lines.append(f"**Categories (CoinGecko):** {', '.join(d['categories'][:6])}")
        lines.append("")

    # -- Key metrics ---------------------------------------------------------
    lines.append("## Key metrics")
    lines.append("")
    lines.append("| Metric | Value | Source |")
    lines.append("|---|---|---|")
    lines.append(f"| Price | {_usd(d.get('price_usd'), 6)} | CoinGecko / GeckoTerminal |")
    lines.append(f"| Market cap | {_usd(d.get('market_cap_usd'))} | CoinGecko / GeckoTerminal |")
    lines.append(f"| Fully diluted valuation | {_usd(d.get('fdv_usd'))} | CoinGecko / GeckoTerminal |")
    lines.append(f"| 24h trading volume | {_usd(d.get('volume_h24_usd'))} | CoinGecko / GeckoTerminal |")
    lines.append(f"| Total liquidity (all pools, aggregate) | {_usd(d.get('total_liquidity_usd'))} | GeckoTerminal |")
    lines.append(f"| Price change 1h / 24h | {_pct(d.get('price_change_h1'))} / {_pct(d.get('price_change_h24'))} | GeckoTerminal |")
    lines.append(f"| Price change 7d / 30d | {_pct(d.get('price_change_7d'))} / {_pct(d.get('price_change_30d'))} | CoinGecko |")
    if d.get("ath_usd") is not None:
        lines.append(
            f"| All-time high | {_usd(d['ath_usd'], 6)} ({_pct(d.get('ath_change_pct'))} from ATH) | CoinGecko |"
        )
    if d.get("volume_vs_14d_avg") is not None:
        lines.append(
            f"| 24h volume vs 14-day average | {d['volume_vs_14d_avg']:.1f}× | CoinGecko market chart |"
        )
    lines.append(f"| Total supply | {_num(d.get('total_supply'))} | CoinGecko / GeckoTerminal |")
    lines.append(f"| Circulating supply | {_num(d.get('circulating_supply'))} | CoinGecko |")
    lines.append(f"| Supply read directly from the mint | {_num(d.get('onchain_supply'))} | Solana RPC |")
    if d.get("gt_score") is not None:
        lines.append(f"| GT Score | {d['gt_score']:.0f}/100 | GeckoTerminal |")
    if d.get("holders_count") is not None:
        lines.append(f"| Holders | {d['holders_count']} | GeckoTerminal |")
    lines.append("")

    # -- Liquidity & pools ----------------------------------------------------
    pools = d.get("pools")
    lines.append("## Liquidity & pools")
    lines.append("")
    if pools:
        lines.append(
            f"Top {pools['count']} pools hold {_usd(pools['total_reserve_usd'])} in combined reserves (both sides of each pair; the aggregate liquidity figure above counts the token side once). "
            f"{pools['new_pools_7d']} pool(s) were created in the last 7 days "
            f"({pools['new_pools_24h']} in the last 24 hours)."
        )
        lines.append("")
        lines.append("| Pool | Liquidity | 24h volume | Pool age | Created |")
        lines.append("|---|---|---|---|---|")
        for p in pools["pools"][:5]:
            age = f"{p['age_days']:.1f} days" if p["age_days"] is not None else "n/a"
            created = (p["created_at"] or "n/a")[:10]
            lines.append(
                f"| {p['name'] or 'n/a'} | {_usd(p['reserve_usd'])} | {_usd(p['volume_h24'])} | {age} | {created} |"
            )
        lines.append("")
    else:
        lines.append("No pool data was returned for this token.")
        lines.append("")

    # -- Holder concentration --------------------------------------------------
    lines.append("## Holder concentration (on-chain)")
    lines.append("")
    conc = d.get("concentration")
    if conc:
        lines.append(
            "Largest token accounts as a share of total supply (Solana RPC "
            "`getTokenLargestAccounts`, or CoinGecko top-holder data when the RPC "
            "call is rate-limited). These accounts include DEX pool vaults and "
            "exchange wallets, so treat the figures as an upper bound on individual "
            "wallet concentration."
        )
        lines.append("")
        lines.append("| Accounts | Share of supply |")
        lines.append("|---|---|")
        lines.append(f"| Largest 1 | {conc['top1_pct']:.1f}% |")
        lines.append(f"| Largest 5 | {conc['top5_pct']:.1f}% |")
        lines.append(f"| Largest 10 | {conc['top10_pct']:.1f}% |")
        lines.append(f"| Largest {conc['accounts_seen']} (all returned) | {conc['top20_pct']:.1f}% |")
        lines.append("")
    else:
        lines.append("Largest-account data was unavailable for this token.")
        lines.append("")

    # -- Mint security ----------------------------------------------------------
    lines.append("## Mint security (on-chain)")
    lines.append("")
    mint = d.get("mint")
    if mint:
        lines.append(f"- **Decimals:** {mint.get('decimals')}")
        ma = mint.get("mint_authority")
        lines.append(
            f"- **Mint authority:** {'⚠️ ACTIVE — ' + str(ma) + ' (new supply can be minted)' if ma else '✅ Revoked (supply cannot be inflated by minting)'}"
        )
        fa = mint.get("freeze_authority")
        lines.append(
            f"- **Freeze authority:** {'⚠️ ACTIVE — ' + str(fa) + ' (accounts can be frozen)' if fa else '✅ Revoked (accounts cannot be frozen)'}"
        )
        lines.append(f"- **Token program:** `{mint.get('owner_program')}`")
    else:
        lines.append("Mint account could not be read (not an SPL token mint, or RPC unavailable).")
    lines.append("")

    # -- Risk flags ---------------------------------------------------------------
    lines.append("## Risk flags")
    lines.append("")
    if flags:
        icons = {"critical": "🔴", "high": "🟠", "medium": "🟡", "low": "🔵"}
        for f in flags:
            lines.append(f"- {icons[f['severity']]} **[{f['severity'].upper()}] {f['title']}** — {f['detail']}")
    else:
        lines.append("No risk flags were raised by the checks in this run. That is not a guarantee of safety — it means none of the measured signals crossed the flag thresholds.")
    lines.append("")

    # -- Why it moved ---------------------------------------------------------------
    lines.append("## Why is it moving?")
    lines.append("")
    for point in why:
        lines.append(f"- {point}")
    lines.append("")

    # -- Coverage / sources -----------------------------------------------------------
    lines.append("## Data sources & coverage")
    lines.append("")
    lines.append("Sources that answered in this run:")
    for s in d["sources_ok"]:
        lines.append(f"- ✅ {s}")
    if d["sources_failed"]:
        lines.append("")
        lines.append("Sources that did not answer (report above relies on the remaining sources):")
        for s in d["sources_failed"]:
            lines.append(f"- ⚠️ {s}")
    lines.append("")
    lines.append(
        "Market and pool data by [CoinGecko](https://www.coingecko.com) and "
        "[GeckoTerminal](https://www.geckoterminal.com); on-chain data from the Solana "
        "public RPC. This report is an automated data summary, not financial advice."
    )
    lines.append("")
    return "\n".join(lines), flags, score, level
