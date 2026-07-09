# DD scoring model

The DD score is a composite 0–100 where **0 means "no flags detected"** and
**100 means "walk away, several serious red flags"**. It is deliberately
skewed toward false-positives (surface concerns for the user to investigate)
over false-negatives (silently approve a problematic property).

## Subscores

Each subscore is 0–100. The composite is a weighted average.

### 1. Ownership churn (weight 0.30)

Signal: how often the property has changed hands, relative to peers.

Compute:
- `holdings = len(ownership_history)` (transitions)
- `avg_holding_years = mean(end_date - start_date for closed intervals)`
- Rank `holdings` within the parent building and within a 500m district window
- Score = `100 * max(building_percentile, district_percentile)` for the top tail

Interpretation:
- Property that flipped 5+ times in 10 years, when the building average is 1: ~85
- Property held by same owner for 15 years: ~5

### 2. Current owner risk (weight 0.20)

Signal: what kind of subject currently owns it.

| Subject type | Base score | Adjustment |
|---|---|---|
| Physical, portfolio ≤ 2 | 5  | Likely resident owner |
| Physical, portfolio 3–10 | 25 | Casual landlord |
| Physical, portfolio 11+ | 60 | Investor pattern |
| Legal, portfolio ≤ 5 | 30 | Small firm |
| Legal, portfolio 6+ | 55 | Investment vehicle |
| Legal, name matches known developer | 70 | Development pipeline |
| State | 40 | Usually blocked from private sale |
| Municipal | 40 | Usually blocked from private sale |
| Mixed (co-owned) | 45 | Increases coordination risk |

### 3. Building health (weight 0.25)

Signal: is the whole building troubled?

Compute over sibling units in `get_building_context`:
- `pct_units_flipped_5yr` — share of units with ≥2 owner changes in last 5 years
- `pct_legal_owners` — share of units owned by legal entities
- `pct_state_municipal` — share of state/municipal-owned units
- `size_heterogeneity` — coefficient of variation of `area_m2`

Score:
- `pct_units_flipped_5yr > 0.30` → +40
- `pct_legal_owners > 0.40` → +20 (investor building)
- `pct_state_municipal > 0.20` → +30 (blocked-title risk in shared ownership)
- `size_heterogeneity > 0.7` → +20 (mixed dev, higher HOA disputes)

Cap at 100.

### 4. Neighbourhood context (weight 0.15)

Signal: what surrounds the property?

Query `nearby_properties(radius_m=200)` and compute:
- `pct_industrial_or_commercial` — negative for residential DD
- `pct_state_municipal` — often means green/park (positive) or unresolved (negative)
- `owner_diversity` — Shannon entropy over `subject_hash` counts; low diversity = one dominant owner nearby (concerning)

Score = weighted sum, capped at 100.

### 5. Data quality (weight 0.10)

Signal: how confident are we in the score at all?

- `ownership_records_count < 2` → +40 (thin history)
- `geometry_missing` → +30 (can't verify neighbourhood)
- `address_missing` → +20 (harder to physically visit)

Purpose: surface when the score itself should be taken with skepticism.

## Composite

```
score = round(
      0.30 * churn
    + 0.20 * owner_risk
    + 0.25 * building_health
    + 0.15 * neighbourhood
    + 0.10 * data_quality
)
```

## Colour bands (for the report)

- **0–20**   🟢  No flags detected. Standard due diligence still applies.
- **21–40**  🟡  Minor concerns. Worth a second look at the highlighted subscores.
- **41–65**  🟠  Significant flags. Involve a lawyer before signing anything.
- **66–100** 🔴  Serious flags. Reconsider unless you have specific reasons.
