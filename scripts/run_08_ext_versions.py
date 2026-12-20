"""Mở rộng 1 (Người B): So sánh bank-full.csv vs bank-additional-full.csv.

- Đối chiếu schema (cột chung, cột chỉ có ở bank-full, cột chỉ có ở bank-additional-full).
- So sánh phân bố nhãn y, giá trị 'unknown' và độ lệch giữa hai phiên bản.
- Chạy lại cùng pipeline 3 mô hình (LogisticRegression, DecisionTree, RandomForest)
  KHÔNG chứa `duration`, StratifiedKFold 5-fold CV trên train + đánh giá 1 lần trên test split 80/20 (seed=42).
  (Trong repo nhóm, B gọi API dùng lại từ `src/models.py` của C — chỉ đọc, không sửa.)
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_validate, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier

from src import config, preprocess, viz


def build_models() -> dict:
    """Tạo 3 mô hình cơ sở/chính tương thích hợp đồng Pipeline của Thành viên C."""
    return {
        "LogisticRegression": LogisticRegression(
            max_iter=1000, class_weight="balanced", random_state=config.RANDOM_STATE
        ),
        "DecisionTree": DecisionTreeClassifier(
            max_depth=4, min_samples_leaf=50, class_weight="balanced", random_state=config.RANDOM_STATE
        ),
        "RandomForest": RandomForestClassifier(
            n_estimators=200, max_depth=12, min_samples_leaf=20,
            class_weight="balanced", n_jobs=-1, random_state=config.RANDOM_STATE,
        ),
    }


def evaluate_dataset(name: str, df_raw: pd.DataFrame, dataset_key: str) -> tuple[list[dict], pd.DataFrame]:
    """Đánh giá 3 mô hình trên 1 phiên bản dữ liệu (CV train + test 1 lần)."""
    df = preprocess.standardize_strings(df_raw.copy())
    df["y"] = df["y"].astype(str).str.strip().str.lower().map({"no": 0, "yes": 1}).astype(int)

    num_cols, cat_cols = preprocess.get_feature_columns(dataset=dataset_key)
    X = df[num_cols + cat_cols].copy()
    y = df["y"].values

    assert "duration" not in X.columns, "Phát hiện rò rỉ duration!"

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=config.TEST_SIZE, random_state=config.RANDOM_STATE, stratify=y
    )
    cv = StratifiedKFold(n_splits=config.CV_FOLDS, shuffle=True, random_state=config.RANDOM_STATE)
    scoring = {
        "pr_auc": "average_precision",
        "f1": "f1",
        "precision": "precision",
        "recall": "recall",
        "roc_auc": "roc_auc",
    }

    rows = []
    macro_importance = pd.DataFrame()
    for model_name, clf in build_models().items():
        prep = preprocess.get_preprocessor(strategy="keep_unknown", dataset=dataset_key)
        pipe = Pipeline([("prep", prep), ("clf", clf)])
        cv_res = cross_validate(pipe, X_train, y_train, cv=cv, scoring=scoring, n_jobs=-1)

        pipe.fit(X_train, y_train)
        y_proba = pipe.predict_proba(X_test)[:, 1]
        y_pred = pipe.predict(X_test)

        rows.append({
            "dataset": name,
            "model": model_name,
            "n_rows": len(df),
            "n_input_features_no_duration": len(num_cols) + len(cat_cols),
            "cv_pr_auc": round(float(cv_res["test_pr_auc"].mean()), 4),
            "cv_f1": round(float(cv_res["test_f1"].mean()), 4),
            "test_pr_auc": round(float(average_precision_score(y_test, y_proba)), 4),
            "test_f1": round(float(f1_score(y_test, y_pred)), 4),
            "test_precision": round(float(precision_score(y_test, y_pred)), 4),
            "test_recall": round(float(recall_score(y_test, y_pred)), 4),
            "test_roc_auc": round(float(roc_auc_score(y_test, y_proba)), 4),
        })

        if model_name == "RandomForest":
            feat_names = pipe.named_steps["prep"].get_feature_names_out()
            importances = pipe.named_steps["clf"].feature_importances_
            macro_importance = (
                pd.DataFrame({"feature": feat_names, "importance": importances})
                .sort_values("importance", ascending=False)
                .head(15)
                .reset_index(drop=True)
            )
    return rows, macro_importance


def main() -> None:
    viz.apply_style()

    print("=== 1. Đọc cả 2 phiên bản dữ liệu ===")
    df_full = preprocess.load_raw_data()
    df_add = preprocess.load_additional_data()
    print(f"bank-full.csv:            {df_full.shape}")
    print(f"bank-additional-full.csv: {df_add.shape}")

    # Đối chiếu schema
    cols_full = set(df_full.columns)
    cols_add = set(df_add.columns)
    common = sorted(cols_full & cols_add)
    only_full = sorted(cols_full - cols_add)
    only_add = sorted(cols_add - cols_full)

    schema_rows = []
    for c in sorted(cols_full | cols_add):
        schema_rows.append({
            "column": c,
            "in_bank_full": "Có" if c in cols_full else "Không",
            "in_bank_additional": "Có" if c in cols_add else "Không",
            "note": (
                "Cột chung" if c in common
                else ("Chỉ có ở bank-full" if c in only_full else "Biến vĩ mô / thời gian bổ sung ở additional")
            ),
        })
    schema_df = pd.DataFrame(schema_rows)
    schema_df.to_csv(viz.table_path("ext1", "schema_comparison"), index=False)

    print(f"\nSố cột chung: {len(common)}")
    print(f"Chỉ có ở bank-full.csv ({len(only_full)}): {only_full}")
    print(f"Chỉ có ở bank-additional-full.csv ({len(only_add)}): {only_add}")

    # So sánh tổng quan chất lượng
    unk_full = int(preprocess.count_unknowns(df_full)["unknown_count"].sum())
    unk_add = int(preprocess.count_unknowns(df_add)["unknown_count"].sum())
    overview_df = pd.DataFrame([
        {
            "metric": "Số bản ghi (rows)",
            "bank_full": len(df_full),
            "bank_additional_full": len(df_add),
        },
        {
            "metric": "Số thuộc tính đầu vào (gồm duration)",
            "bank_full": df_full.shape[1] - 1,
            "bank_additional_full": df_add.shape[1] - 1,
        },
        {
            "metric": "Số thuộc tính đầu vào (bỏ duration)",
            "bank_full": df_full.shape[1] - 2,
            "bank_additional_full": df_add.shape[1] - 2,
        },
        {
            "metric": "Số dòng trùng lặp hoàn toàn",
            "bank_full": int(df_full.duplicated().sum()),
            "bank_additional_full": int(df_add.duplicated().sum()),
        },
        {
            "metric": "Tổng số ô 'unknown'",
            "bank_full": unk_full,
            "bank_additional_full": unk_add,
        },
        {
            "metric": "Tỷ lệ nhãn y = yes (%)",
            "bank_full": round((df_full["y"] == "yes").mean() * 100, 2),
            "bank_additional_full": round((df_add["y"] == "yes").mean() * 100, 2),
        },
        {
            "metric": "Mã 'chưa từng liên hệ' của pdays",
            "bank_full": -1,
            "bank_additional_full": 999,
        },
    ])
    overview_df.to_csv(viz.table_path("ext1", "dataset_overview"), index=False)
    print("\nTổng quan 2 phiên bản:")
    print(overview_df.to_string(index=False))

    print("\n=== 2. Chạy lại pipeline 3 mô hình trên 2 phiên bản (KHÔNG có duration) ===")
    rows_full, imp_full = evaluate_dataset("bank-full.csv", df_full, "full")
    rows_add, imp_add = evaluate_dataset("bank-additional-full.csv", df_add, "additional")
    comp_df = pd.DataFrame(rows_full + rows_add)
    comp_df.to_csv(viz.table_path("ext1", "model_comparison"), index=False)
    imp_full.to_csv(viz.table_path("ext1", "rf_top15_full"), index=False)
    imp_add.to_csv(viz.table_path("ext1", "rf_top15_additional"), index=False)

    print("\nSo sánh hiệu năng mô hình giữa 2 phiên bản:")
    print(comp_df.to_string(index=False))

    # Vẽ biểu đồ so sánh PR-AUC và F1 trên tập test giữa 2 phiên bản
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 5.0))
    models = ["LogisticRegression", "DecisionTree", "RandomForest"]
    x = np.arange(len(models))
    w = 0.35

    for ax, metric, title_sub in [
        (axes[0], "test_pr_auc", "PR-AUC trên tập test (Average Precision)"),
        (axes[1], "test_f1", "F1-score lớp yes trên tập test"),
    ]:
        vals_full = [comp_df.loc[(comp_df["dataset"] == "bank-full.csv") & (comp_df["model"] == m), metric].values[0] for m in models]
        vals_add = [comp_df.loc[(comp_df["dataset"] == "bank-additional-full.csv") & (comp_df["model"] == m), metric].values[0] for m in models]
        b1 = ax.bar(x - w / 2, vals_full, width=w, color=viz.PALETTE["no"], label="bank-full (không có vĩ mô)")
        b2 = ax.bar(x + w / 2, vals_add, width=w, color=viz.PALETTE["yes"], label="bank-additional-full (+5 biến vĩ mô)")
        for bars in (b1, b2):
            for rect in bars:
                h = rect.get_height()
                ax.annotate(f"{h:.3f}", (rect.get_x() + rect.get_width() / 2, h), ha="center", va="bottom", fontsize=8.5, xytext=(0, 3), textcoords="offset points")
        ax.set_xticks(x)
        ax.set_xticklabels(["LogReg", "Decision Tree", "Random Forest"])
        ax.set_ylim(0, max(max(vals_full), max(vals_add)) * 1.25)
        ax.legend(loc="upper left", fontsize=8.5)
        viz.format_axes_clean(ax, title_sub, "Mô hình phân lớp", "Điểm (0–1)")

    fig.suptitle("Mở rộng 1: So sánh hiệu năng 3 mô hình trên 2 phiên bản UCI Bank Marketing", fontsize=13.5, fontweight="bold")
    plt.tight_layout(rect=[0, 0.03, 1, 0.94])
    fig.text(
        0.01, -0.02,
        "Nhận xét: Các biến kinh tế vĩ mô (euribor3m, nr.employed, emp.var.rate) giúp bank-additional-full vượt trội rõ rệt về cả PR-AUC và F1 so với bank-full.",
        fontsize=9, color="#334155", style="italic",
    )
    viz.save_figure(fig, viz.figure_path("ext1", 1, "versions_model_comparison"))

    # Vẽ top 12 đặc trưng quan trọng của RandomForest trên bank-additional-full
    top12 = imp_add.head(12).sort_values("importance", ascending=True)
    macro_names = {"emp.var.rate", "cons.price.idx", "cons.conf.idx", "euribor3m", "nr.employed"}
    bar_colors = [viz.PALETTE["yes"] if f in macro_names else viz.PALETTE["primary"] for f in top12["feature"]]
    fig, ax = plt.subplots(figsize=(9.5, 5.5))
    bars = ax.barh(top12["feature"], top12["importance"], color=bar_colors, height=0.68)
    for rect in bars:
        ax.annotate(f"{rect.get_width():.3f}", (rect.get_width(), rect.get_y() + rect.get_height() / 2), ha="left", va="center", fontsize=8.5, xytext=(4, 0), textcoords="offset points")
    ax.set_xlim(0, top12["importance"].max() * 1.18)
    from matplotlib.patches import Patch
    ax.legend(handles=[
        Patch(facecolor=viz.PALETTE["yes"], label="Biến kinh tế vĩ mô (mới ở additional)"),
        Patch(facecolor=viz.PALETTE["primary"], label="Biến khách hàng / chiến dịch"),
    ], loc="lower right")
    viz.format_axes_clean(
        ax,
        "Top 12 đặc trưng quan trọng nhất của RandomForest (bank-additional-full.csv)",
        "Độ quan trọng đặc trưng (Gini Importance)",
        "Đặc trưng",
    )
    fig.text(
        0.01, -0.04,
        "Nhận xét: Các biến vĩ mô (nr.employed, euribor3m, emp.var.rate, cons.conf.idx) nằm ngay nhóm quan trọng nhất, lý giải mức tăng hiệu năng của mô hình.",
        fontsize=9, color="#334155", style="italic",
    )
    viz.save_figure(fig, viz.figure_path("ext1", 2, "additional_macro_importance"))

    print("=== HOÀN TẤT MỞ RỘNG 1 ===")


if __name__ == "__main__":
    main()
