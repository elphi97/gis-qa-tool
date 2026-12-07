import arcpy
import os

PROJECT_DIR = r"C:\LPA\Projects\gis-qa-tool\arcpy_variant"
gdb_path = os.path.join(PROJECT_DIR, "test_data.gdb")
# Create a new file geodatabase(if not exists)
if not arcpy.Exists(gdb_path):
    arcpy.management.CreateFileGDB(PROJECT_DIR, "test_data.gdb")

# Create a feature class for parcels
fc_path = os.path.join(gdb_path, "test_parcels")
if not arcpy.Exists(fc_path):
    arcpy.management.CreateFeatureclass(
        gdb_path, "test_parcels", "POLYGON", spatial_reference=arcpy.SpatialReference(2180)
    )

    arcpy.management.AddField(fc_path, "parcel_name", "TEXT", field_length=50)

# Insert test data with some invalid geometries

test_polygons = {
    "valid": [(0, 0), (10, 0), (10, 10), (0, 10), (0, 0)],
    "broken": [(0, 20), (10, 30), (0, 30), (10, 20), (0, 20)],
    "invalid": [(0, 40), (10, 50), (0, 50), (10, 40), (0, 40)],
    "duplicate": [(0, 0), (10, 0), (10, 10), (0, 10), (0, 0)],
    "overlapping": [(5, 5), (15, 5), (15, 15), (5, 15), (5, 5)],
}

with arcpy.da.InsertCursor(fc_path, ["parcel_name", "SHAPE@"]) as cursor:
    for name, coords in test_polygons.items():
        polygon = arcpy.Polygon(arcpy.Array(
            [arcpy.Point(x, y) for x, y in coords]))
        cursor.insertRow((name, polygon))

print(f"Test data created at {fc_path}")
