
"""
Member C - Classification predictions on MOCK data.

Outputs:
outputs/predictions/mock/

Lưu ý:
- Chỉ sử dụng dữ liệu mock để phát triển song song.
- Không sử dụng kết quả này làm số liệu báo cáo chính thức.
- Không sửa src/preprocess.py của thành viên B.
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import (
    GridSearchCV,
    StratifiedKFold,
    cross_val_predict,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import (
    FunctionTransformer,
    OneHotEncoder,
    StandardScaler,
)
from sklearn.tree import DecisionTreeClassifier


# =====================================================
# 1. PATHS AND CONFIGURATION
# =====================================================

ROOT = Path(__file__).resolve().parents[1]

DATA_FILE = ROOT / "data" / "sample" / "mock_bank_clean.csv"

OUTPUT_DIR = ROOT / "outputs" / "predictions" / "mock"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

RANDOM_STATE = 42

PRED_COLUMNS = [
    "row_id",
    "y_true",
    "y_pred",
    "y_proba",
]


# =====================================================
# 2. DATA PREPROCESSING
# =====================================================

def replace_unknown_values(X):
    """Chuyển unknown thành NaN để học mode trên train."""

    return X.replace("unknown", np.nan)


def build_preprocessor(X, strategy):
    """Tạo bộ tiền xử lý chưa fit."""

    numeric_features = X.select_dtypes(
        include=["number"]
    ).columns.tolist()

    categorical_features = X.select_dtypes(
        exclude=["number"]
    ).columns.tolist()

    numeric_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])

    categorical_steps = []

    if strategy == "mode_train":
        categorical_steps.append(
            (
                "replace_unknown",
                FunctionTransformer(replace_unknown_values),
            )
        )
    elif strategy != "keep_unknown":
        raise ValueError(f"Strategy không hợp lệ: {strategy}")

    categorical_steps.extend([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore")),
    ])

    categorical_pipeline = Pipeline(categorical_steps)

    return ColumnTransformer([
        ("numeric", numeric_pipeline, numeric_features),
        ("categorical", categorical_pipeline, categorical_features),
    ])


# =====================================================
# 3. MODEL DEFINITIONS
# =====================================================

def build_models(preprocessor):
    """Tạo ba mô hình và lưới tham số tuning."""

    models = {
        "logistic": (
            Pipeline([
                ("preprocessor", clone(preprocessor)),
                ("classifier", LogisticRegression(
                    max_iter=2000,
                    random_state=RANDOM_STATE,
                )),
            ]),
            {
                "classifier__C": [0.1, 1.0, 10.0],
                "classifier__class_weight": [None, "balanced"],
            },
        ),

        "decision_tree": (
            Pipeline([
                ("preprocessor", clone(preprocessor)),
                ("classifier", DecisionTreeClassifier(
                    random_state=RANDOM_STATE,
                )),
            ]),
            {
                "classifier__max_depth": [3, 4],
                "classifier__min_samples_leaf": [10, 20],
                "classifier__class_weight": [None, "balanced"],
            },
        ),

        "random_forest": (
            Pipeline([
                ("preprocessor", clone(preprocessor)),
                ("classifier", RandomForestClassifier(
                    n_estimators=200,
                    random_state=RANDOM_STATE,
                    n_jobs=-1,
                )),
            ]),
            {
                "classifier__max_depth": [None, 10, 20],
                "classifier__min_samples_leaf": [2, 5],
                "classifier__class_weight": [None, "balanced"],
            },
        ),
    }

    return models


# =====================================================
# 4. CROSS VALIDATION AND THRESHOLD
# =====================================================

def make_cv():
    return StratifiedKFold(
        n_splits=5,
        shuffle=True,
        random_state=RANDOM_STATE,
    )


def select_threshold(y_true, y_proba):
    """Chọn threshold tối ưu F1 từ OOF predictions."""

    thresholds = np.arange(0.10, 0.91, 0.01)

    scores = []

    for threshold in thresholds:
        predictions = (
            np.asarray(y_proba) >= threshold
        ).astype(int)

        scores.append(
            f1_score(
                y_true,
                predictions,
                zero_division=0,
            )
        )

    best_index = int(np.argmax(scores))

    return (
        float(thresholds[best_index]),
        float(scores[best_index]),
    )


# =====================================================
# 5. SAVE PREDICTIONS
# =====================================================

def save_predictions(row_ids, y_true, y_proba, threshold, filename):
    """Xuất CSV đúng hợp đồng của nhóm."""

    predictions = pd.DataFrame({
        "row_id": np.asarray(row_ids),
        "y_true": np.asarray(y_true, dtype=int),
        "y_pred": (
            np.asarray(y_proba) >= threshold
        ).astype(int),
        "y_proba": np.asarray(y_proba, dtype=float),
    })

    predictions = predictions[PRED_COLUMNS]

    predictions.to_csv(
        OUTPUT_DIR / filename,
        index=False,
    )

    return predictions


# =====================================================
# 6. MAIN PIPELINE
# =====================================================

def main():

    print("=" * 60)
    print("MEMBER C - MOCK CLASSIFICATION")
    print("=" * 60)

    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Không tìm thấy dữ liệu: {DATA_FILE}"
        )

    df = pd.read_csv(DATA_FILE)

    required_columns = {
        "row_id", "split", "y", "duration"
    }

    missing = required_columns - set(df.columns)

    if missing:
        raise ValueError(
            f"Thiếu cột bắt buộc: {sorted(missing)}"
        )

    train_df = df[df["split"] == "train"].copy()
    test_df = df[df["split"] == "test"].copy()

    if train_df.empty or test_df.empty:
        raise ValueError("Train hoặc test đang rỗng.")

    # Loại row_id, split, y và duration khỏi đặc trưng
    excluded = [
        "row_id",
        "split",
        "y",
        "duration",
    ]

    feature_columns = [
        col for col in df.columns
        if col not in excluded
    ]

    X_train = train_df[feature_columns].copy()
    X_test = test_df[feature_columns].copy()

    y_train = train_df["y"].astype(int)
    y_test = test_df["y"].astype(int)

    if y_train.nunique() != 2:
        raise ValueError("Train phải có đủ hai lớp 0 và 1.")

    print("Train:", len(train_df))
    print("Test:", len(test_df))
    print("Features:", len(feature_columns))

    # So sánh hai chiến lược unknown
    strategies = ["keep_unknown", "mode_train"]

    experiments = {}

    for strategy in strategies:

        print(f"\n{'=' * 50}")
        print("STRATEGY:", strategy)
        print("=" * 50)

        preprocessor = build_preprocessor(
            X_train,
            strategy,
        )

        models = build_models(preprocessor)

        for model_name, (pipeline, param_grid) in models.items():

            print(f"\nTuning: {model_name}")

            search = GridSearchCV(
                estimator=clone(pipeline),
                param_grid=param_grid,
                scoring="average_precision",
                cv=make_cv(),
                n_jobs=-1,
                refit=True,
            )

            search.fit(X_train, y_train)

            # OOF predictions trên train
            oof_proba = cross_val_predict(
                clone(search.best_estimator_),
                X_train,
                y_train,
                cv=make_cv(),
                method="predict_proba",
                n_jobs=-1,
            )[:, 1]

            threshold, oof_f1 = select_threshold(
                y_train,
                oof_proba,
            )

            experiments[(strategy, model_name)] = {
                "best_estimator": search.best_estimator_,
                "best_params": search.best_params_,
                "cv_average_precision": float(search.best_score_),
                "threshold": threshold,
                "oof_f1": oof_f1,
            }

            print("Best params:", search.best_params_)
            print("CV AP:", round(search.best_score_, 4))
            print("Threshold:", threshold)
            print("OOF F1:", round(oof_f1, 4))

    # Chọn strategy tốt nhất dựa trên CV
    best_key = max(
        experiments,
        key=lambda key: experiments[key][
            "cv_average_precision"
        ],
    )

    best_strategy, best_model = best_key

    print("\nBest strategy:", best_strategy)
    print("Best model:", best_model)

    # Xuất dự đoán test cho 3 mô hình
    results = {}

    for model_name in [
        "logistic",
        "decision_tree",
        "random_forest",
    ]:

        item = experiments[(best_strategy, model_name)]

        estimator = item["best_estimator"]
        threshold = item["threshold"]

        y_proba = estimator.predict_proba(X_test)[:, 1]

        predictions = save_predictions(
            test_df["row_id"],
            y_test,
            y_proba,
            threshold,
            f"mock_pred_{model_name}.csv",
        )

        results[model_name] = predictions

    # Chọn mô hình tốt nhất
    final_predictions = results[best_model]

    final_predictions.to_csv(
        OUTPUT_DIR / "mock_pred_final.csv",
        index=False,
    )

    # Bảng so sánh mô hình
    comparison = []

    threshold_comparison = []

    for (strategy, model_name), item in experiments.items():

        comparison.append({
            "strategy": strategy,
            "model": model_name,
            "cv_average_precision": item[
                "cv_average_precision"
            ],
            "best_params": json.dumps(
                item["best_params"],
                ensure_ascii=False,
            ),
        })

        threshold_comparison.append({
            "strategy": strategy,
            "model": model_name,
            "threshold": item["threshold"],
            "oof_f1": item["oof_f1"],
        })

    pd.DataFrame(comparison).to_csv(
        OUTPUT_DIR / "mock_model_comparison.csv",
        index=False,
    )

    pd.DataFrame(threshold_comparison).to_csv(
        OUTPUT_DIR / "mock_threshold_comparison.csv",
        index=False,
    )

    # Metrics JSON
    summary = {
        "data_source": "data/sample/mock_bank_clean.csv",
        "data_status": "MOCK_ONLY_NOT_FOR_FINAL_REPORT",
        "train_rows": len(train_df),
        "test_rows": len(test_df),
        "features": feature_columns,
        "selected_strategy": best_strategy,
        "selected_model": best_model,
        "selected_threshold": experiments[best_key]["threshold"],
        "selected_cv_average_precision": experiments[
            best_key
        ]["cv_average_precision"],
        "selected_oof_f1": experiments[best_key]["oof_f1"],
        "experiments": {
            f"{strategy}_{model}": {
                "best_params": item["best_params"],
                "cv_average_precision": item[
                    "cv_average_precision"
                ],
                "threshold": item["threshold"],
                "oof_f1": item["oof_f1"],
            }
            for (strategy, model), item in experiments.items()
        },
    }

    with open(
        OUTPUT_DIR / "mock_metrics.json",
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            summary,
            file,
            ensure_ascii=False,
            indent=4,
        )

    # README
    readme = f"""# Member C - Mock Predictions

WARNING: MOCK DATA ONLY. NOT FOR FINAL REPORT.

## Dataset

- Source: data/sample/mock_bank_clean.csv
- Train rows: {len(train_df)}
- Test rows: {len(test_df)}
- Duration: excluded from model features.

## Selected configuration

- Strategy: {best_strategy}
- Model: {best_model}
- Threshold: {experiments[best_key]['threshold']:.4f}
- CV Average Precision: {experiments[best_key]['cv_average_precision']:.4f}
- OOF F1: {experiments[best_key]['oof_f1']:.4f}

## Prediction schema

row_id, y_true, y_pred, y_proba

Only test rows are exported.

## Files

- mock_pred_logistic.csv
- mock_pred_decision_tree.csv
- mock_pred_random_forest.csv
- mock_pred_final.csv
- mock_model_comparison.csv
- mock_threshold_comparison.csv
- mock_metrics.json

## Important

These outputs are generated from mock data for parallel development.
Regenerate official predictions after B provides
data/processed/bank_clean_v1.parquet and completes
src/preprocess.py.
"""

    (OUTPUT_DIR / "README.md").write_text(
        readme,
        encoding="utf-8",
    )

    print("\n" + "=" * 60)
    print("MOCK PREDICTIONS EXPORTED SUCCESSFULLY")
    print("=" * 60)

    for file in sorted(OUTPUT_DIR.iterdir()):
        if file.is_file():
            print(file.name)

    print("\nOutput directory:", OUTPUT_DIR)


if __name__ == "__main__":
    main()
