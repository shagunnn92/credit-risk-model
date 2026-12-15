"""Fetch, clean, split, and load the public cohort into a local SQLite database."""

from pathlib import Path
import sys
import sqlite3

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from credit_risk import load_data, prepare_data, evaluate_models, add_segments

DEFAULT_DB = PROJECT_ROOT / "outputs" / "credit_risk.sqlite"


def write_cleaned_database(db_path, features, target, test_indices, segment_labels):
    """Write already-cleaned rows, target, split marker, and held-out cluster labels.

    ``record_id`` is a reproducible row number in the cleaned extract, not a source
    customer identifier. Segment labels are populated only for test-set rows.
    This small function is also used by offline SQL/pandas tests.
    """
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    frame = features.reset_index(drop=True).copy()
    frame.columns = [str(column).lower() for column in frame.columns]
    frame.insert(0, "record_id", np.arange(len(frame), dtype=int))
    frame["default_flag"] = np.asarray(target, dtype=int)
    frame["is_test"] = 0
    frame["is_test"] = frame["is_test"].astype(int)
    frame.loc[list(test_indices), "is_test"] = 1
    frame["segment"] = np.nan
    frame.loc[list(test_indices), "segment"] = np.asarray(segment_labels, dtype=float)

    with sqlite3.connect(db_path) as connection:
        frame.to_sql("customers", connection, if_exists="replace", index=False)
        connection.execute("CREATE INDEX IF NOT EXISTS idx_customers_age ON customers(age)")
        connection.execute("CREATE INDEX IF NOT EXISTS idx_customers_test_segment ON customers(is_test, segment)")
    return len(frame)


def build_database(db_path=DEFAULT_DB):
    """Run the project's existing cleaner and clustering, then rebuild SQLite."""
    raw = load_data()
    features, target, _ = prepare_data(raw)
    metrics, _, split = evaluate_models(features, target)
    # Match the project's existing K-means setup. Only test rows receive labels.
    segments = add_segments(features, target, split)
    row_count = write_cleaned_database(
        db_path,
        features,
        target,
        split["test_idx"],
        segments["segment"].to_numpy(),
    )
    return row_count, metrics, len(split["test_idx"])


def main():
    row_count, metrics, test_count = build_database()
    print(f"SQLite database rebuilt: {DEFAULT_DB}")
    print(f"Cleaned accounts loaded: {row_count:,}; held-out rows with segment labels: {test_count:,}")
    for model_name, values in metrics.items():
        print(f"{model_name}: AUC={values['auc']:.4f}, KS={values['ks']:.4f}")


if __name__ == "__main__":
    main()
