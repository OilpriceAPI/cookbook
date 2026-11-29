"""Recipe 17: Energy Supply Constraints (monitors catalog + US & PADD 1-5 index).

Calls OilPriceAPI's Energy Supply Constraints endpoints:
- GET /v1/constraints/monitors (all plans, including Free; filterable by region/category)
- GET /v1/constraints/us (Starter+ beta: U.S. national seasonal supply tightness)
- GET /v1/constraints/padd/{1..5} (Starter+ beta: PADD regional seasonal tightness)

Run:
    OILPRICEAPI_KEY=your_key python recipes/17_energy_supply_constraints.py
"""

from __future__ import annotations

import os
import sys
from typing import Any

import requests

BASE_URL = "https://api.oilpriceapi.com"
TIMEOUT = 15


def _get(path: str, headers: dict[str, str], params: dict[str, str] | None = None) -> tuple[int, Any]:
    resp = requests.get(f"{BASE_URL}{path}", headers=headers, params=params, timeout=TIMEOUT)
    try:
        body = resp.json()
    except ValueError:
        body = {"raw": resp.text[:200]}
    return resp.status_code, body


def main() -> int:
    api_key = os.environ.get("OILPRICEAPI_KEY", "").strip()
    if not api_key:
        print(
            "Set OILPRICEAPI_KEY to query /v1/constraints/monitors (available on all plans).\n"
            "Sign up at https://www.oilpriceapi.com/auth/signup or inspect live docs at "
            "https://www.oilpriceapi.com/energy-constraints"
        )
        return 1

    headers = {
        "Authorization": f"Token {api_key}",
        "Accept": "application/json",
    }

    status, payload = _get(
        "/v1/constraints/monitors",
        headers,
        params={"region": "north_america"},
    )
    if status != 200:
        print(f"GET /v1/constraints/monitors returned HTTP {status}: {payload}")
        return 1

    data = payload.get("data", payload)
    monitors = data.get("monitors", [])
    print(f"North America constraint monitors: {len(monitors)}")
    for monitor in monitors[:5]:
        print(
            f"  - {monitor['id']} ({monitor['category']}): {monitor['name']} "
            f"[{monitor['api_status']}] — source: {monitor['agency_source']}"
        )

    for label, path in [("US National", "/v1/constraints/us"), ("PADD 3 (Gulf Coast)", "/v1/constraints/padd/3")]:
        c_status, c_payload = _get(path, headers)
        if c_status == 200:
            snap = c_payload.get("data", c_payload)
            print(
                f"\n{label} ({path}): beta={snap.get('beta')} "
                f"source_collected_at={snap.get('source_collected_at')} "
                f"components={sorted(snap.get('components', {}).keys())}"
            )
        elif c_status == 403:
            err = c_payload.get("error", {})
            print(f"\n{label} ({path}): HTTP 403 — {err.get('message', 'Plan upgrade required')}")
        else:
            print(f"\n{label} ({path}): HTTP {c_status} — {c_payload}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
