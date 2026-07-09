"""Pydantic models for cadastre-mcp tool inputs and outputs.

The Bulgarian cadastre identifier format follows the pattern:
    <район>.<землище>.<кадастрален_район>.<имот>[.<обект>]

Example: 68134.4082.5104.1.15 — Sofia, Vitosha region, block 5104, property 1, unit 15.
"""

from __future__ import annotations

from datetime import date
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, computed_field


# ─── Enums ────────────────────────────────────────────────────────────────────

class OwnerType(str, Enum):
    """Classification of a cadastral subject (owner)."""
    PHYSICAL = "physical"        # Физическо лице
    LEGAL = "legal"              # Юридическо лице
    STATE = "state"              # Държавна собственост
    MUNICIPAL = "municipal"      # Общинска собственост
    UNKNOWN = "unknown"


class UseType(str, Enum):
    """Bulgarian cadastre 'начин на трайно ползване' bucketed to high-level types."""
    RESIDENTIAL = "residential"
    COMMERCIAL = "commercial"
    INDUSTRIAL = "industrial"
    AGRICULTURAL = "agricultural"
    FOREST = "forest"
    PUBLIC = "public"
    OTHER = "other"


class PropertyKind(str, Enum):
    """Top-level cadastre object class."""
    PARCEL = "parcel"            # Поземлен имот
    BUILDING = "building"        # Сграда
    UNIT = "unit"                # Самостоятелен обект в сграда (apartment/office/etc.)


# ─── Core entities ────────────────────────────────────────────────────────────

class Property(BaseModel):
    """A single cadastral object (parcel, building, or unit)."""
    identifier: str = Field(
        description="Bulgarian cadastre identifier, e.g. '68134.4082.5104.1.15'.",
    )
    kind: PropertyKind
    address: Optional[str] = Field(
        default=None,
        description="Official address, if present in cadastre records.",
    )
    area_m2: Optional[float] = Field(
        default=None,
        description="Area in square metres.",
    )
    floors: Optional[int] = Field(
        default=None,
        description="Number of floors — for buildings only.",
    )
    floor_no: Optional[int] = Field(
        default=None,
        description="Floor number — for units only.",
    )
    use_type: Optional[UseType] = None
    building_identifier: Optional[str] = Field(
        default=None,
        description="Parent building identifier — for units only.",
    )
    parcel_identifier: Optional[str] = Field(
        default=None,
        description="Parent parcel identifier — for buildings and units.",
    )
    lat: Optional[float] = Field(default=None, description="Centroid latitude (WGS84).")
    lng: Optional[float] = Field(default=None, description="Centroid longitude (WGS84).")


class Owner(BaseModel):
    """A cadastral subject. Physical persons are hashed for privacy."""
    subject_hash: str = Field(
        description=(
            "Stable hashed identifier for the subject. "
            "For physical persons this is a hash of the ЕГН; for legal entities "
            "it may be derived from the ЕИК (which is public)."
        ),
    )
    subject_type: OwnerType
    display_name: Optional[str] = Field(
        default=None,
        description=(
            "Public name of the subject when available (legal entities via "
            "Търговски регистър, or state/municipal bodies). "
            "Always None for physical persons unless caller explicitly opts in."
        ),
    )


class OwnershipRecord(Owner):
    """A single ownership interval on a property.

    Inherits subject_hash / subject_type / display_name from Owner so the
    privacy contract on `display_name` stays in one place.
    """
    start_date: Optional[date] = Field(
        default=None,
        description="Date the ownership record begins. Missing if unknown.",
    )
    end_date: Optional[date] = Field(
        default=None,
        description="Date the ownership record ends. None if current.",
    )
    document_reference: Optional[str] = Field(
        default=None,
        description="Reference to the acquiring document, e.g. 'Нотариален акт № … / …'.",
    )


class BuildingContext(BaseModel):
    """A building and the units it contains.

    `total_units_recorded` is `len(units)`; kept as a computed field so
    callers reading structured JSON don't need to know Python semantics.
    """
    building: Property
    units: list[Property]
    year_built: Optional[int] = None

    @computed_field  # type: ignore[misc]
    @property
    def total_units_recorded(self) -> int:
        return len(self.units)


# ─── Tool input / output containers ───────────────────────────────────────────

class Point(BaseModel):
    """A WGS84 point, used as a spatial anchor."""
    lat: float
    lng: float


class SearchResult(BaseModel):
    """A single hit from address search."""
    property: Property
    score: float = Field(description="Fuzzy match score, 0-1.")


class ToolError(BaseModel):
    """Uniform error envelope for tool failures."""
    error: str
    hint: Optional[str] = Field(
        default=None,
        description="Actionable suggestion for the caller.",
    )
