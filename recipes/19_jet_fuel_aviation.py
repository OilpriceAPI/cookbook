#!/usr/bin/env python3
"""Aviation & charter jet fuel pricing plus Jet-A1 vs. Brent crack spread.

Fetches U.S. Gulf Coast kerosene-type jet fuel (JET_FUEL_USD, USD/gallon) and
Brent crude (BRENT_CRUDE_USD, USD/barrel) from /v1/prices/latest, computes:

    jet_per_barrel = jet_price_per_gal * 42      (42 U.S. gallons per barrel)
    jet_brent_crack = jet_per_barrel - brent_usd_per_bbl
    charter_fuel_cost = gallons * (jet_price_per_gal + fbo_markup_per_gal)

Honest scope note: JET_FUEL_USD is a wholesale hub benchmark and does not
include airport-specific FBO into-plane fees, local taxes, or ramp markups.
Pass --fbo-markup to model your airfield's into-plane spread on top of the
wholesale benchmark.

    OILPRICEAPI_KEY=... python recipes/19_jet_fuel_aviation.py
    OILPRICEAPI_KEY=... python recipes/19_jet_fuel_aviation.py --gallons 3200 --fbo-markup 1.15

Benchmark & provider comparison:
    https://www.oilpriceapi.com/benchmarks/jet-fuel-aviation-api
Live jet fuel series:
    https://www.oilpriceapi.com/live/jet-fuel-price
Sign up:
    https://oilpriceapi.com/auth/signup?utm_source=github_examples&utm_medium=integration&utm_campaign=acq_q4
"""

from __future__ import annotations

import argparse
import os
from decimal import Decimal, ROUND_HALF_UP
from typing import Any

import requests

BASE_URL = "https://api.oilpriceapi.com"
TIMEOUT = 15
GALLONS_PER_BARREL = Decimal("42")


def _quantize(value: Decimal, places: str = "0.01") -> Decimal:
    return value.quantize(Decimal(places), rounding=ROUND_HALF_UP)


def jet_price_to_per_barrel(jet_price: Decimal, unit: str = "gallon") -> Decimal:
    """Convert a jet fuel quote to USD/barrel (42 U.S. gallons = 1 barrel)."""
    normalized = (unit or "gallon").strip().lower()
    if "barrel" in normalized or normalized == "bbl":
        return _quantize(jet_price)
    return _quantize(jet_price * GALLONS_PER_BARREL)


def jet_brent_crack_spread(
    jet_price: Decimal,
    brent_usd_per_bbl: Decimal,
    *,
    jet_unit: str = "gallon",
) -> Decimal:
    """Compute the Jet-A1 minus Brent crack spread in USD/barrel."""
    return _quantize(jet_price_to_per_barrel(jet_price, jet_unit) - brent_usd_per_bbl)


def charter_fuel_estimate(
    jet_usd_per_gal: Decimal,
    gallons: Decimal,
    fbo_markup_per_gal: Decimal = Decimal("0"),
) -> dict[str, Decimal]:
    """Estimate wholesale, FBO uplift markup, and total charter fuel cost (USD)."""
    if gallons < 0:
        raise ValueError("gallons must be non-negative")
    if fbo_markup_per_gal < 0:
        raise ValueError("fbo_markup_per_gal must be non-negative")

    wholesale = _quantize(gallons * jet_usd_per_gal)
    markup = _quantize(gallons * fbo_markup_per_gal)
    effective_per_gal = _quantize(jet_usd_per_gal + fbo_markup_per_gal, "0.0001")
    total = _quantize(wholesale + markup)
    return {
        "gallons": gallons,
        "wholesale_usd": wholesale,
        "fbo_markup_usd": markup,
        "effective_usd_per_gal": effective_per_gal,
        "total_usd": total,
    }


def fetch_latest_price(
    code: str,
    headers: dict[str, str],
    *,
    timeout: int = TIMEOUT,
) -> dict[str, Any]:
    """Fetch a single latest commodity price from /v1/prices/latest."""
    resp = requests.get(
        f"{BASE_URL}/v1/prices/latest",
        headers=headers,
        params={"by_code": code},
        timeout=timeout,
    )
    resp.raise_for_status()
    return resp.json()["data"]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--gallons",
        default="2500",
        help="charter fuel uplift volume in U.S. gallons (default: 2500)",
    )
    parser.add_argument(
        "--fbo-markup",
        default="0.85",
        help="airport FBO into-plane fee & ramp markup in USD/gal (default: 0.85)",
    )
    parser.add_argument(
        "--jet-code",
        default="JET_FUEL_USD",
        help="jet fuel commodity code (default: JET_FUEL_USD)",
    )
    parser.add_argument(
        "--crude-code",
        default="BRENT_CRUDE_USD",
        help="crude benchmark code for crack spread (default: BRENT_CRUDE_USD)",
    )
    args = parser.parse_args()

    api_key = os.environ.get("OILPRICEAPI_KEY", "").strip()
    if not api_key:
        raise SystemExit(
            "Set OILPRICEAPI_KEY to query JET_FUEL_USD and BRENT_CRUDE_USD.\n"
            "Benchmark guide: https://www.oilpriceapi.com/benchmarks/jet-fuel-aviation-api\n"
            "Sign up: https://oilpriceapi.com/auth/signup?utm_source=github_examples&utm_medium=integration&utm_campaign=acq_q4"
        )

    headers = {
        "Authorization": f"Token {api_key}",
        "Accept": "application/json",
        "User-Agent": "oilpriceapi-cookbook/1",
    }

    jet = fetch_latest_price(args.jet_code, headers)
    brent = fetch_latest_price(args.crude_code, headers)

    jet_price = Decimal(str(jet["price"]))
    jet_unit = str(jet.get("unit") or "gallon")
    brent_price = Decimal(str(brent["price"]))
    jet_bbl = jet_price_to_per_barrel(jet_price, jet_unit)
    crack = jet_brent_crack_spread(jet_price, brent_price, jet_unit=jet_unit)

    jet_per_gal = (
        _quantize(jet_price / GALLONS_PER_BARREL, "0.0001")
        if ("barrel" in jet_unit.lower() or jet_unit.lower() == "bbl")
        else jet_price
    )
    estimate = charter_fuel_estimate(
        jet_per_gal,
        Decimal(args.gallons),
        Decimal(args.fbo_markup),
    )

    print(
        f"{jet['code']}: ${jet_price} / {jet_unit} "
        f"(${jet_bbl}/bbl, as of {jet.get('created_at') or jet.get('updated_at')})"
    )
    print(
        f"{brent['code']}: ${brent_price} / {brent.get('unit', 'barrel')} "
        f"(as of {brent.get('created_at') or brent.get('updated_at')})"
    )
    print(f"Jet vs. {brent['code']} crack spread: ${crack:+.2f}/bbl")
    print(
        f"\nCharter fuel estimate ({estimate['gallons']} gal @ "
        f"${estimate['effective_usd_per_gal']}/gal incl. ${Decimal(args.fbo_markup):.2f}/gal FBO markup):"
    )
    print(f"  Wholesale benchmark: ${estimate['wholesale_usd']:,.2f}")
    print(f"  FBO into-plane/ramp: ${estimate['fbo_markup_usd']:,.2f}")
    print(f"  Estimated total:     ${estimate['total_usd']:,.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
