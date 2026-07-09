"""Sanity-check a built cadastre.duckdb.

Usage:
    python etl/verify.py --db data/cadastre.duckdb
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import duckdb


CHECKS = [
    ("Total properties",             "SELECT COUNT(*) FROM properties"),
    ("Parcels",                      "SELECT COUNT(*) FROM properties WHERE kind='parcel'"),
    ("Buildings",                    "SELECT COUNT(*) FROM properties WHERE kind='building'"),
    ("Units",                        "SELECT COUNT(*) FROM properties WHERE kind='unit'"),
    ("Ownership records",            "SELECT COUNT(*) FROM ownership_records"),
    ("Currently-owned records",      "SELECT COUNT(*) FROM ownership_records WHERE end_date IS NULL"),
    ("Physical owner subject count", "SELECT COUNT(DISTINCT subject_hash) FROM ownership_records WHERE subject_type='physical'"),
    ("Legal owner subject count",    "SELECT COUNT(DISTINCT subject_hash) FROM ownership_records WHERE subject_type='legal'"),
    ("Buildings with year_built",    "SELECT COUNT(*) FROM buildings WHERE year_built IS NOT NULL"),
    ("Vitosha district properties",  "SELECT COUNT(*) FROM properties WHERE address ILIKE '%Витоша%'"),
    ("Properties missing geometry",  "SELECT COUNT(*) FROM properties WHERE geometry IS NULL"),
]


def verify(db_path: Path) -> int:
    if not db_path.exists():
        print(f"error: {db_path} does not exist", file=sys.stderr)
        return 1
    conn = duckdb.connect(str(db_path), read_only=True)
    try:
        conn.load_extension("spatial")
    except Exception:
        print("warn: spatial extension not loaded — spatial queries may fail", file=sys.stderr)

    width = max(len(label) for label, _ in CHECKS)
    for label, sql in CHECKS:
        try:
            (value,) = conn.execute(sql).fetchone() or (None,)
            print(f"  {label.ljust(width)}  {value:>12,}" if isinstance(value, int)
                  else f"  {label.ljust(width)}  {value}")
        except Exception as exc:
            print(f"  {label.ljust(width)}  ERROR: {exc}")
    conn.close()
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Path("data/cadastre.duckdb"))
    args = parser.parse_args()
    return verify(args.db)


if __name__ == "__main__":
    sys.exit(main())
