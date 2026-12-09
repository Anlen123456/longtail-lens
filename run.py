#!/usr/bin/env python3
"""Solana Token Due-Diligence Agent — CLI entry point.

Usage:
    python3 run.py <SOLANA_TOKEN_ADDRESS> [--out report.md]

Reads configuration from the environment (or a local .env file):
    COINGECKO_API_KEY   optional — unlocks CoinGecko on-chain endpoints
    COINGECKO_API_PLAN  "pro" (default, Analyst keys) or "demo"
    SOLANA_RPC_URL      optional — defaults to the public mainnet endpoint

The report is written to the --out path (default: reports/<address>.md)
and a short summary is printed to stdout.
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ddagent import collect, report  # noqa: E402


def load_dotenv(path=".env"):
    """Tiny .env reader (no external dependency)."""
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def main():
    parser = argparse.ArgumentParser(description="Solana token due-diligence agent")
    parser.add_argument("address", help="Solana token mint address")
    parser.add_argument("--out", default=None, help="output Markdown path")
    args = parser.parse_args()

    load_dotenv()
    print(f"Collecting data for {args.address} ...", flush=True)
    data = collect.collect(args.address)
    markdown, flags, score, level = report.render(data)

    out = args.out or os.path.join("reports", f"{args.address}.md")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(markdown)

    name = data.get("name") or "Unknown token"
    symbol = (data.get("symbol") or "?").upper()
    print(f"\n=== {name} ({symbol}) ===")
    print(f"Price: {report._usd(data.get('price_usd'), 6)}   "
          f"24h: {report._pct(data.get('price_change_h24'))}   "
          f"Liquidity: {report._usd(data.get('total_liquidity_usd'))}")
    print(f"Risk: {level} (score {score}/100, {len(flags)} flag(s))")
    for f in flags:
        print(f"  [{f['severity'].upper()}] {f['title']}")
    print(f"\nFull report written to {out}")


if __name__ == "__main__":
    main()
