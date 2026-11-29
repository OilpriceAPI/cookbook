"""LangChain + OilPriceAPI Hosted Streamable HTTP MCP example.

Connects LangChain directly to https://mcp.oilpriceapi.com/mcp with zero local
MCP server installation. Demo benchmarks (`energy_get_price`, `energy_compare`,
`energy_market_overview`) work keyless; set `OILPRICEAPI_MCP_ACCESS_TOKEN` for
authenticated datasets (futures curves, marine fuels, drilling, full catalog).

Install:
    pip install langchain-mcp-adapters langgraph langchain-openai
"""

from __future__ import annotations

import asyncio
import os

HOSTED_MCP_URL = "https://mcp.oilpriceapi.com/mcp"


def build_mcp_server_config() -> dict:
    """Return the Streamable HTTP config dict for MultiServerMCPClient."""
    headers: dict[str, str] = {}
    token = os.environ.get("OILPRICEAPI_MCP_ACCESS_TOKEN", "").strip()
    if token:
        headers["Authorization"] = f"Bearer {token}"

    return {
        "oilpriceapi": {
            "transport": "streamable_http",
            "url": HOSTED_MCP_URL,
            **({"headers": headers} if headers else {}),
        }
    }


async def main() -> None:
    from langchain_mcp_adapters.client import MultiServerMCPClient  # type: ignore[import-not-found]

    client = MultiServerMCPClient(build_mcp_server_config())
    tools = await client.get_tools()
    print(f"Loaded {len(tools)} OilPriceAPI MCP tools: {[t.name for t in tools]}")

    price_tool = next(t for t in tools if t.name == "energy_get_price")
    result = await price_tool.ainvoke({"benchmark": "WTI_USD"})
    print("WTI_USD result:", result)


if __name__ == "__main__":
    asyncio.run(main())
