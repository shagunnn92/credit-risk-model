# BI-ready CSV files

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
