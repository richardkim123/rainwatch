"""Train probabilistic rain classifier with time-ordered holdout; save model + metrics."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.calibration import calibration_curve
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    brier_score_loss,
    confusion_matrix,
    log_loss,
    precision_recall_curve,
    roc_auc_score,
    roc_curve,
)
from sklearn.inspection import permutation_importance
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from rainwatch.config import DATA_PATH, METRICS_PATH, MODEL_PATH, TEST_FRACTION
from rainwatch.features import FEATURE_DISPLAY_NAMES, build_dataset, get_xy


def time_ordered_split(
    table: pd.DataFrame, test_fraction: float
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Most recent dates → test (no shuffling)."""
    table = table.sort_values("date").reset_index(drop=True)
    n = len(table)
    n_test = max(1, int(np.floor(n * test_fraction)))
    train = table.iloc[: n - n_test].copy()
    test = table.iloc[n - n_test :].copy()
    return train, test


def make_model(model_name: str) -> Pipeline:
    if model_name == "logistic":
        return Pipeline(
            [
                ("scaler", StandardScaler()),
                (
                    "clf",
                    LogisticRegression(max_iter=2000, class_weight="balanced"),
                ),
            ]
        )
    if model_name == "hgb":
        return Pipeline(
            [
                (
                    "clf",
                    HistGradientBoostingClassifier(
                        max_depth=5,
                        learning_rate=0.06,
                        max_iter=300,
                        random_state=42,
                    ),
                ),
            ]
        )
    raise ValueError(f"Unknown model: {model_name}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Train RainWatch rain classifier.")
    parser.add_argument("--data", type=str, default=DATA_PATH)
    parser.add_argument(
        "--model",
        type=str,
        default="hgb",
        choices=("logistic", "hgb"),
        help="logistic: calibrated probabilities via sigmoid on standardized features; "
        "hgb: HistGradientBoosting (native probabilities).",
    )
    parser.add_argument("--test-fraction", type=float, default=TEST_FRACTION)
    parser.add_argument("--out", type=str, default=MODEL_PATH)
    parser.add_argument("--metrics-out", type=str, default=METRICS_PATH)
    args = parser.parse_args()

    raw = pd.read_csv(args.data, parse_dates=["date"])
    table = build_dataset(raw)
    train_df, test_df = time_ordered_split(table, args.test_fraction)

    X_train, y_train = get_xy(train_df)
    X_test, y_test = get_xy(test_df)

    model = make_model(args.model)
    model.fit(X_train, y_train)

    proba = model.predict_proba(X_test)[:, 1]
    pred = (proba >= 0.5).astype(int)

    metrics = {
        "model": args.model,
        "n_train": int(len(train_df)),
        "n_test": int(len(test_df)),
        "test_start": test_df["date"].min().strftime("%Y-%m-%d"),
        "test_end": test_df["date"].max().strftime("%Y-%m-%d"),
        "roc_auc": float(roc_auc_score(y_test, proba)),
        "average_precision": float(average_precision_score(y_test, proba)),
        "brier": float(brier_score_loss(y_test, proba)),
        "log_loss": float(log_loss(y_test, proba)),
        "accuracy_at_0_5": float(accuracy_score(y_test, pred)),
        "rain_rate_test": float(y_test.mean()),
    }

    fpr, tpr, _ = roc_curve(y_test, proba)
    metrics["roc"] = {"fpr": fpr.tolist(), "tpr": tpr.tolist()}

    prec, rec, _ = precision_recall_curve(y_test, proba)
    metrics["pr"] = {"precision": prec.tolist(), "recall": rec.tolist()}

    cm = confusion_matrix(y_test, pred, labels=[0, 1])
    metrics["confusion_at_0_5"] = {
        "tn": int(cm[0, 0]),
        "fp": int(cm[0, 1]),
        "fn": int(cm[1, 0]),
        "tp": int(cm[1, 1]),
    }

    # Feature strength: |coef| for logistic; permutation importance for HGB (no importances_ in recent sklearn)
    if args.model == "hgb":
        perm = permutation_importance(
            model,
            X_test,
            y_test,
            n_repeats=10,
            random_state=42,
            n_jobs=-1,
        )
        imp = perm.importances_mean
    else:
        imp = np.abs(model.named_steps["clf"].coef_[0])
    order = np.argsort(imp)[::-1]
    cols = list(X_train.columns)
    metrics["feature_importance"] = [
        {
            "name": cols[i],
            "label": FEATURE_DISPLAY_NAMES.get(cols[i], cols[i]),
            "importance": float(imp[i]),
        }
        for i in order
    ]

    prob_true, prob_pred = calibration_curve(
        y_test, proba, n_bins=10, strategy="quantile"
    )
    metrics["calibration"] = {
        "mean_predicted_value": prob_pred.tolist(),
        "fraction_of_positives": prob_true.tolist(),
    }

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    artifact = {
        "model": model,
        "feature_names": list(X_train.columns),
        "train_date_min": train_df["date"].min().isoformat(),
        "train_date_max": train_df["date"].max().isoformat(),
    }
    joblib.dump(artifact, args.out)

    Path(args.metrics_out).parent.mkdir(parents=True, exist_ok=True)
    with open(args.metrics_out, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    compact = {
        k: v
        for k, v in metrics.items()
        if k not in ("roc", "pr", "calibration", "feature_importance")
    }
    print(json.dumps(compact, indent=2))
    print(f"Saved model to {args.out}")
    print(f"Saved metrics to {args.metrics_out} (full JSON includes curves & importances)")


if __name__ == "__main__":
    main()
