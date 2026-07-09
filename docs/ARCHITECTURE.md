# Architecture

## The four pieces

`cadastre-bg` is not a monolithic app — it is a **composition of four primitives**
that work together, each of which is independently useful.

### 1. `cadastre-mcp` — the data primitive

A [FastMCP](https://github.com/modelcontextprotocol/python-sdk) server that exposes
the Bulgarian cadastre as six tools:

| Tool | Purpose |
|---|---|
| `get_property(identifier)` | Canonical single-property lookup |
| `search_by_address(query, city)` | Fuzzy address match, top-N results |
| `nearby_properties(anchor, radius_m, filters)` | Spatial query around a point or property |
| `get_ownership_history(identifier)` | Chronological owner-change timeline |
| `get_owner_portfolio(subject_hash)` | All properties owned by a hashed subject |
| `get_building_context(identifier)` | All apartments in same building + building metadata |

**Storage:** [DuckDB](https://duckdb.org) with the `spatial` extension. Sofia only for MVP
(~120k properties, ~500 MB parquet). Rebuild pipeline takes ~15 minutes on a laptop.

**Why DuckDB not PostGIS:** embeddable in the MCP process (no extra service), reads
GeoJSON/Parquet natively, spatial indexing is production-grade. For a multi-tenant
SaaS later, swap in PostGIS behind the same MCP surface.

### 2. `qgis-mcp` — the tool primitive (external)

We do not build this. [nkarasiak/qgis-mcp](https://github.com/nkarasiak/qgis-mcp)
already ships 51 tools covering layer management, feature editing, processing
algorithms, rendering, styling, and layout export. Actively maintained, works with
Claude Desktop / Claude Code / Cursor / VS Code / Windsurf / Zed.

Kris runs QGIS locally, `qgis-mcp` sockets in, agent drives it.

### 3. `qgis-brain` — the knowledge skill

Curated PyQGIS knowledge for cadastre workflows. Anchored to QGIS 3.44 docs.
Not a RAG dump — a focused index + snippets + fetch guidance.

Structure:
```
qgis-brain/
├── SKILL.md                        # thin (~200 lines): decision rules + index
└── references/
    ├── bulgarian_crs.md            # BGS2005 (EPSG:7801), reprojection recipes
    ├── cadastre_symbology.md       # colour-by-owner, choropleth by churn
    ├── pyqgis_snippets.md          # ~15 proven snippets for common ops
    └── fetch_guide.md              # rules for pulling live docs when off-index
```

### 4. `dd-property` — the orchestrator skill

The user-facing skill. Given a property identifier or address, produces a
structured due-diligence report. Composes all three primitives above.

Report sections:
1. **Profile** — area, floor, building age, use type, official address
2. **Ownership churn** — flip frequency, avg holding period, percentile vs. district
3. **Current owner** — type (physical/legal/state/municipal), portfolio size
4. **Building health** — building-wide churn, owner-type distribution, size mix
5. **Neighbourhood context** — nearby land use, adjacent state property, owner diversity
6. **Red flag score** — normalised 0–100 composite (mirrors the blast-radius pattern in [agent-schema](https://github.com/HadjievK/agent-schema))
7. **Cartographic annex** — QGIS-rendered map of the property + immediate context

## Build phases

### Phase 1 — text-only DD (Weekend 1)
- ETL pipeline: Yurukov mirror → DuckDB spatial
- `cadastre-mcp` with all 6 tools
- `dd-property` skill emitting Markdown report
- Demo on 2 real Sofia candidates

### Phase 2 — cartographic DD (Weekend 2)
- Install `qgis-mcp`, wire into Claude Code
- Build `qgis-brain` (thin SKILL.md + `bulgarian_crs.md` + 5 core snippets)
- `dd-property` skill emits Markdown + embedded QGIS-rendered PNG

### Phase 3 — validation (Weekend 3)
- Ship to 20 real Bulgarian buyers/renters
- Structured feedback: what's useful, what's missing, what would they pay
- Iterate on report shape, not architecture

### Phase 4 — GTM (decided post-validation)
- Pricing model informed by user feedback (not before)
- Landing page + waitlist
- GDPR legal preflight before first paid user

## Design decisions

**Why compose, not build monolith.** Each primitive is useful on its own.
`cadastre-mcp` alone unlocks BG property analytics for anyone; `qgis-brain`
is useful for any BG GIS work. Composition also matches how agent
infrastructure will evolve — data servers + tool servers + knowledge
packages + orchestrators is a common pattern.

**Why Sofia only for MVP.** ~120k properties covers the biggest market,
biggest user base, and keeps the parquet under 500 MB. All-country expansion
is a bigger cron job, not a bigger architecture.

**Why hash owners by default.** Data is officially open, but responsible
defaults matter. The MCP returns `owner_hash` + `owner_type` unless the
caller explicitly asks. Legal entities (via Търговски регистър) can be
surfaced by name because their identity is already public.

**Why not use every KAIS field.** The published schema is dense. We index
the fields with clear DD signal (area, floors, use type, owner type,
ownership timestamps, geometry) and leave the rest in a raw JSON column
for opportunistic access.
