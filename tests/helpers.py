"""Start the real server over stdio and call it, the way a client would."""
import asyncio
import json
import os
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER = Path(__file__).resolve().parent.parent / "server.py"


def with_client(use, role="student"):
    """Run `await use(client)` against a fresh server. role=None leaves NOTICE_ROLE unset."""
    env = {k: v for k, v in os.environ.items() if k != "NOTICE_ROLE"}
    if role is not None:
        env["NOTICE_ROLE"] = role

    async def go():
        params = StdioServerParameters(command=sys.executable, args=[str(SERVER)], env=env)
        async with Client(stdio_client(params)) as c:
            return await use(c)

    return asyncio.run(go())


def call(tool, args, role="student"):
    return with_client(lambda c: c.call_tool(tool, args), role)


def text(result):
    return " ".join(getattr(c, "text", "") for c in result.content)


def rows(result):
    """The SDK sends one text block per notice."""
    assert not result.is_error, text(result)
    return [json.loads(c.text) for c in result.content]
