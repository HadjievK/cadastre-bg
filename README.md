# cadastre-bg

**AI-powered property intelligence for Bulgaria, built on open cadastre data.**

An MCP server, two Claude skills, and an ETL pipeline that together let AI agents
answer real questions about Bulgarian real estate — ownership history, building
context, neighbourhood mix, and cartographic visualisation.

Built on:
- 🇧🇬 **[КАИС OpenData](https://kais.cadastre.bg/bg/OpenData)** — the Bulgarian cadastre's public data feed (parcels, buildings, apartments, ownership).
- 🌍 **[QGIS](https://qgis.org)** via [qgis-mcp](https://github.com/nkarasiak/qgis-mcp) — cartographic rendering, spatial analysis.
- 🤖 **[Claude](https://claude.ai)** — the reasoning layer that ties data + tools + domain knowledge together.

## The composition

```
User → Claude Code
         │
         ▼
  dd-property skill        ← orchestrator (this repo)
         │
    ┌────┼──────────────┐
    ▼    ▼              ▼
cadastre-mcp   qgis-mcp     qgis-brain
 (this repo)  (nkarasiak)   (this repo)
    │
    ▼
 DuckDB + spatial
    │
    ▼
 КАИС OpenData
```

Four pieces:

| Piece | Type | Status | What it does |
|---|---|---|---|
| `cadastre-mcp` | MCP server | 🏗️ this repo | Serves 6 tools over the Bulgarian cadastre |
| `qgis-mcp` | MCP server | ✅ external ([nkarasiak/qgis-mcp](https://github.com/nkarasiak/qgis-mcp)) | Controls a running QGIS session |
| `qgis-brain` | Claude skill | 🏗️ this repo | Curated PyQGIS knowledge for cadastre workflows |
| `dd-property` | Claude skill | 🏗️ this repo | Orchestrates the above into due-diligence reports |

## Quick start

```bash
# 1. Clone + install
git clone https://github.com/HadjievK/cadastre-bg
cd cadastre-bg
uv sync

# 2. Bootstrap the data (Sofia municipality only for MVP)
python etl/download.py --source yurukov-mirror --area sofia
python etl/build_parquet.py --input data/raw --output data/cadastre.duckdb
python etl/verify.py

# 3. Wire the MCP server into Claude Desktop / Code
# (see cadastre-mcp/README.md for platform-specific config)

# 4. Install the skills
cp -r dd-property qgis-brain ~/.claude/skills/

# 5. Ask Claude
# "дай ми DD доклад за апартамент 68134.4082.5104.1.15"
```

## Repository layout

```
cadastre-bg/
├── web/                ← Public web app: недвижим.ai (Next.js 15 + Tailwind)
├── cadastre-mcp/       ← MCP server (Python + FastMCP + DuckDB spatial)
├── etl/                ← Data pipeline (SHP → GeoJSON → Parquet → DuckDB)
├── dd-property/        ← Orchestrator skill (Claude Code / Desktop)
├── qgis-brain/         ← Knowledge skill (PyQGIS + Bulgarian CRS + recipes)
├── docs/
│   └── ARCHITECTURE.md ← Deep dive on composition + design decisions
└── README.md           ← You are here
```

## Web app

The consumer product lives in [`web/`](web/). It is a Next.js app that
currently ships with mock data from the prototype design so we can put the
brand and waitlist live before the backend is done. `web/README.md` has
local dev and Vercel deploy instructions.

## Data provenance

Bootstrap data comes from [Boyan Yurukov's mirror](https://yurukov.net/blog/2025/opendata-kais-problemi/)
of the КАИС OpenData feed (parcels/buildings/apartments as GeoJSON,
24M ownership records as CSV). For production the pipeline pulls directly
from KAIS on a monthly cron.

**Bulgarian ownership records use hashed subject IDs.** This repo preserves
that anonymisation — the MCP server returns `owner_hash` + `owner_type` by
default, never raw names, unless the caller explicitly asks and the underlying
KAIS record contains public data (e.g. legal entities via Търговски регистър).

## Status

MVP under active construction. See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md)
for the current build plan and phase gates.

## License

MIT. See `LICENSE`.

## Credits

- [Boyan Yurukov](https://yurukov.net) — for pioneering the analysis of
  Bulgarian cadastre open data and publishing the bootstrap archive.
- [АГКК](https://www.cadastre.bg) — for publishing КАИС OpenData in the first place.
- [nkarasiak](https://github.com/nkarasiak/qgis-mcp) — for the QGIS MCP server we compose with.
