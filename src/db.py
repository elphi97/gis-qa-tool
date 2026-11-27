import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
    )
    return conn


def get_rule_id(cur, rule_name):
    cur.execute(
        "SELECT rule_id FROM qa_rules WHERE rule_name = %s;", (rule_name,))
    result = cur.fetchone()
    if result is None:
        raise ValueError(f"Rule '{rule_name}' not found in qa_rules")
    return result[0]


def start_run(cur, layer_name, triggered_by='manual'):
    cur.execute("""
    INSERT INTO qa_runs (layer_name, status, triggered_by)
    VALUES (%s, %s, %s)
    RETURNING run_id;
    """, (layer_name, 'running', triggered_by))
    return cur.fetchone()[0]


def finish_run(cur, run_id):
    cur.execute("""
    UPDATE qa_runs
    SET finished_at = now(), status='success'
    WHERE run_id = %s;
    """, (run_id,))


if __name__ == "__main__":
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT version();")
    result = cur.fetchone()
    print(result)
    cur.close()
    conn.close()
