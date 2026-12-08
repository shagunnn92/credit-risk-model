"""Interactive historical portfolio explorer; no customer-level decisions."""

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

from credit_risk import load_data, prepare_data, evaluate_models, add_segments, MONTHS

st.set_page_config(page_title="Credit Risk | Portfolio Explorer", layout="wide")
st.title("Credit risk · portfolio explorer")
st.caption("Historical Taiwan credit-card cohort · statement months Apr–Sep 2005 · educational analysis")

@st.cache_data(show_spinner="Fetching the public UCI dataset…")
def get_data():
    return load_data()

raw = get_data()
features, target, profile = prepare_data(raw)
metrics, fitted, split = evaluate_models(features, target)
segmented = add_segments(features, target, split)

col1, col2, col3 = st.columns(3)
col1.metric("Accounts after cleaning", f"{len(features):,}")
col2.metric("Observed next-month defaults", f"{target.mean():.1%}")
col3.metric("Test records", f"{len(split['test_idx']):,}")

st.subheader("Held-out model comparison")
st.dataframe(pd.DataFrame(metrics).T.rename(columns={"auc": "ROC AUC", "ks": "KS"}).style.format({"ROC AUC": "{:.3f}", "KS": "{:.3f}"}), width="stretch")
st.caption("Fixed stratified 80/20 split, seed 42. AUC measures ranking; KS is max(TPR − FPR). Historical results are not current underwriting evidence.")

st.subheader("Monthly statement profile")
monthly = pd.DataFrame({"Month": MONTHS,
    "Average billed amount": [profile[f"BILL_AMT{i}"].mean() for i in range(6, 0, -1)],
    "Average payment amount": [profile[f"PAY_AMT{i}"].mean() for i in range(6, 0, -1)]}).set_index("Month")
st.line_chart(monthly)
st.caption("Amounts are in New Taiwan dollars (NT$); UCI field suffix 6 is April 2005 and suffix 1 is September 2005.")

st.subheader("Observed defaults by customer segment")
rates = segmented.groupby("segment")["default"].agg(accounts="size", default_rate="mean").reset_index()
left, right = st.columns([2, 1])
with left:
    st.bar_chart(rates.set_index("segment")["default_rate"])
with right:
    st.dataframe(rates.style.format({"default_rate": "{:.1%}"}), hide_index=True, width="stretch")
st.caption("Four K-means groups fit on training data using repayment status, utilization, and bill/payment features. Segment IDs are arbitrary; rates are observed in the held-out sample.")
