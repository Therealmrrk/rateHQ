"""
Rate logic for v1: NGN <-> XOF <-> USD.

Why this shape, not a direct "NGN/XOF black market" scrape:
XOF is pegged to EUR at a fixed treaty rate (never changes). The only
real volatility is on the NGN side vs USD. So we compute NGN/XOF as a
derived cross-rate instead of trusting a single shaky direct quote.

    NGN -> USD   : manual entry (today's Aboki-style parallel rate)
    EUR -> XOF   : fixed peg, hardcoded
    USD -> EUR   : live, from a free no-key API (Frankfurter / ECB data)

Week 1 default: NGN/USD is typed in by hand each day (see update_rates.py).
Automating that scrape is a deliberate week-2+ decision, not a v1 blocker.
"""

import requests
import re
XOF_PER_EUR = 655.957  # fixed CFA franc peg, does not change


def get_usd_eur_rate() -> float:
    """Live USD -> EUR mid-market rate. Free, no API key required."""
    resp = requests.get("https://api.frankfurter.app/latest", params={"from": "USD", "to": "EUR"}, timeout=10)
    resp.raise_for_status()
    return resp.json()["rates"]["EUR"]


def compute_pairs(ngn_per_usd: float) -> dict:
    """
    Given today's manually-entered NGN-per-USD parallel rate, derive
    every pair v1 needs. Returns {pair: (rate, source)}.
    """
    usd_eur = get_usd_eur_rate()
    eur_ngn_source = "frankfurter.app (USD/EUR) + fixed XOF peg"

    ngn_per_eur = ngn_per_usd / usd_eur          # NGN needed to buy 1 EUR
    ngn_per_xof = ngn_per_eur / XOF_PER_EUR       # NGN needed to buy 1 XOF
    xof_per_ngn = 1 / ngn_per_xof

    return {
        "NGN_USD": (ngn_per_usd, "manual (parallel market)"),
        "USD_NGN": (1 / ngn_per_usd, "manual (parallel market)"),
        "NGN_XOF": (ngn_per_xof, eur_ngn_source),
        "XOF_NGN": (xof_per_ngn, eur_ngn_source),
    }


if __name__ == "__main__":
    # quick manual test
    test = compute_pairs(ngn_per_usd=1408.0)
    for pair, (rate, source) in test.items():
        print(f"{pair}: {rate:.6f}  [{source}]")

def scrape_usd_ngn_rate() -> float:
    """Scrapes the free public Aboki Forex page. Fragile by nature —
    if their wording changes, this breaks. That's why /update (manual)
    stays in bot.py as a fallback, not removed."""
    resp = requests.get(
        "https://abokiforex.app/currency-converter/black-market-usd-dollars-to-naira-rate",
        timeout=10,
    )
    resp.raise_for_status()
    text = re.sub(r"<[^>]+>", " ", resp.text)  # strip HTML tags first
    match = re.search(r"equals\s+(\d[\d,]*)\s*Naira", text)
    if not match:
        raise ValueError("Couldn't find rate on page — site format may have changed")
    return float(match.group(1).replace(",", ""))