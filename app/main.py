"""Authenticated FastAPI 0.169+ dual REST + Streamable HTTP MCP server.

Demonstrates the safe dual-stack pattern required by FastAPI's official MCP docs:
  1. Protect /mcp explicitly with a FastMCP auth provider via app.mcp(auth=...).
  2. Protect REST routes separately with FastAPI Depends().
  3. Inject shared server-side dependencies via Annotated[T, Depends(...), MCPDepends(...)]
     so internal state or identity is never exposed as a client-editable MCP tool argument.
"""

from __future__ import annotations

import os
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException
from fastmcp.dependencies import Depends as MCPDepends
from fastmcp.server.auth.providers.jwt import StaticTokenVerifier

MCP_TOKEN = os.environ.get("MCP_TOKEN", "").strip()
if not MCP_TOKEN or MCP_TOKEN == "replace_with_openssl_rand_hex_32":
    raise RuntimeError(
        "Set a strong MCP_TOKEN in .env before starting (e.g. openssl rand -hex 32)."
    )

app = FastAPI(title="FastAPI MCP Starter", version="0.1.0")

# Server-level MCP bearer token verification (replace with OAuth/JWT verifier for multi-tenant prod)
mcp_auth = StaticTokenVerifier(
    tokens={
        MCP_TOKEN: {
            "client_id": "mcp-operator",
            "scopes": ["inventory:read"],
        }
    }
)
mcp = app.mcp("/mcp", auth=mcp_auth)


def get_inventory() -> dict[str, int]:
    """Sample read-only inventory store (swap for PostgreSQL / Redis)."""
    return {
        "flare-2gb": 64,
        "orbit-4gb": 42,
        "comet-8gb": 19,
        "pulsar-16gb": 8,
    }


def verify_http_bearer(authorization: str = Header(default="")) -> None:
    if authorization != f"Bearer {MCP_TOKEN}":
        raise HTTPException(status_code=401, detail="Invalid or missing Bearer token")


# Resolved by FastAPI for HTTP routes AND by FastMCP for MCP tool calls.
# Never exposed to MCP clients as a tool parameter.
Inventory = Annotated[
    dict[str, int],
    Depends(get_inventory),
    MCPDepends(get_inventory),
]


@app.get("/healthz")
def healthz() -> dict[str, str]:
    """Unauthenticated liveness probe for Docker / Caddy / uptime checks."""
    return {"status": "ok"}


@mcp.tool
@app.get("/items/{item}/stock", dependencies=[Depends(verify_http_bearer)])
def get_stock(item: str, stock: Inventory) -> int:
    """Return available unit count for a single catalog item slug."""
    return stock.get(item, 0)


@mcp.tool
@app.get("/items", dependencies=[Depends(verify_http_bearer)])
def list_items(stock: Inventory) -> list[str]:
    """List all catalog item slugs available for stock lookup."""
    return sorted(stock.keys())
