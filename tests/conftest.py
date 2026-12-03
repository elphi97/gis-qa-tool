import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import pytest
from db import get_connection

@pytest.fixture
def db_cursor():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("DELETE FROM qa_results;")
    cur.execute("DELETE FROM qa_runs;")

    cur.execute("DELETE FROM test_parcels;")
    cur.execute("""

        INSERT INTO test_parcels (parcel_name, geom) VALUES
            ('valid', ST_GeomFromText('POLYGON((0 0, 10 0, 10 10, 0 10, 0 0))', 2180)),
            ('broken', ST_GeomFromText('POLYGON((0 20, 10 30, 0 30, 10 20, 0 20))', 2180)),
            ('invalid', ST_GeomFromText('POLYGON((0 40, 10 50, 0 50, 10 40, 0 40))', 2180)),
            ('duplicate', ST_GeomFromText('POLYGON((0 0, 10 0, 10 10, 0 10, 0 0))', 2180)),
            ('overlapping', ST_GeomFromText('POLYGON((5 5, 15 5, 15 15, 5 15, 5 5))', 2180))
            
    """)
    conn.commit()

    yield cur, conn  # testing code will run here

    # TEARDOWN: Clean up the database after the test
    cur.execute("DELETE FROM test_parcels;")
    cur.execute("DELETE FROM qa_results;")
    cur.execute("DELETE FROM qa_runs;")
    conn.commit()
    cur.close()
    conn.close()