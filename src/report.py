import csv
from db import get_connection
import os

SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_OUTPUT = os.path.join(SCRIPTS_DIR, "../docs/qa_report.csv")

def generate_report(output_path=DEFAULT_OUTPUT):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT r.result_id, r.run_id, qr.rule_name, qr.severity,
            r.feature_id, r.detail, r.created_at
        FROM qa_results r
        JOIN qa_rules qr ON r.rule_id = qr.rule_id
        ORDER BY r.run_id, r.feature_id;
    """)

    rows = cur.fetchall()

    column_names = [desc[0] for desc in cur.description]

    with open(output_path, mode='w', newline='', encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(column_names)
        writer.writerows(rows)

    print(f"Report written to {output_path} ({len(rows)} rows).")

    cur.close()
    conn.close()

if __name__ == "__main__":
    generate_report()