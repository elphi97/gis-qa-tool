import sys
import os

# IMPORTANT : This must be before importing local modules (geometry_check, db) -
# otherwise Python will not find the modules in src/
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import pytest
from duplicate_check import run_duplicate_check
from db import get_connection

def test_duplicate_check_finds_duplicate_geometries(db_cursor):
    cur, conn = db_cursor

    run_id = run_duplicate_check(cur, conn)

    cur.execute("SELECT COUNT(*) FROM qa_results WHERE run_id = %s;", (run_id,))
    count = cur.fetchone()[0]

    assert count == 2, f"Expected 2 result rows (1 duplicate pair), found {count}"
