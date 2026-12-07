# Autum Nitro — AI-Assisted Development Guide

**Autum Nitro** is built into `autum-framework` (`autum.nitro`) to accelerate AI-assisted development with tailored architectural guidelines, on-demand Agent Skills, and a zero-dependency `stdio` MCP server.

## Quick Setup

```bash
python3 ./autum nitro:install
```

By default, `nitro:install` detects your project stack (`autum-framework`, `@autum/stack-py-vue`, Python version, `DB_ENGINE`, and `ENABLED_LANGUAGES`) and generates:

- **Guidelines:** `AGENTS.md`, `CLAUDE.md`, `.cursor/rules/autum-stack-py.mdc`, and `.github/copilot-instructions.md`
- **Agent Skills:** `.agents/skills/autum-fullstack-module`, `autum-backend-api`, `autum-frontend-vue`, and `autum-testing-and-qa`
- **MCP Config:** `.mcp.json` and `.cursor/mcp.json` pointing to `autum nitro:mcp`
- **Custom Rules Directory:** `.ai/rules/` (never overwritten by `nitro:update`)

To target specific agents or skip MCP/skills:

```bash
python3 ./autum nitro:install --agents cursor,claude
python3 ./autum nitro:install --agents agents --no-mcp
```

## Keeping Guidelines in Sync

After upgrading `autum-framework` or `@autum/stack-py-vue`, run:

```bash
python3 ./autum nitro:update
```

This refreshes only the Nitro-managed blocks (`<!-- autum-nitro:start -->` ... `<!-- autum-nitro:end -->`) and skills while preserving any custom team rules in `.ai/rules/` or outside the managed markers.

## MCP Server (`autum nitro:mcp`)

The `autum-nitro` MCP server communicates over `stdio` (JSON-RPC 2.0) and exposes read-only project introspection tools:

| Tool | Purpose |
| :--- | :--- |
| `application-info` | Stack versions, database engine, enabled languages, and dependencies |
| `list-modules` | Backend models, schemas, repositories, services, routers, tests, and frontend views |
| `list-routes` | Registered FastAPI endpoints and Vue Router routes |
| `database-schema` | SQLAlchemy models, table names, columns, and Alembic revisions |
| `read-logs` | Recent lines from `logs/` with automatic secret redaction |
| `search-docs` | Search `docs/`, `README*.md`, `UPGRADE.md`, `CHANGELOG.md`, and `.ai/rules/` |
