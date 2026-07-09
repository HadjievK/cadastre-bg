// Shared shapes used across screens.
// When the real backend arrives (cadastre-mcp HTTP wrapper), the API responses
// will match these shapes so the frontend needs no rewrites.

export type Mode = "buyer" | "broker";

export type OwnerType =
  | "physical"
  | "legal"
  | "state"
  | "municipal"
  | "mixed"
  | "unknown";

export interface OwnerRecord {
  period: string;
  name: string;             // Always masked for physical persons.
  type: string;             // Human-readable type + role, e.g. "Юридическо лице (строител)"
  doc: string;              // Document type
  hash: string;             // Opaque subject hash, shown only in broker mode
}

export interface BuildingHealth {
  units: number;            // Total recorded units
  jur: string;              // % owned by legal entities, human-formatted e.g. "22%"
  state: string;            // % state or municipal
  churn: string;            // Average ownership changes per unit, e.g. "2.4"
  note: string;
}

export interface NearbyStat {
  label: string;
  val: string;              // "%" string used as text and as CSS width
  color: string;            // Fill colour for the bar
}

export interface Flag {
  tag: "OK" | "!" | "!!";
  color: string;
  bg: string;
  text: string;
}

export interface ParcelGeometry {
  pts: string;              // SVG polygon points string
  fill: string;
  stroke: string;
  sw: string;               // Stroke width
}

export interface Property {
  id: string;
  addr: string;
  area: string;
  built: string;
  floor: string;
  use: string;
  floorTag: string;
  thumbBg: string;
  score: number;            // 0–100
  churn: string;
  churnNote: string;
  owners: OwnerRecord[];
  building: BuildingHealth;
  nearby: NearbyStat[];
  nearbyNote: string;
  flags: Flag[];
  parcels: ParcelGeometry[];
}

export type Screen = "search" | "analyzing" | "report";
