"""Module tiền xử lý dữ liệu Đề 5 — UCI Bank Marketing (Người B sở hữu).

Nguyên tắc chống rò rỉ dữ liệu (Rubric 4.4):
- KHÔNG bao giờ đưa `duration` vào đặc trưng mô hình/luật/phân cụm.
- Các phép cần fit (imputer, scaler, encoder, PCA) chỉ nằm trong `ColumnTransformer` / `Pipeline`
  và chỉ fit trên tập train.
- `pdays = -1` có nghĩa nghiệp vụ là "chưa từng liên hệ trước", KHÔNG xử lý ngoại lai IQR như biến liên tục.
- `balance` có giá trị âm/0 nên KHÔNG dùng log thường; dùng `signed_log1p` hoặc thang `symlog`.
"""
from __future__ import annotations

from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple, Union

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

try:
    from src import config
except ImportError:
    import config

# Thứ tự tháng chuẩn cho trực quan hóa và phân tích thời gian
MONTH_ORDER = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
DAY_OF_WEEK_ORDER = ["mon", "tue", "wed", "thu", "fri"]

# Cột số và phân loại mặc định của bank-full.csv (KHÔNG chứa duration và y)
NUMERIC_COLS_FULL: List[str] = ["age", "balance", "day", "campaign", "pdays", "previous"]
CATEGORICAL_COLS_FULL: List[str] = [
    "job", "marital", "education", "default", "housing", "loan", "contact", "month", "poutcome"
]
UNKNOWN_CANDIDATE_COLS: List[str] = ["job", "education", "contact", "poutcome"]

# Cột số và phân loại mặc định của bank-additional-full.csv (Mở rộng 1, KHÔNG chứa duration và y)
NUMERIC_COLS_ADDITIONAL: List[str] = [
    "age", "campaign", "pdays", "previous",
    "emp.var.rate", "cons.price.idx", "cons.conf.idx", "euribor3m", "nr.employed",
]
CATEGORICAL_COLS_ADDITIONAL: List[str] = [
    "job", "marital", "education", "default", "housing", "loan",
    "contact", "month", "day_of_week", "poutcome",
]

# Các cột áp dụng kiểm tra / giới hạn ngoại lai IQR (loại trừ pdays vì -1 là mã trạng thái đặc biệt)
IQR_OUTLIER_COLS_FULL: List[str] = ["balance", "campaign", "previous"]

# Ngưỡng rời rạc hóa cố định (domain-driven, không fit theo dữ liệu -> không rò rỉ)
AGE_BINS = [0, 29, 39, 49, 59, 120]
AGE_LABELS = ["18-29", "30-39", "40-49", "50-59", "60+"]

BALANCE_BINS = [-np.inf, 0, 500, 2000, 5000, np.inf]
BALANCE_LABELS = ["<=0", "1-500", "501-2000", "2001-5000", ">5000"]


def replace_unknown_with_nan(X):
    """Thay thế chuỗi 'unknown' bằng np.nan (định nghĩa cấp module để hỗ trợ pickle)."""
    if isinstance(X, pd.DataFrame):
        return X.replace("unknown", np.nan)
    arr = np.asarray(X, dtype=object)
    return np.where(arr == "unknown", np.nan, arr)


def signed_log1p(x: np.ndarray) -> np.ndarray:
    """Biến đổi log có dấu: sign(x) * log1p(|x|), an toàn cho số âm, 0 và dương."""
    arr = np.asarray(x, dtype=float)
    return np.sign(arr) * np.log1p(np.abs(arr))


def load_raw_data(path: Optional[Union[str, Path]] = None, sep: str = ";") -> pd.DataFrame:
    """Đọc dữ liệu thô bank-full.csv (mặc định dấu phân cách `;`)."""
    p = Path(path) if path is not None else Path(config.RAW_BANK_FULL)
    df = pd.read_csv(p, sep=sep)
    return df


def load_additional_data(path: Optional[Union[str, Path]] = None, sep: str = ";") -> pd.DataFrame:
    """Đọc dữ liệu mở rộng bank-additional-full.csv (Mở rộng 1)."""
    p = Path(path) if path is not None else Path(config.RAW_BANK_ADDITIONAL)
    df = pd.read_csv(p, sep=sep)
    return df


def _is_text_or_cat_dtype(series: pd.Series) -> bool:
    """Tương thích cả Pandas 2.x (object) và Pandas 3.x (string/ArrowString)."""
    return (
        pd.api.types.is_object_dtype(series)
        or pd.api.types.is_string_dtype(series)
        or isinstance(series.dtype, pd.CategoricalDtype)
    )


def standardize_strings(df: pd.DataFrame) -> pd.DataFrame:
    """Chuẩn hóa chuỗi: loại khoảng trắng thừa và đưa về chữ thường cho cột văn bản."""
    out = df.copy()
    for col in out.select_dtypes(include=["object", "string"]).columns:
        out[col] = out[col].astype(str).str.strip().str.lower()
    return out


def count_unknowns(df: pd.DataFrame, unknown_token: str = "unknown") -> pd.DataFrame:
    """Đếm số lượng và tỷ lệ giá trị `unknown` ở từng cột."""
    rows = []
    n = len(df)
    for col in df.columns:
        if _is_text_or_cat_dtype(df[col]):
            cnt = int((df[col].astype(str).str.strip().str.lower() == unknown_token).sum())
            if cnt > 0:
                rows.append({
                    "column": col,
                    "unknown_count": cnt,
                    "total_rows": n,
                    "unknown_pct": round(cnt / n * 100, 2),
                })
    result = pd.DataFrame(rows)
    if not result.empty:
        result = result.sort_values("unknown_count", ascending=False).reset_index(drop=True)
    return result


def compute_iqr_bounds(
    df: pd.DataFrame, cols: Iterable[str], factor: float = 1.5
) -> Dict[str, Tuple[float, float, float, float]]:
    """Tính Q1, Q3, ngưỡng dưới, ngưỡng trên theo quy tắc factor * IQR."""
    bounds: Dict[str, Tuple[float, float, float, float]] = {}
    for col in cols:
        q1 = float(df[col].quantile(0.25))
        q3 = float(df[col].quantile(0.75))
        iqr = q3 - q1
        lower = q1 - factor * iqr
        upper = q3 + factor * iqr
        bounds[col] = (q1, q3, lower, upper)
    return bounds


def summarize_outliers_iqr(
    df: pd.DataFrame, cols: Iterable[str] = IQR_OUTLIER_COLS_FULL, factor: float = 1.5
) -> pd.DataFrame:
    """Thống kê số lượng ngoại lai theo quy tắc IQR (trước khi xử lý)."""
    bounds = compute_iqr_bounds(df, cols, factor=factor)
    n = len(df)
    rows = []
    for col, (q1, q3, lower, upper) in bounds.items():
        n_low = int((df[col] < lower).sum())
        n_high = int((df[col] > upper).sum())
        rows.append({
            "column": col,
            "Q1": round(q1, 2),
            "Q3": round(q3, 2),
            "IQR": round(q3 - q1, 2),
            "lower_bound": round(lower, 2),
            "upper_bound": round(upper, 2),
            "n_below": n_low,
            "n_above": n_high,
            "n_outliers": n_low + n_high,
            "outlier_pct": round((n_low + n_high) / n * 100, 2),
            "min": round(float(df[col].min()), 2),
            "max": round(float(df[col].max()), 2),
        })
    return pd.DataFrame(rows)


def apply_iqr_capping(
    df: pd.DataFrame,
    bounds: Dict[str, Tuple[float, float, float, float]],
    inplace: bool = False,
) -> pd.DataFrame:
    """Capping (winsorizing) các cột số theo ngưỡng IQR đã tính (chỉ tính từ train)."""
    out = df if inplace else df.copy()
    for col, (_, _, lower, upper) in bounds.items():
        if col in out.columns:
            out[col] = out[col].clip(lower=lower, upper=upper)
    return out


def add_derived_bins(df: pd.DataFrame, include_balance: bool = True) -> pd.DataFrame:
    """Rời rạc hóa age, balance bằng ngưỡng cố định và tạo cờ was_contacted_before cho pdays."""
    out = df.copy()
    if "age" in out.columns:
        out["age_group"] = pd.cut(
            out["age"], bins=AGE_BINS, labels=AGE_LABELS, right=True, include_lowest=True
        ).astype(str)
    if include_balance and "balance" in out.columns:
        out["balance_group"] = pd.cut(
            out["balance"], bins=BALANCE_BINS, labels=BALANCE_LABELS, right=True, include_lowest=True
        ).astype(str)
    if "pdays" in out.columns:
        # Lưu ý: ở bank-additional-full.csv mã chưa liên hệ là 999, ở bank-full.csv là -1
        if (out["pdays"] == 999).any() and not (out["pdays"] == -1).any():
            out["was_contacted_before"] = (out["pdays"] != 999).astype(int)
        else:
            out["was_contacted_before"] = (out["pdays"] != -1).astype(int)
    return out


def build_clean_dataset(
    raw_df: pd.DataFrame,
    test_size: float = config.TEST_SIZE,
    random_state: int = config.RANDOM_STATE,
    drop_duplicates: bool = True,
) -> Tuple[pd.DataFrame, Dict[str, Tuple[float, float, float, float]]]:
    """Tạo bảng dữ liệu sạch v1 theo đúng hợp đồng dự án:

    - `row_id`: index gốc 0-based trong `bank-full.csv`
    - `y`: mã hóa 0/1 (no=0, yes=1)
    - `split`: train/test chia phân tầng một lần duy nhất (seed 42)
    - Chuẩn hóa chuỗi, kiểm tra/bỏ trùng lặp (nếu có)
    - Rời rạc hóa `age_group`, `balance_group` theo ngưỡng cố định
    - Tạo cờ `was_contacted_before` (pdays != -1)
    - GIỮ NGUYÊN `unknown` dạng chuỗi/category và thêm cờ `has_unknown`
    - Các phép cần fit (capping IQR theo train, scaler, encoder, imputer `unknown`)
      được thực hiện trong Pipeline/train để đảm bảo không rò rỉ dữ liệu.
    """
    df = raw_df.copy()
    df.insert(0, config.ROW_ID_COL, np.arange(len(df), dtype=int))
    df = standardize_strings(df)

    # Mã hóa nhãn y: no -> 0, yes -> 1
    if _is_text_or_cat_dtype(df[config.TARGET]):
        df[config.TARGET] = df[config.TARGET].astype(str).str.strip().str.lower().map({"no": 0, "yes": 1}).astype(int)

    if drop_duplicates:
        non_id_cols = [c for c in df.columns if c != config.ROW_ID_COL]
        df = df.drop_duplicates(subset=non_id_cols, keep="first").reset_index(drop=True)

    # Chia train/test phân tầng cố định một lần duy nhất
    train_idx, test_idx = train_test_split(
        df.index,
        test_size=test_size,
        random_state=random_state,
        stratify=df[config.TARGET],
    )
    df[config.SPLIT_COL] = "train"
    df.loc[test_idx, config.SPLIT_COL] = "test"

    # Thêm cờ có chứa 'unknown' trên các cột đầu vào
    cat_check = [c for c in CATEGORICAL_COLS_FULL if c in df.columns]
    df["unknown_count_row"] = (df[cat_check] == "unknown").sum(axis=1).astype(int)
    df["has_unknown"] = (df["unknown_count_row"] > 0).astype(int)

    # Thêm nhóm rời rạc hóa cố định (domain-driven)
    df = add_derived_bins(df, include_balance=True)

    # Tính ngưỡng IQR CHỈ TRÊN TRAIN để phục vụ phân tích trước/sau (không fit trên test)
    train_df = df[df[config.SPLIT_COL] == "train"]
    iqr_bounds = compute_iqr_bounds(train_df, IQR_OUTLIER_COLS_FULL, factor=1.5)

    return df, iqr_bounds


def get_feature_columns(
    dataset: str = "full",
    include_derived: bool = False,
) -> Tuple[List[str], List[str]]:
    """Trả về (numeric_cols, categorical_cols) đảm bảo KHÔNG chứa `duration`, `y`, `row_id`, `split`."""
    if dataset == "full":
        num_cols = list(NUMERIC_COLS_FULL)
        cat_cols = list(CATEGORICAL_COLS_FULL)
        if include_derived:
            num_cols.append("was_contacted_before")
    elif dataset == "additional":
        num_cols = list(NUMERIC_COLS_ADDITIONAL)
        cat_cols = list(CATEGORICAL_COLS_ADDITIONAL)
        if include_derived:
            num_cols.append("was_contacted_before")
    else:
        raise ValueError(f"dataset không hợp lệ: {dataset!r}. Chọn 'full' hoặc 'additional'.")

    forbidden = set(config.DROP_FOR_MODEL) | {config.TARGET, config.ROW_ID_COL, config.SPLIT_COL}
    num_cols = [c for c in num_cols if c not in forbidden]
    cat_cols = [c for c in cat_check(cat_cols) if c not in forbidden]
    return num_cols, cat_cols


def cat_check(cols: List[str]) -> List[str]:
    return list(cols)


def get_preprocessor(
    strategy: str = "keep_unknown",
    dataset: str = "full",
    numeric_cols: Optional[List[str]] = None,
    categorical_cols: Optional[List[str]] = None,
    use_signed_log_balance: bool = False,
) -> ColumnTransformer:
    """Trả về `ColumnTransformer` CHƯA FIT tuân thủ hợp đồng nhóm.

    Tham số
    -------
    strategy : {"keep_unknown", "mode_train"}
        - "keep_unknown": giữ giá trị `"unknown"` thành một nhóm/category riêng trong OneHotEncoder.
        - "mode_train": coi `"unknown"` là missing value và thay bằng giá trị mode tính trên tập train.
    dataset : {"full", "additional"}
        - "full": dùng schema của `bank-full.csv` (16 biến đầu vào - bỏ duration = 15 biến).
        - "additional": dùng schema của `bank-additional-full.csv` (20 biến đầu vào - bỏ duration = 19 biến).
    use_signed_log_balance : bool
        - Nếu True và có cột `balance`, áp dụng biến đổi `signed_log1p` trước khi chuẩn hóa.
    """
    if strategy not in ("keep_unknown", "mode_train"):
        raise ValueError(f"strategy phải là 'keep_unknown' hoặc 'mode_train', nhận được: {strategy!r}")

    default_num, default_cat = get_feature_columns(dataset=dataset)
    num_cols = list(numeric_cols) if numeric_cols is not None else default_num
    cat_cols = list(categorical_cols) if categorical_cols is not None else default_cat

    # Chốt chặn bảo mật chống rò rỉ duration
    forbidden = set(config.DROP_FOR_MODEL) | {config.TARGET, config.ROW_ID_COL, config.SPLIT_COL}
    overlap = forbidden.intersection(num_cols + cat_cols)
    if overlap:
        raise ValueError(f"Phát hiện cột bị cấm (rò rỉ thông tin) trong preprocessor: {sorted(overlap)}")

    transformers = []

    if use_signed_log_balance and "balance" in num_cols:
        other_num = [c for c in num_cols if c != "balance"]
        balance_pipe = Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("signed_log", FunctionTransformer(signed_log1p, feature_names_out="one-to-one")),
            ("scaler", StandardScaler()),
        ])
        transformers.append(("balance_log", balance_pipe, ["balance"]))
        if other_num:
            num_pipe = Pipeline([
                ("imputer", SimpleImputer(strategy="median")),
                ("scaler", StandardScaler()),
            ])
            transformers.append(("num", num_pipe, other_num))
    else:
        num_pipe = Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ])
        transformers.append(("num", num_pipe, num_cols))

    if strategy == "keep_unknown":
        cat_pipe = Pipeline([
            ("imputer", SimpleImputer(strategy="constant", fill_value="unknown")),
            ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ])
    else:  # mode_train
        cat_pipe = Pipeline([
            ("unknown_to_nan", FunctionTransformer(replace_unknown_with_nan, feature_names_out="one-to-one")),
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ])

    transformers.append(("cat", cat_pipe, cat_cols))

    return ColumnTransformer(
        transformers=transformers,
        remainder="drop",
        verbose_feature_names_out=False,
    )


def build_data_dictionary(raw_df: pd.DataFrame, clean_df: pd.DataFrame) -> pd.DataFrame:
    """Tạo bảng từ điển dữ liệu đầy đủ cho 17 cột gốc + các cột phát sinh trong bản sạch v1."""
    meta = [
        ("age", "Định lượng (int64)", "Độ tuổi khách hàng", "Năm (18–95)", "Đầu vào"),
        ("job", "Định tính (object)", "Nghề nghiệp của khách hàng", "12 nhóm (có 'unknown')", "Đầu vào"),
        ("marital", "Định tính (object)", "Tình trạng hôn nhân", "married, single, divorced", "Đầu vào"),
        ("education", "Thứ bậc / Định tính", "Trình độ học vấn", "primary, secondary, tertiary, unknown", "Đầu vào"),
        ("default", "Nhị phân (object)", "Có nợ tín dụng quá hạn không", "yes, no", "Đầu vào"),
        ("balance", "Định lượng (int64)", "Số dư trung bình hằng năm trong tài khoản", "EUR (có thể âm hoặc 0)", "Đầu vào"),
        ("housing", "Nhị phân (object)", "Có vay mua nhà không", "yes, no", "Đầu vào"),
        ("loan", "Nhị phân (object)", "Có vay tiêu dùng cá nhân không", "yes, no", "Đầu vào"),
        ("contact", "Định tính (object)", "Kênh liên hệ trong chiến dịch", "cellular, telephone, unknown", "Đầu vào"),
        ("day", "Định lượng (int64)", "Ngày liên hệ cuối trong tháng", "1–31", "Đầu vào"),
        ("month", "Thứ bậc / Định tính", "Tháng liên hệ cuối trong năm", "jan–dec", "Đầu vào"),
        ("duration", "Định lượng (int64)", "Thời lượng cuộc gọi cuối (chỉ biết sau khi gọi)", "Giây (>=0)", "LOẠI BỎ khỏi mô hình (rò rỉ)"),
        ("campaign", "Định lượng (int64)", "Số lần liên hệ trong chiến dịch hiện tại", "Lần (>=1)", "Đầu vào"),
        ("pdays", "Định lượng (int64)", "Số ngày từ lần liên hệ ở chiến dịch trước (-1: chưa từng)", "Ngày (-1 hoặc >=1)", "Đầu vào (lưu ý -1)"),
        ("previous", "Định lượng (int64)", "Số lần liên hệ trước chiến dịch này", "Lần (>=0)", "Đầu vào"),
        ("poutcome", "Định tính (object)", "Kết quả chiến dịch tiếp thị trước đó", "success, failure, other, unknown", "Đầu vào"),
        ("y", "Nhị phân (object→int)", "Khách hàng có đăng ký tiền gửi kỳ hạn không", "0 (no), 1 (yes)", "Nhãn mục tiêu (Target)"),
    ]

    n = len(raw_df)
    rows = []
    for col, dtype_label, desc, domain, role in meta:
        s = raw_df[col]
        n_null = int(s.isna().sum())
        n_unk = int((s.astype(str).str.strip().str.lower() == "unknown").sum()) if _is_text_or_cat_dtype(s) else 0
        if pd.api.types.is_numeric_dtype(s):
            example_range = f"min={s.min()}, median={s.median():.1f}, max={s.max()}"
        else:
            vals = s.astype(str).value_counts().head(3).index.tolist()
            example_range = f"{s.nunique()} nhóm; top: {', '.join(vals)}"
        rows.append({
            "column": col,
            "origin": "Gốc (bank-full.csv)",
            "data_type": dtype_label,
            "description": desc,
            "domain_or_unit": domain,
            "stats_summary": example_range,
            "missing_nan": n_null,
            "unknown_count": n_unk,
            "unknown_pct": round(n_unk / n * 100, 2),
            "role": role,
        })

    # Bổ sung các cột phát sinh trong bank_clean_v1.parquet
    derived_meta = [
        ("row_id", "Định danh (int64)", "Chỉ số dòng gốc 0-based trong bank-full.csv", "0–45210", "Định danh (Contract)"),
        ("split", "Định tính (str)", "Nhãn chia tập phân tầng cố định (seed=42)", "train (80%), test (20%)", "Phân chia tập (Contract)"),
        ("unknown_count_row", "Định lượng (int64)", "Số lượng giá trị 'unknown' trên mỗi dòng", "0–4", "Cờ chất lượng dữ liệu"),
        ("has_unknown", "Nhị phân (int64)", "Cờ đánh dấu dòng có ít nhất một 'unknown'", "0, 1", "Cờ chất lượng dữ liệu"),
        ("age_group", "Thứ bậc (str)", "Nhóm độ tuổi rời rạc theo ngưỡng cố định", "18-29, 30-39, 40-49, 50-59, 60+", "Phân tích / Luật / EDA"),
        ("balance_group", "Thứ bậc (str)", "Nhóm số dư rời rạc theo ngưỡng cố định", "<=0, 1-500, 501-2000, 2001-5000, >5000", "Phân tích / Luật / EDA"),
        ("was_contacted_before", "Nhị phân (int64)", "Cờ đã từng liên hệ ở chiến dịch trước (pdays != -1)", "0, 1", "Đặc trưng dẫn xuất"),
    ]
    for col, dtype_label, desc, domain, role in derived_meta:
        if col in clean_df.columns:
            s = clean_df[col]
            if pd.api.types.is_numeric_dtype(s):
                stats = f"min={s.min()}, max={s.max()}"
            else:
                stats = f"{s.nunique()} nhóm: {', '.join(s.astype(str).value_counts().head(5).index.tolist())}"
            rows.append({
                "column": col,
                "origin": "Phát sinh (v1)",
                "data_type": dtype_label,
                "description": desc,
                "domain_or_unit": domain,
                "stats_summary": stats,
                "missing_nan": int(s.isna().sum()),
                "unknown_count": 0,
                "unknown_pct": 0.0,
                "role": role,
            })

    return pd.DataFrame(rows)
