"""Smoke test: start the server over stdio, list its tools, call list_events.

Run with:  uv run test_server.py
"""

import asyncio
import json
import os
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

PROJECT_DIR = Path(__file__).resolve().parent


async def main() -> None:
    params = StdioServerParameters(
        command="uv",
        args=["--directory", str(PROJECT_DIR), "run", "server.py"],
        env={**os.environ, "GOOGLE_PRIVATE_DIR": r"C:\my-private"},
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = (await session.list_tools()).tools
            print(f"Server exposes {len(tools)} tools:")
            for tool in tools:
                print(f"  - {tool.name}")

            print("\nCalling list_events(days_ahead=1) ...")
            result = await session.call_tool("list_events", {"days_ahead": 1})
            if result.isError:
                print("ERROR:", result.content[0].text)
                return
            events = (result.structuredContent or {}).get("result", [])
            print(f"{len(events)} event(s) in the next 24 hours:")
            print(json.dumps(events, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    asyncio.run(main())
