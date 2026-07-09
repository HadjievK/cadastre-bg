"""DuckDB storage layer for cadastre-mcp.

The MCP server holds one long-lived read-only connection to a DuckDB file
populated by the ETL pipeline. All queries go through this module so tool
implementations stay declarative.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import duckdb


DEFAULT_DB_PATH = Path.home() / ".cadastre-bg" / "cadastre.duckdb"

# Storage keeps geometries in WGS84 for GeoJSON interop; distance calculations
# reproject to BGS2005 / UTM Zone 35N for metre-accuracy on Bulgarian territory.
STORAGE_CRS = "EPSG:4326"
METRIC_CRS = "EPSG:7801"


class CadastreStore:
    """Read-only DuckDB wrapper. Instantiated once at server startup."""

    def __init__(self, db_path: str | Path | None = None) -> None:
        env_path = os.getenv("CADASTRE_DB_PATH")
        resolved = Path(db_path or env_path or DEFAULT_DB_PATH).expanduser()
        if not resolved.exists():
            raise FileNotFoundError(
                f"DuckDB file not found at {resolved}. "
                f"Run `python etl/build_parquet.py` first, or set CADASTRE_DB_PATH."
            )
        self._path = resolved
        # read_only=True lets multiple processes attach concurrently.
        self._conn = duckdb.connect(str(resolved), read_only=True)
        self._conn.install_extension("spatial")
        self._conn.load_extension("spatial")

    @property
    def path(self) -> Path:
        return self._path

    def fetchone(self, sql: str, params: list[Any] | None = None) -> tuple | None:
        return self._conn.execute(sql, params or []).fetchone()

    def fetchall(self, sql: str, params: list[Any] | None = None) -> list[tuple]:
        return self._conn.execute(sql, params or []).fetchall()

    def close(self) -> None:
        self._conn.close()


# ─── Query templates ──────────────────────────────────────────────────────────
# Keep SQL here (not scattered across tool functions) so ETL and MCP evolve together.
#
# Every property SELECT shares the same 11-column projection so the single
# `_row_to_property` mapper in server.py works everywhere. When adding a
# column, update _PROPERTY_COLS and Property together.

_PROPERTY_COLS = """
    p.identifier,
    p.kind,
    p.address,
    p.area_m2,
    p.floors,
    p.floor_no,
    p.use_type,
    p.building_identifier,
    p.parcel_identifier,
    ST_Y(ST_Centroid(p.geometry)) AS lat,
    ST_X(ST_Centroid(p.geometry)) AS lng
"""


SQL_GET_PROPERTY = f"""
SELECT {_PROPERTY_COLS}
FROM properties p
WHERE p.identifier = ?
"""


SQL_SEARCH_BY_ADDRESS = f"""
SELECT {_PROPERTY_COLS}
FROM properties p
WHERE p.city = ?
  AND p.address ILIKE ?
LIMIT ?
"""


# Reproject once per row into a CTE so DuckDB doesn't recompute ST_Transform
# for both DWithin and Distance.
SQL_NEARBY_BY_POINT = f"""
WITH anchor AS (
    SELECT ST_Transform(ST_Point(?, ?), '{STORAGE_CRS}', '{METRIC_CRS}') AS g
)
SELECT {_PROPERTY_COLS}
FROM properties p, anchor
WHERE ST_DWithin(
    ST_Transform(p.geometry, '{STORAGE_CRS}', '{METRIC_CRS}'),
    anchor.g,
    ?
)
ORDER BY ST_Distance(
    ST_Transform(p.geometry, '{STORAGE_CRS}', '{METRIC_CRS}'),
    anchor.g
)
LIMIT ?
"""


# Owner privacy is enforced here at the data layer: display_name is masked
# to NULL for physical persons directly in SQL, so raw values never cross
# the storage boundary. Any future ownership query MUST apply the same mask.
SQL_OWNERSHIP_HISTORY = """
SELECT
    o.subject_hash,
    o.subject_type,
    CASE WHEN o.subject_type = 'physical' THEN NULL ELSE o.display_name END
        AS display_name,
    o.start_date,
    o.end_date,
    o.document_reference
FROM ownership_records o
WHERE o.property_identifier = ?
ORDER BY COALESCE(o.start_date, DATE '1900-01-01') ASC
"""


SQL_OWNER_PORTFOLIO = f"""
SELECT DISTINCT {_PROPERTY_COLS}
FROM properties p
JOIN ownership_records o
    ON o.property_identifier = p.identifier
WHERE o.subject_hash = ?
  AND o.end_date IS NULL
LIMIT ?
"""


SQL_BUILDING_UNITS = f"""
SELECT {_PROPERTY_COLS}
FROM properties p
WHERE p.building_identifier = ?
  AND p.kind = 'unit'
ORDER BY p.floor_no NULLS LAST, p.identifier
"""


SQL_BUILDING_META = """
SELECT b.year_built
FROM buildings b
WHERE b.identifier = ?
"""
