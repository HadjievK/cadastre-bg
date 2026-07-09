// Score-to-visual mapping. Kept in one place so the report screen and any
// future scorecard on the search screen stay visually consistent.
//
// Bands mirror dd-property/references/scoring.md and the Python `_band`
// helper in dd-property/scripts/generate_report.py. If you tune the
// thresholds, update all three (or extract them into a shared config).
type Band = { max: number; color: string; label: string };

const SCORE_BANDS: readonly Band[] = [
  { max: 20,  color: "#7FA98F", label: "Няма отчетени флагове" },   // green
  { max: 40,  color: "#D9A23F", label: "Леки съмнения" },           // yellow
  { max: 65,  color: "#D96A4E", label: "Значителни флагове" },      // orange
  { max: 100, color: "#A63325", label: "Сериозни флагове" },        // red
];

function scoreBand(score: number): Band {
  return SCORE_BANDS.find((b) => score <= b.max) ?? SCORE_BANDS[SCORE_BANDS.length - 1];
}

export function scoreColor(score: number): string {
  return scoreBand(score).color;
}

export function scoreLabel(score: number): string {
  return scoreBand(score).label;
}

// The analyzing sequence: each step names a real cadastre-mcp tool call
// (or the final Claude synthesis). The tool names are shown when
// `showTools` is on — same content as the future backend will emit.
export const ANALYZING_STEPS = [
  { label: "Изтегляне на кадастрални данни",       tool: "cadastre-mcp › get_property" },
  { label: "История на собствеността",              tool: "cadastre-mcp › get_ownership_history" },
  { label: "Портфолио на собственика",              tool: "cadastre-mcp › get_owner_portfolio" },
  { label: "Контекст на сградата",                  tool: "cadastre-mcp › get_building_context" },
  { label: "Съседни имоти в 200 м",                 tool: "cadastre-mcp › nearby_properties" },
  { label: "Claude съставя доклада.",               tool: "claude › synthesis" },
] as const;

// Advance rate for the analyzing sequence, matching the prototype's feel.
export const STEP_INTERVAL_MS = 620;

// Format a Date as DD.MM.YYYY (Bulgarian convention).
export function formatBGDate(d: Date): string {
  const dd = String(d.getDate()).padStart(2, "0");
  const mm = String(d.getMonth() + 1).padStart(2, "0");
  return `${dd}.${mm}.${d.getFullYear()}`;
}
