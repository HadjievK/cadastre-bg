# PyQGIS snippets

Copy-adapt library. Each snippet is self-contained and version-anchored to
QGIS 3.44. Use via `qgis-mcp.execute_code`.

## Load a vector layer

```python
from qgis.core import QgsVectorLayer, QgsProject

layer = QgsVectorLayer("/path/to/parcels.geojson", "sofia_parcels", "ogr")
if not layer.isValid():
    raise RuntimeError(f"failed to load: {layer.error().message()}")
QgsProject.instance().addMapLayer(layer)
```

For a Shapefile, use `.shp` and ensure the sidecar files (`.shx`, `.dbf`,
`.prj`, `.cpg`) are in the same directory.

## Buffer around a feature

```python
from qgis import processing

# 200-metre buffer; input CRS must be metric (EPSG:7801 for Bulgaria).
result = processing.run("native:buffer", {
    "INPUT": layer,
    "DISTANCE": 200,
    "SEGMENTS": 24,
    "END_CAP_STYLE": 0,   # round
    "JOIN_STYLE": 0,      # round
    "MITER_LIMIT": 2,
    "DISSOLVE": False,
    "OUTPUT": "memory:buffer",
})
buffer_layer = result["OUTPUT"]
QgsProject.instance().addMapLayer(buffer_layer)
```

## Extract features by attribute

```python
from qgis import processing

result = processing.run("native:extractbyattribute", {
    "INPUT": layer,
    "FIELD": "current_owner_type",
    "OPERATOR": 0,           # 0 = equals
    "VALUE": "legal",
    "OUTPUT": "memory:legal_owned",
})
```

## Spatial intersection

```python
from qgis import processing

result = processing.run("native:intersection", {
    "INPUT": target_property_layer,
    "OVERLAY": nearby_parcels_layer,
    "OUTPUT": "memory:intersections",
})
```

## Centroid of every feature

```python
from qgis import processing

result = processing.run("native:centroids", {
    "INPUT": layer,
    "ALL_PARTS": False,
    "OUTPUT": "memory:centroids",
})
```

## Iterate features and compute a derived field

```python
from qgis.core import QgsField
from qgis.PyQt.QtCore import QVariant

layer.startEditing()
layer.dataProvider().addAttributes([QgsField("area_ha", QVariant.Double)])
layer.updateFields()

idx = layer.fields().indexOf("area_ha")
for feat in layer.getFeatures():
    layer.changeAttributeValue(feat.id(), idx, feat.geometry().area() / 10_000)
layer.commitChanges()
```

Reminder: for the area to be in m² (and this in hectares) the layer must be
in a metric CRS. Reproject first if needed.

## Save layer to disk

```python
from qgis.core import QgsVectorFileWriter, QgsCoordinateTransformContext

options = QgsVectorFileWriter.SaveVectorOptions()
options.driverName = "GeoJSON"

QgsVectorFileWriter.writeAsVectorFormatV3(
    layer,
    "/tmp/sofia_parcels_annotated.geojson",
    QgsCoordinateTransformContext(),
    options,
)
```

## Create a print layout and export PNG

```python
from qgis.core import (
    QgsLayoutExporter,
    QgsPrintLayout,
    QgsLayoutItemMap,
    QgsLayoutSize,
    QgsUnitTypes,
    QgsProject,
    QgsRectangle,
)

project = QgsProject.instance()
layout = QgsPrintLayout(project)
layout.initializeDefaults()
layout.setName("dd_annex")
project.layoutManager().addLayout(layout)

# A single map item filling most of the page
map_item = QgsLayoutItemMap(layout)
map_item.setRect(20, 20, 200, 200)
map_item.setExtent(target_extent_bgs2005)   # QgsRectangle in the project CRS
layout.addLayoutItem(map_item)
map_item.attemptResize(QgsLayoutSize(240, 180, QgsUnitTypes.LayoutMillimeters))
map_item.attemptMove(map_item.positionWithUnits())

exporter = QgsLayoutExporter(layout)
result = exporter.exportToImage(
    "/tmp/dd_annex.png",
    QgsLayoutExporter.ImageExportSettings(),
)
if result != QgsLayoutExporter.Success:
    raise RuntimeError(f"layout export failed: {result}")
```

## Set an extent from a feature's bounding box + margin

```python
from qgis.core import QgsRectangle

feat = next(target_layer.getFeatures())
bbox: QgsRectangle = feat.geometry().boundingBox()
bbox.grow(100)  # 100-unit margin (metres in EPSG:7801)
map_item.setExtent(bbox)
```

## Add an XYZ tile basemap (OSM)

```python
osm_url = "type=xyz&url=https://tile.openstreetmap.org/{z}/{x}/{y}.png&zmax=19&zmin=0"
basemap = QgsRasterLayer(osm_url, "OSM", "wms")
QgsProject.instance().addMapLayer(basemap)
```

Move it to the bottom of the layer tree so it renders below vectors:

```python
root = QgsProject.instance().layerTreeRoot()
node = root.findLayer(basemap.id())
root.insertChildNode(-1, node.clone())
root.removeChildNode(node)
```
