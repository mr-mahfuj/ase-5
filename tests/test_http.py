"""The real server over HTTP, as the partner's agent uses it."""
import asyncio
import os
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request

import httpx2
import pytest
from helpers import SERVER, rows, text
from mcp import Client
from mcp.client.streamable_http import streamable_http_client

from access import parse_tokens

TOKENS = "partner:student,prof:faculty,looper:student,other:student"


@pytest.fixture(scope="module")
def url():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    # NOTICE_ROLE must have no effect over HTTP.
    env = {**os.environ, "NOTICE_TOKENS": TOKENS, "NOTICE_ROLE": "faculty"}
    p = subprocess.Popen([sys.executable, str(SERVER), "--http", "--port", str(port)], env=env,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(300):
            try:
                socket.create_connection(("127.0.0.1", port), timeout=1).close()
                break
            except OSError:
                assert p.poll() is None, "server stopped"
                time.sleep(0.1)
        else:
            pytest.fail("server did not listen on --port")
        yield f"http://127.0.0.1:{port}/mcp"
    finally:
        p.terminate()
        p.wait(10)


def with_token(url, token, use):
    async def go():
        async with httpx2.AsyncClient(headers={"Authorization": f"Bearer {token}"}, timeout=30) as h:
            async with Client(streamable_http_client(url, http_client=h)) as c:
                return await use(c)
    return asyncio.run(go())


@pytest.mark.parametrize("header", [None, "Bearer wrong", "Bearer ", "Bearer partner:student", "Basic partner", "partner"])
def test_no_valid_token_is_401(url, header):
    req = urllib.request.Request(url, data=b'{"jsonrpc":"2.0","id":1,"method":"tools/list"}', method="POST",
                                 headers={"Content-Type": "application/json", "Accept": "application/json, text/event-stream"})
    if header is not None:
        req.add_header("Authorization", header)
    with pytest.raises(urllib.error.HTTPError) as e:
        urllib.request.urlopen(req, timeout=10)
    assert e.value.code == 401
    assert e.value.headers["WWW-Authenticate"] == "Bearer"


def test_role_comes_from_the_token(url):
    async def use(c):
        return (await c.call_tool("get_notice", {"notice_id": "IIT-2026-140"}),
                await c.call_tool("search_notices", {"query": "question paper submission deadline"}))

    got, found = with_token(url, "prof", use)
    assert rows(got)[0]["id"] == "IIT-2026-140" and "IIT-2026-140" in text(found)
    got, found = with_token(url, "partner", use)
    assert got.is_error and "IIT-2026-140" not in text(found)


def test_partner_finds_the_personal_notice(url):
    r = with_token(url, "partner", lambda c: c.call_tool("search_notices", {"query": "VR headset"}))
    assert rows(r)[0]["id"] == "IIT-2026-205"


def test_bad_token_entries_are_ignored():
    assert parse_tokens("a:student, b:faculty,c:admin,:faculty,d,,") == {"a": "student", "b": "faculty"}
    assert parse_tokens("") == {}
