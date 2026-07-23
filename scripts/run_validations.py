"""
Run all SQL validation scripts in sql/validation/ against Postgres and
report a pass/fail summary. Each script should return zero rows to pass -
any row returned is treated as a violation.

Usage:
    python scripts/run_validations.py
"""

import os
import sys
from pathlib import Path

import psycopg2

DB_CONFIG = dict(
    host=os.environ.get("DB_HOST", "localhost"),
    port=5432,
    dbname="contact_center",
    user="dataeng",
    password="dataeng",
)

VALIDATION_DIR = Path("sql/validation")


def run_validation_file(cur, filepath):
    sql = filepath.read_text()
    cur.execute(sql)
    try:
        rows = cur.fetchall()
    except psycopg2.ProgrammingError:
        # statement returned no result set at all
        rows = []
    return rows


def main():
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()

    sql_files = sorted(VALIDATION_DIR.glob("*.sql"))
    if not sql_files:
        print(f"No SQL files found in {VALIDATION_DIR}")
        sys.exit(1)

    results = []
    for filepath in sql_files:
        print(f"Running {filepath.name} ...")
        try:
            rows = run_validation_file(cur, filepath)
            passed = len(rows) == 0
            results.append((filepath.name, passed, len(rows)))
            status = "PASS" if passed else f"FAIL ({len(rows)} violation rows)"
            print(f"  -> {status}")
            if not passed:
                # show up to 5 sample violation rows for quick triage
                for row in rows[:5]:
                    print(f"     sample: {row}")
                if len(rows) > 5:
                    print(f"     ... and {len(rows) - 5} more")
        except Exception as e:
            conn.rollback()
            results.append((filepath.name, False, -1))
            print(f"  -> ERROR: {e}")

    cur.close()
    conn.close()

    print("\n" + "=" * 60)
    print("VALIDATION SUMMARY")
    print("=" * 60)
    all_passed = True
    for name, passed, count in results:
        status = "PASS" if passed else "FAIL"
        if not passed:
            all_passed = False
        print(f"  [{status}] {name}" + (f" ({count} rows)" if count > 0 else ""))
    print("=" * 60)

    if not all_passed:
        print("One or more validations FAILED.")
        sys.exit(1)
    else:
        print("All validations PASSED.")


if __name__ == "__main__":
    main()