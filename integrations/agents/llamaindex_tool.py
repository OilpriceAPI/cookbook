"""LlamaIndex FunctionTool wrapper for OilPriceAPI prices & Energy Constraints.

Works keyless for demo benchmarks and commodity catalog discovery, and unlocks
Energy Supply Constraints (`/v1/constraints/monitors`, `/us`, `/padd/{1..5}`)
and catalog-wide prices when `OILPRICEAPI_KEY` is set.

Install:
    pip install llama-index-core requests
"""

from __future__ import annotations

import json
import os

import requests

BASE_URL = "https://api.oilpriceapi.com"


def get_energy_price(code: str = "WTI_USD") -> str:
    """Return latest OilPriceAPI price JSON for a commodity code."""
    api_key = os.environ.get("OILPRICEAPI_KEY", "").strip()
    if api_key:
        resp = requests.get(
            f"{BASE_URL}/v1/prices/latest",
            headers={"Authorization": f"Token {api_key}", "Accept": "application/json"},
            params={"by_code": code},
            timeout=15,
        )
        resp.raise_for_status()
        return json.dumps(resp.json().get("data", {}))

    resp = requests.get(f"{BASE_URL}/v1/demo/prices", timeout=15)
    resp.raise_for_status()
    prices = resp.json().get("data", {}).get("prices", [])
    match = next((p for p in prices if p.get("code") == code), None)
    return json.dumps(match or {"availability": "unavailable", "code": code})


def list_constraint_monitors(region: str | None = None, category: str | None = None) -> str:
    """List OilPriceAPI Energy Supply Constraint monitors (requires OILPRICEAPI_KEY)."""
    api_key = os.environ.get("OILPRICEAPI_KEY", "").strip()
    if not api_key:
        return json.dumps(
            {
                "error": "OILPRICEAPI_KEY required for /v1/constraints/monitors",
                "signup_url": "https://www.oilpriceapi.com/auth/signup",
            }
        )
    params = {k: v for k, v in {"region": region, "category": category}.items() if v}
    resp = requests.get(
        f"{BASE_URL}/v1/constraints/monitors",
        headers={"Authorization": f"Token {api_key}", "Accept": "application/json"},
        params=params,
        timeout=15,
    )
    resp.raise_for_status()
    return json.dumps(resp.json().get("data", {}))


def build_llamaindex_tools():
    """Return LlamaIndex FunctionTool instances for an agent or workflow."""
    from llama_index.core.tools import FunctionTool  # type: ignore[import-not-found]

    return [
        FunctionTool.from_defaults(fn=get_energy_price),
        FunctionTool.from_defaults(fn=list_constraint_monitors),
    ]


if __name__ == "__main__":
    print(get_energy_price("WTI_USD"))
