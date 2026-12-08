"""Shared, deterministic data/model steps used by the notebook and dashboard."""

import numpy as np
import pandas as pd
from ucimlrepo import fetch_ucirepo
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler, FunctionTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score, roc_curve
from sklearn.cluster import KMeans

TARGET = "default.payment.next.month"
MONTHS = ["Apr 2005", "May 2005", "Jun 2005", "Jul 2005", "Aug 2005", "Sep 2005"]

def load_data():
    dataset = fetch_ucirepo(id=350)
    x, y = dataset.data.features.copy(), dataset.data.targets.copy()
    # ucimlrepo exposes generic X1..X23 labels; restore UCI's documented order.
    x.columns = [
        "LIMIT_BAL", "SEX", "EDUCATION", "MARRIAGE", "AGE",
        "PAY_0", "PAY_2", "PAY_3", "PAY_4", "PAY_5", "PAY_6",
        "BILL_AMT1", "BILL_AMT2", "BILL_AMT3", "BILL_AMT4", "BILL_AMT5", "BILL_AMT6",
        "PAY_AMT1", "PAY_AMT2", "PAY_AMT3", "PAY_AMT4", "PAY_AMT5", "PAY_AMT6",
    ]
    # UCI's label has one published target column; use it explicitly to avoid silent column ordering assumptions.
    y.columns = [TARGET]
    return pd.concat([x.reset_index(drop=True), y.reset_index(drop=True)], axis=1)

def prepare_data(raw):
    clean = raw.copy()
    clean.columns = [str(c).strip().replace(" ", "_").replace(".", "_").upper() for c in clean.columns]
    target_name = TARGET.replace(".", "_").upper()
    clean = clean.drop_duplicates()
    clean = clean.loc[clean[target_name].isin([0, 1])].copy()
    # UCI's first repayment field is published as PAY_0 (not PAY_1).
    bill_cols = [f"BILL_AMT{i}" for i in range(1, 7)]
    pay_cols = [f"PAY_AMT{i}" for i in range(1, 7)]
    pay_status = [c for c in ["PAY_0", "PAY_2", "PAY_3", "PAY_4", "PAY_5", "PAY_6"] if c in clean]
    limit_col = "LIMIT_BAL"
    clean["AVG_BILL_AMT"] = clean[bill_cols].mean(axis=1)
    clean["AVG_PAY_AMT"] = clean[pay_cols].mean(axis=1)
    clean["PAYMENT_TO_BILL"] = clean["AVG_PAY_AMT"] / clean["AVG_BILL_AMT"].abs().replace(0, np.nan)
    clean["PAYMENT_TO_BILL"] = clean["PAYMENT_TO_BILL"].replace([np.inf, -np.inf], np.nan)
    clean["CREDIT_UTILIZATION"] = clean["AVG_BILL_AMT"] / clean[limit_col].replace(0, np.nan)
    clean["DELINQUENT_MONTHS"] = (clean[pay_status] > 0).sum(axis=1)
    y = clean.pop(target_name).astype(int)
    clean = clean.drop(columns=[c for c in ["ID"] if c in clean])
    return clean, y, raw

def _model_pipeline(X, estimator):
    # Coded demographic categories are categorical even though stored as integers.
    categorical = [c for c in ["SEX", "EDUCATION", "MARRIAGE"] if c in X]
    numeric = [c for c in X.columns if c not in categorical]
    prep = ColumnTransformer([
        # Extreme but valid payment ratios can destabilize a linear optimizer; bound
        # standardized outliers while retaining their direction and relative rank.
        ("num", Pipeline([("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler()),
                          ("clip", FunctionTransformer(np.clip, kw_args={"a_min": -10.0, "a_max": 10.0}))]), numeric),
        ("cat", Pipeline([("impute", SimpleImputer(strategy="most_frequent")), ("encode", OneHotEncoder(handle_unknown="ignore"))]), categorical),
    ])
    return Pipeline([("prep", prep), ("model", estimator)])

def evaluate_models(X, y):
    train_idx, test_idx = train_test_split(np.arange(len(y)), test_size=.2, stratify=y, random_state=42)
    models = {
        # liblinear avoids an Apple Accelerate matmul warning seen with lbfgs on this host.
        "Logistic regression": _model_pipeline(X, LogisticRegression(solver="liblinear", max_iter=1500, class_weight="balanced", random_state=42)),
        "Decision tree": _model_pipeline(X, DecisionTreeClassifier(max_depth=5, min_samples_leaf=100, class_weight="balanced", random_state=42)),
    }
    results = {}
    for name, model in models.items():
        model.fit(X.iloc[train_idx], y.iloc[train_idx])
        prob = model.predict_proba(X.iloc[test_idx])[:, 1]
        fpr, tpr, _ = roc_curve(y.iloc[test_idx], prob)
        results[name] = {"auc": roc_auc_score(y.iloc[test_idx], prob), "ks": float(np.max(tpr - fpr))}
    return results, models, {"train_idx": train_idx, "test_idx": test_idx}

def add_segments(X, y, split):
    cols = [c for c in ["PAY_0", "PAY_2", "PAY_3", "PAY_4", "PAY_5", "PAY_6", "CREDIT_UTILIZATION", "DELINQUENT_MONTHS", "AVG_BILL_AMT", "AVG_PAY_AMT"] if c in X]
    scaler = StandardScaler()
    train_x = X.iloc[split["train_idx"]][cols].replace([np.inf, -np.inf], np.nan)
    medians = train_x.median()
    train_z = np.clip(scaler.fit_transform(train_x.fillna(medians)), -8.0, 8.0)
    km = KMeans(n_clusters=4, init="random", random_state=42, n_init=10).fit(train_z)
    test_x = X.iloc[split["test_idx"]][cols].replace([np.inf, -np.inf], np.nan).fillna(medians)
    labels = km.predict(np.clip(scaler.transform(test_x), -8.0, 8.0))
    return pd.DataFrame({"segment": labels, "default": y.iloc[split["test_idx"]].to_numpy()})
