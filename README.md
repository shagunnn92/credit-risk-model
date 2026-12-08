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
jupyter notebook credit_risk_analysis.ipynb
```

Run notebook cells top to bottom. The notebook downloads data from UCI, prints the exact sample-level results, and records the library versions. Requires network access to UCI on first run.

Start the interactive monthly-style dashboard after the first data download (or separately with network access):

```bash
streamlit run app.py
```

The dashboard displays monthly bill/payment patterns across the six statement months, the selected model's held-out AUC and KS, and segment default rates. Metrics are recalculated from the same reproducible split. It is a portfolio exploration tool, not a real-time monthly monitoring feed.

## Method

- Stratified 80/20 train/test split with fixed seed `42`; preprocessing and models are fit only on train data.
- Missing numeric fields, if any, are median-imputed; categorical codes are mode-imputed. Feature engineering adds bill/payment averages, payment-to-bill ratio, credit-limit utilization, and number of recent delinquent months.
- Logistic regression uses one-hot categorical encoding and standardization. Decision tree is depth-limited to reduce overfit. Compare ROC AUC and KS (`max(TPR - FPR)`). No threshold tuning on the test split.
- K-means clusters scaled repayment and utilization features into four segments, fit on training data; report test-set default frequency by assigned segment. Cluster names/numbers are arbitrary and do not imply risk classes.

## Results

**Not yet measured in this environment.** This workspace has Python 3.9 without the required packages, and package installation could not reach PyPI. Do not put estimated metrics on a resume. Run the notebook and use its printed table for the exact AUC, KS, and segment rates, then replace this section with those outputs and the tested library versions.

## Resume wording (fill with measured values)

> Built an interpretable credit-default modeling workflow on 30,000 UCI credit-card records; compared logistic regression and decision tree (ROC AUC: [measured], KS: [measured]), engineered repayment/utilization features, and profiled four customer clusters by observed default rate in a Streamlit dashboard.

Only use this wording after the notebook has completed successfully. Describe it as a historical educational analysis, not a production credit score.
