"""Validate Postman collection, environment, and new integration modules."""

from __future__ import annotations

import json
import py_compile
import unittest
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
            ROOT / "integrations" / "quantconnect" / "oilpriceapi_custom_data.py",
            ROOT / "integrations" / "agents" / "langchain_mcp.py",
            ROOT / "integrations" / "agents" / "pydantic_ai_mcp.py",
            ROOT / "integrations" / "agents" / "crewai_tool.py",
            ROOT / "integrations" / "agents" / "llamaindex_tool.py",
        ]
        for path in files:
            self.assertTrue(path.exists(), f"Missing expected file: {path}")
            py_compile.compile(str(path), doraise=True)


if __name__ == "__main__":
    unittest.main()
