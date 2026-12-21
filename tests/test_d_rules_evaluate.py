"""Test cho khối D: src/rules.py và src/evaluate.py (chạy: pytest -q).

Chỉ dùng mock trong data/sample/ nên chạy được khi chưa có dữ liệu thật.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src import config as cfg
from src import evaluate as E
from src import rules as R


@pytest.fixture(scope="module")
def mock_df() -> pd.DataFrame:
    return pd.read_csv(cfg.SAMPLE_DATA_DIR / "mock_bank_clean.csv")


@pytest.fixture(scope="module")
def mock_pred(mock_df) -> pd.DataFrame:
    pred = pd.read_csv(cfg.SAMPLE_DATA_DIR / "pred_mock.csv")
    test_ids = set(mock_df.loc[mock_df[cfg.SPLIT_COL] == cfg.TEST_SPLIT, cfg.ROW_ID_COL])
    return pred[pred["row_id"].isin(test_ids)].reset_index(drop=True)


@pytest.fixture(scope="module")
def mined(mock_df):
    train, test = R.split_train_test(mock_df)
    onehot = R.build_onehot(R.build_transactions_df(train))
    itemsets = R.mine_itemsets(onehot, 0.03)
    rules = R.generate_rules(itemsets, len(onehot))
    return train, test, onehot, itemsets, rules


# ----------------------------- rules.py ------------------------------------
def test_transactions_have_no_duration_and_have_target(mock_df):
    tx = R.build_transactions_df(mock_df)
    assert "duration" not in tx.columns
    assert set(tx[cfg.TARGET].unique()) <= {"yes", "no"}
    onehot = R.build_onehot(tx)
    assert not any(c.startswith("duration") for c in onehot.columns)
    assert R.YES_ITEM in onehot.columns


def test_pdays_minus_one_is_never_contacted_not_missing(mock_df):
    out = R.add_discretized_columns(mock_df)
    assert (out.loc[mock_df["pdays"] == -1, "pdays_group"] == R.PDAYS_NEVER).all()
    assert out["pdays_group"].notna().all()


def test_unknown_not_an_item_by_default(mock_df):
    onehot = R.build_onehot(R.build_transactions_df(mock_df))
    assert not any(c.endswith("=unknown") for c in onehot.columns)
    kept = R.build_onehot(R.build_transactions_df(mock_df, drop_unknown_items=False))
    assert any(c.endswith("=unknown") for c in kept.columns)


def test_onehot_alignment_with_reference_columns(mock_df):
    train, test = R.split_train_test(mock_df)
    oh_train = R.build_onehot(R.build_transactions_df(train))
    oh_test = R.build_onehot(R.build_transactions_df(test), list(oh_train.columns))
    assert list(oh_test.columns) == list(oh_train.columns)


def test_apriori_and_fpgrowth_find_same_itemsets(mined):
    _, _, onehot, _, _ = mined
    a = R.mine_itemsets(onehot, 0.05, algo="apriori")
    f = R.mine_itemsets(onehot, 0.05, algo="fpgrowth")
    assert {frozenset(s) for s in a["itemsets"]} == {frozenset(s) for s in f["itemsets"]}


def test_yes_rules_have_lift_gt_1_and_rhs_is_yes(mined):
    _, _, _, _, rules = mined
    yes = R.select_rules(rules, R.YES_ITEM)
    assert len(yes) > 0
    assert (yes["lift"] > 1).all()
    assert all(c == frozenset({R.YES_ITEM}) for c in yes["consequents"])
    assert (yes["n_vt"] <= 3).all()
    assert yes["lift"].is_monotonic_decreasing


def test_prune_redundant_removes_no_more_than_all(mined):
    _, _, _, _, rules = mined
    yes = R.select_rules(rules)
    pruned = R.prune_redundant(yes)
    assert 0 < len(pruned) <= len(yes)


def test_rules_recomputed_on_same_data_match(mined):
    _, _, onehot, _, rules = mined
    yes = R.select_rules(rules).head(5)
    again = R.evaluate_rules_on(onehot, yes)
    np.testing.assert_allclose(again["lift"].to_numpy(), yes["lift"].to_numpy(), rtol=1e-9)
    np.testing.assert_allclose(again["confidence"].to_numpy(), yes["confidence"].to_numpy(), rtol=1e-9)


def test_cramers_v_bounds():
    independent = np.array([[50, 50], [50, 50]])
    perfect = np.array([[100, 0], [0, 100]])
    assert R.cramers_v(independent)[2] == pytest.approx(0.0, abs=1e-9)
    assert R.cramers_v(perfect, bias_correction=False)[2] == pytest.approx(1.0)


def test_association_table_sorted(mock_df):
    tx = R.build_transactions_df(mock_df)
    assoc = R.association_with_target(tx)
    assert assoc["cramers_v"].is_monotonic_decreasing
    assert assoc["cramers_v"].between(0, 1).all()


# ----------------------------- evaluate.py ---------------------------------
def test_compute_metrics_toy_example():
    m = E.compute_metrics([1, 1, 1, 1, 0, 0, 0, 0, 0, 0], [1, 1, 1, 0, 1, 1, 0, 0, 0, 0])
    assert (m["TP"], m["FP"], m["FN"], m["TN"]) == (3, 2, 1, 4)
    assert m["precision"] == pytest.approx(0.6)
    assert m["recall"] == pytest.approx(0.75)
    assert m["f1"] == pytest.approx(2 * 0.6 * 0.75 / 1.35)


def test_call_all_baseline():
    b = E.baseline_call_all([1, 0, 0, 0])
    assert b["recall"] == 1.0 and b["precision"] == pytest.approx(0.25)


def test_random_baseline_precision_close_to_base_rate(mock_pred):
    base = mock_pred["y_true"].mean()
    r = E.baseline_random(mock_pred["y_true"], 0.3, n_rep=500)
    assert r["precision"] == pytest.approx(base, abs=0.02)


def test_validate_predictions_detects_errors(mock_pred):
    assert E.validate_predictions(mock_pred) == []
    bad = mock_pred.copy()
    bad.loc[0, "y_proba"] = 1.5
    assert any("y_proba" in e for e in E.validate_predictions(bad))
    wrong_cols = mock_pred[["y_true", "row_id", "y_pred", "y_proba"]]
    assert E.validate_predictions(wrong_cols)


def test_run_test_cases_on_mock_has_no_fail(mock_df, mock_pred, mined):
    train, test, onehot, _, rules = mined
    yes = R.select_rules(rules).head(10)
    on_test = R.evaluate_rules_on(
        R.build_onehot(R.build_transactions_df(test), list(onehot.columns)), yes
    )
    cases = E.run_test_cases(mock_df, mock_pred, yes, on_test)
    assert list(cases["ma_ca"]) == [f"KT{i:02d}" for i in range(1, 12)]
    assert "FAIL" not in set(cases["trang_thai"]), cases[cases["trang_thai"] == "FAIL"]


def test_pred_with_train_rows_fails_kt07(mock_df):
    pred_all = pd.read_csv(cfg.SAMPLE_DATA_DIR / "pred_mock.csv")  # có cả train
    cases = E.run_test_cases(mock_df, pred_all).set_index("ma_ca")
    assert cases.loc["KT07", "trang_thai"] == "FAIL"


def test_preprocessor_check_pass_and_fail(monkeypatch, mock_df):
    from sklearn.compose import ColumnTransformer
    from sklearn.preprocessing import StandardScaler

    def good(strategy="keep_unknown"):
        return ColumnTransformer([("num", StandardScaler(), ["age", "campaign"])])

    monkeypatch.setattr("src.preprocess.get_preprocessor", good)
    assert E._check_preprocessor_fit(mock_df)["trang_thai"] == "PASS"

    def already_fitted(strategy="keep_unknown"):
        return good().fit(mock_df)

    monkeypatch.setattr("src.preprocess.get_preprocessor", already_fitted)
    assert E._check_preprocessor_fit(mock_df)["trang_thai"] == "FAIL"

    def leaks_duration(strategy="keep_unknown"):
        return ColumnTransformer([("num", StandardScaler(), ["age", "duration"])])

    monkeypatch.setattr("src.preprocess.get_preprocessor", leaks_duration)
    assert E._check_no_duration()["trang_thai"] == "FAIL"


def test_markdown_table_has_six_columns_for_appendix(mock_df):
    cases = E.run_test_cases(mock_df)
    md = E.appendix_d_markdown(cases)
    assert md.splitlines()[0].count("|") == 7  # 6 cột -> 7 dấu |


def test_compare_models_skips_duplicate_pred_final(tmp_path, mock_pred):
    mock_pred.to_csv(tmp_path / "pred_lr.csv", index=False)
    mock_pred.to_csv(tmp_path / "pred_final.csv", index=False)  # bản sao của lr
    table = E.compare_models(tmp_path)
    assert list(table["mo_hinh"][:1]) == ["lr"]
    assert "final" not in set(table["mo_hinh"])
    only_final = tmp_path / "solo"
    only_final.mkdir()
    mock_pred.to_csv(only_final / "pred_final.csv", index=False)
    assert "final" in set(E.compare_models(only_final)["mo_hinh"])


def test_figures_saved_under_cfg_figures_dir(monkeypatch, tmp_path, mined):
    import matplotlib
    matplotlib.use("Agg")
    monkeypatch.setattr(cfg, "FIGURES_DIR", tmp_path / "figs")
    _, _, _, _, rules = mined
    yes = R.select_rules(rules)
    _, path = R.plot_top_rules(yes, "fig_d_99_test.png", "test")
    assert path == tmp_path / "figs" / "fig_d_99_test.png" and path.exists()
    with pytest.raises(ValueError):
        R._save_fig(None, "sai_ten.png")
