"""Validate Postman collection, environment, and new integration modules."""

from __future__ import annotations

import importlib.util
import json
import py_compile
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class PostmanAndIntegrationsTest(unittest.TestCase):
    def test_postman_collection_is_valid_and_credential_free(self) -> None:
        collection_path = ROOT / "postman" / "OilPriceAPI.postman_collection.json"
        env_path = ROOT / "postman" / "OilPriceAPI.postman_environment.json"

        collection = json.loads(collection_path.read_text(encoding="utf-8"))
        environment = json.loads(env_path.read_text(encoding="utf-8"))

        self.assertIn("collection/v2.1.0", collection["info"]["schema"])
        self.assertGreaterEqual(len(collection["item"]), 5)

        vars_by_key = {v["key"]: v["value"] for v in collection["variable"]}
        self.assertEqual(vars_by_key["base_url"], "https://api.oilpriceapi.com")
        self.assertEqual(vars_by_key["api_key"], "")

        env_by_key = {v["key"]: v["value"] for v in environment["values"]}
        self.assertEqual(env_by_key["base_url"], "https://api.oilpriceapi.com")
        self.assertEqual(env_by_key["api_key"], "")

    def test_new_recipes_and_integrations_compile(self) -> None:
        files = [
            ROOT / "recipes" / "17_energy_supply_constraints.py",
            ROOT / "recipes" / "18_crack_spread_benchmark_basis.py",
            ROOT / "recipes" / "19_jet_fuel_aviation.py",
            ROOT / "integrations" / "quantconnect" / "oilpriceapi_custom_data.py",
            ROOT / "integrations" / "agents" / "langchain_mcp.py",
            ROOT / "integrations" / "agents" / "pydantic_ai_mcp.py",
            ROOT / "integrations" / "agents" / "crewai_tool.py",
            ROOT / "integrations" / "agents" / "llamaindex_tool.py",
        ]
        for path in files:
            self.assertTrue(path.exists(), f"Missing expected file: {path}")
            py_compile.compile(str(path), doraise=True)

    def test_jet_fuel_aviation_recipe_calculations_and_index(self) -> None:
        recipe_path = ROOT / "recipes" / "19_jet_fuel_aviation.py"
        spec = importlib.util.spec_from_file_location("jet_fuel_aviation", recipe_path)
        assert spec and spec.loader
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)

        # $2.71/gal * 42 gal/bbl = $113.82/bbl; minus $90.00 Brent = +$23.82/bbl
        self.assertEqual(mod.jet_price_to_per_barrel(Decimal("2.71")), Decimal("113.82"))
        self.assertEqual(
            mod.jet_brent_crack_spread(Decimal("2.71"), Decimal("90.00")),
            Decimal("23.82"),
        )
        # Barrel-denominated jet benchmark (e.g. Singapore Jet Kerosene) is not multiplied by 42
        self.assertEqual(
            mod.jet_brent_crack_spread(Decimal("124.90"), Decimal("90.00"), jet_unit="barrel"),
            Decimal("34.90"),
        )

        est = mod.charter_fuel_estimate(Decimal("2.71"), Decimal("2500"), Decimal("0.85"))
        self.assertEqual(est["wholesale_usd"], Decimal("6775.00"))
        self.assertEqual(est["fbo_markup_usd"], Decimal("2125.00"))
        self.assertEqual(est["effective_usd_per_gal"], Decimal("3.5600"))
        self.assertEqual(est["total_usd"], Decimal("8900.00"))

        recipes_index = json.loads((ROOT / "recipes.json").read_text(encoding="utf-8"))
        files = {entry["file"] for entry in recipes_index}
        self.assertIn("recipes/19_jet_fuel_aviation.py", files)


if __name__ == "__main__":
    unittest.main()
