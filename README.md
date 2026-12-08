# GIS Data Quality Assurance Tool

A PostgreSQL/PostGIS + Python tool that automatically detects common data quality issues
in spatial layers — invalid geometries, duplicate features, and overlapping polygons —
and logs the results for review. Includes an additional variant using Esri's `arcpy` for
comparison with ArcGIS Desktop/Pro workflows.

## Why this project

Spatial datasets (parcels, boundaries, infrastructure layers) frequently contain errors
introduced during digitization, data migration, or editing: self-intersecting polygons,
duplicated features, overlapping boundaries. Catching these early — rather than during
analysis or production use — is a core responsibility in GIS data management. This project
automates that check as a repeatable, auditable process rather than manual inspection.

## Architecture

- **Database**: PostgreSQL + PostGIS (schema below)
- **Rules engine**: Python (`psycopg2`) — three independent rules, each logging its own run
- **Orchestrator**: runs all rules against a shared connection
- **Reporting**: exports results to CSV
- **Tests**: `pytest` suite with isolated fixtures (setup/teardown per test)
- **Esri variant**: equivalent geometry check using `arcpy.management.CheckGeometry`

## Database schema


```mermaid
erDiagram
    QA_RULES ||--o{ QA_RESULTS : "defines"
    QA_RUNS ||--o{ QA_RESULTS : "produces"

    QA_RULES {
        int rule_id PK
        varchar rule_name UK
        varchar description
        varchar severity
        varchar target_layer
    }

    QA_RUNS {
        int run_id PK
        varchar layer_name
        timestamp started_at
        timestamp finished_at
        varchar status
        varchar triggered_by
    }

    QA_RESULTS {
        int result_id PK
        int run_id FK
        int rule_id FK
        varchar feature_id
        varchar detail
        timestamp created_at
    }
```

- `qa_rules` — dictionary of available checks
- `qa_runs` — execution log (one row per rule run, with status and timing)
- `qa_results` — individual findings, linked to both the run and the rule that found them

## Rules implemented

| Rule | PostGIS function | Severity |
|---|---|---|
| Invalid geometry | `ST_IsValid` / `ST_IsValidReason` | error |
| Duplicate geometry | `ST_Equals` (self-join) | warning |
| Overlapping geometry | `ST_Overlaps` (self-join, pre-filtered by `ST_IsValid`) | warning |

## Setup

1. Create a PostgreSQL database with PostGIS enabled:
   ```sql
   CREATE DATABASE gis_qa;
   \c gis_qa
   CREATE EXTENSION postgis;
   ```
2. Run the schema: `sql/01_schema.sql`
3. Create a virtual environment and install dependencies:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```
4. Create a `.env` file (see `.env.example`) with your database credentials.

## Usage

Run all QA rules in one pass:
```bash
cd src
python run_all.py
```

Generate a CSV report of all findings:
```bash
python report.py
```

Run the test suite:
```bash
pytest tests/ -v
```

## Esri arcpy variant

`arcpy_variant/` contains an equivalent geometry check built on ArcGIS Pro's `arcpy`
instead of PostGIS, for comparison with Esri-based workflows (as required in many GIS
analyst/specialist roles). It must be run from an ArcGIS Pro Python environment
(`arcgispro-py3`), not the main project's virtual environment.

```bash
python arcpy_variant/create_test_data.py
python arcpy_variant/check_geometry_arcpy.py
```

### A notable finding

Testing the same self-intersecting polygon in both engines produced different results:
PostGIS's `ST_IsValid` correctly flagged it as invalid, while Esri's `arcpy.Polygon`
silently repaired it at construction time — splitting it into a valid multipart geometry
(confirmed via `isMultipart=True` and a halved area matching the two resulting triangles).
As a result, `CheckGeometry` reported zero errors on data that PostGIS flagged as broken.
This illustrates a real, practical difference between the GEOS geometry engine (PostGIS)
and Esri's geometry engine — worth knowing when migrating QA logic between the two
ecosystems.

## Possible extensions

- Additional rules (e.g. `ST_Contains` for topology checks, attribute completeness checks)
- Writing `arcpy` findings back into the same `qa_results` table for a unified report
- A simple dashboard (Streamlit) visualizing QA history over time