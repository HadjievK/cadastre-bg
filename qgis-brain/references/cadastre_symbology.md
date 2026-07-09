# Cadastre symbology recipes

Standard colour-and-style choices for visualising Bulgarian cadastre data.
Consistent across DD reports so the reader learns the visual vocabulary once.

## Recipe 1 — Colour by owner type (categorised)

Use when the map's job is to show ownership composition of a neighbourhood.

| Owner type | Fill | Outline | Notes |
|---|---|---|---|
| physical | `#4A90E2` (soft blue) | 0.2mm dark blue | Residents |
| legal | `#F5A623` (amber) | 0.2mm dark amber | Firms / investors |
| state | `#7B7B7B` (slate) | 0.3mm black | Държавна |
| municipal | `#9B9B9B` (light slate) | 0.3mm black | Общинска |
| unknown | `#E0E0E0` | 0.2mm grey | Missing owner data |

```python
from qgis.core import (
    QgsCategorizedSymbolRenderer,
    QgsFillSymbol,
    QgsRendererCategory,
    QgsSymbol,
)

categories = []
for owner_type, fill in [
    ("physical",  "#4A90E2"),
    ("legal",     "#F5A623"),
    ("state",     "#7B7B7B"),
    ("municipal", "#9B9B9B"),
    ("unknown",   "#E0E0E0"),
]:
    symbol = QgsFillSymbol.createSimple({
        "color": fill,
        "outline_color": "black",
        "outline_width": "0.2",
    })
    categories.append(QgsRendererCategory(owner_type, symbol, owner_type))

renderer = QgsCategorizedSymbolRenderer("current_owner_type", categories)
layer.setRenderer(renderer)
layer.triggerRepaint()
```

## Recipe 2 — Choropleth by churn score (graduated)

Use when the map's job is to show which properties are volatile.

Five natural-breaks classes over `churn_score` (0–100):

| Range | Fill |
|---|---|
| 0–20 | `#E8F5E9` (very pale green) |
| 21–40 | `#A5D6A7` (light green) |
| 41–60 | `#FFF59D` (light amber) |
| 61–80 | `#FF8A65` (orange) |
| 81–100 | `#C62828` (deep red) |

```python
from qgis.core import (
    QgsGraduatedSymbolRenderer,
    QgsClassificationRange,
    QgsFillSymbol,
    QgsRendererRange,
)

ranges = [
    (0,   20,  "#E8F5E9", "низкая (0–20)"),
    (21,  40,  "#A5D6A7", "минимална (21–40)"),
    (41,  60,  "#FFF59D", "умерена (41–60)"),
    (61,  80,  "#FF8A65", "висока (61–80)"),
    (81, 100,  "#C62828", "критична (81–100)"),
]

renderer_ranges = []
for low, high, colour, label in ranges:
    symbol = QgsFillSymbol.createSimple({"color": colour, "outline_color": "black", "outline_width": "0.15"})
    renderer_ranges.append(QgsRendererRange(low, high, symbol, label))

renderer = QgsGraduatedSymbolRenderer("churn_score", renderer_ranges)
layer.setRenderer(renderer)
layer.triggerRepaint()
```

## Recipe 3 — Highlight the target property

Use on the top layer when the map has a specific subject property.

```python
from qgis.core import QgsFillSymbol

highlight_symbol = QgsFillSymbol.createSimple({
    "color": "255,255,0,180",       # semi-transparent yellow
    "outline_color": "#000000",
    "outline_width": "0.8",
    "outline_style": "solid",
})
# apply as single-symbol renderer on the highlight layer
```

Add a label at the centroid:

```python
from qgis.core import QgsPalLayerSettings, QgsTextFormat, QgsVectorLayerSimpleLabeling

label_settings = QgsPalLayerSettings()
label_settings.fieldName = "identifier"
label_settings.placement = QgsPalLayerSettings.OverPoint
text_format = QgsTextFormat()
text_format.setSize(10)
label_settings.setFormat(text_format)

layer.setLabeling(QgsVectorLayerSimpleLabeling(label_settings))
layer.setLabelsEnabled(True)
```

## Recipe 4 — Basemap layering order

For the cartographic annex in DD reports, use this z-order from bottom to top:

1. OSM basemap (from XYZ tile source or QuickMapServices plugin)
2. Parcel boundaries (outline only, no fill, 0.15mm grey)
3. Building footprints (categorised by owner type, Recipe 1)
4. Target property highlight (Recipe 3)
5. Text labels (only for the target)
