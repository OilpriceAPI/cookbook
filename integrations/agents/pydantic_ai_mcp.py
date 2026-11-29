"""PydanticAI + OilPriceAPI Hosted Streamable HTTP MCP example.

Connects a PydanticAI Agent directly to https://mcp.oilpriceapi.com/mcp
using native Streamable HTTP MCP transport (zero API key required for demo
benchmarks).

Install:
    pip install pydantic-ai
"""

from __future__ import annotations

import asyncio
import os

HOSTED_MCP_URL = "https://mcp.oilpriceapi.com/mcp"


async def main() -> None:
    from pydantic_ai import Agent  # type: ignore[import-not-found]
    from pydantic_ai.mcp import MCPServerStreamableHTTP  # type: ignore[import-not-found]

    headers: dict[str, str] = {}
    token = os.environ.get("OILPRICEAPI_MCP_ACCESS_TOKEN", "").strip()
    if token:
        headers["Authorization"] = f"Bearer {token}"

    server = MCPServerStreamableHTTP(HOSTED_MCP_URL, headers=headers or None)
    agent = Agent(
        os.environ.get("PYDANTIC_AI_MODEL", "openai:gpt-4o-mini"),
        toolsets=[server],
        instructions=(
            "Use OilPriceAPI MCP tools for energy prices. Preserve currency, "
            "unit, and source timestamps; never invent unavailable values."
        ),
    )

    async with agent:
        result = await agent.run(
            "Compare latest WTI_USD and BRENT_CRUDE_USD prices and report their timestamps."
        )
        print(result.output)


if __name__ == "__main__":
    asyncio.run(main())
