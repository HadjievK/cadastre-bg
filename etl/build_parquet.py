"""Transform raw GeoJSON + CSV downloads into a queryable DuckDB file.

Usage:
    python etl/build_parquet.py --input data/raw --output data/cadastre.duckdb
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import duckdb


SCHEMA_SQL = """
INSTALL spatial;
LOAD spatial;

CREATE TABLE IF NOT EXISTS properties (
    identifier          VARCHAR PRIMARY KEY,
    kind                VARCHAR NOT NULL,
    address             VARCHAR,
    city                VARCHAR,
    area_m2             DOUBLE,
    floors              INTEGER,
    floor_no            INTEGER,
    use_type            VARCHAR,
    building_identifier VARCHAR,
    parcel_identifier   VARCHAR,
    geometry            GEOMETRY,
    raw                 JSON
);

CREATE TABLE IF NOT EXISTS ownership_records (
    property_identifier VARCHAR NOT NULL,
    subject_hash        VARCHAR NOT NULL,
    subject_type        VARCHAR NOT NULL,
    display_name        VARCHAR,
    start_date          DATE,
    end_date            DATE,
    document_reference  VARCHAR
);

CREATE TABLE IF NOT EXISTS buildings (
    identifier   VARCHAR PRIMARY KEY,
    year_built   INTEGER,
    total_units  INTEGER,
    geometry     GEOMETRY
);
"""


INDEX_SQL = """
CREATE INDEX IF NOT EXISTS idx_properties_building
    ON properties(building_identifier);
CREATE INDEX IF NOT EXISTS idx_properties_city_addr
    ON properties(city, address);
CREATE INDEX IF NOT EXISTS idx_ownership_property
    ON ownership_records(property_identifier);
CREATE INDEX IF NOT EXISTS idx_ownership_subject
    ON ownership_records(subject_hash);
-- Spatial index requires a materialised table with a GEOMETRY column;
-- DuckDB's spatial extension uses RTREE via ST_ operations transparently.
"""


def build(input_dir: Path, db_path: Path, area: str) -> None:
    """Populate DuckDB from raw files.

    The concrete steps depend on which source we downloaded from. The
    high-level shape is:
        1. Load parcels GeoJSON  → properties (kind='parcel')
        2. Load buildings GeoJSON → properties (kind='building') + buildings
        3. Load units GeoJSON     → properties (kind='unit')
        4. Load ownership CSV     → ownership_records
        5. Backfill parent identifiers via prefix matching on the cadastre ID
        6. Compute centroids and enforce WGS84
        7. Create indexes
    """
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = duckdb.connect(str(db_path))
    conn.execute(SCHEMA_SQL)

    parcels_geojson = input_dir / f"{area}_parcels.geojson"
    buildings_geojson = input_dir / f"{area}_buildings.geojson"
    units_geojson = input_dir / f"{area}_units.geojson"
    ownership_csv = input_dir / f"{area}_ownership.csv"

    # TODO: Once concrete Yurukov file names are known, replace with real loaders.
    # Example shape:
    #
    # conn.execute(f\"\"\"
    #     INSERT INTO properties (identifier, kind, area_m2, geometry, raw)
    #     SELECT
    #         properties->>'identifier',
    #         'parcel',
    #         CAST(properties->>'area' AS DOUBLE),
    #         ST_GeomFromGeoJSON(geometry::VARCHAR),
    #         properties
    #     FROM read_json_auto('{parcels_geojson}', format='newline_delimited')
    # \"\"\")

    for path in (parcels_geojson, buildings_geojson, units_geojson, ownership_csv):
        if not path.exists():
            print(f"[warn] missing input: {path}", file=sys.stderr)

    conn.execute(INDEX_SQL)
    print(f"Wrote database to {db_path}")
    conn.close()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("data/raw"))
    parser.add_argument("--output", type=Path, default=Path("data/cadastre.duckdb"))
    parser.add_argument("--area", default="sofia")
    args = parser.parse_args()

    build(args.input, args.output, args.area)
    return 0


if __name__ == "__main__":
    sys.exit(main())
