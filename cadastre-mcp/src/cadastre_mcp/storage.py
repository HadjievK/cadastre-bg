"""DuckDB storage layer for cadastre-mcp.

The MCP server holds one long-lived read-only connection to a DuckDB file
populated by the ETL pipeline. All queries go through this module so tool
implementations stay declarative.
"""

from __future__ import annotations

import os
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

import duckdb


DEFAULT_DB_PATH = Path.home() / ".cadastre-bg" / "cadastre.duckdb"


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

    @contextmanager
    def cursor(self) -> Iterator[duckdb.DuckDBPyConnection]:
        """Yield a cursor. Uses the shared connection — DuckDB serialises internally."""
        yield self._conn

    def fetchone(self, sql: str, params: list[Any] | None = None) -> tuple | None:
        return self._conn.execute(sql, params or []).fetchone()

    def fetchall(self, sql: str, params: list[Any] | None = None) -> list[tuple]:
        return self._conn.execute(sql, params or []).fetchall()

    def close(self) -> None:
        self._conn.close()


# ─── Query templates ──────────────────────────────────────────────────────────
# Keep SQL here (not scattered across tool functions) so ETL and MCP evolve together.

SQL_GET_PROPERTY = """
SELECT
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
FROM properties p
WHERE p.identifier = ?
"""


SQL_SEARCH_BY_ADDRESS = """
SELECT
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
FROM properties p
WHERE p.city = ?
  AND p.address ILIKE ?
LIMIT ?
"""


SQL_NEARBY_BY_POINT = """
SELECT
    p.identifier,
    p.kind,
    p.address,
    p.area_m2,
    p.use_type,
    ST_Y(ST_Centroid(p.geometry)) AS lat,
    ST_X(ST_Centroid(p.geometry)) AS lng
FROM properties p
WHERE ST_DWithin(
    ST_Transform(p.geometry, 'EPSG:4326', 'EPSG:7801'),
    ST_Transform(ST_Point(?, ?), 'EPSG:4326', 'EPSG:7801'),
    ?
)
ORDER BY ST_Distance(
    ST_Transform(p.geometry, 'EPSG:4326', 'EPSG:7801'),
    ST_Transform(ST_Point(?, ?), 'EPSG:4326', 'EPSG:7801')
)
LIMIT ?
"""


SQL_OWNERSHIP_HISTORY = """
SELECT
    o.subject_hash,
    o.subject_type,
    o.display_name,
    o.start_date,
    o.end_date,
    o.document_reference
FROM ownership_records o
WHERE o.property_identifier = ?
ORDER BY COALESCE(o.start_date, DATE '1900-01-01') ASC
"""


SQL_OWNER_PORTFOLIO = """
SELECT DISTINCT
    p.identifier,
    p.kind,
    p.address,
    p.area_m2,
    p.use_type,
    ST_Y(ST_Centroid(p.geometry)) AS lat,
    ST_X(ST_Centroid(p.geometry)) AS lng
FROM properties p
JOIN ownership_records o
    ON o.property_identifier = p.identifier
WHERE o.subject_hash = ?
  AND o.end_date IS NULL
"""


SQL_BUILDING_UNITS = """
SELECT
    p.identifier,
    p.kind,
    p.address,
    p.area_m2,
    p.floor_no,
    p.use_type,
    p.building_identifier,
    p.parcel_identifier,
    ST_Y(ST_Centroid(p.geometry)) AS lat,
    ST_X(ST_Centroid(p.geometry)) AS lng
FROM properties p
WHERE p.building_identifier = ?
  AND p.kind = 'unit'
ORDER BY p.floor_no NULLS LAST, p.identifier
"""


SQL_BUILDING_META = """
SELECT
    b.identifier,
    b.year_built,
    b.total_units,
    ST_Y(ST_Centroid(b.geometry)) AS lat,
    ST_X(ST_Centroid(b.geometry)) AS lng
FROM buildings b
WHERE b.identifier = ?
"""
