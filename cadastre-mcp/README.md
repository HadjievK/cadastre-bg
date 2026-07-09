# cadastre-mcp

MCP server exposing the Bulgarian cadastre (КАИС OpenData) as six tools
for LLM agents.

## Install

```bash
cd cadastre-mcp
uv sync
```

## Configure

**Claude Desktop** (`claude_desktop_config.json`):
```json
{
  "mcpServers": {
    "cadastre": {
      "command": "uv",
      "args": [
        "--directory", "/absolute/path/to/cadastre-bg/cadastre-mcp",
        "run", "cadastre-mcp"
      ],
      "env": {
        "CADASTRE_DB_PATH": "/absolute/path/to/data/cadastre.duckdb"
      }
    }
  }
}
```

**Claude Code:**
```bash
claude mcp add cadastre \
  --env CADASTRE_DB_PATH=/path/to/data/cadastre.duckdb \
  -- uv --directory /path/to/cadastre-bg/cadastre-mcp run cadastre-mcp
```

## Tools

| Tool | Read | Description |
|---|---|---|
| `get_property` | ✓ | Look up a single property by cadastre identifier |
| `search_by_address` | ✓ | Fuzzy search properties by address, returns top matches |
| `nearby_properties` | ✓ | Spatial query — properties within radius of a point or property |
| `get_ownership_history` | ✓ | Timeline of ownership changes for a property |
| `get_owner_portfolio` | ✓ | All properties tied to a hashed owner ID |
| `get_building_context` | ✓ | All units within the same building + building metadata |

All tools are read-only. See `src/cadastre_mcp/server.py` for full schemas.

## Data expectations

The server expects a DuckDB file with three tables:
- `properties` — geometry, identifier, address, area, floors, use type, building_id
- `ownership_records` — property_id, subject_hash, subject_type, start_date, end_date, doc_ref
- `buildings` — building_id, year_built, total_units, geometry

Populate via the ETL pipeline (see `etl/README.md`).

## Development

```bash
# Run locally with stdio transport
uv run cadastre-mcp

# Sanity check with MCP Inspector
npx @modelcontextprotocol/inspector uv run cadastre-mcp
```
