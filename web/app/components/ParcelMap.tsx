import type { ParcelGeometry } from "@/app/lib/types";

interface Props {
  parcels: ParcelGeometry[];
}

/**
 * Schematic parcel-and-neighbours map. The polygon geometry is illustrative,
 * not a real cartographic render — Phase 2 will replace this with a QGIS-
 * generated PNG or a vector tile for the real property centroid.
 */
export function ParcelMap({ parcels }: Props) {
  return (
    <svg
      viewBox="0 0 420 280"
      role="img"
      aria-label="Схематична карта на парцела и съседите"
      className="w-full rounded-[5px] border border-rule-hair bg-canvas"
    >
      {parcels.map((pc, i) => (
        <polygon
          key={i}
          points={pc.pts}
          fill={pc.fill}
          stroke={pc.stroke}
          strokeWidth={pc.sw}
        />
      ))}
      <text
        x={163}
        y={145}
        className="font-mono"
        style={{ fontSize: 11, fill: "#8C3220", fontWeight: 600 }}
      >
        вашият парцел
      </text>
    </svg>
  );
}
