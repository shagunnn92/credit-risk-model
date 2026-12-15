"""Offline checks that compare the SQL results with pandas on identical rows."""

from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from scripts.build_sqlite import write_cleaned_database
from scripts.run_sql_analysis import run_all_queries


def sample_data():
    """Small transparent cohort with varied ages, codes, bills, delays, and labels."""
    frame = pd.DataFrame({
        "AGE": [22, 27, 32, 37, 42, 47, 53, 65],
        "EDUCATION": [1, 2, 3, 1, 2, 3, 4, 2],
        "MARRIAGE": [1, 2, 3, 1, 2, 3, 0, 2],
        "LIMIT_BAL": [20000, 50000, 90000, 120000, 180000, 250000, 400000, 600000],
        "PAY_0": [0, 1, 2, 0, -1, 3, 0, 1],
        "PAY_2": [0, 0, 1, 0, 1, 2, 0, 0],
        "PAY_3": [0, 0, 0, 0, 0, 1, 0, 2],
        "PAY_4": [0, 0, 0, 1, 0, 1, 0, 2],
        "PAY_5": [0, 0, 0, 0, 0, 1, 0, 1],
        "PAY_6": [0, 0, 0, 0, 0, 1, 0, 1],
        "BILL_AMT1": [1000, 8000, 12000, 20000, 15000, 40000, 30000, 80000],
        "BILL_AMT2": [900, 7500, 11000, 19000, 14500, 38000, 29000, 78000],
        "BILL_AMT3": [800, 7000, 10000, 18000, 14000, 36000, 28000, 76000],
        "BILL_AMT4": [700, 6500, 9000, 17000, 13500, 34000, 27000, 74000],
        "BILL_AMT5": [600, 6000, 8500, 16000, 13000, 32000, 26000, 72000],
        "BILL_AMT6": [500, 5500, 8000, 15000, 12500, 30000, 25000, 70000],
        "PAY_AMT1": [300, 1000, 1000, 1500, 2000, 1000, 2500, 2000],
        "PAY_AMT2": [300, 1000, 1000, 1500, 2000, 1000, 2500, 2000],
        "PAY_AMT3": [300, 1000, 1000, 1500, 2000, 1000, 2500, 2000],
        "PAY_AMT4": [300, 1000, 1000, 1500, 2000, 1000, 2500, 2000],
        "PAY_AMT5": [300, 1000, 1000, 1500, 2000, 1000, 2500, 2000],
        "PAY_AMT6": [300, 1000, 1000, 1500, 2000, 1000, 2500, 2000],
    })
    frame["AVG_BILL_AMT"] = frame[[f"BILL_AMT{i}" for i in range(1, 7)]].mean(axis=1)
    frame["AVG_PAY_AMT"] = frame[[f"PAY_AMT{i}" for i in range(1, 7)]].mean(axis=1)
    frame["CREDIT_UTILIZATION"] = frame["AVG_BILL_AMT"] / frame["LIMIT_BAL"]
    frame["DELINQUENT_MONTHS"] = (frame[["PAY_0", "PAY_2", "PAY_3", "PAY_4", "PAY_5", "PAY_6"]] > 0).sum(axis=1)
    target = pd.Series([0, 1, 0, 0, 1, 1, 0, 1], name="default_flag")
    return frame, target


class SqlAnalysisMatchesPandas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary_directory = tempfile.TemporaryDirectory()
        cls.db_path = Path(cls.temporary_directory.name) / "sample.sqlite"
        cls.output_path = Path(cls.temporary_directory.name) / "csv"
        cls.features, cls.target = sample_data()
        cls.test_indices = [0, 2, 4, 6, 7]
        cls.segment_labels = [0, 1, 1, 2, 3]
        write_cleaned_database(cls.db_path, cls.features, cls.target,
                               cls.test_indices, cls.segment_labels)
        cls.sql_results = run_all_queries(cls.db_path, PROJECT_ROOT / "sql", cls.output_path)

    @classmethod
    def tearDownClass(cls):
        cls.temporary_directory.cleanup()

    def test_age_education_and_marital_groups_match_pandas(self):
        data = self.features.copy()
        data["default_flag"] = self.target
        data["age_band"] = data["AGE"].map(
            lambda age: "Under 30" if age < 30 else "30-39" if age < 40 else
            "40-49" if age < 50 else "50-59" if age < 60 else "60+")
        expected_age = data.groupby("age_band", sort=False).agg(
            account_count=("default_flag", "size"), default_count=("default_flag", "sum"))
        expected_age["default_rate"] = expected_age.default_count / expected_age.account_count
        expected_age = expected_age.reset_index()
        pd.testing.assert_frame_equal(self.sql_results["01_default_by_age_band"], expected_age,
                                      check_dtype=False, check_exact=False, atol=1e-12)

        for column, query_name, output_column in [
            ("EDUCATION", "02_default_by_education_code", "education_code"),
            ("MARRIAGE", "03_default_by_marital_status_code", "marital_status_code"),
        ]:
            expected = data.groupby(column, as_index=False).agg(
                account_count=("default_flag", "size"), default_count=("default_flag", "sum"))
            expected["default_rate"] = expected.default_count / expected.account_count
            expected = expected.rename(columns={column: output_column})
            pd.testing.assert_frame_equal(self.sql_results[query_name], expected,
                                          check_dtype=False, check_exact=False, atol=1e-12)

    def test_customer_feature_cte_matches_pandas(self):
        data = self.features.copy()
        data["default_flag"] = self.target
        data["utilisation_pct"] = 100 * data.AVG_BILL_AMT / data.LIMIT_BAL
        data["delayed_months"] = (data[["PAY_0", "PAY_2", "PAY_3", "PAY_4", "PAY_5", "PAY_6"]] > 0).sum(axis=1)
        data["utilisation_band"] = data.utilisation_pct.map(
            lambda value: "Under 30%" if value < 30 else "30-59%" if value < 60 else
            "60-89%" if value < 90 else "90%+")
        expected = data.groupby(["utilisation_band", "delayed_months"], as_index=False).agg(
            account_count=("default_flag", "size"), default_count=("default_flag", "sum"))
        expected["default_rate"] = expected.default_count / expected.account_count
        order = {"Under 30%": 1, "30-59%": 2, "60-89%": 3, "90%+": 4}
        expected["_order"] = expected.utilisation_band.map(order)
        expected = expected.sort_values(["_order", "delayed_months"]).drop(columns="_order").reset_index(drop=True)
        pd.testing.assert_frame_equal(self.sql_results["04_default_by_utilisation_and_delay"], expected,
                                      check_dtype=False, check_exact=False, atol=1e-12)

    def test_monthly_window_query_matches_pandas(self):
        month_columns = [
            ("Apr 2005", "BILL_AMT6", "PAY_6"), ("May 2005", "BILL_AMT5", "PAY_5"),
            ("Jun 2005", "BILL_AMT4", "PAY_4"), ("Jul 2005", "BILL_AMT3", "PAY_3"),
            ("Aug 2005", "BILL_AMT2", "PAY_2"), ("Sep 2005", "BILL_AMT1", "PAY_0"),
        ]
        expected = pd.DataFrame([{
            "month": month,
            "average_bill_amount": self.features[bill].mean(),
            "delayed_payment_share": (self.features[pay] > 0).mean(),
        } for month, bill, pay in month_columns])
        expected["prior_month_average_bill"] = expected.average_bill_amount.shift(1)
        expected["change_from_prior_month"] = expected.average_bill_amount - expected.prior_month_average_bill
        expected["bill_amount_rank"] = expected.average_bill_amount.rank(method="min", ascending=False).astype(int)
        expected = expected[["month", "average_bill_amount", "change_from_prior_month",
                             "delayed_payment_share", "bill_amount_rank"]]
        pd.testing.assert_frame_equal(self.sql_results["05_monthly_bill_and_delay_window"], expected,
                                      check_dtype=False, check_exact=False, atol=1e-10)

    def test_held_out_segment_default_rates_match_pandas(self):
        data = pd.DataFrame({"segment": self.segment_labels,
                             "default_flag": self.target.iloc[self.test_indices].to_numpy()})
        expected = data.groupby("segment", as_index=False).agg(
            test_account_count=("default_flag", "size"), default_count=("default_flag", "sum"))
        expected["default_rate"] = expected.default_count / expected.test_account_count
        pd.testing.assert_frame_equal(self.sql_results["06_default_by_kmeans_segment"], expected,
                                      check_dtype=False, check_exact=False, atol=1e-12)

    def test_credit_limit_and_delay_summaries_match_pandas(self):
        data = self.features.copy()
        data["default_flag"] = self.target
        data["credit_limit_band"] = data.LIMIT_BAL.map(
            lambda limit: "Under NT$50k" if limit < 50000 else "NT$50k-99k" if limit < 100000 else
            "NT$100k-199k" if limit < 200000 else "NT$200k+")
        expected_credit = data.groupby("credit_limit_band", sort=False).agg(
            account_count=("default_flag", "size"), default_count=("default_flag", "sum"))
        expected_credit["default_rate"] = expected_credit.default_count / expected_credit.account_count
        expected_credit = expected_credit.reset_index()
        pd.testing.assert_frame_equal(self.sql_results["07_default_by_credit_limit_band"], expected_credit,
                                      check_dtype=False, check_exact=False, atol=1e-12)

        delay_columns = ["PAY_0", "PAY_2", "PAY_3", "PAY_4", "PAY_5", "PAY_6"]
        data["delayed_months"] = (data[delay_columns] > 0).sum(axis=1)
        expected_delay = data.groupby("delayed_months", as_index=False).agg(
            account_count=("default_flag", "size"), default_count=("default_flag", "sum"))
        expected_delay["default_rate"] = expected_delay.default_count / expected_delay.account_count
        pd.testing.assert_frame_equal(self.sql_results["08_default_by_delayed_month_count"], expected_delay,
                                      check_dtype=False, check_exact=False, atol=1e-12)


if __name__ == "__main__":
    unittest.main()
