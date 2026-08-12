"""
Run this once a day (manually, for now) to refresh rates.

    python update_rates.py 1408

where 1408 is today's NGN-per-USD parallel-market rate — check abokifx.com
(or your chosen source) and type it in. This is the v1 "data collection"
step: intentionally manual, see rates.py for why.
"""

import sys
from db import init_db, save_rate
from rates import compute_pairs


def main():
    if len(sys.argv) != 2:
        print("Usage: python update_rates.py <ngn_per_usd_rate>")
        print("Example: python update_rates.py 1408")
        sys.exit(1)

    ngn_per_usd = float(sys.argv[1])
    init_db()

    pairs = compute_pairs(ngn_per_usd)
    for pair, (rate, source) in pairs.items():
        save_rate(pair, rate, source)
        print(f"Saved {pair}: {rate:.6f}  [{source}]")


if __name__ == "__main__":
    main()
