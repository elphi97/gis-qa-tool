from db import get_connection, get_rule_id, start_run, finish_run


def run_geometry_check():
    conn = get_connection()
    cur = conn.cursor()

    run_id = start_run(cur, 'test_parcels', 'manual')
    conn.commit()

    rule_id = get_rule_id(cur, 'duplicate_geometry_checker')

    cur.execute("""
        SELECT parcel_id, ST_IsValidReason(geom)
        FROM test_parcels
        WHERE NOT ST_IsValid(geom);
    """)
    invalid_rows = cur.fetchall()

    for row in invalid_rows:
        parcel_id, reason = row[0], row[1]
        cur.execute("""
            INSERT INTO qa_results (run_id, rule_id, feature_id, detail)
            VALUES (%s, %s, %s, %s);
        """, (run_id, rule_id, parcel_id, reason))

    finish_run(cur, run_id)
    conn.commit()

    cur.close()
    conn.close()

    print(f"Run {run_id} finished. Found {len(invalid_rows)} invalid geometries.")


if __name__ == "__main__":
    run_geometry_check()
