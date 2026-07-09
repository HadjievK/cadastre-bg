---
name: qgis-brain
description: Curated PyQGIS knowledge for working with Bulgarian cadastre data in QGIS 3.44, via the qgis-mcp server. Use whenever loading, styling, projecting, or exporting cadastre layers in QGIS — including when you need to reproject BGS2005/EPSG:7801 data to WGS84 for web display, style parcels by owner type or ownership churn, run buffer/intersection/centroid analysis, export a map layout, or handle a PRJ-file mismatch. Also triggers on requests about "PyQGIS", "QGIS Python", "iface.addVectorLayer", "processing.run", cartography for Sofia/Vitosha/Malinova Dolina, or any mention of coordinate reference system issues on Bulgarian data.
---

# qgis-brain

A focused knowledge package for driving QGIS 3.44 from an agent against
Bulgarian cadastre data. Not a docs mirror — a curated index of the
snippets, CRS handling, and symbology recipes that actually come up when
working on `cadastre-bg`.

## Version anchor

Everything in this skill assumes **QGIS 3.44** (`docs.qgis.org/3.44/`).
PyQGIS APIs shift between minor versions. When `qgis-mcp` reports a
different QGIS version:

- **3.34–3.44:** most snippets work; verify method signatures via
  `references/fetch_guide.md` before use.
- **< 3.34 or > 3.46:** consult live docs before trusting anything here.

## Quick decision map

| The user wants… | Read… |
|---|---|
| To reproject cadastre data or debug a PRJ file | `references/bulgarian_crs.md` |
| To colour parcels by owner type / churn / area | `references/cadastre_symbology.md` |
| A working PyQGIS snippet for load / buffer / export | `references/pyqgis_snippets.md` |
| Something not covered above | `references/fetch_guide.md` |

## Working through qgis-mcp

`qgis-mcp` gives you tool calls like `execute_code`, `add_vector_layer`,
`export_layout`. This skill supplies **what to run** — the actual PyQGIS
Python. Standard pattern:

1. Confirm QGIS is running (`qgis-mcp.ping`)
2. Look up the right recipe in this skill's references
3. Call `qgis-mcp.execute_code` with the snippet, parameterised
4. Handle errors; retry with adjusted CRS or layer path if needed

## Cadastre-specific defaults

When working with `cadastre-bg` data:

- **Storage CRS:** WGS84 (EPSG:4326) — GeoJSON convention
- **Analysis CRS:** BGS2005 UTM Zone 35N (EPSG:7801) — for distance/area
- **Display CRS:** Web Mercator (EPSG:3857) or WGS84 depending on target
- **Layer naming:** `{scope}_{kind}` — e.g. `sofia_parcels`, `vitosha_buildings`

## Two common failure modes

**1. Silent reprojection distortion.** QGIS will happily reproject on-the-fly
between mismatched CRSs; areas and distances silently become wrong. Rule:
before any `ST_Distance` / `$area` / buffer operation, explicitly reproject
the layer to EPSG:7801 and verify the reported units are metres.

**2. Malformed PRJ files from KAIS.** Some KAIS SHP downloads ship a PRJ
file that resolves to a non-Bulgarian CRS. Treat PRJ as advisory; if the
displayed layer lands in Africa or the Pacific, override the CRS
explicitly. See `references/bulgarian_crs.md` for the exact override snippet.

## References

- `references/bulgarian_crs.md` — CRS choices + PRJ handling
- `references/cadastre_symbology.md` — colour rules for cadastre visualisation
- `references/pyqgis_snippets.md` — proven PyQGIS snippets for the common ops
- `references/fetch_guide.md` — how to pull live docs when off-index
