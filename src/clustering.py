"""Phân cụm khách hàng bằng K-means — Owner: A (khối F).

Hợp đồng chi tiết: docs/contracts.md
- Đặc trưng nhân khẩu + tài chính: age, balance, job, marital, education, default,
  housing, loan (chuẩn hóa + one-hot). KHÔNG đưa y và duration vào phân cụm.
- Chọn k bằng khuỷu tay + silhouette (silhouette tính trên mẫu con).
- Mô tả từng cụm kèm tỷ lệ đăng ký (chỉ dùng y để mô tả cụm).

Quy ước vận hành:
- Mọi phép fit (imputer/encoder/scaler/PCA/KMeans) chỉ thực hiện trên
  ``split == "train"``; sau đó transform/predict cho toàn bộ dữ liệu.
- Nhãn ``y`` chỉ được dùng ở bước mô tả cụm (sau khi đã fit), không tham gia
  vào việc tạo đặc trưng, chọn k hay huấn luyện KMeans.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.compose import ColumnTransformer
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src import config

# ---------------------------------------------------------------------------
# Đặc trưng & tham số khối F (chủ khối A tự chốt, ghi rõ trong notebook/báo cáo)
# ---------------------------------------------------------------------------
CLUSTER_NUMERIC_FEATURES = ("age", "balance")
CLUSTER_CATEGORICAL_FEATURES = (
    "job",
    "marital",
    "education",
    "default",
    "housing",
    "loan",
)
CLUSTER_FEATURES = CLUSTER_NUMERIC_FEATURES + CLUSTER_CATEGORICAL_FEATURES

K_VALUES = tuple(range(2, 11))  # thử k = 2..10
SILHOUETTE_SAMPLE_SIZE = 5000  # ~3.000–5.000 dòng theo phân công
KMEANS_N_INIT = 10


@dataclass
class ClusteringResult:
    """Kết quả một lần chạy pipeline phân cụm K-means."""

    k_metrics: pd.DataFrame
    chosen_k: int
    model: KMeans
    preprocessor: ColumnTransformer
    pca: PCA
    labels: np.ndarray
    pca_coords: np.ndarray
    pca_variance_pct: np.ndarray
    profile: pd.DataFrame
    train_size: int
    total_size: int
    features: tuple[str, ...] = CLUSTER_FEATURES


def make_cluster_preprocessor() -> ColumnTransformer:
    """Tạo ColumnTransformer chưa fit cho đặc trưng phân cụm.

    - Biến số ``age``, ``balance``: StandardScaler.
    - Biến phân loại: OneHotEncoder (giữ ``unknown`` thành category riêng,
      ``handle_unknown="ignore"`` để an toàn nếu test có giá trị lạ).
    - ``duration`` và ``y`` không nằm trong danh sách đặc trưng.
    """
    return ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), list(CLUSTER_NUMERIC_FEATURES)),
            (
                "cat",
                OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                list(CLUSTER_CATEGORICAL_FEATURES),
            ),
        ],
        remainder="drop",
        verbose_feature_names_out=False,
    )


def to_binary_y(series: pd.Series) -> np.ndarray:
    """Chuẩn hóa nhãn ``y`` về mảng 0/1 (chấp nhận 0/1, yes/no, bool)."""
    if pd.api.types.is_bool_dtype(series):
        return series.astype(int).to_numpy()

    numeric = pd.to_numeric(series, errors="coerce")
    if numeric.notna().all() and set(numeric.unique()) <= {0, 1}:
        return numeric.astype(int).to_numpy()

    mapping = {
        "yes": 1,
        "no": 0,
        "true": 1,
        "false": 0,
        "1": 1,
        "0": 0,
    }
    mapped = series.astype(str).str.strip().str.lower().map(mapping)
    if mapped.isna().any():
        bad = sorted(series[mapped.isna()].astype(str).unique().tolist())
        raise ValueError(f"Nhãn y không hợp lệ: {bad}")
    return mapped.astype(int).to_numpy()


def _validate_input(df: pd.DataFrame) -> None:
    missing = [c for c in CLUSTER_FEATURES if c not in df.columns]
    if missing:
        raise KeyError(f"Thiếu cột đặc trưng phân cụm: {missing}")
    if config.SPLIT_COL not in df.columns:
        raise KeyError(f"Thiếu cột split ({config.SPLIT_COL!r}) để fit trên train")
    if config.TARGET not in df.columns:
        raise KeyError(f"Thiếu cột nhãn ({config.TARGET!r}) để mô tả cụm")


def _as_dense(matrix) -> np.ndarray:
    """Đưa ma trận sau transform về numpy dense float."""
    if hasattr(matrix, "toarray"):
        matrix = matrix.toarray()
    return np.asarray(matrix, dtype=float)


def evaluate_k(
    X_train: np.ndarray,
    k_values: Iterable[int] = K_VALUES,
    *,
    random_state: int = config.RANDOM_STATE,
    silhouette_sample_size: int = SILHOUETTE_SAMPLE_SIZE,
) -> pd.DataFrame:
    """Tính inertia (elbow) và silhouette cho từng k trên dữ liệu train đã transform.

    Silhouette được tính trên mẫu con tối đa ``silhouette_sample_size`` dòng
    (nếu tập train nhỏ hơn thì dùng toàn bộ) với ``random_state`` cố định.
    """
    X_train = _as_dense(X_train)
    n_samples = X_train.shape[0]
    if n_samples < 3:
        raise ValueError("Cần ít nhất 3 dòng train để đánh giá phân cụm")

    rows: list[dict[str, float | int]] = []
    for k in k_values:
        k = int(k)
        if k < 2 or k >= n_samples:
            raise ValueError(f"k={k} không hợp lệ với {n_samples} dòng train (cần 2 <= k < n)")
        model = KMeans(n_clusters=k, n_init=KMEANS_N_INIT, random_state=random_state)
        labels = model.fit_predict(X_train)

        if n_samples > silhouette_sample_size:
            sil = silhouette_score(
                X_train,
                labels,
                sample_size=silhouette_sample_size,
                random_state=random_state,
            )
        else:
            sil = silhouette_score(X_train, labels)

        rows.append(
            {
                "k": k,
                "inertia": float(model.inertia_),
                "silhouette": float(sil),
            }
        )

    return pd.DataFrame(rows).sort_values("k").reset_index(drop=True)


def choose_k(k_metrics: pd.DataFrame) -> int:
    """Chọn k có silhouette cao nhất (kết hợp quan sát khuỷu tay trên biểu đồ)."""
    if k_metrics.empty:
        raise ValueError("k_metrics rỗng")
    best_row = k_metrics.loc[k_metrics["silhouette"].idxmax()]
    return int(best_row["k"])


def _top_category(series: pd.Series) -> tuple[str, float]:
    """Trả về (giá trị xuất hiện nhiều nhất, tỷ lệ % của giá trị đó)."""
    counts = series.value_counts(dropna=False)
    if counts.empty:
        return "", float("nan")
    return str(counts.index[0]), float(counts.iloc[0] / counts.sum() * 100.0)


def _pct_yes(series: pd.Series) -> float:
    """Tỷ lệ % giá trị 'yes' trong một cột phân loại."""
    return float((series.astype(str).str.strip().str.lower() == "yes").mean() * 100.0)


def build_cluster_profile(df: pd.DataFrame, labels: np.ndarray) -> pd.DataFrame:
    """Mô tả từng cụm: kích thước, nhân khẩu – tài chính, tỷ lệ đăng ký.

    ``y`` chỉ được dùng ở đây để mô tả (không tham gia fit KMeans).
    ``balance`` có phân bố lệch nên báo cáo cả trung bình và trung vị.
    """
    _validate_input(df)
    labels = np.asarray(labels).astype(int)
    if len(labels) != len(df):
        raise ValueError("labels phải có cùng độ dài với df")

    work = df.loc[:, list(CLUSTER_FEATURES)].copy()
    work["_cluster"] = labels
    work["_y"] = to_binary_y(df[config.TARGET])

    rows: list[dict[str, object]] = []
    total = len(work)
    for cluster_id, group in work.groupby("_cluster", sort=True):
        top_job, top_job_pct = _top_category(group["job"])
        top_marital, top_marital_pct = _top_category(group["marital"])
        top_education, top_education_pct = _top_category(group["education"])
        y_yes = int(group["_y"].sum())
        rows.append(
            {
                "cluster": int(cluster_id),
                "n": int(len(group)),
                "share_pct": round(len(group) / total * 100.0, 2),
                "age_mean": round(float(group["age"].mean()), 1),
                "age_median": round(float(group["age"].median()), 1),
                "balance_mean": round(float(group["balance"].mean()), 1),
                "balance_median": round(float(group["balance"].median()), 1),
                "balance_negative_pct": round(float((group["balance"] < 0).mean() * 100.0), 2),
                "top_job": top_job,
                "top_job_pct": round(top_job_pct, 2),
                "top_marital": top_marital,
                "top_marital_pct": round(top_marital_pct, 2),
                "top_education": top_education,
                "top_education_pct": round(top_education_pct, 2),
                "housing_yes_pct": round(_pct_yes(group["housing"]), 2),
                "loan_yes_pct": round(_pct_yes(group["loan"]), 2),
                "default_yes_pct": round(_pct_yes(group["default"]), 2),
                "y_yes": y_yes,
                "y_rate_pct": round(y_yes / len(group) * 100.0, 2),
            }
        )

    return pd.DataFrame(rows).sort_values("cluster").reset_index(drop=True)


def run_kmeans_pipeline(
    df: pd.DataFrame,
    *,
    k_values: Iterable[int] = K_VALUES,
    chosen_k: int | None = None,
    random_state: int = config.RANDOM_STATE,
    silhouette_sample_size: int = SILHOUETTE_SAMPLE_SIZE,
) -> ClusteringResult:
    """Chạy trọn pipeline phân cụm K-means.

    Các bước:
    1. Fit preprocessor (scale + one-hot) trên ``split == "train"``.
    2. Đánh giá k bằng inertia + silhouette trên train -> chọn k (hoặc dùng
       ``chosen_k`` do người phân tích chỉ định sau khi xem elbow/silhouette).
    3. Fit KMeans trên train; gán cụm cho toàn bộ dòng bằng ``predict``.
    4. Fit PCA 2D trên train để trực quan hóa (chỉ để vẽ, không dùng chọn k).
    5. Mô tả cụm trên toàn bộ dữ liệu kèm tỷ lệ ``y=1``.
    """
    _validate_input(df)
    train_mask = df[config.SPLIT_COL].astype(str).str.lower() == config.TRAIN_SPLIT
    if not train_mask.any():
        raise ValueError("Không có dòng nào có split == 'train'")

    preprocessor = make_cluster_preprocessor()
    X_train = _as_dense(preprocessor.fit_transform(df.loc[train_mask, list(CLUSTER_FEATURES)]))

    k_metrics = evaluate_k(
        X_train,
        k_values=k_values,
        random_state=random_state,
        silhouette_sample_size=silhouette_sample_size,
    )
    if chosen_k is None:
        chosen_k = choose_k(k_metrics)
    chosen_k = int(chosen_k)
    if chosen_k < 2 or chosen_k >= X_train.shape[0]:
        raise ValueError(f"chosen_k={chosen_k} không hợp lệ với {X_train.shape[0]} dòng train")

    model = KMeans(n_clusters=chosen_k, n_init=KMEANS_N_INIT, random_state=random_state)
    model.fit(X_train)

    X_all = _as_dense(preprocessor.transform(df.loc[:, list(CLUSTER_FEATURES)]))
    labels = model.predict(X_all)

    pca = PCA(n_components=2, random_state=random_state)
    pca.fit(X_train)
    pca_coords = pca.transform(X_all)
    pca_variance_pct = pca.explained_variance_ratio_ * 100.0

    profile = build_cluster_profile(df, labels)

    return ClusteringResult(
        k_metrics=k_metrics,
        chosen_k=chosen_k,
        model=model,
        preprocessor=preprocessor,
        pca=pca,
        labels=labels,
        pca_coords=pca_coords,
        pca_variance_pct=pca_variance_pct,
        profile=profile,
        train_size=int(train_mask.sum()),
        total_size=int(len(df)),
    )


def save_clustering_tables(result: ClusteringResult) -> dict[str, str]:
    """Lưu 3 bảng kết quả khối F vào ``outputs/tables/`` (CSV, UTF-8-SIG)."""
    config.TABLES_DIR.mkdir(parents=True, exist_ok=True)

    paths = {
        "k_selection": config.TABLES_DIR / "tbl_f_k_selection.csv",
        "clusters": config.TABLES_DIR / "tbl_f_clusters.csv",
        "pca_variance": config.TABLES_DIR / "tbl_f_pca_variance.csv",
    }

    k_table = result.k_metrics.copy()
    best_mask = k_table["k"] == result.chosen_k
    k_table["chosen"] = best_mask
    k_table["inertia"] = k_table["inertia"].round(3)
    k_table["silhouette"] = k_table["silhouette"].round(4)
    k_table.to_csv(paths["k_selection"], index=False, encoding="utf-8-sig")

    result.profile.to_csv(paths["clusters"], index=False, encoding="utf-8-sig")

    pca_table = pd.DataFrame(
        {
            "component": ["PC1", "PC2"],
            "explained_variance_pct": np.round(result.pca_variance_pct, 3),
            "explained_variance_cum_pct": np.round(np.cumsum(result.pca_variance_pct), 3),
            "chosen_k": result.chosen_k,
        }
    )
    pca_table.to_csv(paths["pca_variance"], index=False, encoding="utf-8-sig")

    return {name: str(path) for name, path in paths.items()}
