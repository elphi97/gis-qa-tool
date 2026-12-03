import sys
import os

# IMPORTANT : This must be before importing local modules (geometry_check, db) -
# otherwise Python will not find the modules in src/
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import pytest
from overlap_check import run_overlap_check
from db import get_connection

def test_overlap_check_finds_overlapping_geometries(db_cursor):
    cur, conn = db_cursor

    run_id = run_overlap_check(cur, conn)

    cur.execute("SELECT COUNT(*) FROM qa_results WHERE run_id = %s;", (run_id,))
    count = cur.fetchone()[0]

    assert count == 4, f"Expected 4 result rows (2 overlapping pairs), found {count}"
