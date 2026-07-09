// Score-to-visual mapping. Kept in one place so the report screen and any
// future scorecard on the search screen stay visually consistent.

export function scoreColor(score: number): string {
  if (score < 30) return "#7FA98F"; // low
  if (score < 55) return "#D9A23F"; // med
  return "#D96A4E";                 // high
}

export function scoreLabel(score: number): string {
  if (score < 30) return "Нисък риск";
  if (score < 55) return "Умерен риск";
  return "Повишен риск";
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
