from pathlib import Path
import json
import joblib
import pandas as pd
import numpy as np

from sklearn.model_selection import (
    train_test_split,
    RepeatedStratifiedKFold,
    cross_validate,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
)

DATA_DIR = Path("data")
OUTPUT_DIR = Path("outputs")
MODEL_DIR = OUTPUT_DIR / "models"

DATASET = DATA_DIR / "model_dataset.csv"
TRAIN_TEST_PREDICTIONS = OUTPUT_DIR / "test_predictions.csv"
METRICS_FILE = OUTPUT_DIR / "metrics.json"
CV_METRICS_FILE = OUTPUT_DIR / "cv_metrics.json"

FEATURE_COLUMNS = [
    "total_process_creation_events",
    "unique_process_names",
    "max_process_tree_depth",
    "total_file_write_events",
    "unique_directories_modified",
    "ratio_system_directory_writes",
    "total_registry_modification_events",
    "persistence_key_modifications",
    "total_outbound_connections",
    "unique_destination_ips",
    "unique_ports_contacted",
    "max_command_line_length",
    "total_dns_queries",
]


def compute_metrics(y_true, y_pred, y_prob):
    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "precision": float(precision_score(y_true, y_pred, pos_label=1, zero_division=0)),
        "recall": float(recall_score(y_true, y_pred, pos_label=1, zero_division=0)),
        "f1": float(f1_score(y_true, y_pred, pos_label=1, zero_division=0)),
        "roc_auc": float(roc_auc_score(y_true, y_prob)),
    }


def summarize_cv_scores(cv_results):
    summary = {}

    for metric_name, values in cv_results.items():
        if not metric_name.startswith("test_"):
            continue

        clean_name = metric_name.replace("test_", "")
        values = np.asarray(values, dtype=float)

        summary[clean_name] = {
            "mean": float(values.mean()),
            "std": float(values.std(ddof=1)),
            "min": float(values.min()),
            "max": float(values.max()),
        }

    return summary


def run_repeated_cv(model, X, y):
    cv = RepeatedStratifiedKFold(
        n_splits=5,
        n_repeats=10,
        random_state=42,
    )

    scoring = {
        "accuracy": "accuracy",
        "precision": "precision",
        "recall": "recall",
        "f1": "f1",
        "roc_auc": "roc_auc",
    }

    cv_results = cross_validate(
        estimator=model,
        X=X,
        y=y,
        cv=cv,
        scoring=scoring,
        n_jobs=-1,
        return_train_score=False,
    )

    return summarize_cv_scores(cv_results)


def main():
    if not DATASET.exists():
        raise FileNotFoundError(f"Missing dataset: {DATASET}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(DATASET)

    missing_cols = [col for col in FEATURE_COLUMNS if col not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing feature columns in dataset: {missing_cols}")

    if "label" not in df.columns:
        raise ValueError("Dataset must contain a 'label' column.")

    X = df[FEATURE_COLUMNS].copy()
    y = df["label"].map({"benign": 0, "malware": 1})

    if y.isna().any():
        bad_labels = sorted(df.loc[y.isna(), "label"].dropna().unique().tolist())
        raise ValueError(f"Unexpected label values found: {bad_labels}")

    logistic_model = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", LogisticRegression(max_iter=2000, random_state=42))
    ])

    rf_model = RandomForestClassifier(
        n_estimators=300,
        random_state=42,
        class_weight="balanced"
    )

    X_train, X_test, y_train, y_test, _, test_meta = train_test_split(
        X,
        y,
        df[["sample_name", "label"]],
        test_size=0.30,
        random_state=42,
        stratify=y,
    )

    logistic_model.fit(X_train, y_train)
    rf_model.fit(X_train, y_train)

    lr_pred = logistic_model.predict(X_test)
    lr_prob = logistic_model.predict_proba(X_test)[:, 1]

    rf_pred = rf_model.predict(X_test)
    rf_prob = rf_model.predict_proba(X_test)[:, 1]

    holdout_metrics = {
        "logistic_regression": compute_metrics(y_test, lr_pred, lr_prob),
        "random_forest": compute_metrics(y_test, rf_pred, rf_prob),
        "feature_columns": FEATURE_COLUMNS,
        "train_size": int(len(X_train)),
        "test_size": int(len(X_test)),
    }

    cv_metrics = {
        "cv_strategy": {
            "type": "RepeatedStratifiedKFold",
            "n_splits": 5,
            "n_repeats": 10,
            "random_state": 42,
        },
        "logistic_regression": run_repeated_cv(logistic_model, X, y),
        "random_forest": run_repeated_cv(rf_model, X, y),
        "feature_columns": FEATURE_COLUMNS,
        "dataset_size": int(len(X)),
    }

    joblib.dump(logistic_model, MODEL_DIR / "logistic_regression.joblib")
    joblib.dump(rf_model, MODEL_DIR / "random_forest.joblib")

    pred_df = test_meta.copy().reset_index(drop=True)
    pred_df["true_label_num"] = y_test.reset_index(drop=True)
    pred_df["lr_pred"] = lr_pred
    pred_df["lr_prob_malware"] = lr_prob
    pred_df["rf_pred"] = rf_pred
    pred_df["rf_prob_malware"] = rf_prob
    pred_df.to_csv(TRAIN_TEST_PREDICTIONS, index=False)

    with open(METRICS_FILE, "w", encoding="utf-8") as f:
        json.dump(holdout_metrics, f, indent=2)

    with open(CV_METRICS_FILE, "w", encoding="utf-8") as f:
        json.dump(cv_metrics, f, indent=2)

    print("Saved models to:", MODEL_DIR)
    print("Saved holdout metrics to:", METRICS_FILE)
    print("Saved CV metrics to:", CV_METRICS_FILE)
    print("Saved test predictions to:", TRAIN_TEST_PREDICTIONS)

    print("\nHoldout metrics:")
    print(json.dumps(holdout_metrics, indent=2))

    print("\nRepeated CV metrics:")
    print(json.dumps(cv_metrics, indent=2))


if __name__ == "__main__":
    main()