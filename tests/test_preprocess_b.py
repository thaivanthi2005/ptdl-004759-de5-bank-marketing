"""Kiểm thử tự động hợp đồng và chất lượng phần việc của Người B."""
import pandas as pd
import pytest

from src import config, preprocess, viz


def test_no_duration_in_features():
    for ds in ("full", "additional"):
        num_cols, cat_cols = preprocess.get_feature_columns(dataset=ds)
        assert "duration" not in num_cols
        assert "duration" not in cat_cols
        assert "y" not in num_cols and "y" not in cat_cols


def test_preprocessor_rejects_duration():
    with pytest.raises(ValueError, match="rò rỉ thông tin"):
        preprocess.get_preprocessor(numeric_cols=["age", "duration"])


def test_preprocessor_strategies_fit_transform():
    df = pd.read_parquet(config.CLEAN_DATA_PATH)
    train_df = df[df[config.SPLIT_COL] == "train"].head(500)
    test_df = df[df[config.SPLIT_COL] == "test"].head(200)
    num_cols, cat_cols = preprocess.get_feature_columns("full")

    for strat in ("keep_unknown", "mode_train"):
        prep = preprocess.get_preprocessor(strategy=strat, dataset="full", use_signed_log_balance=True)
        X_tr = prep.fit_transform(train_df[num_cols + cat_cols])
        X_te = prep.transform(test_df[num_cols + cat_cols])
        assert X_tr.shape[0] == len(train_df)
        assert X_te.shape[0] == len(test_df)
        assert X_tr.shape[1] == X_te.shape[1]
        assert not pd.isna(X_tr).any()
        assert not pd.isna(X_te).any()


def test_clean_parquet_contract():
    df = pd.read_parquet(config.CLEAN_DATA_PATH)
    assert len(df) == 45211
    for col in ("row_id", "y", "split", "age_group", "balance_group", "was_contacted_before", "has_unknown"):
        assert col in df.columns
    assert set(df["y"].unique()) == {0, 1}
    assert set(df["split"].unique()) == {"train", "test"}

    # Kiểm tra chênh lệch tỷ lệ yes giữa train/test < 0.5 điểm %
    train_yes = df.loc[df["split"] == "train", "y"].mean() * 100
    test_yes = df.loc[df["split"] == "test", "y"].mean() * 100
    assert abs(train_yes - test_yes) < 0.5


def test_data_dictionary_exists_and_complete():
    dd = pd.read_csv(config.DATA_DICT_PATH)
    for col in ("age", "job", "balance", "duration", "pdays", "poutcome", "y", "row_id", "split"):
        assert col in set(dd["column"])


def test_viz_naming_contract():
    p_fig = viz.figure_path("c", 1, "target_imbalance")
    p_tbl = viz.table_path("b", "unknown_strategy_cv")
    assert p_fig.name == "fig_c_01_target_imbalance.png"
    assert p_tbl.name == "tbl_b_unknown_strategy_cv.csv"
