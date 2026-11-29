from db import get_connection
from geometry_check import run_geometry_check
from duplicate_check import run_duplicate_check
from overlap_check import run_overlap_check


def run_all_checks():
    conn = get_connection()
    cur = conn.cursor()

    print("Starting full QA run...")
    run_geometry_check(cur, conn)
    run_duplicate_check(cur, conn)
    run_overlap_check(cur, conn)
    print("All check completed.")

    cur.close()
    conn.close()


if __name__ == "__main__":
    run_all_checks()
