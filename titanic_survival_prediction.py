"""Titanic Survival Prediction - CodSoft Data Science Internship Task 1.

Trains a machine learning pipeline on the Titanic dataset to predict whether a
passenger survived. The script performs exploratory preprocessing, feature
engineering, trains Logistic Regression and Random Forest classifiers, and
reports evaluation metrics on a held-out test split.

Usage:
    python titanic_survival_prediction.py \
        --data data/titanic.csv \
        --output outputs/

Outputs written to ``outputs/``:
    - metrics.txt: accuracy / precision / recall / F1 / ROC-AUC for each model
    - confusion_matrix_<model>.png
    - feature_importance_random_forest.png
    - best_model.joblib
"""

from __future__ import annotations

import argparse
import os
from dataclasses import dataclass

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

RANDOM_STATE = 42


@dataclass
class EvalResult:
    name: str
    accuracy: float
    precision: float
    recall: float
    f1: float
    roc_auc: float
    report: str


def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    print(f"Loaded dataset: {df.shape[0]} rows, {df.shape[1]} columns")
    return df


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Create a few simple derived features commonly used on the Titanic dataset."""
    df = df.copy()

    # Family size and travelling alone flag
    df["FamilySize"] = df["SibSp"].fillna(0) + df["Parch"].fillna(0) + 1
    df["IsAlone"] = (df["FamilySize"] == 1).astype(int)

    # Extract title from Name (Mr, Mrs, Miss, Master, rare titles grouped)
    title = df["Name"].str.extract(r",\s*([^\.]+)\.", expand=False).str.strip()
    common = {"Mr", "Mrs", "Miss", "Master"}
    df["Title"] = title.where(title.isin(common), other="Rare")

    # Has cabin indicator (cabin info is mostly missing; presence can be informative)
    df["HasCabin"] = df["Cabin"].notna().astype(int)

    return df


def build_preprocessor() -> ColumnTransformer:
    numeric_features = ["Age", "Fare", "SibSp", "Parch", "FamilySize", "IsAlone", "HasCabin"]
    categorical_features = ["Pclass", "Sex", "Embarked", "Title"]

    numeric_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )

    categorical_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore")),
        ]
    )

    return ColumnTransformer(
        transformers=[
            ("num", numeric_pipeline, numeric_features),
            ("cat", categorical_pipeline, categorical_features),
        ]
    )


def evaluate(name: str, model: Pipeline, X_test: pd.DataFrame, y_test: pd.Series) -> EvalResult:
    preds = model.predict(X_test)
    proba = model.predict_proba(X_test)[:, 1]
    return EvalResult(
        name=name,
        accuracy=accuracy_score(y_test, preds),
        precision=precision_score(y_test, preds),
        recall=recall_score(y_test, preds),
        f1=f1_score(y_test, preds),
        roc_auc=roc_auc_score(y_test, proba),
        report=classification_report(y_test, preds, target_names=["Did not survive", "Survived"]),
    )


def save_confusion_matrix(model: Pipeline, X_test, y_test, name: str, out_path: str) -> None:
    preds = model.predict(X_test)
    cm = confusion_matrix(y_test, preds)
    fig, ax = plt.subplots(figsize=(5, 4))
    sns.heatmap(
        cm,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=["Did not survive", "Survived"],
        yticklabels=["Did not survive", "Survived"],
        ax=ax,
    )
    ax.set_title(f"Confusion Matrix - {name}")
    ax.set_xlabel("Predicted")
    ax.set_ylabel("Actual")
    fig.tight_layout()
    fig.savefig(out_path, dpi=120)
    plt.close(fig)


def save_feature_importance(model: Pipeline, out_path: str) -> None:
    clf = model.named_steps["classifier"]
    if not hasattr(clf, "feature_importances_"):
        return

    preproc: ColumnTransformer = model.named_steps["preprocessor"]
    feature_names = preproc.get_feature_names_out()
    importances = clf.feature_importances_
    order = np.argsort(importances)[::-1][:15]

    fig, ax = plt.subplots(figsize=(8, 6))
    sns.barplot(x=importances[order], y=feature_names[order], ax=ax, color="steelblue")
    ax.set_title("Random Forest - Top Feature Importances")
    ax.set_xlabel("Importance")
    fig.tight_layout()
    fig.savefig(out_path, dpi=120)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", default="data/titanic.csv", help="Path to titanic.csv")
    parser.add_argument("--output", default="outputs", help="Directory to write outputs to")
    parser.add_argument("--test-size", type=float, default=0.2)
    args = parser.parse_args()

    os.makedirs(args.output, exist_ok=True)

    df = load_data(args.data)
    df = engineer_features(df)

    feature_cols = [
        "Pclass", "Sex", "Age", "SibSp", "Parch", "Fare", "Embarked",
        "FamilySize", "IsAlone", "Title", "HasCabin",
    ]
    X = df[feature_cols]
    y = df["Survived"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=args.test_size, random_state=RANDOM_STATE, stratify=y
    )
    print(f"Train size: {len(X_train)} | Test size: {len(X_test)}")

    preprocessor = build_preprocessor()

    models = {
        "logistic_regression": LogisticRegression(max_iter=1000, random_state=RANDOM_STATE),
        "random_forest": RandomForestClassifier(
            n_estimators=300, max_depth=6, random_state=RANDOM_STATE, n_jobs=-1
        ),
    }

    results: list[EvalResult] = []
    fitted: dict[str, Pipeline] = {}
    for name, clf in models.items():
        pipeline = Pipeline(steps=[("preprocessor", preprocessor), ("classifier", clf)])
        pipeline.fit(X_train, y_train)
        res = evaluate(name, pipeline, X_test, y_test)
        results.append(res)
        fitted[name] = pipeline
        save_confusion_matrix(
            pipeline, X_test, y_test, name,
            os.path.join(args.output, f"confusion_matrix_{name}.png"),
        )
        print(
            f"\n=== {name} ===\n"
            f"Accuracy : {res.accuracy:.4f}\n"
            f"Precision: {res.precision:.4f}\n"
            f"Recall   : {res.recall:.4f}\n"
            f"F1       : {res.f1:.4f}\n"
            f"ROC-AUC  : {res.roc_auc:.4f}\n"
            f"{res.report}"
        )

    save_feature_importance(
        fitted["random_forest"],
        os.path.join(args.output, "feature_importance_random_forest.png"),
    )

    best = max(results, key=lambda r: r.f1)
    print(f"\nBest model by F1: {best.name} (F1={best.f1:.4f})")
    joblib.dump(fitted[best.name], os.path.join(args.output, "best_model.joblib"))

    with open(os.path.join(args.output, "metrics.txt"), "w") as fh:
        for r in results:
            fh.write(
                f"=== {r.name} ===\n"
                f"Accuracy : {r.accuracy:.4f}\n"
                f"Precision: {r.precision:.4f}\n"
                f"Recall   : {r.recall:.4f}\n"
                f"F1       : {r.f1:.4f}\n"
                f"ROC-AUC  : {r.roc_auc:.4f}\n\n"
                f"{r.report}\n\n"
            )
        fh.write(f"Best model by F1: {best.name}\n")


if __name__ == "__main__":
    main()
