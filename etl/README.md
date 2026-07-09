# etl

Data pipeline from КАИС OpenData to a queryable DuckDB file.

## Two ingest paths

**Bootstrap (fast, one-time):** pull Boyan Yurukov's pre-processed mirror.
GeoJSON files for parcels/buildings/apartments plus a 24M-row CSV of
ownership records, all converted from the original SHP. This is what we
use for MVP so we can iterate on tooling without fighting projection issues.

**Canonical (production):** pull the monthly SHP archives directly from
[kais.cadastre.bg](https://kais.cadastre.bg/bg/OpenData). Slower, requires
handling the BGS2005 → WGS84 reprojection ourselves, but is the only route
to be current.

## Pipeline stages

```
1. download.py         → data/raw/
2. build_parquet.py    → data/*.parquet + data/cadastre.duckdb
3. verify.py           → prints row counts and sanity checks
```

## Usage

```bash
# Bootstrap Sofia only (MVP scope)
python etl/download.py --source yurukov-mirror --area sofia
python etl/build_parquet.py --input data/raw --output data/cadastre.duckdb --area sofia
python etl/verify.py --db data/cadastre.duckdb
```

## Schema produced

```sql
-- properties: one row per parcel, building, or unit
CREATE TABLE properties (
    identifier          VARCHAR PRIMARY KEY,
    kind                VARCHAR NOT NULL,   -- parcel | building | unit
    address             VARCHAR,
    city                VARCHAR,
    area_m2             DOUBLE,
    floors              INTEGER,
    floor_no            INTEGER,
    use_type            VARCHAR,
    building_identifier VARCHAR,
    parcel_identifier   VARCHAR,
    geometry            GEOMETRY,           -- WGS84
    raw                 JSON                -- opportunistic KAIS extras
);

CREATE INDEX idx_properties_building  ON properties(building_identifier);
CREATE INDEX idx_properties_city_addr ON properties(city, address);
CREATE INDEX idx_properties_geom      ON properties USING RTREE(geometry);

-- ownership_records: many rows per property, ordered by time
CREATE TABLE ownership_records (
    property_identifier VARCHAR NOT NULL,
    subject_hash        VARCHAR NOT NULL,
    subject_type        VARCHAR NOT NULL,   -- physical | legal | state | municipal
    display_name        VARCHAR,            -- NULL for physical persons
    start_date          DATE,
    end_date            DATE,               -- NULL if current
    document_reference  VARCHAR
);

CREATE INDEX idx_ownership_property ON ownership_records(property_identifier);
CREATE INDEX idx_ownership_subject  ON ownership_records(subject_hash);

-- buildings: per-building metadata
CREATE TABLE buildings (
    identifier   VARCHAR PRIMARY KEY,
    year_built   INTEGER,
    total_units  INTEGER,
    geometry     GEOMETRY
);
```

## Refresh strategy

Cron once monthly. Diff by identifier — new/updated properties become
INSERT/UPDATE, dropped identifiers become archival (soft delete, never
hard delete — history matters).

## Known issues to handle

- **PRJ file interpretation.** Some SHP archives ship with malformed PRJ
  files that point the layer to Africa. Detect and override with an explicit
  BGS2005 (EPSG:7801) or UTM 35N (EPSG:32635) CRS. See `qgis-brain/references/bulgarian_crs.md`.
- **Duplicate identifiers across archives.** Same identifier can appear in
  multiple archive drops with slightly different geometry. Take the newest.
- **Missing addresses.** Roughly 8% of properties have no address string.
  Fall back to reverse geocoding from centroid where possible.
