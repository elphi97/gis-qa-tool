import sys
import os

# IMPORTANT : This must be before importing local modules (geometry_check, db) -
# otherwise Python will not find the modules in src/
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import pytest
from geometry_check import run_geometry_check
from db import get_connection



sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))



def test_geometry_check_finds_invalid_geometry(db_cursor):
    cur, conn = db_cursor

    run_id = run_geometry_check(cur, conn)

    cur.execute("SELECT COUNT(*) FROM qa_results WHERE run_id = %s;", (run_id,))
    count = cur.fetchone()[0]

    assert count == 2, f"Expected 2 invalid geometries, found {count}"
