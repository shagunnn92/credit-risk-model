"""Export aggregate, dashboard-ready CSVs from the saved SQL questions."""

from pathlib import Path
import sqlite3
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.build_sqlite import DEFAULT_DB, build_database

SQL_DIR = ROOT / "sql"
OUTPUT_DIR = ROOT / "outputs" / "bi_ready"
QUERY_DIR = OUTPUT_DIR / "query_results"


def export_dashboard_csvs(db_path=DEFAULT_DB, sql_dir=SQL_DIR, output_dir=OUTPUT_DIR):
    """Run each documented SQL query and write BI-friendly aggregate extracts."""
    if not Path(db_path).exists():
        build_database(db_path)

    output_dir = Path(output_dir)
    query_dir = output_dir / "query_results"
    query_dir.mkdir(parents=True, exist_ok=True)
    results = {}
    with sqlite3.connect(db_path) as connection:
        for query_path in sorted(Path(sql_dir).glob("*.sql")):
            result = pd.read_sql_query(query_path.read_text(encoding="utf-8"), connection)
            results[query_path.stem] = result
            result.to_csv(query_dir / f"{query_path.stem}.csv", index=False)

    if len(results) != 8:
        raise RuntimeError(f"Expected 8 SQL queries, found {len(results)}")

    segments = results["06_default_by_kmeans_segment"].copy()
    segments["default_rate_pct"] = (segments.pop("default_rate") * 100).round(4)
    segments.to_csv(output_dir / "segment_summary.csv", index=False)

    monthly = results["05_monthly_bill_and_delay_window"].copy()
    monthly["delayed_payment_share_pct"] = (monthly.pop("delayed_payment_share") * 100).round(4)
    monthly.to_csv(output_dir / "monthly_trends.csv", index=False)

    note = """# BI-ready CSV files

All files here are aggregate results; none contains account-level records or direct identifiers. Rates in the dashboard-specific summary files are expressed as percentages from 0 to 100. The original query-result files retain SQL's fractional rates from 0 to 1.

| File | What it contains | Useful fields |
|---|---|---|
| `segment_summary.csv` | Held-out K-means segment counts and observed defaults | `segment`, `test_account_count`, `default_count`, `default_rate_pct` |
| `monthly_trends.csv` | Six historical statement-month bill and delay summaries | `month`, `average_bill_amount`, `change_from_prior_month`, `delayed_payment_share_pct`, `bill_amount_rank` |
| `query_results/01_default_by_age_band.csv` | Default rate by age band | `age_band`, `account_count`, `default_count`, `default_rate` |
| `query_results/02_default_by_education_code.csv` | Default rate by source education code | `education_code`, `account_count`, `default_count`, `default_rate` |
| `query_results/03_default_by_marital_status_code.csv` | Default rate by source marital-status code | `marital_status_code`, `account_count`, `default_count`, `default_rate` |
| `query_results/04_default_by_utilisation_and_delay.csv` | Default rates by utilization band and delayed-month count | `utilisation_band`, `delayed_months`, `account_count`, `default_count`, `default_rate` |
| `query_results/05_monthly_bill_and_delay_window.csv` | Original SQL monthly trend with change, late-payment share, and bill ranking | `month`, `average_bill_amount`, `change_from_prior_month`, `delayed_payment_share`, `bill_amount_rank` |
| `query_results/06_default_by_kmeans_segment.csv` | Held-out segment results with fractional rate | `segment`, `test_account_count`, `default_count`, `default_rate` |
| `query_results/07_default_by_credit_limit_band.csv` | Default rate by historical credit-limit band | `credit_limit_band`, `account_count`, `default_count`, `default_rate` |
| `query_results/08_default_by_delayed_month_count.csv` | Default rate by number of positive repayment-status fields | `delayed_months`, `account_count`, `default_count`, `default_rate` |

The period covers the historical UCI 2005 cohort only. Segment results use the fixed held-out split; cluster numbers are arbitrary. These files are descriptive and do not demonstrate causation or current portfolio performance.
"""
    (output_dir / "README.md").write_text(note, encoding="utf-8")
    return results


def main():
    results = export_dashboard_csvs()
    print(f"Exported {len(results)} SQL result CSVs to {QUERY_DIR}")
    print(f"Created {OUTPUT_DIR / 'segment_summary.csv'} and {OUTPUT_DIR / 'monthly_trends.csv'}")
    print(f"Added file guide: {OUTPUT_DIR / 'README.md'}")


if __name__ == "__main__":
    main()
