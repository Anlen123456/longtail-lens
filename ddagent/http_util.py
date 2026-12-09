"""Minimal HTTP helpers built on the standard library only.

Retries on 429 / 5xx with backoff so the agent survives the rate limits of
the free API tiers. Returns (data, error) tuples instead of raising, so a
single failing data source never kills the whole report.
"""

import json
import time
import urllib.error
import urllib.request

USER_AGENT = "solana-dd-agent/1.0 (+https://www.coingecko.com)"


def get_json(url, headers=None, timeout=30, retries=3):
    """GET a JSON document. Returns (parsed_json_or_None, error_str_or_None)."""
    req_headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if headers:
        req_headers.update(headers)
    last_err = None
    for attempt in range(retries):
        req = urllib.request.Request(url, headers=req_headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8")), None
        except urllib.error.HTTPError as e:
            last_err = f"HTTP {e.code} for {url}"
            if e.code in (429, 500, 502, 503, 504) and attempt < retries - 1:
                time.sleep(2 * (attempt + 1))
                continue
            return None, last_err
        except Exception as e:  # network hiccups, DNS, timeouts
            last_err = f"{type(e).__name__}: {e} for {url}"
            if attempt < retries - 1:
                time.sleep(2 * (attempt + 1))
                continue
            return None, last_err
    return None, last_err


def post_json(url, payload, timeout=30, retries=4):
    """POST a JSON body (used for Solana JSON-RPC). Same return contract."""
    body = json.dumps(payload).encode("utf-8")
    req_headers = {
        "User-Agent": USER_AGENT,
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    last_err = None
    for attempt in range(retries):
        req = urllib.request.Request(url, data=body, headers=req_headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8")), None
        except urllib.error.HTTPError as e:
            last_err = f"HTTP {e.code} for {url}"
            if e.code in (429, 500, 502, 503, 504) and attempt < retries - 1:
                time.sleep(2 * (attempt + 1))
                continue
            return None, last_err
        except Exception as e:
            last_err = f"{type(e).__name__}: {e} for {url}"
            if attempt < retries - 1:
                time.sleep(2 * (attempt + 1))
                continue
            return None, last_err
    return None, last_err
