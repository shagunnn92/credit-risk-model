# Credit risk model and portfolio dashboard

An educational, reproducible analysis of the UCI **Default of Credit Card Clients** dataset. It predicts whether a credit card client in Taiwan defaulted on the following month's payment, compares logistic regression with a decision tree, and segments customers with K-means. This historical 2005 dataset is not a lending decision system and does not establish present-day performance or fairness.

## Dataset and attribution

Data: [UCI Machine Learning Repository, Default of Credit Card Clients (ID 350)](https://archive.ics.uci.edu/dataset/350/default%2Bof%2Bcredit%2Bcard%2Bclients), by I-Cheng Yeh. UCI lists the dataset under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The notebook fetches it through `ucimlrepo`; no copy of the data is checked in. Please retain attribution and consult the license for reuse terms.

The target is `default.payment.next.month`. Demographic fields are treated as predictors for this historical experiment, although using protected or sensitive traits in real credit decisions raises legal and ethical concerns. The data represent one Taiwanese card portfolio and a particular period; results do not generalize automatically.

## Run locally

Clone the repository, then enter its folder:

```bash
git clone https://github.com/shagunnn92/credit-risk-model.git
cd credit-risk-model
```

Set up the environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

The scripts below run from the repository root with the environment activated. The first data build downloads the public UCI dataset; later workbook and BI exports use the local SQLite database.

Rebuild SQLite and execute all eight SQL questions, printing results and saving CSVs in `outputs/sql_results/`:

```bash
python scripts/run_sql_analysis.py
```

Generate the formula-driven Excel workbook:

```bash
python excel/build_workbook.py
```

Create the Power BI or Looker Studio extracts:

```bash
python scripts/build_bi_exports.py
```

Run the notebook cells top to bottom to reproduce the model analysis:

```bash
python -m notebook credit_risk_analysis.ipynb
```

Start the interactive historical portfolio dashboard:

```bash
python -m streamlit run app.py
```

The dashboard displays monthly bill/payment patterns across the six statement months, held-out AUC and KS for both models, and segment default rates. Metrics are recalculated from the same reproducible split. It is a portfolio exploration tool, not a real-time monthly monitoring feed.

## Dashboard screenshots

<!-- Screenshot placeholder: save a Streamlit dashboard capture as docs/screenshots/streamlit_dashboard.png, then replace this note with an embedded image. -->

<!-- Screenshot placeholder: save the Excel Summary sheet as docs/screenshots/excel_summary.png, then replace this note with an embedded image. -->

## Method

- Stratified 80/20 train/test split with fixed seed `42`; preprocessing and models are fit only on train data.
- Missing numeric fields, if any, are median-imputed; categorical codes are mode-imputed. Feature engineering adds bill/payment averages, payment-to-bill ratio, credit-limit utilization, and number of recent delinquent months.
- Logistic regression uses one-hot categorical encoding, standardization, and clips extreme standardized numeric values to ±10. Decision tree is depth-limited to reduce overfit. Compare ROC AUC and KS (`max(TPR - FPR)`). No threshold tuning on the test split.
- K-means clusters scaled repayment and utilization features into four segments, fit on training data; report test-set default frequency by assigned segment. Cluster names/numbers are arbitrary and do not imply risk classes.

## Excel workbook

Generate `excel/credit_risk_analysis.xlsx` from the repository root:

```bash
python -m pip install -r requirements.txt
python excel/build_workbook.py
```

The builder uses the local SQLite database created in Stage 1, and builds it from UCI if it is missing. The workbook contains a cleaned data table, formula-based summaries by held-out K-means segment, age band, and credit-limit band, plus three grayscale charts. `COUNTIFS` counts matching accounts, `SUMIFS` totals the 0/1 default flag, and `AVERAGEIFS` calculates its share, which is the observed default rate. Formula results are saved alongside the editable formulas so spreadsheet previews show values. The script compares saved values with pandas before finishing.

This workbook does not contain native Excel PivotTables; these formula summaries are not PivotTables. To create one in desktop Excel, select a cell in `tblClean` on `Cleaned Data`, choose **Insert > PivotTable > From Table/Range > New Worksheet**, put `segment` in Rows and `is_test` in Filters, then add `default_flag` to Values twice. Set one Values field to Average and the other to Count, filter `is_test` to `1`, and format the average as a percentage. Refresh the PivotTable after changing source data.

## Results

Fixed-seed run on 29,965 records after removing 35 duplicate rows. The stratified test set contains 5,993 accounts (20%).

| Model | ROC AUC | KS |
|---|---:|---:|
| Logistic regression | 0.7519 | 0.3914 |
| Decision tree (depth 5) | 0.7579 | 0.4002 |

Held-out default rates by K-means segment:

| Segment | Test accounts | Observed defaults | Default rate |
|---:|---:|---:|---:|
| 0 | 694 | 425 | 61.24% |
| 1 | 674 | 110 | 16.32% |
| 2 | 2,676 | 473 | 17.68% |
| 3 | 1,949 | 318 | 16.32% |

These are single-split results, not cross-validated or externally validated results. The dataset's full-row positive rate after cleaning is 22.13%. Python 3.9.6, NumPy 1.26.4, pandas 2.3.3, scikit-learn 1.6.1, ucimlrepo 0.0.7. Re-run the notebook in your target environment before reusing the metrics; exact versions can affect small differences.

## Business findings

See [`docs/business_findings.md`](docs/business_findings.md) for the manager memo, monitoring suggestions, and limitations. Its segment, delay-count, and monthly-trend figures are calculated from the cleaned SQLite cohort. The recommendations are exploratory and do not imply causation or a present-day credit policy.

## Dashboard-ready exports

`outputs/bi_ready/` contains `segment_summary.csv`, `monthly_trends.csv`, and the eight SQL result files under `query_results/`. The folder's [`README.md`](outputs/bi_ready/README.md) describes each export and its columns. The dedicated dashboard files express percentages on a 0–100 scale; raw SQL result rates remain fractions from 0 to 1.

## Limitations

- The model comparison uses one stratified 80/20 split with seed `42`; there is no cross-validation or external validation.
- This is one historical Taiwan portfolio from 2005. It does not establish performance on current applicants or portfolios.
- Differences between customer groups are descriptive associations, not evidence that one feature caused default.
- K-means IDs are arbitrary, exploratory segment labels, not validated risk grades.
- Demographic variables are present in the historical analysis. Their use in real credit decisions requires appropriate legal, fairness, and governance review.
- The Streamlit and monthly CSV views summarize six historical statement periods; they are not live monitoring feeds.

This repository is an educational analysis, not a production credit score or lending decision system.
