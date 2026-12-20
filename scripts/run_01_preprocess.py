"""Chạy toàn bộ Khối B: Kiểm tra dữ liệu, làm sạch, so sánh unknown bằng CV, PCA và xuất v1."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.pipeline import Pipeline

from src import config, preprocess, viz


def main() -> dict:
    viz.apply_style()

    print("=== 1. Đọc dữ liệu gốc bank-full.csv ===")
    raw_df = preprocess.load_raw_data()
    print(f"Shape gốc: {raw_df.shape}")
    print(f"Số dòng NaN thực tế: {int(raw_df.isna().sum().sum())}")
    n_dup = int(raw_df.duplicated().sum())
    print(f"Số dòng trùng lặp hoàn toàn: {n_dup}")

    # Kiểm tra mất cân bằng nhãn gốc
    y_counts = raw_df["y"].value_counts()
    y_pct = (raw_df["y"].value_counts(normalize=True) * 100).round(2)
    target_summary = pd.DataFrame({
        "label": y_counts.index,
        "count": y_counts.values,
        "pct": y_pct.values,
    })
    target_summary.to_csv(viz.table_path("b", "target_imbalance"), index=False)
    print("\nPhân bố nhãn y (gốc):")
    print(target_summary.to_string(index=False))

    # Thống kê mô tả biến số
    num_all = ["age", "balance", "day", "duration", "campaign", "pdays", "previous"]
    desc_rows = []
    for col in num_all:
        s = raw_df[col]
        q1, med, q3 = s.quantile([0.25, 0.5, 0.75])
        desc_rows.append({
            "column": col,
            "count": int(s.count()),
            "mean": round(float(s.mean()), 2),
            "std": round(float(s.std()), 2),
            "min": round(float(s.min()), 2),
            "Q1": round(float(q1), 2),
            "median": round(float(med), 2),
            "Q3": round(float(q3), 2),
            "max": round(float(s.max()), 2),
            "IQR": round(float(q3 - q1), 2),
            "skewness": round(float(s.skew()), 2),
        })
    desc_num = pd.DataFrame(desc_rows)
    desc_num.to_csv(viz.table_path("b", "desc_numeric"), index=False)

    # Thống kê mô tả biến phân loại
    cat_all = preprocess.CATEGORICAL_COLS_FULL + ["y"]
    cat_rows = []
    for col in cat_all:
        s = raw_df[col].astype(str)
        vc = s.value_counts()
        n_unk = int((s == "unknown").sum())
        cat_rows.append({
            "column": col,
            "nunique": int(s.nunique()),
            "mode": vc.index[0],
            "mode_count": int(vc.iloc[0]),
            "mode_pct": round(vc.iloc[0] / len(raw_df) * 100, 2),
            "unknown_count": n_unk,
            "unknown_pct": round(n_unk / len(raw_df) * 100, 2),
        })
    desc_cat = pd.DataFrame(cat_rows)
    desc_cat.to_csv(viz.table_path("b", "desc_categorical"), index=False)

    print("\n=== 2. Đếm 'unknown' trước khi xử lý ===")
    unk_before = preprocess.count_unknowns(raw_df)
    unk_before.to_csv(viz.table_path("b", "unknown_before"), index=False)
    print(unk_before.to_string(index=False))

    # Kiểm tra giá trị vô lý / nhất quán
    consistency_checks = [
        {"check": "age < 18 hoặc age > 100", "count": int(((raw_df["age"] < 18) | (raw_df["age"] > 100)).sum()), "note": "Hợp lệ nếu = 0"},
        {"check": "duration < 0", "count": int((raw_df["duration"] < 0).sum()), "note": "Hợp lệ nếu = 0 (nhưng sẽ loại khỏi mô hình)"},
        {"check": "duration == 0", "count": int((raw_df["duration"] == 0).sum()), "note": "Cuộc gọi không thành công / nhấc máy rồi tắt"},
        {"check": "campaign < 1", "count": int((raw_df["campaign"] < 1).sum()), "note": "Hợp lệ nếu = 0"},
        {"check": "previous < 0", "count": int((raw_df["previous"] < 0).sum()), "note": "Hợp lệ nếu = 0"},
        {"check": "day ngoài [1, 31]", "count": int(((raw_df["day"] < 1) | (raw_df["day"] > 31)).sum()), "note": "Hợp lệ nếu = 0"},
        {"check": "pdays == -1 (chưa liên hệ trước)", "count": int((raw_df["pdays"] == -1).sum()), "note": "KHÔNG phải thiếu/ngoại lai — tách cờ was_contacted_before"},
        {"check": "balance < 0 (số dư âm)", "count": int((raw_df["balance"] < 0).sum()), "note": "Hợp lệ (thấu chi) — KHÔNG dùng log thường"},
        {"check": "balance == 0", "count": int((raw_df["balance"] == 0).sum()), "note": "Số dư bằng 0 — dùng symlog / signed_log1p"},
        {"check": "pdays == -1 nhưng previous > 0", "count": int(((raw_df["pdays"] == -1) & (raw_df["previous"] > 0)).sum()), "note": "Kiểm tra nhất quán nghiệp vụ"},
        {"check": "pdays != -1 nhưng previous == 0", "count": int(((raw_df["pdays"] != -1) & (raw_df["previous"] == 0)).sum()), "note": "Kiểm tra nhất quán nghiệp vụ"},
        {"check": "pdays == -1 nhưng poutcome != 'unknown'", "count": int(((raw_df["pdays"] == -1) & (raw_df["poutcome"] != "unknown")).sum()), "note": "Kiểm tra nhất quán nghiệp vụ"},
        {"check": "Dòng trùng lặp hoàn toàn (17 cột)", "count": n_dup, "note": "Kiểm tra trùng lặp"},
        {"check": "Giá trị NaN/null thực tế", "count": int(raw_df.isna().sum().sum()), "note": "Dữ liệu dùng chuỗi 'unknown' thay vì NaN"},
    ]
    df_consistency = pd.DataFrame(consistency_checks)
    df_consistency.to_csv(viz.table_path("b", "consistency_checks"), index=False)
    print("\nKiểm tra nhất quán dữ liệu:")
    print(df_consistency.to_string(index=False))

    print("\n=== 3. Ngoại lai IQR TRƯỚC xử lý (balance, campaign, previous) ===")
    outliers_before = preprocess.summarize_outliers_iqr(raw_df, preprocess.IQR_OUTLIER_COLS_FULL, factor=1.5)
    outliers_before.to_csv(viz.table_path("b", "outliers_before"), index=False)
    print(outliers_before.to_string(index=False))

    print("\n=== 4. Xây dựng bank_clean_v1.parquet và data_dictionary.csv ===")
    clean_df, train_iqr_bounds = preprocess.build_clean_dataset(raw_df)
    clean_df.to_parquet(config.CLEAN_DATA_PATH, index=False)
    print(f"Đã lưu: {config.CLEAN_DATA_PATH} | shape={clean_df.shape}")

    data_dict = preprocess.build_data_dictionary(raw_df, clean_df)
    data_dict.to_csv(config.DATA_DICT_PATH, index=False, encoding="utf-8-sig")
    print(f"Đã lưu: {config.DATA_DICT_PATH} | rows={len(data_dict)}")

    # Kiểm tra cân bằng train/test split
    split_rows = []
    for sp in ["train", "test"]:
        sub = clean_df[clean_df[config.SPLIT_COL] == sp]
        split_rows.append({
            "split": sp,
            "n_rows": len(sub),
            "pct_total": round(len(sub) / len(clean_df) * 100, 2),
            "n_yes": int((sub["y"] == 1).sum()),
            "yes_pct": round(sub["y"].mean() * 100, 3),
        })
    split_df = pd.DataFrame(split_rows)
    diff_pp = abs(split_df.loc[0, "yes_pct"] - split_df.loc[1, "yes_pct"])
    split_df.to_csv(viz.table_path("b", "split_summary"), index=False)
    print(f"\nPhân chia train/test (chênh lệch tỷ lệ yes = {diff_pp:.4f} điểm %):")
    print(split_df.to_string(index=False))

    # So sánh trước/sau capping IQR (tính ngưỡng CHỈ trên train)
    train_df = clean_df[clean_df[config.SPLIT_COL] == "train"].copy()
    train_capped = preprocess.apply_iqr_capping(train_df, train_iqr_bounds)
    clean_before_after_rows = []
    for col in preprocess.IQR_OUTLIER_COLS_FULL:
        q1, q3, low, high = train_iqr_bounds[col]
        b_out = int(((train_df[col] < low) | (train_df[col] > high)).sum())
        a_out = int(((train_capped[col] < low) | (train_capped[col] > high)).sum())
        clean_before_after_rows.append({
            "column": col,
            "train_rows": len(train_df),
            "lower_bound": round(low, 2),
            "upper_bound": round(high, 2),
            "outliers_before_cap": b_out,
            "outliers_before_pct": round(b_out / len(train_df) * 100, 2),
            "outliers_after_cap": a_out,
            "mean_before": round(float(train_df[col].mean()), 2),
            "mean_after": round(float(train_capped[col].mean()), 2),
            "std_before": round(float(train_df[col].std()), 2),
            "std_after": round(float(train_capped[col].std()), 2),
            "max_before": round(float(train_df[col].max()), 2),
            "max_after": round(float(train_capped[col].max()), 2),
        })
    outliers_before_after = pd.DataFrame(clean_before_after_rows)
    outliers_before_after.to_csv(viz.table_path("b", "outliers_before_after_cap"), index=False)
    print("\nTrước / sau capping ngoại lai IQR (tập train):")
    print(outliers_before_after.to_string(index=False))

    # Bảng tổng hợp trước/sau làm sạch
    before_after_all = pd.DataFrame([
        {
            "metric": "Số bản ghi (rows)",
            "before": len(raw_df),
            "after": len(clean_df),
            "note": "Giữ nguyên toàn bộ bản ghi (không trùng lặp, cap ngoại lai thay vì xóa)",
        },
        {
            "metric": "Số cột",
            "before": raw_df.shape[1],
            "after": clean_df.shape[1],
            "note": "Thêm row_id, split, unknown_count_row, has_unknown, age_group, balance_group, was_contacted_before",
        },
        {
            "metric": "Số giá trị 'unknown' (tổng ô)",
            "before": int(unk_before["unknown_count"].sum()),
            "after": int(unk_before["unknown_count"].sum()),
            "note": "Giữ nguyên dạng category/flag trong v1; xử lý trong get_preprocessor(strategy)",
        },
        {
            "metric": "Ngoại lai balance (trên train, 1.5*IQR)",
            "before": int(outliers_before_after.loc[0, "outliers_before_cap"]),
            "after": int(outliers_before_after.loc[0, "outliers_after_cap"]),
            "note": "Capping theo ngưỡng IQR tính trên train (không rò rỉ)",
        },
        {
            "metric": "Ngoại lai campaign (trên train, 1.5*IQR)",
            "before": int(outliers_before_after.loc[1, "outliers_before_cap"]),
            "after": int(outliers_before_after.loc[1, "outliers_after_cap"]),
            "note": "Capping theo ngưỡng IQR tính trên train (không rò rỉ)",
        },
        {
            "metric": "Ngoại lai previous (trên train, 1.5*IQR)",
            "before": int(outliers_before_after.loc[2, "outliers_before_cap"]),
            "after": int(outliers_before_after.loc[2, "outliers_after_cap"]),
            "note": "Capping theo ngưỡng IQR tính trên train (không rò rỉ)",
        },
        {
            "metric": "Số cột đưa vào mô hình (loại duration)",
            "before": 16,
            "after": 15,
            "note": "Loại bỏ hoàn toàn duration để chống rò rỉ thông tin",
        },
    ])
    before_after_all.to_csv(viz.table_path("b", "cleaning_before_after"), index=False)

    print("\n=== 5. So sánh 2 chiến lược xử lý 'unknown' trên CV train (KHÔNG nhìn test) ===")
    num_cols, cat_cols = preprocess.get_feature_columns("full")
    X_train = train_df[num_cols + cat_cols].copy()
    y_train = train_df[config.TARGET].values
    X_train_capped = train_capped[num_cols + cat_cols].copy()

    cv = StratifiedKFold(n_splits=config.CV_FOLDS, shuffle=True, random_state=config.RANDOM_STATE)
    scoring = {
        "pr_auc": "average_precision",
        "f1": "f1",
        "precision": "precision",
        "recall": "recall",
        "roc_auc": "roc_auc",
    }

    experiments = [
        ("keep_unknown", False, False, "Giữ 'unknown' (raw numeric)"),
        ("mode_train", False, False, "Thay mode trên train (raw numeric)"),
        ("keep_unknown", True, False, "Giữ 'unknown' + signed_log(balance)"),
        ("keep_unknown", True, True, "Giữ 'unknown' + signed_log(balance) + IQR cap"),
        ("mode_train", True, True, "Thay mode trên train + signed_log(balance) + IQR cap"),
    ]
    cv_rows = []
    for strat, use_log, use_cap, label in experiments:
        prep = preprocess.get_preprocessor(strategy=strat, dataset="full", use_signed_log_balance=use_log)
        pipe = Pipeline([
            ("prep", prep),
            ("clf", LogisticRegression(max_iter=1000, class_weight="balanced", random_state=config.RANDOM_STATE)),
        ])
        X_use = X_train_capped if use_cap else X_train
        res = cross_validate(pipe, X_use, y_train, cv=cv, scoring=scoring, n_jobs=-1)
        row = {
            "strategy": strat,
            "signed_log_balance": use_log,
            "iqr_cap_train": use_cap,
            "experiment": label,
        }
        for k in scoring:
            row[f"{k}_mean"] = round(float(res[f"test_{k}"].mean()), 4)
            row[f"{k}_std"] = round(float(res[f"test_{k}"].std()), 4)
        cv_rows.append(row)

    cv_compare = pd.DataFrame(cv_rows)
    cv_compare.to_csv(viz.table_path("b", "unknown_strategy_cv"), index=False)
    print(cv_compare[["experiment", "pr_auc_mean", "pr_auc_std", "f1_mean", "precision_mean", "recall_mean", "roc_auc_mean"]].to_string(index=False))

    # Vẽ biểu đồ so sánh chiến lược unknown
    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    df_plot = cv_compare.iloc[:2].copy()
    metrics = ["pr_auc_mean", "f1_mean", "precision_mean", "recall_mean", "roc_auc_mean"]
    labels_m = ["PR-AUC", "F1 (yes)", "Precision (yes)", "Recall (yes)", "ROC-AUC"]
    x = np.arange(len(metrics))
    w = 0.34
    b1 = ax.bar(x - w / 2, df_plot.iloc[0][metrics].values, width=w, color=viz.PALETTE["primary"], label="keep_unknown (giữ nhóm riêng)")
    b2 = ax.bar(x + w / 2, df_plot.iloc[1][metrics].values, width=w, color=viz.PALETTE["secondary"], label="mode_train (điền mode từ train)")
    for bars in (b1, b2):
        for rect in bars:
            h = rect.get_height()
            ax.annotate(f"{h:.4f}", (rect.get_x() + rect.get_width() / 2, h), ha="center", va="bottom", fontsize=8.5, xytext=(0, 3), textcoords="offset points")
    ax.set_xticks(x)
    ax.set_xticklabels(labels_m)
    ax.set_ylim(0, 0.92)
    viz.format_axes_clean(
        ax,
        "So sánh 2 chiến lược xử lý 'unknown' trên 5-fold Stratified CV (tập train)",
        "Độ đo đánh giá (LogisticRegression, class_weight='balanced')",
        "Điểm trung bình (0–1)",
    )
    ax.legend(loc="upper left")
    fig.text(0.01, -0.04, "Nhận xét: Chiến lược keep_unknown đạt điểm PR-AUC, F1 và ROC-AUC cao hơn mode_train vì 'unknown' mang thông tin ẩn (đặc biệt ở contact/poutcome).", fontsize=9, color="#334155", style="italic")
    viz.save_figure(fig, viz.figure_path("b", 1, "unknown_strategy_cv"))

    print("\n=== 6. Giảm chiều PCA (CHỈ fit trên tập train) ===")
    prep_pca = preprocess.get_preprocessor(strategy="keep_unknown", dataset="full", use_signed_log_balance=True)
    X_train_enc = prep_pca.fit_transform(X_train)
    n_features = X_train_enc.shape[1]
    pca = PCA(random_state=config.RANDOM_STATE)
    pca.fit(X_train_enc)
    cum_var = np.cumsum(pca.explained_variance_ratio_)
    n_80 = int(np.searchsorted(cum_var, 0.80) + 1)
    n_90 = int(np.searchsorted(cum_var, 0.90) + 1)
    n_95 = int(np.searchsorted(cum_var, 0.95) + 1)
    print(f"Tổng số chiều sau One-Hot + Scale: {n_features}")
    print(f"Số thành phần chính giữ 80% phương sai: {n_80} | 90%: {n_90} | 95%: {n_95}")

    pca_df = pd.DataFrame({
        "component": np.arange(1, n_features + 1),
        "explained_variance_ratio": np.round(pca.explained_variance_ratio_, 5),
        "cumulative_variance_ratio": np.round(cum_var, 5),
    })
    pca_df.to_csv(viz.table_path("b", "pca_variance"), index=False)

    # So sánh CV có PCA (90% / 95%) và không PCA
    pca_cv_rows = []
    for name, n_comp in [("Không PCA (full features)", None), (f"PCA (90% var, k={n_90})", n_90), (f"PCA (95% var, k={n_95})", n_95)]:
        steps = [("prep", preprocess.get_preprocessor(strategy="keep_unknown", dataset="full", use_signed_log_balance=True))]
        if n_comp is not None:
            steps.append(("pca", PCA(n_components=n_comp, random_state=config.RANDOM_STATE)))
        steps.append(("clf", LogisticRegression(max_iter=1000, class_weight="balanced", random_state=config.RANDOM_STATE)))
        pipe = Pipeline(steps)
        res = cross_validate(pipe, X_train, y_train, cv=cv, scoring={"pr_auc": "average_precision", "f1": "f1", "roc_auc": "roc_auc"}, n_jobs=-1)
        pca_cv_rows.append({
            "config": name,
            "n_features": n_features if n_comp is None else n_comp,
            "pr_auc_mean": round(float(res["test_pr_auc"].mean()), 4),
            "f1_mean": round(float(res["test_f1"].mean()), 4),
            "roc_auc_mean": round(float(res["test_roc_auc"].mean()), 4),
        })
    pca_cv_df = pd.DataFrame(pca_cv_rows)
    pca_cv_df.to_csv(viz.table_path("b", "pca_cv_comparison"), index=False)
    print("\nSo sánh CV có/không PCA:")
    print(pca_cv_df.to_string(index=False))

    # Vẽ Scree Plot + Cumulative Explained Variance
    fig, ax1 = plt.subplots(figsize=(9.5, 5.2))
    comps = np.arange(1, n_features + 1)
    ax1.bar(comps, pca.explained_variance_ratio_ * 100, color="#93C5FD", alpha=0.85, label="Phương sai từng thành phần (%)")
    ax1.set_ylabel("Phương sai giải thích riêng (%)", color=viz.PALETTE["primary"])
    ax1.set_xlabel("Số thành phần chính (PC)")
    ax1.set_ylim(0, max(pca.explained_variance_ratio_ * 100) * 1.25)

    ax2 = ax1.twinx()
    ax2.spines["top"].set_visible(False)
    ax2.plot(comps, cum_var * 100, color=viz.PALETTE["yes"], marker="o", markersize=3.5, linewidth=2, label="Phương sai tích lũy (%)")
    ax2.axhline(90, color="#F59E0B", linestyle="--", linewidth=1.2, label=f"Ngưỡng 90% (k={n_90})")
    ax2.axhline(95, color="#10B981", linestyle=":", linewidth=1.2, label=f"Ngưỡng 95% (k={n_95})")
    ax2.set_ylabel("Phương sai tích lũy (%)", color=viz.PALETTE["yes"])
    ax2.set_ylim(0, 105)

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="center right")
    ax1.set_title("Biểu đồ Scree Plot & phương sai tích lũy của PCA (chỉ fit trên tập train)", fontsize=12.5, fontweight="bold", pad=12)
    fig.text(0.01, -0.04, f"Nhận xét: Từ {n_features} chiều sau mã hóa One-Hot, cần {n_80} PC để giữ 80%, {n_90} PC giữ 90% và {n_95} PC giữ 95% phương sai.", fontsize=9, color="#334155", style="italic")
    viz.save_figure(fig, viz.figure_path("b", 2, "pca_scree_cumulative"))

    # Vẽ hình minh họa trước/sau capping cho balance & campaign
    fig, axes = plt.subplots(2, 2, figsize=(11, 7))
    for idx, col in enumerate(["balance", "campaign"]):
        # Trước
        ax_b = axes[idx, 0]
        ax_b.boxplot(train_df[col], vert=False, patch_artist=True, boxprops=dict(facecolor="#BFDBFE", color=viz.PALETTE["primary"]), medianprops=dict(color=viz.PALETTE["yes"], linewidth=2))
        ax_b.set_title(f"{col} — TRƯỚC capping (train)")
        ax_b.set_xlabel("EUR" if col == "balance" else "Số lần liên hệ")
        ax_b.set_yticks([])
        # Sau
        ax_a = axes[idx, 1]
        ax_a.boxplot(train_capped[col], vert=False, patch_artist=True, boxprops=dict(facecolor="#BBF7D0", color=viz.PALETTE["accent"]), medianprops=dict(color=viz.PALETTE["yes"], linewidth=2))
        ax_a.set_title(f"{col} — SAU capping 1.5×IQR (train)")
        ax_a.set_xlabel("EUR" if col == "balance" else "Số lần liên hệ")
        ax_a.set_yticks([])
    fig.suptitle("So sánh phân bố balance và campaign trước & sau capping ngoại lai IQR (tập train)", fontsize=13, fontweight="bold")
    plt.tight_layout(rect=[0, 0.03, 1, 0.95])
    fig.text(0.01, -0.01, "Nhận xét: Capping giúp giảm mạnh độ lệch và tác động của điểm cực đoan mà vẫn giữ nguyên 100% số lượng bản ghi của tập train.", fontsize=9, color="#334155", style="italic")
    viz.save_figure(fig, viz.figure_path("b", 3, "iqr_capping_before_after"))

    summary = {
        "n_raw": int(len(raw_df)),
        "n_clean": int(len(clean_df)),
        "n_features_encoded": int(n_features),
        "pca_k80": n_80,
        "pca_k90": n_90,
        "pca_k95": n_95,
        "split_yes_diff_pp": float(round(diff_pp, 4)),
    }
    print("\n=== HOÀN TẤT KHỐI B ===")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return summary


if __name__ == "__main__":
    main()
