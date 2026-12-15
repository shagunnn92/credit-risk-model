# Credit risk model and portfolio dashboard

An educational, reproducible analysis of the UCI **Default of Credit Card Clients** dataset. It predicts whether a credit card client in Taiwan defaulted on the following month's payment, compares logistic regression with a decision tree, and segments customers with K-means. This historical 2005 dataset is not a lending decision system and does not establish present-day performance or fairness.

## Dataset and attribution

Data: [UCI Machine Learning Repository, Default of Credit Card Clients (ID 350)](https://archive.ics.uci.edu/dataset/350/default%2Bof%2Bcredit%2Bcard%2Bclients), by I-Cheng Yeh. UCI lists the dataset under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The notebook fetches it through `ucimlrepo`; no copy of the data is checked in. Please retain attribution and consult the license for reuse terms.

The target is `default.payment.next.month`. Demographic fields are treated as predictors for this historical experiment, although using protected or sensitive traits in real credit decisions raises legal and ethical concerns. The data represent one Taiwanese card portfolio and a particular period; results do not generalize automatically.

## Run locally

```bash
cd credit-risk-dashboard
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m notebook credit_risk_analysis.ipynb
```

Run notebook cells top to bottom. The notebook downloads data from UCI, prints the exact sample-level results, and records the library versions. Requires network access to UCI on first run.

Start the interactive monthly-style dashboard after the first data download (or separately with network access):

```bash
python -m streamlit run app.py
```

The dashboard displays monthly bill/payment patterns across the six statement months, held-out AUC and KS for both models, and segment default rates. Metrics are recalculated from the same reproducible split. It is a portfolio exploration tool, not a real-time monthly monitoring feed.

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

## Resume wording

> Built a credit-default modeling workflow on 30,000 UCI credit-card records; compared logistic regression and decision tree (ROC AUC: 0.752/0.758, KS: 0.391/0.400), engineered repayment/utilization features, and profiled four customer clusters by observed default rate in a Streamlit dashboard.

This wording reflects a single stratified 80/20 holdout and four exploratory clusters. Describe it as a historical educational analysis, not a production credit score.
