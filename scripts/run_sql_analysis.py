"""Rebuild the database, run every saved SQL question, and export result CSVs."""

from pathlib import Path
import sqlite3
import sys

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.build_sqlite import DEFAULT_DB, build_database

SQL_DIR = PROJECT_ROOT / "sql"
RESULTS_DIR = PROJECT_ROOT / "outputs" / "sql_results"


def run_all_queries(db_path=DEFAULT_DB, sql_dir=SQL_DIR, results_dir=RESULTS_DIR):
    """Execute sorted .sql files and save each full result as a same-named CSV."""
    results_dir = Path(results_dir)
    results_dir.mkdir(parents=True, exist_ok=True)
    outputs = {}
    with sqlite3.connect(db_path) as connection:
        for query_path in sorted(Path(sql_dir).glob("*.sql")):
            query = query_path.read_text(encoding="utf-8")
            result = pd.read_sql_query(query, connection)
            output_path = results_dir / f"{query_path.stem}.csv"
            result.to_csv(output_path, index=False)
            outputs[query_path.stem] = result
            print(f"\n=== {query_path.name} ({len(result)} result rows) ===")
            print(result.to_string(index=False))
            print(f"Saved: {output_path}")
    if not outputs:
        raise RuntimeError(f"No .sql queries found in {SQL_DIR}")
    return outputs


def main():
    row_count, _, test_count = build_database()
    print(f"Rebuilt SQLite from {row_count:,} cleaned accounts ({test_count:,} held-out rows have segment labels).")
    run_all_queries()
    print(f"\nCompleted {len(list(SQL_DIR.glob('*.sql')))} queries; CSVs saved under {RESULTS_DIR}.")


if __name__ == "__main__":
    main()
