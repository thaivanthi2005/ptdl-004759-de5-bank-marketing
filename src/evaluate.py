"""Đánh giá mô hình & bảng ca kiểm thử — Owner: D (khối G).

Hợp đồng chi tiết: docs/contracts.md (mục 4)
- Chỉ ĐỌC ``outputs/predictions/pred_*.csv`` (cột ``row_id, y_true, y_pred, y_proba``);
  không sửa file của C.
- Độ đo chính: precision / recall / F1 của lớp ``yes`` + PR-AUC. Accuracy chỉ để tham khảo
  vì luôn đoán "no" đã đạt ~88%.
- So với hai mốc: *gọi tất cả* và *gọi ngẫu nhiên cùng số lượng*.
- Ca kiểm thử chạy tự động -> bảng Phụ lục D (outputs/tables/tbl_g_ca_kiem_thu.csv).

Luồng dùng điển hình (xem notebooks/06_evaluation.ipynb)::

    pred = load_predictions(cfg.PRED_FINAL_FILE)
    m = compute_metrics(pred["y_true"], pred["y_pred"], pred["y_proba"])
    table = compare_models(cfg.PREDICTIONS_DIR)
    cases = run_test_cases(clean_df=df, pred=pred)
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import (
    average_precision_score,
    confusion_matrix,
    precision_recall_curve,
    roc_auc_score,
)

from src import config as cfg

# ---------------------------------------------------------------------------
# Hằng số riêng của khối G (ĐẶT TRƯỚC khi nhìn kết quả — tránh "chọn ngưỡng cho vừa số")
# ---------------------------------------------------------------------------
MIN_RECALL_YES = 0.50        # chiến dịch muốn bắt được ít nhất 1/2 khách sẽ đăng ký
MIN_PRECISION_LIFT = 2.0     # precision phải gấp >= 2 lần gọi ngẫu nhiên
MAX_RATE_GAP_PP = 0.5        # tỷ lệ yes train/test chênh < 0,5 điểm phần trăm
EPS = 1e-12
TABLE_PREFIX = "tbl_g_"


# ---------------------------------------------------------------------------
# 1. Đọc và kiểm tra file dự đoán
# ---------------------------------------------------------------------------
def load_predictions(path: Path | str) -> pd.DataFrame:
    """Đọc một file ``pred_*.csv``; báo lỗi rõ ràng nếu sai hợp đồng."""
    pred = pd.read_csv(path)
    errors = validate_predictions(pred)
    if errors:
        raise ValueError(f"{path} sai hợp đồng: " + "; ".join(errors))
    return pred


def validate_predictions(pred: pd.DataFrame) -> list[str]:
    """Trả về danh sách lỗi (rỗng = hợp lệ)."""
    errors: list[str] = []
    if list(pred.columns) != cfg.PRED_COLUMNS:
        errors.append(f"cột phải là {cfg.PRED_COLUMNS}, nhận {list(pred.columns)}")
        return errors
    if pred.isna().any().any():
        errors.append("có giá trị NaN")
    if not pred["row_id"].is_unique:
        errors.append("row_id bị trùng")
    if not set(pred["y_true"].unique()) <= {0, 1}:
        errors.append("y_true phải là 0/1")
    if not set(pred["y_pred"].unique()) <= {0, 1}:
        errors.append("y_pred phải là 0/1")
    if not pred["y_proba"].between(0, 1).all():
        errors.append("y_proba phải nằm trong [0, 1]")
    return errors


# ---------------------------------------------------------------------------
# 2. Độ đo
# ---------------------------------------------------------------------------
def _safe_div(a: float, b: float) -> float:
    return float(a / b) if b else 0.0


def compute_metrics(y_true, y_pred, y_proba=None) -> dict:
    """Độ đo cho lớp yes (nhãn 1) tại ngưỡng đã chốt trong ``y_pred``.

    precision = TP/(TP+FP)  : trong số khách bị gọi, bao nhiêu % đăng ký thật
    recall    = TP/(TP+FN)  : trong số khách sẽ đăng ký, bao nhiêu % được gọi tới
    F1        = trung bình điều hòa của precision và recall
    PR-AUC    = diện tích dưới đường precision–recall (average precision)
    """
    y_true = np.asarray(y_true).astype(int)
    y_pred = np.asarray(y_pred).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    precision = _safe_div(tp, tp + fp)
    recall = _safe_div(tp, tp + fn)
    out = {
        "n": int(len(y_true)),
        "n_yes": int(y_true.sum()),
        "ty_le_yes_nen": float(y_true.mean()),
        "TP": int(tp), "FP": int(fp), "FN": int(fn), "TN": int(tn),
        "n_goi": int(tp + fp),
        "ty_le_goi": float((tp + fp) / len(y_true)),
        "precision": precision,
        "recall": recall,
        "f1": _safe_div(2 * precision * recall, precision + recall),
        "accuracy": float((tp + tn) / len(y_true)),  # chỉ tham khảo, KHÔNG là độ đo chính
    }
    if y_proba is not None:
        y_proba = np.asarray(y_proba, dtype=float)
        out["pr_auc"] = float(average_precision_score(y_true, y_proba))
        out["roc_auc"] = float(roc_auc_score(y_true, y_proba))
    out["precision_lift"] = precision / out["ty_le_yes_nen"] if out["ty_le_yes_nen"] else np.nan
    return out


def confusion_df(y_true, y_pred) -> pd.DataFrame:
    """Ma trận nhầm lẫn dạng bảng (hàng = thực tế, cột = dự đoán)."""
    cm = confusion_matrix(np.asarray(y_true).astype(int), np.asarray(y_pred).astype(int), labels=[0, 1])
    return pd.DataFrame(cm, index=["thuc_te_no", "thuc_te_yes"], columns=["du_doan_no", "du_doan_yes"])


def baseline_call_all(y_true) -> dict:
    """Mốc "gọi tất cả": gọi 100% khách -> recall = 1, precision = tỷ lệ yes nền."""
    y_true = np.asarray(y_true).astype(int)
    base = float(y_true.mean())
    return {
        "n": int(len(y_true)), "n_yes": int(y_true.sum()), "ty_le_yes_nen": base,
        "n_goi": int(len(y_true)), "ty_le_goi": 1.0,
        "precision": base, "recall": 1.0, "f1": _safe_div(2 * base, 1 + base),
        "precision_lift": 1.0,
    }


def baseline_random(y_true, call_rate: float, n_rep: int = 1000, seed: int = cfg.RANDOM_STATE) -> dict:
    """Mốc "gọi ngẫu nhiên": gọi ngẫu nhiên ``call_rate`` khách (cùng khối lượng với mô hình).

    Kỳ vọng lý thuyết: precision = tỷ lệ yes nền, recall = call_rate. Hàm này còn mô phỏng
    ``n_rep`` lần để thấy độ dao động (trả về giá trị trung bình).
    """
    y_true = np.asarray(y_true).astype(int)
    n = len(y_true)
    k = int(round(call_rate * n))
    rng = np.random.default_rng(seed)
    precs, recs = [], []
    for _ in range(n_rep):
        idx = rng.choice(n, size=k, replace=False)
        tp = y_true[idx].sum()
        precs.append(_safe_div(tp, k))
        recs.append(_safe_div(tp, y_true.sum()))
    p, r = float(np.mean(precs)), float(np.mean(recs))
    return {
        "n": n, "n_yes": int(y_true.sum()), "ty_le_yes_nen": float(y_true.mean()),
        "n_goi": k, "ty_le_goi": k / n,
        "precision": p, "recall": r, "f1": _safe_div(2 * p * r, p + r),
        "precision_lift": p / float(y_true.mean()) if y_true.mean() else np.nan,
        "precision_std": float(np.std(precs)),
    }


def compare_models(pred_dir: Path | str = cfg.PREDICTIONS_DIR, include_baselines: bool = True) -> pd.DataFrame:
    """Bảng so sánh mọi ``pred_*.csv`` trong thư mục + hai mốc cơ sở.

    Sắp xếp theo PR-AUC giảm dần (mô hình), mốc cơ sở nằm cuối bảng.
    """
    files = sorted(Path(pred_dir).glob("pred_*.csv"))
    # pred_final.csv chỉ là bản sao của mô hình được chọn -> bỏ để không bị lặp hàng,
    # trừ khi đó là file duy nhất.
    if len(files) > 1:
        files = [f for f in files if f.stem != "pred_final"]
    rows = []
    for path in files:
        pred = load_predictions(path)
        m = compute_metrics(pred["y_true"], pred["y_pred"], pred["y_proba"])
        rows.append({"mo_hinh": path.stem.removeprefix("pred_"), **m})
    table = pd.DataFrame(rows)
    if not table.empty:
        table = table.sort_values("pr_auc", ascending=False).reset_index(drop=True)
    if include_baselines and not table.empty:
        y_true = load_predictions(files[0])["y_true"]
        call_rate = float(table["ty_le_goi"].iloc[0])  # cùng khối lượng với mô hình đứng đầu
        base = pd.DataFrame([
            {"mo_hinh": "goi_tat_ca", **baseline_call_all(y_true)},
            {"mo_hinh": "goi_ngau_nhien_cung_khoi_luong", **baseline_random(y_true, call_rate)},
        ])
        table = pd.concat([table, base], ignore_index=True)
    return table


def threshold_table(y_true, y_proba, thresholds=(0.1, 0.2, 0.3, 0.4, 0.5, 0.6)) -> pd.DataFrame:
    """Minh họa đánh đổi precision/recall khi đổi ngưỡng.

    CHỈ để minh họa/giải thích. KHÔNG dùng để chọn ngưỡng trên tập test (C chọn ngưỡng
    bằng CV trên train).
    """
    y_true = np.asarray(y_true).astype(int)
    y_proba = np.asarray(y_proba, dtype=float)
    rows = []
    for t in thresholds:
        m = compute_metrics(y_true, (y_proba >= t).astype(int))
        rows.append({"nguong": t, "n_goi": m["n_goi"], "precision": m["precision"],
                     "recall": m["recall"], "f1": m["f1"]})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# 3. Bảng ca kiểm thử (Phụ lục D, rubric 5.1)
# ---------------------------------------------------------------------------
def _case(code, goal, data, expected, actual, ok, note="") -> dict:
    status = "SKIP" if ok is None else ("PASS" if ok else "FAIL")
    return {
        "ma_ca": code, "muc_tieu": goal, "du_lieu_kiem_thu": data,
        "ket_qua_mong_doi": expected, "ket_qua_thuc_te": f"[{status}] {actual}",
        "nhan_xet_dieu_chinh": note, "trang_thai": status,
    }


def _check_metric_functions() -> tuple[bool, str]:
    """Ca KT01: kiểm tra chính hàm compute_metrics trên ví dụ tính tay.

    y_true = [1,1,1,1,0,0,0,0,0,0], y_pred = [1,1,1,0,1,1,0,0,0,0]
    TP=3, FN=1, FP=2, TN=4 -> precision=0,6; recall=0,75; F1=2*0,6*0,75/1,35=0,6667
    """
    m = compute_metrics([1, 1, 1, 1, 0, 0, 0, 0, 0, 0], [1, 1, 1, 0, 1, 1, 0, 0, 0, 0])
    ok = (m["TP"], m["FP"], m["FN"], m["TN"]) == (3, 2, 1, 4) and \
        abs(m["precision"] - 0.6) < 1e-9 and abs(m["recall"] - 0.75) < 1e-9 and \
        abs(m["f1"] - 2 * 0.6 * 0.75 / 1.35) < 1e-9
    return ok, f"TP={m['TP']}, FP={m['FP']}, FN={m['FN']}, TN={m['TN']}, " \
               f"precision={m['precision']:.3f}, recall={m['recall']:.3f}, F1={m['f1']:.4f}"


def run_test_cases(
    clean_df: pd.DataFrame | None = None,
    pred: pd.DataFrame | None = None,
    yes_rules_train: pd.DataFrame | None = None,
    yes_rules_test: pd.DataFrame | None = None,
    top_rules: int = 10,
    min_recall: float = MIN_RECALL_YES,
) -> pd.DataFrame:
    """Chạy toàn bộ ca kiểm thử tự động; thiếu đầu vào -> ca đó SKIP (kèm lý do).

    Tham số
    -------
    clean_df         : bank_clean (có cột split, y, row_id).
    pred             : pred_final (đúng hợp đồng) của C.
    yes_rules_train  : bảng luật y=yes khai phá trên train (src.rules.select_rules).
    yes_rules_test   : cùng các luật nhưng tính lại trên test (rules.evaluate_rules_on).
    """
    cases: list[dict] = []

    # KT01 — chính hàm tính độ đo
    ok, actual = _check_metric_functions()
    cases.append(_case("KT01", "Hàm compute_metrics tính đúng precision/recall/F1",
                       "Ví dụ 10 khách tính tay (TP=3, FP=2, FN=1, TN=4)",
                       "precision=0,600; recall=0,750; F1=0,6667", actual, ok))

    # KT02 — tỷ lệ yes train vs test
    if clean_df is not None:
        rates = clean_df.groupby(cfg.SPLIT_COL)[cfg.TARGET].mean() * 100
        gap = abs(rates.get(cfg.TRAIN_SPLIT, np.nan) - rates.get(cfg.TEST_SPLIT, np.nan))
        cases.append(_case("KT02", "Chia tập phân tầng giữ nguyên tỷ lệ yes",
                           "bank_clean_v1: cột split, y",
                           f"Chênh lệch tỷ lệ yes train/test < {MAX_RATE_GAP_PP} điểm %",
                           f"train={rates.get(cfg.TRAIN_SPLIT):.2f}%, test={rates.get(cfg.TEST_SPLIT):.2f}%, "
                           f"chênh={gap:.3f} điểm %", bool(gap < MAX_RATE_GAP_PP)))
        # KT03 — row_id không rò rỉ
        tr = set(clean_df.loc[clean_df[cfg.SPLIT_COL] == cfg.TRAIN_SPLIT, cfg.ROW_ID_COL])
        te = set(clean_df.loc[clean_df[cfg.SPLIT_COL] == cfg.TEST_SPLIT, cfg.ROW_ID_COL])
        cases.append(_case("KT03", "Train và test không giao nhau, row_id duy nhất",
                           "bank_clean_v1: row_id, split",
                           "Giao(train, test) = rỗng; row_id không trùng",
                           f"|train∩test|={len(tr & te)}; row_id duy nhất={clean_df[cfg.ROW_ID_COL].is_unique}",
                           (len(tr & te) == 0) and clean_df[cfg.ROW_ID_COL].is_unique))
    else:
        for code, goal in (("KT02", "Chia tập phân tầng giữ nguyên tỷ lệ yes"),
                           ("KT03", "Train và test không giao nhau")):
            cases.append(_case(code, goal, "bank_clean_v1", "—", "thiếu bank_clean (chờ B merge)", None))

    # KT04 — duration không lọt vào đặc trưng
    cases.append(_check_no_duration())

    # KT05 — preprocessor chưa fit khi trả về, chỉ fit trên train
    cases.append(_check_preprocessor_fit(clean_df))

    # KT06–KT10 — dự đoán của C
    if pred is not None:
        errs = validate_predictions(pred)
        cases.append(_case("KT06", "File dự đoán đúng hợp đồng (cột, 0/1, [0,1], không NaN)",
                           "pred_final.csv", "Không có lỗi hợp đồng",
                           "không lỗi" if not errs else "; ".join(errs), not errs))
        if clean_df is not None:
            te_ids = set(clean_df.loc[clean_df[cfg.SPLIT_COL] == cfg.TEST_SPLIT, cfg.ROW_ID_COL])
            same = set(pred["row_id"]) == te_ids
            cases.append(_case("KT07", "pred_final chỉ gồm đúng các dòng thuộc tập test",
                               "pred_final.row_id so với bank_clean split=test",
                               "Hai tập row_id bằng nhau",
                               f"pred={len(pred)} dòng, test={len(te_ids)} dòng, trùng khớp={same}", same,
                               "" if same else "Báo C: pred phải chỉ chứa dòng test (hợp đồng mục 4)."))
        m = compute_metrics(pred["y_true"], pred["y_pred"], pred["y_proba"])
        # KT08 — y_pred nhất quán với một ngưỡng duy nhất
        p1 = pred.loc[pred["y_pred"] == 1, "y_proba"]
        p0 = pred.loc[pred["y_pred"] == 0, "y_proba"]
        consistent = (len(p1) == 0) or (len(p0) == 0) or (p1.min() >= p0.max())
        cases.append(_case("KT08", "y_pred nhất quán với một ngưỡng duy nhất trên y_proba",
                           "pred_final: y_pred, y_proba",
                           "min(y_proba | y_pred=1) >= max(y_proba | y_pred=0)",
                           f"min1={p1.min() if len(p1) else float('nan'):.4f}, "
                           f"max0={p0.max() if len(p0) else float('nan'):.4f}", bool(consistent)))
        cases.append(_case("KT09", "Recall lớp yes đạt ngưỡng đặt trước",
                           "pred_final trên tập test",
                           f"recall_yes >= {min_recall:.2f}",
                           f"recall={m['recall']:.3f} (precision={m['precision']:.3f}, F1={m['f1']:.3f})",
                           m["recall"] >= min_recall,
                           "" if m["recall"] >= min_recall else "Nhờ C xem lại ngưỡng/class_weight (Issue)."))
        rnd = baseline_random(pred["y_true"], m["ty_le_goi"])
        lift = m["precision"] / max(rnd["precision"], EPS)
        cases.append(_case("KT10", "Precision hơn hẳn gọi ngẫu nhiên cùng khối lượng",
                           "pred_final vs mô phỏng gọi ngẫu nhiên (1000 lần, seed 42)",
                           f"precision >= {MIN_PRECISION_LIFT:.0f} x precision ngẫu nhiên; PR-AUC > tỷ lệ yes nền",
                           f"precision={m['precision']:.3f} vs ngẫu nhiên={rnd['precision']:.3f} "
                           f"(gấp {lift:.2f} lần); PR-AUC={m['pr_auc']:.3f} vs nền={m['ty_le_yes_nen']:.3f}",
                           bool(lift >= MIN_PRECISION_LIFT and m["pr_auc"] > m["ty_le_yes_nen"])))
    else:
        for code, goal in (("KT06", "File dự đoán đúng hợp đồng"), ("KT07", "pred_final chỉ gồm dòng test"),
                           ("KT08", "y_pred nhất quán với một ngưỡng"), ("KT09", "Recall lớp yes đạt ngưỡng"),
                           ("KT10", "Precision hơn hẳn gọi ngẫu nhiên")):
            cases.append(_case(code, goal, "pred_final.csv", "—", "thiếu pred_final (chờ C merge)", None))

    # KT11 — luật top có lift > 1 cả trên train và test
    if yes_rules_train is not None and len(yes_rules_train):
        top_tr = yes_rules_train.head(top_rules)
        ok_tr = bool((top_tr["lift"] > 1).all())
        actual = f"train: lift nhỏ nhất trong top {len(top_tr)} = {top_tr['lift'].min():.2f}"
        ok = ok_tr
        if yes_rules_test is not None and len(yes_rules_test):
            top_te = yes_rules_test.head(top_rules)
            share = float((top_te["lift"] > 1).mean())
            actual += f"; test: {share:.0%} luật còn lift > 1 (lift nhỏ nhất {top_te['lift'].min():.2f})"
            ok = ok_tr and share >= 0.8
        cases.append(_case("KT11", "Các luật top (y=yes) có lift > 1 và ổn định trên test",
                           f"Top {top_rules} luật khai phá trên train; tính lại trên test",
                           "Mọi luật top có lift > 1 trên train; >= 80% còn lift > 1 trên test",
                           actual, ok,
                           "" if ok else "Luật không ổn định -> tăng min_support hoặc prune_redundant."))
    else:
        cases.append(_case("KT11", "Các luật top (y=yes) có lift > 1", "03_rules.ipynb", "—",
                           "chưa có bảng luật", None))
    return pd.DataFrame(cases)


def _check_no_duration() -> dict:
    """KT04: duration không nằm trong DROP_FOR_MODEL-bypass, giao dịch luật, preprocessor."""
    from src import rules as R  # import muộn để tránh vòng phụ thuộc khi chỉ dùng evaluate

    problems = []
    if "duration" not in cfg.DROP_FOR_MODEL:
        problems.append("config.DROP_FOR_MODEL thiếu duration")
    if any("duration" in f for f in R.RULE_FEATURES):
        problems.append("RULE_FEATURES chứa duration")
    checked = ["config.DROP_FOR_MODEL", "rules.RULE_FEATURES"]
    try:
        from src.preprocess import get_preprocessor

        pre = get_preprocessor("keep_unknown")
        cols = [c for _, _, cols_ in pre.transformers for c in (cols_ if isinstance(cols_, (list, tuple)) else [cols_])]
        checked.append("get_preprocessor().transformers")
        if "duration" in cols:
            problems.append("get_preprocessor có duration")
    except NotImplementedError:
        checked.append("get_preprocessor (chưa có, bỏ qua)")
    return _case("KT04", "duration không nằm trong đặc trưng của model/luật/preprocessor",
                 "Kiểm tra: " + ", ".join(checked), "Không đâu chứa duration",
                 "không thấy duration" if not problems else "; ".join(problems), not problems)


def _check_preprocessor_fit(clean_df: pd.DataFrame | None) -> dict:
    """KT05: get_preprocessor trả về bộ biến đổi CHƯA fit; fit trên train thì chỉ thấy n_train mẫu."""
    goal = "Preprocessor trả về chưa fit và chỉ học trên train"
    try:
        from sklearn.exceptions import NotFittedError
        from sklearn.utils.validation import check_is_fitted

        from src.preprocess import get_preprocessor

        pre = get_preprocessor("keep_unknown")
    except NotImplementedError:
        return _case("KT05", goal, "src/preprocess.get_preprocessor", "—",
                     "B chưa triển khai get_preprocessor (chờ merge)", None)
    try:
        check_is_fitted(pre)
        return _case("KT05", goal, "get_preprocessor('keep_unknown')", "Chưa fit khi trả về",
                     "đã fit sẵn khi trả về -> rò rỉ tiềm ẩn", False,
                     "Nhờ B sửa: chỉ trả ColumnTransformer chưa fit (hợp đồng mục 3).")
    except NotFittedError:
        pass
    if clean_df is None:
        return _case("KT05", goal, "get_preprocessor", "Chưa fit khi trả về",
                     "chưa fit khi trả về (chưa kiểm n_samples vì thiếu bank_clean)", True)
    train = clean_df[clean_df[cfg.SPLIT_COL] == cfg.TRAIN_SPLIT]
    X = train.drop(columns=[cfg.TARGET, cfg.SPLIT_COL, cfg.ROW_ID_COL], errors="ignore")
    pre.fit(X)
    seen = []
    for _, tr, _ in pre.transformers_:
        for step in (getattr(tr, "steps", None) or [("", tr)]):
            est = step[1] if isinstance(step, tuple) else step
            if hasattr(est, "n_samples_seen_"):
                seen.append(int(np.max(est.n_samples_seen_)))
    ok = all(s == len(train) for s in seen) if seen else True
    return _case("KT05", goal, f"fit trên {len(train)} dòng train",
                 "Chưa fit khi trả về; mọi scaler chỉ thấy đúng số dòng train",
                 f"chưa fit khi trả về; n_samples_seen_={sorted(set(seen)) or 'không có scaler'}", ok)


# ---------------------------------------------------------------------------
# 4. Xuất bảng / markdown / hình
# ---------------------------------------------------------------------------
def _save_fig(fig, filename: str) -> Path:
    """Lưu hình vào ``cfg.FIGURES_DIR/filename`` (tên phải dạng fig_<khối>_<nn>_<mô tả>.png).

    Tự viết thay vì dùng ``viz.save_figure`` vì chữ ký hàm đó đã bị đổi trong ``viz.py``
    (hiện nhận *đường dẫn đầy đủ*, bản khung nhận *tên file*) — viết riêng để khối D
    không phụ thuộc vào thay đổi của file người khác.
    """
    if not (filename.startswith("fig_") and filename.endswith(f".{cfg.FIG_FORMAT}")):
        raise ValueError(f"Tên hình phải dạng fig_<khối>_<nn>_<mô tả>.{cfg.FIG_FORMAT}: {filename!r}")
    cfg.FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    out = cfg.FIGURES_DIR / filename
    fig.tight_layout()
    fig.savefig(out, dpi=cfg.FIG_DPI, bbox_inches="tight", facecolor="white")
    return out


def save_table(df: pd.DataFrame, desc: str, index: bool = False) -> Path:
    """Lưu bảng vào outputs/tables/tbl_g_<desc>.csv."""
    cfg.TABLES_DIR.mkdir(parents=True, exist_ok=True)
    path = cfg.TABLES_DIR / f"{TABLE_PREFIX}{desc}.csv"
    df.to_csv(path, index=index, encoding="utf-8-sig")
    return path


def to_markdown(df: pd.DataFrame, float_fmt: str = "{:.3f}") -> str:
    """Bảng markdown (không cần thư viện tabulate) để dán vào Phụ lục D / báo cáo."""
    def fmt(v):
        if isinstance(v, (float, np.floating)):
            return float_fmt.format(v)
        return str(v).replace("|", "\\|").replace("\n", " ")

    header = "| " + " | ".join(map(str, df.columns)) + " |"
    sep = "|" + "|".join("---" for _ in df.columns) + "|"
    body = ["| " + " | ".join(fmt(v) for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join([header, sep, *body])


def appendix_d_markdown(cases: pd.DataFrame) -> str:
    """Bảng đúng 6 cột của Phụ lục D trong đề bài."""
    out = cases.rename(columns={
        "ma_ca": "Mã ca", "muc_tieu": "Mục tiêu kiểm thử", "du_lieu_kiem_thu": "Dữ liệu kiểm thử",
        "ket_qua_mong_doi": "Kết quả mong đợi", "ket_qua_thuc_te": "Kết quả thực tế",
        "nhan_xet_dieu_chinh": "Nhận xét và điều chỉnh",
    })
    return to_markdown(out.drop(columns=["trang_thai"]))


def plot_confusion_matrix(y_true, y_pred, filename: str, title: str):
    """Ma trận nhầm lẫn có số đếm và % theo hàng (hàng = thực tế)."""
    import matplotlib.pyplot as plt
    from src.viz import apply_style

    apply_style()
    cm = confusion_matrix(np.asarray(y_true).astype(int), np.asarray(y_pred).astype(int), labels=[0, 1])
    pct = cm / cm.sum(axis=1, keepdims=True)
    fig, ax = plt.subplots(figsize=(5.5, 4.5))
    ax.imshow(pct, cmap="Blues", vmin=0, vmax=1)
    ax.grid(False)
    for i in range(2):
        for j in range(2):
            ax.text(j, i, f"{cm[i, j]:,}\n({pct[i, j]:.1%})", ha="center", va="center",
                    color="white" if pct[i, j] > 0.5 else "black")
    ax.set_xticks([0, 1], labels=["no", "yes"])
    ax.set_yticks([0, 1], labels=["no", "yes"])
    ax.set_xlabel("Dự đoán")
    ax.set_ylabel("Thực tế")
    ax.set_title(title)
    return fig, _save_fig(fig, filename)


def plot_model_comparison(table: pd.DataFrame, filename: str, title: str):
    """Cột nhóm: precision / recall / F1 của lớp yes cho từng mô hình và mốc cơ sở."""
    import matplotlib.pyplot as plt
    from src.viz import apply_style

    apply_style()
    metrics = ["precision", "recall", "f1"]
    labels = ["Precision (yes)", "Recall (yes)", "F1 (yes)"]
    x = np.arange(len(table))
    width = 0.26
    fig, ax = plt.subplots(figsize=(max(8, 1.6 * len(table)), 5))
    for k, (m, lab) in enumerate(zip(metrics, labels)):
        ax.bar(x + (k - 1) * width, table[m], width, label=lab)
    ax.set_xticks(x, labels=[s.replace("_", "\n") for s in table["mo_hinh"]])
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Giá trị độ đo (0–1)")
    ax.set_xlabel("Mô hình / mốc cơ sở")
    ax.set_title(title)
    ax.legend()
    return fig, _save_fig(fig, filename)


def plot_pr_curves(pred_by_model: dict[str, pd.DataFrame], filename: str, title: str):
    """Đường precision–recall của các mô hình + đường nền (= tỷ lệ yes, gọi ngẫu nhiên)."""
    import matplotlib.pyplot as plt
    from src.viz import apply_style

    apply_style()
    fig, ax = plt.subplots()
    base = None
    for name, pred in pred_by_model.items():
        p, r, _ = precision_recall_curve(pred["y_true"], pred["y_proba"])
        ap = average_precision_score(pred["y_true"], pred["y_proba"])
        ax.plot(r, p, label=f"{name} (PR-AUC={ap:.3f})")
        base = float(pred["y_true"].mean())
    if base is not None:
        ax.axhline(base, color="gray", linestyle="--", label=f"Gọi ngẫu nhiên (precision={base:.3f})")
    ax.set_xlabel("Recall (lớp yes)")
    ax.set_ylabel("Precision (lớp yes)")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1.02)
    ax.set_title(title)
    ax.legend()
    return fig, _save_fig(fig, filename)
