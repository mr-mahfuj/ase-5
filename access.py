"""Who is calling over HTTP: bearer tokens from NOTICE_TOKENS, checked before MCP sees the request."""
import hmac
import json

from starlette.datastructures import Headers


def parse_tokens(value: str) -> dict[str, str]:
    """'token1:student,token2:faculty' -> {token: role}. Entries that are not valid are ignored."""
    tokens = {}
    for entry in value.split(","):
        token, _, role = entry.strip().rpartition(":")
        if token and role in ("student", "faculty"):
            tokens[token] = role
    return tokens


def find_token(headers, tokens: dict[str, str]) -> str | None:
    """The valid token in the Authorization header, or None."""
    scheme, _, sent = (headers.get("authorization") or "").partition(" ")
    if scheme.lower() != "bearer":
        return None
    sent = sent.strip().encode()
    found = None
    for token in tokens:  # compare with every token, in constant time
        if hmac.compare_digest(sent, token.encode()):
            found = token
    return found


class RequireToken:
    """ASGI middleware: no valid token, no MCP. Listing the tools needs a token too."""

    def __init__(self, app, tokens: dict[str, str]):
        self.app, self.tokens = app, tokens

    async def __call__(self, scope, receive, send):
        if scope["type"] == "lifespan" or (
                scope["type"] == "http" and find_token(Headers(scope=scope), self.tokens)):
            return await self.app(scope, receive, send)
        if scope["type"] != "http":
            return
        body = json.dumps({"error": "Missing or invalid token. Send the header: Authorization: Bearer <token>"}).encode()
        await send({"type": "http.response.start", "status": 401, "headers": [
            (b"content-type", b"application/json"), (b"www-authenticate", b"Bearer"),
            (b"content-length", str(len(body)).encode())]})
        await send({"type": "http.response.body", "body": body})
