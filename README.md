<p align="center">
  <img src="assets/banner.svg" alt="FastAPI MCP Starter by PrivateByte" width="100%" />
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-111111?style=flat-square" alt="MIT License" /></a>
  <img src="https://img.shields.io/badge/fastapi-%3E%3D0.169.1-111111?style=flat-square" alt="FastAPI 0.169.1+" />
  <img src="https://img.shields.io/badge/mcp-FastMCP-111111?style=flat-square" alt="FastMCP" />
  <img src="https://img.shields.io/badge/docker-hardened-111111?style=flat-square" alt="Hardened Docker" />
</p>

# FastAPI MCP Starter (`FastAPI 0.169+`)

Production-hardened, authenticated starter kit for **FastAPI `0.169+` native MCP support (`app.mcp()`)** on any Linux VPS with Docker Compose and Caddy HTTPS.

> Read the full engineering walkthrough and `Depends()` authentication audit on the [PrivateByte Engineering Blog](https://privatebyte.com/blog/fastapi-0-169-native-mcp-auth-fastmcp-vps-guide?utm_source=github&utm_medium=readme&utm_campaign=fastapi-mcp-starter).

## Why This Starter Exists (The `Depends()` Security Trap)

FastAPI `0.169.0` introduced native MCP support via `app.mcp()` and FastMCP, with a critical security warning documented upstream:

1. **FastAPI `Depends()` (including global app dependencies) does NOT protect MCP tools.** Protecting a REST route still leaves `/mcp` open to anonymous callers unless you pass a FastMCP auth provider into `app.mcp(auth=...)`.
2. **A dependency declared only with `Depends(...)` can be exposed as a client-supplied MCP tool argument.** Shared server-side dependencies must combine FastAPI's `Depends` with `from fastmcp.dependencies import Depends as MCPDepends` inside `Annotated[...]`.

This starter wires both layers cleanly, fails closed if `MCP_TOKEN` is missing, drops all Linux container capabilities (`cap_drop: [ALL]`, `read_only: true`), and configures Caddy with `flush_interval -1` for Streamable HTTP.

## Quick Start (Linux VPS)

```bash
git clone https://github.com/privatebyte-com/fastapi-mcp-starter.git /opt/fastapi-mcp
cd /opt/fastapi-mcp

cp .env.example .env && chmod 600 .env
# Generate a strong bearer token and put it in .env:
# sed -i "s/replace_with_openssl_rand_hex_32/$(openssl rand -hex 32)/" .env

docker compose up -d --build
curl -s http://127.0.0.1:8000/healthz
```

### Verify Authenticated REST & MCP Calls

```bash
source .env

# REST endpoint (401 without token, 200 with Bearer token)
curl -H "Authorization: Bearer $MCP_TOKEN" http://127.0.0.1:8000/items/orbit-4gb/stock

# MCP tool discovery via FastMCP CLI (pass auth header per client config)
uv run fastmcp list http://127.0.0.1:8000/mcp
```

## VPS Sizing Guide

| Workload | Suggested KVM Spec | Flat Monthly (Unmetered) |
|---|---|---|
| Single FastAPI + MCP service + Caddy HTTPS | 1 vCPU · 2 GB RAM · 25 GB SSD (Flare) | `$5.99/mo` |
| FastAPI MCP + PostgreSQL + Redis + background workers | 2 vCPU · 4 GB RAM · 50 GB SSD (Orbit) | `$7.99/mo` |
| High-concurrency multi-agent MCP gateway | 4 vCPU · 8 GB RAM · 100 GB SSD (Comet) | `$15.99/mo` |

## Related PrivateByte Resources

- [FastAPI 0.169 Native MCP: Auth Trap & VPS Deploy Guide](https://privatebyte.com/blog/fastapi-0-169-native-mcp-auth-fastmcp-vps-guide?utm_source=github&utm_medium=readme&utm_campaign=fastapi-mcp-starter)
- [MCP Server Hosting on KVM VPS](https://privatebyte.com/mcp-server-hosting?utm_source=github&utm_medium=readme&utm_campaign=fastapi-mcp-starter)
- [AI Agent Hosting](https://privatebyte.com/agents?utm_source=github&utm_medium=readme&utm_campaign=fastapi-mcp-starter)
- [Hardware-Isolated Agent Sandboxes](https://privatebyte.com/sandboxes?utm_source=github&utm_medium=readme&utm_campaign=fastapi-mcp-starter)
- [Unmetered KVM VPS Plans](https://privatebyte.com/servers?utm_source=github&utm_medium=readme&utm_campaign=fastapi-mcp-starter)

## License

MIT.
