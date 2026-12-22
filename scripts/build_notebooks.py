"""Tạo 3 notebook chuẩn của Người B: 01_preprocess.ipynb, 02_eda.ipynb, 08_ext_versions.ipynb.

Tuân thủ quy tắc Git của nhóm:
- Mỗi notebook sạch, cấu trúc markdown + code rõ ràng, chạy lại từ trên xuống dưới.
- Clear All Outputs (output trống) trước khi commit để tránh conflict JSON.
"""
from __future__ import annotations

from pathlib import Path
import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
NB_DIR = ROOT / "notebooks"
NB_DIR.mkdir(parents=True, exist_ok=True)


def md(text: str):
    return nbf.v4.new_markdown_cell(text.strip())


def code(src: str):
    return nbf.v4.new_code_cell(src.strip())


def build_nb_01() -> nbf.NotebookNode:
    nb = nbf.v4.new_notebook()
    nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
    nb.cells = [
        md("""
# 01 — Tiền xử lý dữ liệu & Kiểm tra chất lượng (Khối B — Người B)

**Đề tài:** Đề 5 — Dự đoán khách hàng gửi tiết kiệm từ chiến dịch tiếp thị ngân hàng (`UCI Bank Marketing`).  
**Nhánh Git:** `feat/b-preprocess`  
**Mục tiêu:**
1. Đọc `data/raw/bank-full.csv` (`sep=";"`, 45.211 bản ghi, 17 cột).
2. Kiểm tra chất lượng dữ liệu: giá trị thiếu/`"unknown"`, trùng lặp, nhất quán nghiệp vụ, ngoại lai IQR (không áp IQR cho `pdays`).
3. So sánh **≥ 2 chiến lược xử lý `"unknown"`** (`keep_unknown` vs `mode_train`) bằng **5-fold Stratified CV chỉ trên tập train** (tuyệt đối không nhìn tập test).
4. Thực hiện chuyển hóa (`signed_log1p` cho `balance`, rời rạc hóa cố định `age_group`/`balance_group`, tách cờ `was_contacted_before`).
5. Giảm chiều **PCA** (chỉ fit trên train) và đánh giá ảnh hưởng lên CV.
6. Xuất dữ liệu sạch bất biến theo hợp đồng: `data/processed/bank_clean_v1.parquet` và `data/processed/data_dictionary.csv`.
        """),
        code("""
import sys
from pathlib import Path
ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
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
viz.apply_style()
        """),
        md("## 1. Đọc dữ liệu gốc & kiểm tra tổng quan"),
        code("""
raw_df = preprocess.load_raw_data()
print("Shape gốc:", raw_df.shape)
print("Số ô NaN thực tế:", int(raw_df.isna().sum().sum()))
print("Số dòng trùng lặp hoàn toàn:", int(raw_df.duplicated().sum()))
raw_df.head(5)
        """),
        md("## 2. Đếm giá trị `'unknown'`, kiểm tra mất cân bằng nhãn & ngoại lai IQR"),
        code("""
display(raw_df["y"].value_counts().to_frame("count").assign(pct=lambda d: (d["count"]/len(raw_df)*100).round(2)))
display(preprocess.count_unknowns(raw_df))
display(preprocess.summarize_outliers_iqr(raw_df, preprocess.IQR_OUTLIER_COLS_FULL, factor=1.5))
        """),
        md("""
> **Lưu ý quan trọng:**
> - `pdays = -1` có nghĩa nghiệp vụ là *chưa từng liên hệ ở chiến dịch trước* (36.954 dòng), **không** áp IQR như biến liên tục.
> - `previous` có `Q1 = Q3 = 0` nên `IQR = 0`; nếu cap máy móc theo `1.5 × IQR` sẽ xóa sạch thông tin `previous > 0`. Trong thực tế mô hình hóa, ta **chỉ cap `balance` và `campaign`** (theo ngưỡng tính từ train) hoặc dùng `signed_log1p(balance)` + cờ `was_contacted_before`.
        """),
        md("## 3. Xây dựng & lưu `bank_clean_v1.parquet` và `data_dictionary.csv`"),
        code("""
clean_df, train_iqr_bounds = preprocess.build_clean_dataset(raw_df)
clean_df.to_parquet(config.CLEAN_DATA_PATH, index=False)

data_dict = preprocess.build_data_dictionary(raw_df, clean_df)
data_dict.to_csv(config.DATA_DICT_PATH, index=False, encoding="utf-8-sig")

print("Đã lưu:", config.CLEAN_DATA_PATH, clean_df.shape)
print("Đã lưu:", config.DATA_DICT_PATH, data_dict.shape)
clean_df.groupby("split")["y"].agg(["count", "sum", "mean"]).assign(yes_pct=lambda d: (d["mean"]*100).round(3))
        """),
        md("## 4. So sánh 2 chiến lược xử lý `'unknown'` trên 5-fold Stratified CV (chỉ tập train)"),
        code("""
train_df = clean_df[clean_df[config.SPLIT_COL] == "train"].copy()
num_cols, cat_cols = preprocess.get_feature_columns("full")
assert "duration" not in (num_cols + cat_cols), "CẢNH BÁO: duration bị lọt vào đặc trưng!"

X_train = train_df[num_cols + cat_cols]
y_train = train_df[config.TARGET].values
cv = StratifiedKFold(n_splits=config.CV_FOLDS, shuffle=True, random_state=config.RANDOM_STATE)
scoring = {"pr_auc": "average_precision", "f1": "f1", "precision": "precision", "recall": "recall", "roc_auc": "roc_auc"}

rows = []
for strat, use_log in [("keep_unknown", False), ("mode_train", False), ("keep_unknown", True)]:
    pipe = Pipeline([
        ("prep", preprocess.get_preprocessor(strategy=strat, dataset="full", use_signed_log_balance=use_log)),
        ("clf", LogisticRegression(max_iter=1000, class_weight="balanced", random_state=config.RANDOM_STATE)),
    ])
    res = cross_validate(pipe, X_train, y_train, cv=cv, scoring=scoring, n_jobs=-1)
    rows.append({
        "strategy": strat,
        "signed_log_balance": use_log,
        **{f"{k}_mean": round(float(res[f"test_{k}"].mean()), 4) for k in scoring},
    })
pd.DataFrame(rows)
        """),
        md("## 5. Giảm chiều PCA (chỉ fit trên tập train)"),
        code("""
prep_pca = preprocess.get_preprocessor(strategy="keep_unknown", dataset="full", use_signed_log_balance=True)
X_enc = prep_pca.fit_transform(X_train)
pca = PCA(random_state=config.RANDOM_STATE).fit(X_enc)
cum_var = np.cumsum(pca.explained_variance_ratio_)
print(f"Tổng chiều sau One-Hot: {X_enc.shape[1]}")
print("PC giữ 80%:", int(np.searchsorted(cum_var, 0.80)+1),
      "| 90%:", int(np.searchsorted(cum_var, 0.90)+1),
      "| 95%:", int(np.searchsorted(cum_var, 0.95)+1))
        """),
        md("## 6. Chạy script xuất đầy đủ bảng & biểu đồ Khối B"),
        code("""
# Chạy toàn bộ để tái lập mọi bảng CSV và hình PNG của Khối B
from scripts.run_01_preprocess import main as run_b
summary_b = run_b()
summary_b
        """),
    ]
    return nb


def build_nb_02() -> nbf.NotebookNode:
    nb = nbf.v4.new_notebook()
    nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
    nb.cells = [
        md("""
# 02 — Trực quan hóa dữ liệu khám phá (EDA) — Khối C (Người B)

**Mục tiêu:** Xây dựng **9 biểu đồ thuộc 5 loại khác nhau** (vượt yêu cầu tối thiểu ≥ 8 biểu đồ, ≥ 4 loại):
1. `fig_c_01_target_imbalance.png` — Bar chart phân bố nhãn `y` (mất cân bằng lớp).
2. `fig_c_02_rate_by_job.png` — Horizontal bar tỷ lệ đăng ký theo nghề nghiệp (`job`).
3. `fig_c_03_rate_by_education.png` — Bar chart tỷ lệ đăng ký theo học vấn (`education`).
4. `fig_c_04_volume_and_rate_by_month.png` — Combo bar + line theo tháng (`month`).
5. `fig_c_05_rate_by_contact_poutcome.png` — Grouped/side-by-side bar theo `contact` & `poutcome`.
6. `fig_c_06_age_distribution_by_y.png` — Histogram mật độ độ tuổi (`age`) theo nhãn `y`.
7. `fig_c_07_balance_symlog_by_y.png` — Histogram thang `symlog` + Boxplot số dư (`balance`).
8. `fig_c_08_correlation_heatmap.png` — Heatmap tương quan Pearson (có `duration` chỉ để minh họa rò rỉ).
9. `fig_c_09_rate_by_campaign.png` — Line chart tỷ lệ đăng ký theo số lần gọi (`campaign`).
        """),
        code("""
import sys
from pathlib import Path
ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd
from src import config, viz
viz.apply_style()

df = pd.read_parquet(config.CLEAN_DATA_PATH)
print("Shape:", df.shape, "| Tỷ lệ yes:", round(df["y"].mean()*100, 2), "%")
df.head()
        """),
        md("## Chạy pipeline sinh toàn bộ 9 biểu đồ và bảng tổng hợp EDA"),
        code("""
from scripts.run_02_eda import main as run_eda
run_eda()
        """),
        md("## Kiểm tra danh sách hình đã xuất"),
        code("""
sorted(p.name for p in config.FIGURES_DIR.glob("fig_c_*.png"))
        """),
    ]
    return nb


def build_nb_08() -> nbf.NotebookNode:
    nb = nbf.v4.new_notebook()
    nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
    nb.cells = [
        md("""
# 08 — Mở rộng 1: So sánh hai phiên bản dữ liệu UCI Bank Marketing (Người B)

**Phạm vi:** So sánh `bank-full.csv` (45.211 dòng, 16 đầu vào + `y`) với `bank-additional-full.csv` (41.188 dòng, 20 đầu vào + `y`).  
**Điểm khác biệt schema chính:**
- `bank-additional-full.csv` **không có** `balance`, `day`.
- `bank-additional-full.csv` **bổ sung** `day_of_week` và **5 biến kinh tế vĩ mô**: `emp.var.rate`, `cons.price.idx`, `cons.conf.idx`, `euribor3m`, `nr.employed`.
- Mã chưa từng liên hệ của `pdays`: `-1` ở `bank-full.csv`, `999` ở `bank-additional-full.csv`.

**Lưu ý phối hợp nhóm:** Khi repo nhóm có `src/models.py` của Thành viên C, notebook gọi trực tiếp API train–predict dùng lại (chỉ đọc, không sửa file của C).
        """),
        code("""
import sys
from pathlib import Path
ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.run_08_ext_versions import main as run_ext1
run_ext1()
        """),
        md("## Đọc lại bảng so sánh hiệu năng giữa 2 phiên bản dữ liệu"),
        code("""
import pandas as pd
from src import viz
display(pd.read_csv(viz.table_path("ext1", "schema_comparison")))
display(pd.read_csv(viz.table_path("ext1", "dataset_overview")))
display(pd.read_csv(viz.table_path("ext1", "model_comparison")))
        """),
    ]
    return nb


def main() -> None:
    for name, builder in [
        ("01_preprocess.ipynb", build_nb_01),
        ("02_eda.ipynb", build_nb_02),
        ("08_ext_versions.ipynb", build_nb_08),
    ]:
        nb = builder()
        nbf.validate(nb)
        out = NB_DIR / name
        nbf.write(nb, out)
        print(f"Đã tạo notebook hợp lệ (cleared outputs): {out}")


if __name__ == "__main__":
    main()
