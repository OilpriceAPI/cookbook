"""Recipe 18: Crack spreads with explicit physical-spot vs. futures leg basis.

Calls GET /v1/spreads/crack and GET /v1/spreads/crack/historical and prints
the per-leg `benchmark_basis` map (`physical_spot` vs. `futures`) alongside
each leg's unit and timestamp so models never confuse spot and futures inputs.

Run:
    OILPRICEAPI_KEY=your_key python recipes/18_crack_spread_benchmark_basis.py
"""

from __future__ import annotations

import os
import sys

import requests

BASE_URL = "https://api.oilpriceapi.com"
TIMEOUT = 15


def main() -> int:
    api_key = os.environ.get("OILPRICEAPI_KEY", "").strip()
    if not api_key:
        print(
            "Set OILPRICEAPI_KEY to query /v1/spreads/crack (paid plans).\n"
            "See https://www.oilpriceapi.com/pricing for plan entitlements."
        )
        return 1

    headers = {
        "Authorization": f"Token {api_key}",
        "Accept": "application/json",
    }

    resp = requests.get(
        f"{BASE_URL}/v1/spreads/crack",
        headers=headers,
        params={"type": "diesel", "crude": "WTI_SPOT_USD"},
        timeout=TIMEOUT,
    )
    if resp.status_code != 200:
        print(f"GET /v1/spreads/crack returned HTTP {resp.status_code}: {resp.text[:300]}")
        return 1

    data = resp.json().get("data", {})
    print(
        f"Diesel crack ({data.get('crude_benchmark')}): "
        f"{data.get('value')} {data.get('unit')} (as of {data.get('timestamp')})"
    )
    basis = data.get("benchmark_basis") or {}
    for leg_name, leg in (data.get("components") or {}).items():
        code = leg.get("code")
        print(
            f"  - {leg_name}: {code} = {leg.get('price')} {leg.get('unit')} "
            f"[basis={basis.get(code, 'unreported')}]"
        )

    hist = requests.get(
        f"{BASE_URL}/v1/spreads/crack/historical",
        headers=headers,
        params={"type": "diesel", "crude": "WTI_SPOT_USD"},
        timeout=TIMEOUT,
    )
    if hist.status_code == 200:
        hdata = hist.json().get("data", {})
        print(
            f"\nHistorical window: {hdata.get('count')} rows "
            f"unit={hdata.get('unit')} benchmark_basis={hdata.get('benchmark_basis')}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
