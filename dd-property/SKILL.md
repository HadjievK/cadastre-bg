---
name: dd-property
description: Produce a structured due-diligence report for a specific Bulgarian real-estate property. Use whenever the user asks about a specific apartment, house, parcel, or building — whether by cadastre identifier (e.g. "68134.4082.5104.1.15"), by address ("апартамент на ул. Малинова долина 15"), or in the context of a purchase decision ("струва ли си да купя", "какво знаеш за", "provera на имот"). Also triggers on: "due diligence", "проверка на имот", "историята на този апартамент", "кой е собственикът", "колко пъти е продаван". Composes the cadastre-mcp (data), qgis-mcp (cartography) and qgis-brain (GIS knowledge) into a single report.
---

# dd-property

Produces a structured due-diligence report for a Bulgarian real-estate property.

## When this triggers

The user is considering a specific property — buying, renting, valuing, or
investigating. They will either give you a **cadastre identifier** (e.g.
`68134.4082.5104.1.15`) or a **human address**. Both entry points are handled.

## Prerequisites

This skill assumes three MCP tools / skills are available:

- `cadastre-mcp` — Bulgarian cadastre lookup (this repo)
- `qgis-mcp` — QGIS session control ([nkarasiak/qgis-mcp](https://github.com/nkarasiak/qgis-mcp)) — optional but recommended for the map annex
- `qgis-brain` skill — PyQGIS knowledge (this repo) — required if `qgis-mcp` is used

Check availability before starting. If `qgis-mcp` is not present, produce the
text-only report and note the missing map annex at the end.

## Workflow

### 1. Resolve the property

If the user gave an address, call `search_by_address` first. If more than one
plausible match comes back, **ask the user to confirm** before proceeding —
picking the wrong property for a DD report is a serious failure mode.

If they gave an identifier, call `get_property` to confirm it exists.

### 2. Gather data (parallel where possible)

For the resolved property identifier, gather in one batch:

- `get_property(id)` — canonical metadata (already have if resolved via search)
- `get_ownership_history(id)` — timeline of owners
- `get_building_context(id)` — the parent building + siblings
- `nearby_properties(lat, lng, radius_m=200)` — neighbourhood mix

For each **current** owner returned by ownership history, additionally call:

- `get_owner_portfolio(subject_hash)` — how many other properties they hold

### 3. Compute the score

See `references/scoring.md` for the exact model. High level:

- Ownership churn percentile (vs. building, vs. district)
- Owner-type risk (physical resident owner scores lowest; investor legal entity higher; state/municipal often neutral)
- Building health (churn distribution, owner-type mix, size heterogeneity)
- Neighbourhood context (adjacent industrial, adjacent state property, owner diversity)

Composite is 0–100 where 0 is "no flags detected" and 100 is "walk away".

### 4. Render the report

Use the template in `references/report_template.md`. Sections in order:

1. Profile
2. Ownership churn
3. Current owner analysis
4. Building health
5. Neighbourhood context
6. Red flag score (composite + subscores)
7. Cartographic annex (if `qgis-mcp` available — see step 5)

### 5. Cartographic annex (optional)

If `qgis-mcp` is available, consult `qgis-brain` for the current cadastre
symbology recipe. Standard workflow:

1. `qgis-mcp.create_project` in a scratch location
2. Load nearby parcels as a vector layer via `add_vector_layer` — pass the
   GeoJSON output from `nearby_properties`
3. Style using the `cadastre_symbology` recipe (colour by owner type, opacity
   by churn percentile)
4. Add the target property as a highlighted layer
5. `qgis-mcp.export_layout` → PNG
6. Embed the PNG in the report annex

If any step fails (QGIS not running, layer load error, projection issue),
degrade gracefully and note the failure — the text report is still useful.

## Output format

Markdown by default. If the user asks for PDF, generate Markdown then convert
via `pandoc` or by using the code-execution environment.

## Important guardrails

- **Never surface names of physical-person owners.** The MCP already blocks
  this at the data layer; do not attempt to work around it.
- **Never guarantee a purchase decision.** Frame the report as evidence that
  helps the user's own analysis, not as a recommendation to buy/not buy.
- **Cite the KAIS data date** — the underlying data is refreshed monthly; a
  report from stale data can miss recent transactions.
- **Distinguish absence of signal from absence of risk.** If ownership history
  has few records, that could mean a stable long-term owner OR incomplete data.
  Say so.

## References

- `references/scoring.md` — the exact scoring model
- `references/report_template.md` — Markdown template for the output
- `scripts/generate_report.py` — helper for programmatic invocation
