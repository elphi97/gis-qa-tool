from db import get_connection, get_rule_id, start_run, finish_run


def run_overlap_check(cur, conn):

    run_id = start_run(cur, 'test_parcels', 'manual')
    conn.commit()

    rule_id = get_rule_id(cur, 'overlap_checker')

    cur.execute("""
        SELECT a.parcel_id, b.parcel_id
        FROM test_parcels a
        JOIN test_parcels b ON ST_Overlaps(a.geom, b.geom)
        WHERE a.parcel_id < b.parcel_id
            AND ST_IsValid(a.geom) AND ST_IsValid(b.geom) 
        ;
    """)
    overlapping_pairs = cur.fetchall()

    for pair in overlapping_pairs:
        id_a, id_b = pair[0], pair[1]

        cur.execute("""
            INSERT INTO qa_results (run_id, rule_id, feature_id, detail)
            VALUES (%s, %s, %s, %s);
        """, (run_id, rule_id, id_a, f"Overlaps with parcel_id {id_b}"))

        cur.execute("""
            INSERT INTO qa_results (run_id, rule_id, feature_id, detail)
            VALUES (%s, %s, %s, %s);
        """, (run_id, rule_id, id_b, f"Overlaps with parcel_id {id_a}"))

    finish_run(cur, run_id)
    conn.commit()

    print(f"Run {run_id} finished. Found {len(overlapping_pairs)} overlapping pairs "
          f"({len(overlapping_pairs) * 2} result rows).")
    return run_id

if __name__ == "__main__":
    _conn = get_connection()
    _cur = _conn.cursor()
    run_overlap_check(_cur, _conn)
    _cur.close()
    _conn.close()
