"""CrewAI Tool wrapper for OilPriceAPI (keyless demo + authenticated REST).

Provides a drop-in CrewAI tool that reads keyless demo prices when
`OILPRICEAPI_KEY` is unset, or authenticated commodity latest prices and
Energy Supply Constraints monitors when `OILPRICEAPI_KEY` is configured.

Install:
    pip install crewai requests
"""

from __future__ import annotations

import json
import os
from typing import Type

import requests
from pydantic import BaseModel, Field

BASE_URL = "https://api.oilpriceapi.com"


class EnergyPriceQuery(BaseModel):
    code: str = Field(
        default="BRENT_CRUDE_USD",
        description="OilPriceAPI commodity code (e.g. BRENT_CRUDE_USD, WTI_USD, NATURAL_GAS_USD).",
    )


def fetch_oilpriceapi_quote(code: str) -> str:
    """Fetch a verified latest price (keyless demo fallback when OILPRICEAPI_KEY is unset)."""
    api_key = os.environ.get("OILPRICEAPI_KEY", "").strip()
    if api_key:
        resp = requests.get(
            f"{BASE_URL}/v1/prices/latest",
            headers={"Authorization": f"Token {api_key}", "Accept": "application/json"},
            params={"by_code": code},
            timeout=15,
        )
        resp.raise_for_status()
        return json.dumps(resp.json().get("data", {}), indent=2)

    resp = requests.get(f"{BASE_URL}/v1/demo/prices", timeout=15)
    resp.raise_for_status()
    prices = resp.json().get("data", {}).get("prices", [])
    match = next((p for p in prices if p.get("code") == code), None)
    if not match:
        available = [p.get("code") for p in prices]
        return json.dumps(
            {
                "error": f"{code} is not in the keyless demo set.",
                "demo_codes": available,
                "signup_url": "https://www.oilpriceapi.com/auth/signup",
            }
        )
    return json.dumps(match, indent=2)


try:
    from crewai.tools import BaseTool  # type: ignore[import-not-found]

    class OilPriceAPITool(BaseTool):
        name: str = "oilpriceapi_get_price"
        description: str = (
            "Fetch source-timestamped energy benchmark prices from OilPriceAPI. "
            "Preserves currency, unit, and observation timestamp."
        )
        args_schema: Type[BaseModel] = EnergyPriceQuery

        def _run(self, code: str = "BRENT_CRUDE_USD") -> str:
            return fetch_oilpriceapi_quote(code)
except ImportError:
    OilPriceAPITool = None  # type: ignore[misc,assignment]


if __name__ == "__main__":
    print(fetch_oilpriceapi_quote("BRENT_CRUDE_USD"))
