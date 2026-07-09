"""Helper for producing a DD report programmatically.

The skill's happy path runs Claude-in-the-loop and drives the MCP tools
turn-by-turn. This script exists for the batch case — running many properties
through the pipeline for validation or evaluation.

Usage:
    python scripts/generate_report.py \\
        --bundle bundles/68134_4082_5104_1_15.json \\
        --output reports/apartment_1.md
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any


# --- Data classes mirroring MCP outputs ---

@dataclass
class Subscore:
    value: float
    weight: float
    notes: list[str] = field(default_factory=list)


@dataclass
class ReportBundle:
    identifier: str
    property_data: dict[str, Any]
    ownership_history: list[dict[str, Any]]
    building_context: dict[str, Any]
    neighbourhood: list[dict[str, Any]]
    current_owner_portfolio: dict[str, list[dict[str, Any]]]


# --- Scoring (kept in Python so batch runs don't cost API tokens) ---

def score_churn(bundle: ReportBundle) -> Subscore:
    holdings = len(bundle.ownership_history)
    sibling_churn = [
        len(u.get("ownership_history", []))
        for u in bundle.building_context.get("units", [])
    ]
    if not sibling_churn:
        return Subscore(0, 0.30, ["No sibling data available."])
    peer_max = max(sibling_churn) or 1
    percentile = min(100.0, 100 * holdings / peer_max)
    return Subscore(percentile, 0.30, [
        f"{holdings} owner transitions; building peer max is {peer_max}."
    ])


def score_owner_risk(bundle: ReportBundle) -> Subscore:
    current = [r for r in bundle.ownership_history if r.get("end_date") is None]
    if not current:
        return Subscore(50, 0.20, ["No current owner on record."])
    scores = [
        _owner_score(
            r.get("subject_type", "unknown"),
            len(bundle.current_owner_portfolio.get(r["subject_hash"], [])),
        )
        for r in current
    ]
    return Subscore(max(scores), 0.20, [
        f"{len(current)} current owner(s); worst-owner score used."
    ])


def _owner_score(subject_type: str, portfolio_size: int) -> float:
    if subject_type == "physical":
        if portfolio_size <= 2:
            return 5
        if portfolio_size <= 10:
            return 25
        return 60
    if subject_type == "legal":
        return 30 if portfolio_size <= 5 else 55
    if subject_type in ("state", "municipal"):
        return 40
    return 45


def score_building_health(bundle: ReportBundle) -> Subscore:
    units = bundle.building_context.get("units", [])
    if not units:
        return Subscore(0, 0.25, ["No building context."])
    n = len(units)
    pct_flipped = sum(1 for u in units if len(u.get("ownership_history", [])) >= 2) / n
    pct_legal = _pct_current_owner_of_type(units, ("legal",))
    pct_public = _pct_current_owner_of_type(units, ("state", "municipal"))
    areas = [u.get("area_m2", 0) or 0 for u in units]
    cv = _cv(areas) if areas else 0.0
    # Rule table: (metric, threshold, points if metric > threshold). Tune by
    # editing one line; matches dd-property/references/scoring.md.
    rules = [
        (pct_flipped, 0.30, 40),
        (pct_legal,   0.40, 20),
        (pct_public,  0.20, 30),
        (cv,          0.70, 20),
    ]
    score = sum(pts for metric, thr, pts in rules if metric > thr)
    return Subscore(min(100, score), 0.25, [
        f"pct_flipped={pct_flipped:.0%}, pct_legal={pct_legal:.0%}, "
        f"pct_public={pct_public:.0%}."
    ])


def _pct_current_owner_of_type(
    units: list[dict[str, Any]], subject_types: tuple[str, ...]
) -> float:
    """Share of units whose *current* owner (end_date is None) is in `subject_types`."""
    if not units:
        return 0.0
    matching = sum(
        1
        for u in units
        if any(
            r.get("subject_type") in subject_types and r.get("end_date") is None
            for r in u.get("ownership_history", [])
        )
    )
    return matching / len(units)


def _cv(values: list[float]) -> float:
    if not values:
        return 0.0
    mean = sum(values) / len(values)
    if mean == 0:
        return 0.0
    var = sum((v - mean) ** 2 for v in values) / len(values)
    return math.sqrt(var) / mean


def score_neighbourhood(bundle: ReportBundle) -> Subscore:
    neighbours = bundle.neighbourhood
    if not neighbours:
        return Subscore(30, 0.15, ["No neighbourhood data."])
    commercial = sum(
        1 for p in neighbours
        if p.get("use_type") in ("commercial", "industrial")
    ) / len(neighbours)
    score = min(100, 100 * commercial * 1.5)
    return Subscore(score, 0.15, [
        f"{commercial:.0%} of nearby properties are commercial/industrial."
    ])


def score_data_quality(bundle: ReportBundle) -> Subscore:
    score = 0
    notes: list[str] = []
    if len(bundle.ownership_history) < 2:
        score += 40
        notes.append("Thin ownership history (<2 records).")
    if not bundle.property_data.get("lat"):
        score += 30
        notes.append("Property has no geometry.")
    if not bundle.property_data.get("address"):
        score += 20
        notes.append("Property has no address.")
    return Subscore(min(100, score), 0.10, notes)


def composite(subscores: dict[str, Subscore]) -> int:
    return round(sum(s.value * s.weight for s in subscores.values()))


# --- I/O ---

def load_bundle_from_json(path: Path) -> ReportBundle:
    raw = json.loads(path.read_text(encoding="utf-8"))
    return ReportBundle(**raw)


def render_markdown(bundle: ReportBundle, subscores: dict[str, Subscore], score: int) -> str:
    band = _band(score)
    header = (
        f"# DD доклад: {bundle.property_data.get('address', bundle.identifier)}\n\n"
        f"**Идентификатор:** `{bundle.identifier}`\n"
        f"**Дата на доклада:** {date.today().isoformat()}\n\n"
        f"## Общ score: **{score}/100** {band}\n\n"
    )
    body = "\n".join(
        f"- **{name}** ({s.weight:.0%}): {s.value:.0f}/100 — "
        f"{'; '.join(s.notes) or 'no notes'}"
        for name, s in subscores.items()
    )
    return header + body + "\n"


def _band(score: int) -> str:
    if score <= 20:
        return "🟢 No flags detected."
    if score <= 40:
        return "🟡 Minor concerns."
    if score <= 65:
        return "🟠 Significant flags."
    return "🔴 Serious flags."


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    bundle = load_bundle_from_json(args.bundle)
    subscores = {
        "Ownership churn": score_churn(bundle),
        "Owner risk": score_owner_risk(bundle),
        "Building health": score_building_health(bundle),
        "Neighbourhood": score_neighbourhood(bundle),
        "Data quality": score_data_quality(bundle),
    }
    score = composite(subscores)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(render_markdown(bundle, subscores, score), encoding="utf-8")
    print(f"Wrote {args.output} (score={score})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
