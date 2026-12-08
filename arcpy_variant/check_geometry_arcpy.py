import arcpy
import os

PROJECT_DIR = r"C:\LPA\Projects\gis-qa-tool\arcpy_variant"
gdb_path = os.path.join(PROJECT_DIR, "test_data.gdb")
fc_path = os.path.join(gdb_path, "test_parcels")
output_table = os.path.join(gdb_path, "geometry_errors")

# Build  a dictionary to map feature IDs to parcel names for better error reporting
id_to_name = {}
with arcpy.da.SearchCursor(fc_path, ["OID@", "parcel_name"]) as cursor:
    for oid, name in cursor:
        id_to_name[oid] = name

if arcpy.Exists(output_table):
    arcpy.management.Delete(output_table)

arcpy.management.CheckGeometry(
    in_features=fc_path,
    out_table=output_table
)

with arcpy.da.SearchCursor(output_table, ["FEATURE_ID", "PROBLEM"]) as cursor:
    error_count = 0
    for feature_id, problem in cursor:
        name = id_to_name.get(feature_id, "unknown")
        print(f"Feature {feature_id} ({name}): {problem}")
        error_count += 1

print(f"\nTotal geometry errors found: {error_count}")