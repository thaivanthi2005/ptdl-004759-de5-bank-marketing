"""Smoke test cho bộ khung dự án (chạy: pytest -q)."""

from __future__ import annotations

import pandas as pd

from src import config
from src.viz import figure_path


def test_config_core():
    assert config.RANDOM_STATE == 42
    assert config.TEST_SIZE == 0.2
    assert config.TARGET == "y"
    assert config.POSITIVE_LABEL == "yes"
    assert "duration" in config.DROP_FOR_MODEL
    assert config.PRED_COLUMNS == ["row_id", "y_true", "y_pred", "y_proba"]
    assert config.ROW_ID_COL == "row_id"
    assert config.SPLIT_COL == "split"


def test_mock_bank_clean_schema():
    path = config.SAMPLE_DATA_DIR / "mock_bank_clean.csv"
    assert path.exists(), "Chạy: python scripts/make_mock_data.py"
    df = pd.read_csv(path)
    for col in ["row_id", "y", "split", "age_group", "balance_group", "duration"]:
        assert col in df.columns, f"Thiếu cột {col}"
    assert set(df["y"].unique()) <= {0, 1}
    assert set(df["split"].unique()) <= {config.TRAIN_SPLIT, config.TEST_SPLIT}
    assert df["row_id"].is_unique


def test_pred_mock_schema():
    path = config.SAMPLE_DATA_DIR / "pred_mock.csv"
    assert path.exists(), "Chạy: python scripts/make_mock_data.py"
    df = pd.read_csv(path)
    assert list(df.columns) == config.PRED_COLUMNS
    assert df["y_proba"].between(0, 1).all()
    assert set(df["y_pred"].unique()) <= {0, 1}


def test_figure_path_convention():
    p = figure_path("E", 1, "Confusion Matrix - Logistic")
    assert p.name == "fig_e_01_confusion_matrix_logistic.png"
    assert p.parent == config.FIGURES_DIR
