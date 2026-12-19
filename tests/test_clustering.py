"""Kiểm thử nhanh module phân cụm K-means của A (khối F)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from src import config
from src.clustering import (
    CLUSTER_FEATURES,
    K_VALUES,
    build_cluster_profile,
    make_cluster_preprocessor,
    run_kmeans_pipeline,
)


def _mock_df() -> pd.DataFrame:
    return pd.read_csv(config.SAMPLE_DATA_DIR / "mock_bank_clean.csv")


def test_cluster_features_exclude_leakage_columns():
    assert "duration" not in CLUSTER_FEATURES
    assert config.TARGET not in CLUSTER_FEATURES
    assert set(CLUSTER_FEATURES) == {
        "age",
        "balance",
        "job",
        "marital",
        "education",
        "default",
        "housing",
        "loan",
    }


def test_preprocessor_fit_on_train_and_ignores_target():
    df = _mock_df()
    train = df[df[config.SPLIT_COL] == config.TRAIN_SPLIT]
    pre = make_cluster_preprocessor()
    X_train = pre.fit_transform(train.loc[:, list(CLUSTER_FEATURES)])
    X_all = pre.transform(df.loc[:, list(CLUSTER_FEATURES)])
    assert X_train.shape[0] == len(train)
    assert X_all.shape[0] == len(df)
    assert X_train.shape[1] == X_all.shape[1]


def test_kmeans_pipeline_on_mock_is_consistent():
    df = _mock_df()
    res = run_kmeans_pipeline(df, k_values=K_VALUES)

    assert res.chosen_k in K_VALUES
    assert len(res.labels) == len(df)
    assert set(np.unique(res.labels)) <= set(range(res.chosen_k))
    assert res.profile["n"].sum() == len(df)
    assert abs(res.profile["share_pct"].sum() - 100.0) < 0.05
    assert res.profile["y_rate_pct"].between(0, 100).all()
    assert res.pca_coords.shape == (len(df), 2)
    assert 0 < res.pca_variance_pct.sum() <= 100


def test_pipeline_does_not_fit_on_test_rows():
    df = _mock_df()
    base = run_kmeans_pipeline(df, k_values=range(2, 6))

    modified = df.copy()
    test_mask = modified[config.SPLIT_COL] == config.TEST_SPLIT
    modified.loc[test_mask, "age"] = 99
    modified.loc[test_mask, "balance"] = 999_999
    changed = run_kmeans_pipeline(modified, k_values=range(2, 6), chosen_k=base.chosen_k)

    pd.testing.assert_frame_equal(base.k_metrics, changed.k_metrics)
    assert np.allclose(base.model.cluster_centers_, changed.model.cluster_centers_)
    assert np.allclose(base.pca.components_, changed.pca.components_)


def test_profile_y_only_describes_not_fits():
    df = _mock_df()
    base = run_kmeans_pipeline(df, k_values=range(2, 6))
    flipped = df.copy()
    flipped[config.TARGET] = 1 - flipped[config.TARGET].astype(int)
    changed = run_kmeans_pipeline(flipped, k_values=range(2, 6), chosen_k=base.chosen_k)

    assert np.array_equal(base.labels, changed.labels)
    assert np.allclose(base.pca_coords, changed.pca_coords)
    # Đổi nhãn y chỉ làm đổi cột mô tả tỷ lệ đăng ký
    assert not base.profile["y_rate_pct"].equals(changed.profile["y_rate_pct"])
    assert base.profile.drop(columns=["y_yes", "y_rate_pct"]).equals(
        changed.profile.drop(columns=["y_yes", "y_rate_pct"])
    )


def test_build_cluster_profile_rejects_length_mismatch():
    df = _mock_df()
    labels = np.zeros(len(df) - 1, dtype=int)
    try:
        build_cluster_profile(df, labels)
    except ValueError:
        pass
    else:
        raise AssertionError("Phải báo lỗi khi labels không cùng độ dài với df")
