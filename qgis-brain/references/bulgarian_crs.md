# Bulgarian CRS handling

## The CRSs that matter

| EPSG | Name | Use for |
|---|---|---|
| **7801** | BGS2005 / UTM Zone 35N | **Analysis** — buffers, distances, areas |
| **4326** | WGS84 | Storage, GeoJSON exchange, GPS coordinates |
| **3857** | Web Mercator | Web tile display (Leaflet, Mapbox basemaps) |
| 32635 | WGS84 / UTM 35N | Interop fallback if BGS2005 unavailable |
| 2320, 2321 | BGS 1950 | Legacy — do not use for new work |

**BGS2005 (EPSG:7801) is the current official Bulgarian coordinate system.**
The switch from the older BGS 1950 / Zone 34/35 happened around 2010.
Any KAIS SHP export from 2010 onward should be BGS2005.

## Set project CRS

```python
from qgis.core import QgsProject, QgsCoordinateReferenceSystem

QgsProject.instance().setCrs(QgsCoordinateReferenceSystem("EPSG:7801"))
```

## Reproject a loaded layer

Save a copy in the target CRS — do not rely on on-the-fly reprojection for
analysis:

```python
from qgis.core import QgsVectorFileWriter, QgsCoordinateTransformContext

src_layer = QgsProject.instance().mapLayersByName("sofia_parcels")[0]
target_crs = QgsCoordinateReferenceSystem("EPSG:7801")

options = QgsVectorFileWriter.SaveVectorOptions()
options.driverName = "GPKG"
options.destinationCrs = target_crs
options.ct = QgsCoordinateTransform(src_layer.crs(), target_crs, QgsProject.instance())

QgsVectorFileWriter.writeAsVectorFormatV3(
    src_layer,
    "/tmp/sofia_parcels_bgs2005.gpkg",
    QgsCoordinateTransformContext(),
    options,
)
```

## Overriding a broken PRJ file

Some KAIS SHP archives arrive with a PRJ that misidentifies the CRS —
symptom: layer displays somewhere in Africa or Antarctica. Fix by
overriding at load time:

```python
from qgis.core import QgsVectorLayer, QgsCoordinateReferenceSystem

layer = QgsVectorLayer("/path/to/parcels.shp", "sofia_parcels", "ogr")
if not layer.isValid():
    raise RuntimeError("SHP failed to load")

# If PRJ is missing or wrong, force the CRS. This does NOT reproject —
# it declares "the coordinates in this file are actually in EPSG:7801".
layer.setCrs(QgsCoordinateReferenceSystem("EPSG:7801"))

QgsProject.instance().addMapLayer(layer)
```

**Verify** before proceeding: `layer.extent()` should return coordinates
in the ~200,000–900,000 range for BGS2005 UTM (metres from central meridian
27° E). If you see values under 100 or over 1e7, something is off.

## Distance computation — the safe pattern

Always compute distances in a projected CRS with metre units:

```python
from qgis.core import QgsGeometry, QgsPointXY, QgsCoordinateTransform, QgsProject

# Anchor point in WGS84
anchor_4326 = QgsPointXY(23.3219, 42.6977)  # Sofia city centre

# Transform to BGS2005 for metric distance
xform = QgsCoordinateTransform(
    QgsCoordinateReferenceSystem("EPSG:4326"),
    QgsCoordinateReferenceSystem("EPSG:7801"),
    QgsProject.instance(),
)
anchor_7801 = xform.transform(anchor_4326)

# Now any distance from feature_geom (also in 7801) is in metres
distance_m = feature_geom.distance(QgsGeometry.fromPointXY(anchor_7801))
```

## References

- QGIS user manual, CRS chapter:
  `https://docs.qgis.org/3.44/en/docs/user_manual/working_with_projections/index.html`
- PyQGIS cookbook, CRS section:
  `https://docs.qgis.org/3.44/en/docs/pyqgis_developer_cookbook/crs.html`
