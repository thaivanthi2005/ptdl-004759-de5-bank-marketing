
"""Mô hình phân lớp — Owner: C.

Các mô hình:
- Logistic Regression
- Decision Tree
- Random Forest

Yêu cầu:
- Mỗi mô hình là Pipeline(preprocessor, classifier).
- Không sử dụng duration.
- Tuning bằng StratifiedKFold 5-fold trên train.
- So sánh keep_unknown và mode_train.
- Chọn threshold từ OOF predictions trên train.
- Không dùng test để chọn mô hình hoặc threshold.
- Xuất predictions đúng hợp đồng của nhóm.
"""

from __future__ import annotations

import json

import numpy as np
import pandas as pd

from sklearn.base import clone
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import (
    GridSearchCV,
    StratifiedKFold,
    cross_val_predict,
)
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier

from src.config import (
    BANK_CLEAN_FILE,
    DROP_FOR_MODEL,
    PRED_COLUMNS,
    PREDICTIONS_DIR,
    PRED_FINAL_FILE,
    RANDOM_STATE,
    ROW_ID_COL,
    SPLIT_COL,
    TARGET,
    TEST_SPLIT,
    TRAIN_SPLIT,
)
from src.preprocess import get_preprocessor


def build_models(strategy: str = "keep_unknown") -> dict:
    """Tạo ba Pipeline và lưới tham số để tuning."""

    models = {
        "logistic": (
            Pipeline([
                ("preprocessor", get_preprocessor(strategy)),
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
                ("preprocessor", get_preprocessor(strategy)),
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
                ("preprocessor", get_preprocessor(strategy)),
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


def make_cv() -> StratifiedKFold:
    """Tạo StratifiedKFold 5-fold dùng thống nhất."""

    return StratifiedKFold(
        n_splits=5,
        shuffle=True,
        random_state=RANDOM_STATE,
    )


def tune_model(
    pipeline: Pipeline,
    param_grid: dict,
    X_train: pd.DataFrame,
    y_train: pd.Series,
) -> GridSearchCV:
    """Tuning tham số bằng GridSearchCV trên tập train."""

    search = GridSearchCV(
        estimator=clone(pipeline),
        param_grid=param_grid,
        scoring="average_precision",
        cv=make_cv(),
        n_jobs=-1,
        refit=True,
        verbose=0,
    )

    search.fit(X_train, y_train)

    return search


def select_threshold(
    y_true,
    y_proba,
) -> tuple[float, float]:
    """Chọn threshold có F1 cao nhất từ OOF predictions."""

    thresholds = np.arange(0.10, 0.91, 0.01)

    scores = []

    for threshold in thresholds:
        y_pred = (np.asarray(y_proba) >= threshold).astype(int)

        scores.append(
            f1_score(
                y_true,
                y_pred,
                zero_division=0,
            )
        )

    best_index = int(np.argmax(scores))

    return (
        float(thresholds[best_index]),
        float(scores[best_index]),
    )


def get_oof_predictions(
    estimator: Pipeline,
    X_train: pd.DataFrame,
    y_train: pd.Series,
) -> np.ndarray:
    """Tạo xác suất OOF trên train, không sử dụng test."""

    oof_proba = cross_val_predict(
        clone(estimator),
        X_train,
        y_train,
        cv=make_cv(),
        method="predict_proba",
        n_jobs=-1,
    )[:, 1]

    return oof_proba


def load_clean_data() -> pd.DataFrame:
    """Đọc dữ liệu đã được B làm sạch."""

    if not BANK_CLEAN_FILE.exists():
        raise FileNotFoundError(
            f"Chưa tìm thấy {BANK_CLEAN_FILE}. "
            "Cần chờ B hoàn thành bank_clean_v1.parquet."
        )

    df = pd.read_parquet(BANK_CLEAN_FILE)

    required = {
        ROW_ID_COL,
        SPLIT_COL,
        TARGET,
        *DROP_FOR_MODEL,
    }

    missing = required - set(df.columns)

    if missing:
        raise ValueError(
            f"Dữ liệu thiếu các cột bắt buộc: {sorted(missing)}"
        )

    if not set(df[SPLIT_COL].unique()).issubset(
        {TRAIN_SPLIT, TEST_SPLIT}
    ):
        raise ValueError("Cột split chỉ được chứa train hoặc test.")

    if not set(df[TARGET].dropna().unique()).issubset({0, 1}):
        raise ValueError("Cột y phải được mã hóa 0=no và 1=yes.")

    return df


def prepare_features(df: pd.DataFrame):
    """Tách X/y, loại row_id, split, y và duration."""

    excluded = {
        ROW_ID_COL,
        SPLIT_COL,
        TARGET,
        *DROP_FOR_MODEL,
    }

    feature_columns = [
        column
        for column in df.columns
        if column not in excluded
    ]

    if not feature_columns:
        raise ValueError("Không tìm thấy cột đặc trưng.")

    X = df[feature_columns].copy()
    y = df[TARGET].astype(int).copy()

    return X, y


def save_predictions(
    row_ids,
    y_true,
    y_proba,
    threshold: float,
    filename: str,
) -> pd.DataFrame:
    """Lưu predictions đúng thứ tự cột trong hợp đồng."""

    PREDICTIONS_DIR.mkdir(parents=True, exist_ok=True)

    result = pd.DataFrame({
        ROW_ID_COL: np.asarray(row_ids),
        "y_true": np.asarray(y_true, dtype=int),
        "y_pred": (
            np.asarray(y_proba) >= threshold
        ).astype(int),
        "y_proba": np.asarray(y_proba, dtype=float),
    })

    result = result[PRED_COLUMNS]

    result.to_csv(
        PREDICTIONS_DIR / filename,
        index=False,
    )

    return result


def train_and_export() -> dict:
    """So sánh mô hình/chiến lược trên train và xuất test predictions.

    Chiến lược tốt nhất được chọn bằng average precision CV trên train.
    Threshold được chọn từ OOF predictions trên train.
    Tập test chỉ được dự đoán sau khi đã chọn xong mô hình và threshold.
    """

    df = load_clean_data()

    train_df = df[df[SPLIT_COL] == TRAIN_SPLIT].copy()
    test_df = df[df[SPLIT_COL] == TEST_SPLIT].copy()

    if train_df.empty or test_df.empty:
        raise ValueError("Tập train hoặc test đang rỗng.")

    X_train, y_train = prepare_features(train_df)
    X_test, y_test = prepare_features(test_df)

    # Bảo đảm cùng thứ tự và cùng tập cột đặc trưng.
    X_test = X_test[X_train.columns]

    strategies = ("keep_unknown", "mode_train")

    experiments = {}

    # Bước 1: So sánh hai chiến lược và ba mô hình bằng CV trên train.
    for strategy in strategies:
        models = build_models(strategy)

        for model_name, (pipeline, param_grid) in models.items():
            print(
                f"\nĐang tuning: {model_name} | "
                f"strategy={strategy}"
            )

            search = tune_model(
                pipeline,
                param_grid,
                X_train,
                y_train,
            )

            oof_proba = get_oof_predictions(
                search.best_estimator_,
                X_train,
                y_train,
            )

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

            print("Best parameters:", search.best_params_)
            print("CV average precision:", search.best_score_)
            print("OOF threshold:", threshold)
            print("OOF F1:", oof_f1)

    # Bước 2: Chọn cấu hình tốt nhất chỉ dựa trên CV train.
    best_key = max(
        experiments,
        key=lambda key: experiments[key]["cv_average_precision"],
    )

    best_strategy, best_model_name = best_key

    print("\nCấu hình tốt nhất:")
    print("Strategy:", best_strategy)
    print("Model:", best_model_name)

    # Bước 3: Xuất dự đoán test cho ba mô hình thuộc strategy tốt nhất.
    results = {}

    for model_name in (
        "logistic",
        "decision_tree",
        "random_forest",
    ):
        item = experiments[(best_strategy, model_name)]

        estimator = item["best_estimator"]
        threshold = item["threshold"]

        # Chỉ đến bước này mới dùng X_test để dự đoán.
        y_proba = estimator.predict_proba(X_test)[:, 1]

        predictions = save_predictions(
            test_df[ROW_ID_COL],
            y_test,
            y_proba,
            threshold,
            f"pred_{model_name}.csv",
        )

        results[model_name] = {
            **item,
            "predictions": predictions,
        }

    # Bước 4: Xuất pred_final.csv theo mô hình tốt nhất.
    final_result = results[best_model_name]["predictions"]

    PREDICTIONS_DIR.mkdir(parents=True, exist_ok=True)

    final_result.to_csv(
        PRED_FINAL_FILE,
        index=False,
    )

    # Bước 5: Ghi thông tin mô hình và threshold.
    summary = {
        "selected_strategy": best_strategy,
        "selected_model": best_model_name,
        "selected_threshold": experiments[best_key]["threshold"],
        "selected_cv_average_precision": experiments[best_key][
            "cv_average_precision"
        ],
        "selected_oof_f1": experiments[best_key]["oof_f1"],
        "experiments": {
            f"{strategy}_{model}": {
                "best_params": item["best_params"],
                "cv_average_precision": item["cv_average_precision"],
                "threshold": item["threshold"],
                "oof_f1": item["oof_f1"],
            }
            for (strategy, model), item in experiments.items()
        },
    }

    with open(
        PREDICTIONS_DIR / "metrics.json",
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            summary,
            file,
            ensure_ascii=False,
            indent=4,
        )

    print("\nĐã xuất dự đoán tại:", PREDICTIONS_DIR)
    print("Mô hình cuối:", best_model_name)
    print("Threshold cuối:", summary["selected_threshold"])

    return {
        "experiments": experiments,
        "results": results,
        "best_model": best_model_name,
        "best_strategy": best_strategy,
        "final_predictions": final_result,
        "summary": summary,
    }
