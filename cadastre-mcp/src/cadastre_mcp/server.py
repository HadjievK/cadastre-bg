"""FastMCP server exposing 6 tools over the Bulgarian cadastre.

Design notes
------------
- All tools are read-only. `openWorldHint=False` because the dataset is static
  between ETL runs (KAIS OpenData is refreshed monthly).
- Owner display names for physical persons are never returned. Legal entities
  and state/municipal bodies may include display_name because that information
  is already public.
- Distances use EPSG:7801 (BGS2005 UTM Zone 35N) for metre-accuracy on Bulgarian
  territory. Storage keeps geometries in WGS84 to interop with GeoJSON.

TODO before shipping
--------------------
- [ ] Wire storage.CadastreStore into module-level singleton on `main()`
- [ ] Implement `_row_to_property` mapping
- [ ] Add pagination cursors to `search_by_address` and `nearby_properties`
- [ ] Add typed structured_content responses once mcp SDK stabilises them
"""

from __future__ import annotations

import logging
from typing import Annotated, Optional

from mcp.server.fastmcp import FastMCP
from pydantic import Field

from .models import (
    BuildingContext,
    OwnershipRecord,
    Property,
    SearchResult,
    ToolError,
)
from .storage import (
    SQL_BUILDING_META,
    SQL_BUILDING_UNITS,
    SQL_GET_PROPERTY,
    SQL_NEARBY_BY_POINT,
    SQL_OWNER_PORTFOLIO,
    SQL_OWNERSHIP_HISTORY,
    SQL_SEARCH_BY_ADDRESS,
    CadastreStore,
)


logger = logging.getLogger("cadastre-mcp")

mcp = FastMCP(
    name="cadastre-mcp",
    instructions=(
        "This server exposes read-only access to the Bulgarian cadastre "
        "(КАИС OpenData). Use it to answer questions about property identifiers, "
        "addresses, ownership history, and spatial neighbourhoods in Bulgaria. "
        "All owners of type='physical' are returned as opaque hashes — never "
        "attempt to de-anonymise them. Legal, state, and municipal owners may "
        "include public display names."
    ),
)


# Populated in main() so tools can share one DuckDB connection.
_store: Optional[CadastreStore] = None


def get_store() -> CadastreStore:
    global _store
    if _store is None:
        _store = CadastreStore()
    return _store


# ─── Row mappers ──────────────────────────────────────────────────────────────

def _row_to_property(row: tuple) -> Property:
    """Map a canonical property row to a Property model.

    Column order must match SQL_GET_PROPERTY.
    """
    (
        identifier, kind, address, area_m2, floors, floor_no,
        use_type, building_identifier, parcel_identifier, lat, lng,
    ) = row
    return Property(
        identifier=identifier,
        kind=kind,
        address=address,
        area_m2=area_m2,
        floors=floors,
        floor_no=floor_no,
        use_type=use_type,
        building_identifier=building_identifier,
        parcel_identifier=parcel_identifier,
        lat=lat,
        lng=lng,
    )


def _row_to_ownership_record(row: tuple) -> OwnershipRecord:
    subject_hash, subject_type, display_name, start_date, end_date, doc_ref = row
    # Never surface display_name for physical persons.
    if subject_type == "physical":
        display_name = None
    return OwnershipRecord(
        subject_hash=subject_hash,
        subject_type=subject_type,
        display_name=display_name,
        start_date=start_date,
        end_date=end_date,
        document_reference=doc_ref,
    )


# ─── Tools ────────────────────────────────────────────────────────────────────

@mcp.tool(
    annotations={
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False,
    },
)
def get_property(
    identifier: Annotated[
        str,
        Field(
            description=(
                "Bulgarian cadastre identifier, e.g. '68134.4082.5104.1.15'. "
                "Format: <район>.<землище>.<кадастрален_район>.<имот>[.<обект>]"
            ),
            examples=["68134.4082.5104.1.15", "68134.1934.5.7"],
        ),
    ],
) -> Property | ToolError:
    """Look up a single property by its cadastre identifier.

    Returns the property with metadata, centroid coordinates (WGS84), and links
    to parent building/parcel where applicable. Returns a ToolError if the
    identifier is not found.
    """
    row = get_store().fetchone(SQL_GET_PROPERTY, [identifier])
    if not row:
        return ToolError(
            error=f"No property found with identifier '{identifier}'.",
            hint=(
                "Verify the identifier format (район.землище.район.имот[.обект]). "
                "If unsure, call `search_by_address` first."
            ),
        )
    return _row_to_property(row)


@mcp.tool(
    annotations={
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False,
    },
)
def search_by_address(
    query: Annotated[
        str,
        Field(
            description=(
                "Free-text address fragment. Cyrillic or Latin transliteration "
                "both accepted. Fuzzy matched against the cadastre's official "
                "address field."
            ),
            examples=["ул. Малинова долина 15", "Vitosha blvd 89"],
        ),
    ],
    city: Annotated[
        str,
        Field(
            description="City name in Cyrillic. Currently only Sofia is indexed.",
            examples=["София"],
        ),
    ] = "София",
    limit: Annotated[
        int,
        Field(
            description="Maximum number of matches to return, 1-20.",
            ge=1,
            le=20,
        ),
    ] = 5,
) -> list[SearchResult]:
    """Fuzzy-match properties by address. Returns top matches with scores.

    Use this when the caller has a human-readable address but no cadastre
    identifier. Confirm the match with the caller before feeding an identifier
    into other tools — the top hit is not always the intended property.
    """
    # Naive SQL LIKE for MVP; upgrade to trigram or full rapidfuzz post-fetch later.
    like_pattern = f"%{query}%"
    rows = get_store().fetchall(SQL_SEARCH_BY_ADDRESS, [city, like_pattern, limit])
    return [
        SearchResult(property=_row_to_property(row), score=1.0)  # TODO: real scoring
        for row in rows
    ]


@mcp.tool(
    annotations={
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False,
    },
)
def nearby_properties(
    lat: Annotated[
        float,
        Field(description="Anchor latitude (WGS84).", ge=41.0, le=44.5),
    ],
    lng: Annotated[
        float,
        Field(description="Anchor longitude (WGS84).", ge=22.0, le=28.5),
    ],
    radius_m: Annotated[
        int,
        Field(
            description="Search radius in metres. Distances computed in BGS2005 (EPSG:7801).",
            ge=10,
            le=5000,
        ),
    ] = 200,
    limit: Annotated[
        int,
        Field(description="Maximum number of properties to return.", ge=1, le=100),
    ] = 25,
) -> list[Property]:
    """Return properties within radius of an anchor point, closest first.

    Bulgarian territory bounds are enforced on the input coordinates to catch
    accidentally-swapped lat/lng or values outside the country.
    """
    rows = get_store().fetchall(
        SQL_NEARBY_BY_POINT,
        [lng, lat, radius_m, lng, lat, limit],
    )
    # Note: SQL_NEARBY_BY_POINT returns fewer columns; adjust mapper accordingly.
    # TODO: unify column projection or add a dedicated mapper.
    return [
        Property(
            identifier=r[0],
            kind=r[1],
            address=r[2],
            area_m2=r[3],
            use_type=r[4],
            lat=r[5],
            lng=r[6],
        )
        for r in rows
    ]


@mcp.tool(
    annotations={
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False,
    },
)
def get_ownership_history(
    identifier: Annotated[
        str,
        Field(
            description="Bulgarian cadastre identifier.",
            examples=["68134.4082.5104.1.15"],
        ),
    ],
) -> list[OwnershipRecord]:
    """Return the chronological ownership history for a property.

    Records are ordered by start date, oldest first. Physical-person owners
    are returned as subject_hash only — the display_name field is always None
    for subject_type='physical'.

    Empty list means no ownership records are indexed (either the property
    genuinely has none in the public data, or the identifier is invalid — use
    `get_property` to disambiguate).
    """
    rows = get_store().fetchall(SQL_OWNERSHIP_HISTORY, [identifier])
    return [_row_to_ownership_record(row) for row in rows]


@mcp.tool(
    annotations={
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False,
    },
)
def get_owner_portfolio(
    subject_hash: Annotated[
        str,
        Field(
            description=(
                "Hashed subject identifier as returned by `get_ownership_history`. "
                "Do not attempt to construct this from a person's name or ЕГН."
            ),
        ),
    ],
    limit: Annotated[
        int,
        Field(description="Maximum number of properties to return.", ge=1, le=500),
    ] = 100,
) -> list[Property]:
    """List all currently-owned properties for a hashed subject.

    Useful for spotting investor patterns (a subject with 40+ properties is
    almost certainly an investor rather than a resident owner). Only current
    ownership is returned (records where end_date is NULL).
    """
    rows = get_store().fetchall(SQL_OWNER_PORTFOLIO, [subject_hash])
    return [
        Property(
            identifier=r[0],
            kind=r[1],
            address=r[2],
            area_m2=r[3],
            use_type=r[4],
            lat=r[5],
            lng=r[6],
        )
        for r in rows[:limit]
    ]


@mcp.tool(
    annotations={
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False,
    },
)
def get_building_context(
    identifier: Annotated[
        str,
        Field(
            description=(
                "Either a building identifier (e.g. '68134.4082.5104.1') "
                "or a unit identifier — the parent building will be resolved."
            ),
        ),
    ],
) -> BuildingContext | ToolError:
    """Return the building and all units within it.

    Critical for due-diligence: a single unit's ownership churn is much more
    interpretable when compared against the whole building.
    """
    # If a unit identifier is passed, walk up to the building.
    prop_row = get_store().fetchone(SQL_GET_PROPERTY, [identifier])
    if not prop_row:
        return ToolError(
            error=f"Identifier '{identifier}' not found.",
            hint="Verify with `get_property` first.",
        )
    prop = _row_to_property(prop_row)
    building_id = prop.building_identifier or (
        prop.identifier if prop.kind == "building" else None
    )
    if not building_id:
        return ToolError(
            error=f"'{identifier}' is not part of any building (kind={prop.kind}).",
            hint="`get_building_context` only makes sense for buildings and units.",
        )

    meta_row = get_store().fetchone(SQL_BUILDING_META, [building_id])
    unit_rows = get_store().fetchall(SQL_BUILDING_UNITS, [building_id])

    building = _row_to_property(
        get_store().fetchone(SQL_GET_PROPERTY, [building_id])
    )
    units = [_row_to_property(r) for r in unit_rows]

    return BuildingContext(
        building=building,
        units=units,
        year_built=meta_row[1] if meta_row else None,
        total_units_recorded=len(units),
    )


# ─── Entry point ──────────────────────────────────────────────────────────────

def main() -> None:
    """Entry point for the `cadastre-mcp` console script."""
    logging.basicConfig(level=logging.INFO)
    # Force store initialisation so misconfiguration fails fast at startup
    # rather than on first tool call.
    get_store()
    logger.info("cadastre-mcp starting on stdio transport")
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
