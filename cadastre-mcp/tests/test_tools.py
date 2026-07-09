"""Smoke tests for cadastre-mcp tool wiring.

Runs against a small fixture DuckDB — see `etl/build_test_fixture.py` (TODO).
"""

from __future__ import annotations

import pytest

from cadastre_mcp.models import (
    OwnerType,
    Property,
    PropertyKind,
    SearchResult,
    ToolError,
)


SOFIA_TEST_IDENTIFIER = "68134.4082.5104.1.15"


@pytest.mark.skip(reason="Requires fixture DB — implement after ETL is functional.")
def test_get_property_known_identifier() -> None:
    from cadastre_mcp.server import get_property
    result = get_property(SOFIA_TEST_IDENTIFIER)
    assert isinstance(result, Property)
    assert result.identifier == SOFIA_TEST_IDENTIFIER
    assert result.kind == PropertyKind.UNIT


@pytest.mark.skip(reason="Requires fixture DB.")
def test_get_property_unknown_returns_error() -> None:
    from cadastre_mcp.server import get_property
    result = get_property("00000.0000.0000.0.0")
    assert isinstance(result, ToolError)
    assert "not found" in result.error.lower() or "no property" in result.error.lower()


@pytest.mark.skip(reason="Requires fixture DB.")
def test_ownership_hides_physical_person_names() -> None:
    from cadastre_mcp.server import get_ownership_history
    records = get_ownership_history(SOFIA_TEST_IDENTIFIER)
    for r in records:
        if r.subject_type == OwnerType.PHYSICAL:
            assert r.display_name is None, (
                "Physical person display_name must never be surfaced"
            )
