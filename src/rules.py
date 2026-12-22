"""Luật kết hợp & tương quan — Owner: D (khối D, trọng tâm).

Hợp đồng chi tiết: docs/contracts.md (mục 5)
- Mỗi khách hàng là một *transaction* gồm các cặp ``thuộc_tính=giá_trị`` kèm ``y=yes/no``.
- KHÔNG dùng ``duration`` (chỉ biết sau khi gọi xong -> rò rỉ thông tin).
- Rời rạc hóa: ``age_group``, ``balance_group`` lấy từ bank_clean (B); các biến
  ``campaign``, ``previous``, ``pdays``, ``day`` do D rời rạc hóa trong module này
  (ngưỡng ghi ở hằng số ``*_BINS`` bên dưới, báo cáo phải trích đúng các ngưỡng này).
- Luật được khai phá trên tập TRAIN; tập TEST chỉ dùng để kiểm tra luật có còn đúng.

Luồng dùng điển hình (xem notebooks/03_rules.ipynb)::

    df, is_mock = load_clean()                          # bank_clean_v1.parquet (hoặc mock)
    train, test = split_train_test(df)
    tx = build_transactions_df(train)
    onehot = build_onehot(tx)                           # bảng True/False cho mlxtend
    itemsets = mine_itemsets(onehot, min_support=0.01)  # FP-growth
    rules = generate_rules(itemsets, n_transactions=len(onehot))
    yes_rules = select_rules(rules, target="y=yes")
"""

from __future__ import annotations

import time
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from mlxtend.frequent_patterns import apriori, association_rules, fpgrowth
from scipy.stats import chi2_contingency

from src import config as cfg

# ---------------------------------------------------------------------------
# Hằng số riêng của khối D (config.py do A giữ nên không thêm vào đó)
# ---------------------------------------------------------------------------
MIN_SUPPORT_RULES = 0.01    # yes chỉ ~11,7% -> phải hạ support (đề gợi ý 0,01–0,03)
MAX_LEN_RULES = 4           # itemset dài tối đa 4 = tối đa 3 item vế trái + 1 item vế phải
MIN_CONFIDENCE_RULES = 0.0  # lọc theo lift là chính; confidence xếp hạng sau
MIN_LIFT_RULES = 1.0        # đề: lift > 1
SUPPORT_GRID = (0.03, 0.02, 0.01)  # các ngưỡng support thử để so sánh số itemset/thời gian

YES_ITEM = "y=yes"
NO_ITEM = "y=no"

# Ngưỡng rời rạc hóa (nhãn ASCII để dễ làm tên item). pd.cut dùng khoảng (a, b].
CAMPAIGN_BINS = ([0, 1, 3, 5, np.inf], ["1", "2-3", "4-5", ">=6"])
PREVIOUS_BINS = ([-1, 0, 2, np.inf], ["0", "1-2", ">=3"])
PDAYS_BINS = ([0, 90, 180, np.inf], ["1-90", "91-180", ">180"])  # pdays = -1 xử lý riêng
DAY_BINS = ([0, 10, 20, 31], ["1-10", "11-20", "21-31"])
PDAYS_NEVER = "chua_lien_he"  # pdays == -1: CHƯA TỪNG liên hệ, không phải giá trị thiếu

# Các thuộc tính đưa vào giao dịch (không có duration, không có y).
CATEGORICAL_FEATURES = [
    "job", "marital", "education", "default", "housing", "loan",
    "contact", "month", "poutcome",
]
DISCRETIZED_FEATURES = ["campaign_group", "previous_group", "pdays_group", "day_group"]
FROM_CLEAN_FEATURES = ["age_group", "balance_group"]  # B đã rời rạc hóa sẵn
RULE_FEATURES = FROM_CLEAN_FEATURES + CATEGORICAL_FEATURES + DISCRETIZED_FEATURES

TABLE_PREFIX = "tbl_d_"


# ---------------------------------------------------------------------------
# 1. Nạp dữ liệu
# ---------------------------------------------------------------------------
def load_clean(allow_mock: bool = True) -> tuple[pd.DataFrame, bool]:
    """Đọc bank_clean_v1.parquet (của B). Trả về ``(df, is_mock)``.

    Nếu B chưa merge file thật và ``allow_mock=True`` thì dùng mock 300 dòng để code
    chạy được. Khi ``is_mock=True`` TUYỆT ĐỐI không dùng số liệu vào báo cáo.
    """
    if cfg.BANK_CLEAN_FILE.exists():
        return pd.read_parquet(cfg.BANK_CLEAN_FILE), False
    mock = cfg.SAMPLE_DATA_DIR / "mock_bank_clean.csv"
    if allow_mock and mock.exists():
        return pd.read_csv(mock), True
    raise FileNotFoundError(
        f"Chưa có {cfg.BANK_CLEAN_FILE}. Chạy: git fetch origin && git merge origin/develop "
        "sau khi B merge PR bank_clean_v1.parquet."
    )


def split_train_test(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Tách theo cột ``split`` đã chốt một lần (seed 42) — KHÔNG tự chia lại."""
    train = df[df[cfg.SPLIT_COL] == cfg.TRAIN_SPLIT].copy()
    test = df[df[cfg.SPLIT_COL] == cfg.TEST_SPLIT].copy()
    return train, test


# ---------------------------------------------------------------------------
# 2. Rời rạc hóa + dựng giao dịch
# ---------------------------------------------------------------------------
def add_discretized_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Thêm campaign_group, previous_group, pdays_group, day_group (không sửa df gốc)."""
    out = df.copy()
    out["campaign_group"] = pd.cut(out["campaign"], CAMPAIGN_BINS[0], labels=CAMPAIGN_BINS[1])
    out["previous_group"] = pd.cut(out["previous"], PREVIOUS_BINS[0], labels=PREVIOUS_BINS[1])
    out["day_group"] = pd.cut(out["day"], DAY_BINS[0], labels=DAY_BINS[1])
    pdays_group = pd.cut(out["pdays"], PDAYS_BINS[0], labels=PDAYS_BINS[1]).astype("object")
    pdays_group[out["pdays"] == -1] = PDAYS_NEVER  # -1 = chưa liên hệ trước đó
    out["pdays_group"] = pdays_group
    for col in DISCRETIZED_FEATURES:
        out[col] = out[col].astype(str)
    return out


def build_transactions_df(df: pd.DataFrame, drop_unknown_items: bool = True) -> pd.DataFrame:
    """Biến mỗi khách hàng thành một dòng gồm các cột thuộc tính (chưa one-hot).

    - Tự thêm các cột rời rạc hóa; bảo đảm không có ``duration``.
    - ``drop_unknown_items=True``: giá trị ``unknown`` KHÔNG trở thành item (item
      ``poutcome=unknown`` hay ``contact=unknown`` chỉ nghĩa là "không có thông tin",
      rất phổ biến nên làm luật nhiễu). Đây là một cách xử lý unknown riêng cho khối
      luật; phải nêu rõ trong báo cáo.
    - Cột ``y`` được thêm dạng ``yes``/``no`` để có item ``y=yes`` / ``y=no``.
    """
    enriched = add_discretized_columns(df)
    tx = enriched[RULE_FEATURES].astype(str).copy()
    if drop_unknown_items:
        tx = tx.mask(tx == "unknown")
    tx[cfg.TARGET] = np.where(enriched[cfg.TARGET].astype(int) == 1, "yes", "no")
    assert "duration" not in tx.columns, "duration không được nằm trong giao dịch"
    tx.index = enriched.index
    return tx


def build_onehot(tx: pd.DataFrame, columns: list[str] | None = None) -> pd.DataFrame:
    """Chuyển bảng giao dịch thành ma trận True/False, tên cột ``thuộc_tính=giá_trị``.

    ``columns``: nếu truyền vào (danh sách item của tập train) thì tập khác (test) được
    căn đúng bộ cột đó (item vắng mặt -> toàn False).
    """
    parts = {}
    for col in tx.columns:
        for v in tx[col].dropna().unique():
            parts[f"{col}={v}"] = (tx[col] == v).to_numpy()
    onehot = pd.DataFrame(parts, index=tx.index)
    if columns is not None:
        onehot = onehot.reindex(columns=columns, fill_value=False)
    return onehot.astype(bool)


# ---------------------------------------------------------------------------
# 3. Tập mục thường xuyên
# ---------------------------------------------------------------------------
def mine_itemsets(
    onehot: pd.DataFrame,
    min_support: float = MIN_SUPPORT_RULES,
    max_len: int = MAX_LEN_RULES,
    algo: str = "fpgrowth",
) -> pd.DataFrame:
    """Tìm tập mục thường xuyên bằng FP-growth (mặc định) hoặc Apriori (mlxtend)."""
    if algo == "apriori":
        # low_memory=True: Apriori ở support 0,01 với 36 000 dòng có thể đòi >4 GB RAM
        # nếu để mặc định; chế độ này chậm hơn một chút nhưng không làm treo máy.
        return apriori(onehot, min_support=min_support, use_colnames=True,
                       max_len=max_len, low_memory=True)
    return fpgrowth(onehot, min_support=min_support, use_colnames=True, max_len=max_len)


def compare_algorithms(
    onehot: pd.DataFrame,
    supports: tuple[float, ...] = SUPPORT_GRID,
    max_len: int = MAX_LEN_RULES,
) -> pd.DataFrame:
    """So sánh Apriori và FP-growth: số itemset + thời gian ở nhiều ngưỡng support."""
    rows = []
    for s in supports:
        for algo in ("apriori", "fpgrowth"):
            t0 = time.perf_counter()
            found = mine_itemsets(onehot, s, max_len, algo)
            rows.append({
                "min_support": s,
                "thuat_toan": algo,
                "so_itemset": len(found),
                "thoi_gian_giay": round(time.perf_counter() - t0, 3),
            })
    return pd.DataFrame(rows)


def itemset_counts_by_length(itemsets: pd.DataFrame) -> pd.DataFrame:
    """Đếm số itemset theo độ dài (1, 2, 3, 4 phần tử)."""
    lengths = itemsets["itemsets"].map(len)
    return lengths.value_counts().sort_index().rename_axis("do_dai").reset_index(name="so_itemset")


# ---------------------------------------------------------------------------
# 4. Sinh và lọc luật
# ---------------------------------------------------------------------------
def _fmt_items(items: frozenset) -> str:
    return " & ".join(sorted(items))


def generate_rules(
    itemsets: pd.DataFrame,
    n_transactions: int,
    min_lift: float = MIN_LIFT_RULES,
    min_confidence: float = MIN_CONFIDENCE_RULES,
) -> pd.DataFrame:
    """Sinh luật từ itemset, giữ luật có lift >= ``min_lift``.

    Thêm cột dễ đọc: ``luat`` ("A & B -> y=yes"), ``n_vt`` (số item vế trái).
    """
    rules = association_rules(
        itemsets, num_itemsets=n_transactions, metric="lift", min_threshold=min_lift
    )
    rules = rules[rules["confidence"] >= min_confidence].copy()
    rules["n_vt"] = rules["antecedents"].map(len)
    rules["luat"] = rules.apply(
        lambda r: f"{_fmt_items(r['antecedents'])} -> {_fmt_items(r['consequents'])}", axis=1
    )
    return rules.reset_index(drop=True)


def select_rules(
    rules: pd.DataFrame,
    target: str = YES_ITEM,
    max_antecedent: int = 3,
    min_lift: float = 1.0,
) -> pd.DataFrame:
    """Lấy luật có vế phải đúng bằng ``target`` (``y=yes`` hoặc ``y=no``), sắp theo lift."""
    mask = rules["consequents"].map(lambda c: c == frozenset({target}))
    sel = rules[mask & (rules["n_vt"] <= max_antecedent) & (rules["lift"] > min_lift)]
    return sel.sort_values(["lift", "confidence", "support"], ascending=False).reset_index(drop=True)


def prune_redundant(rules: pd.DataFrame, tol: float = 0.05) -> pd.DataFrame:
    """Bỏ luật "thừa": vế trái dài hơn nhưng lift không hơn luật con quá ``tol`` (5%).

    Ví dụ: {month=mar} -> yes lift 3,0 và {month=mar & loan=no} -> yes lift 3,05 thì
    luật thứ hai không thêm thông tin mới.
    """
    lift_by_ant = {r.antecedents: r.lift for r in rules.itertuples()}
    keep = []
    for r in rules.itertuples():
        redundant = False
        for k in range(1, len(r.antecedents)):
            for sub in combinations(r.antecedents, k):
                sub_lift = lift_by_ant.get(frozenset(sub))
                if sub_lift is not None and r.lift <= sub_lift * (1 + tol):
                    redundant = True
                    break
            if redundant:
                break
        keep.append(not redundant)
    return rules[keep].reset_index(drop=True)


def rules_to_table(rules: pd.DataFrame, top: int | None = None) -> pd.DataFrame:
    """Bảng gọn (để lưu CSV/dán báo cáo): luật, support, confidence, lift..."""
    cols = ["luat", "antecedent support", "support", "confidence", "lift", "leverage", "conviction"]
    out = rules[cols].rename(columns={"antecedent support": "support_ve_trai"})
    if top:
        out = out.head(top)
    return out.round({"support_ve_trai": 4, "support": 4, "confidence": 4, "lift": 3,
                      "leverage": 4, "conviction": 3}).reset_index(drop=True)


def evaluate_rules_on(df_onehot: pd.DataFrame, rules: pd.DataFrame) -> pd.DataFrame:
    """Tính lại support/confidence/lift của các luật trên MỘT tập khác (ví dụ test).

    Trả lời câu hỏi: "luật tìm được trên train có còn đúng trên test không?".
    """
    n = len(df_onehot)
    rows = []
    for r in rules.itertuples():
        ant = df_onehot[list(r.antecedents)].all(axis=1)
        con = df_onehot[list(r.consequents)].all(axis=1)
        both = int((ant & con).sum())
        n_ant = int(ant.sum())
        p_con = con.mean()
        conf = both / n_ant if n_ant else np.nan
        rows.append({
            "luat": r.luat,
            "n_ve_trai": n_ant,
            "support": both / n,
            "confidence": conf,
            "lift": conf / p_con if (p_con and not np.isnan(conf)) else np.nan,
        })
    return pd.DataFrame(rows)


def explain_rule(row: pd.Series, base_rate: float) -> str:
    """Câu diễn giải tiếng Việt cho một luật ``... -> y=yes`` (dùng trong báo cáo)."""
    ant = row["luat"].split(" -> ")[0]
    return (
        f"Khách hàng có [{ant}] đăng ký tiền gửi với xác suất {row['confidence']:.1%}, "
        f"gấp {row['lift']:.2f} lần mức chung ({base_rate:.1%}); "
        f"nhóm này chiếm {row['support']:.2%} tổng số khách (support)."
    )


# ---------------------------------------------------------------------------
# 5. Tương quan thuộc tính phân loại với nhãn: lift, χ², Cramér's V
# ---------------------------------------------------------------------------
def category_lift_table(tx: pd.DataFrame, features: list[str] | None = None) -> pd.DataFrame:
    """Với mỗi giá trị ``thuộc_tính=giá_trị``: số khách, tỷ lệ yes và lift so với nền.

    lift = P(yes | giá trị) / P(yes). lift > 1: nhóm đăng ký nhiều hơn mức trung bình.
    """
    features = features or RULE_FEATURES
    yes = tx[cfg.TARGET] == "yes"
    base = yes.mean()
    rows = []
    for col in features:
        grp = pd.DataFrame({"v": tx[col], "yes": yes}).dropna().groupby("v")["yes"].agg(["size", "mean"])
        for v, r in grp.iterrows():
            rows.append({
                "thuoc_tinh": col, "gia_tri": v, "so_khach": int(r["size"]),
                "ty_le_yes": r["mean"], "lift": r["mean"] / base,
            })
    return pd.DataFrame(rows).sort_values("lift", ascending=False).reset_index(drop=True)


def cramers_v(table: np.ndarray, bias_correction: bool = True) -> tuple[float, float, float, int]:
    """Trả về ``(chi2, p_value, V, dof)`` cho bảng chéo ``table``.

    V = sqrt(chi2 / (n * min(r-1, c-1))) ∈ [0, 1]: 0 = độc lập, 1 = phụ thuộc hoàn toàn.
    ``bias_correction=True``: hiệu chỉnh Bergsma (tốt hơn khi bảng nhiều ô/ít mẫu).
    """
    chi2, p, dof, _ = chi2_contingency(table, correction=False)
    n = table.sum()
    r, c = table.shape
    phi2 = chi2 / n
    if bias_correction:
        phi2 = max(0.0, phi2 - (r - 1) * (c - 1) / (n - 1))
        r = r - (r - 1) ** 2 / (n - 1)
        c = c - (c - 1) ** 2 / (n - 1)
    denom = min(r - 1, c - 1)
    v = float(np.sqrt(phi2 / denom)) if denom > 0 else 0.0
    return float(chi2), float(p), v, int(dof)


def association_with_target(tx: pd.DataFrame, features: list[str] | None = None) -> pd.DataFrame:
    """χ² + Cramér's V giữa từng thuộc tính phân loại và nhãn y; sắp theo V giảm dần.

    Khi đọc kết quả: với ~36 000 dòng, p-value gần như luôn < 0,05, nên hãy nhìn
    *độ mạnh* V (V < 0,1 yếu; 0,1–0,3 vừa; > 0,3 mạnh) thay vì chỉ nhìn p-value.
    """
    features = features or RULE_FEATURES
    rows = []
    for col in features:
        sub = tx[[col, cfg.TARGET]].dropna()
        table = pd.crosstab(sub[col], sub[cfg.TARGET]).to_numpy()
        if table.shape[0] < 2 or table.shape[1] < 2:
            continue
        chi2, p, v, dof = cramers_v(table)
        rows.append({"thuoc_tinh": col, "chi2": chi2, "dof": dof, "p_value": p,
                     "cramers_v": v, "n": int(table.sum())})
    out = pd.DataFrame(rows).sort_values("cramers_v", ascending=False).reset_index(drop=True)
    out["muc_do"] = pd.cut(out["cramers_v"], [-0.01, 0.1, 0.3, 1.0],
                           labels=["yeu", "vua", "manh"]).astype(str)
    return out


# ---------------------------------------------------------------------------
# 6. Lưu bảng + vẽ hình (dùng style chung của B trong src/viz.py)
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
    """Lưu bảng vào outputs/tables/tbl_d_<desc>.csv (đúng quy ước đặt tên)."""
    cfg.TABLES_DIR.mkdir(parents=True, exist_ok=True)
    path = cfg.TABLES_DIR / f"{TABLE_PREFIX}{desc}.csv"
    df.to_csv(path, index=index, encoding="utf-8-sig")  # utf-8-sig: Excel đọc đúng tiếng Việt
    return path


def plot_rules_scatter(rules: pd.DataFrame, filename: str, title: str):
    """Scatter support–confidence, màu theo lift (rubric 3.2: trực quan hóa luật)."""
    import matplotlib.pyplot as plt
    from src.viz import apply_style

    apply_style()
    fig, ax = plt.subplots()
    sc = ax.scatter(rules["support"] * 100, rules["confidence"] * 100, c=rules["lift"],
                    cmap="viridis", s=40, alpha=0.8, edgecolor="white", linewidth=0.4)
    fig.colorbar(sc, ax=ax, label="Lift")
    ax.set_xlabel("Support (% tổng số khách hàng)")
    ax.set_ylabel("Confidence (% khách đăng ký trong nhóm)")
    ax.set_title(title)
    return fig, _save_fig(fig, filename)


def plot_top_rules(rules: pd.DataFrame, filename: str, title: str, top: int = 10):
    """Biểu đồ cột ngang: lift của top luật."""
    import matplotlib.pyplot as plt
    from src.viz import apply_style

    apply_style()
    data = rules.head(top).iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 0.55 * len(data) + 1.5))
    ax.barh([s.replace(" -> y=yes", "") for s in data["luat"]], data["lift"], color="#1f77b4")
    ax.axvline(1, color="red", linestyle="--", linewidth=1, label="Lift = 1 (không liên hệ)")
    ax.set_xlabel("Lift (lần so với tỷ lệ đăng ký chung)")
    ax.set_ylabel("Vế trái của luật")
    ax.set_title(title)
    ax.legend()
    return fig, _save_fig(fig, filename)


def plot_cramers_v(assoc: pd.DataFrame, filename: str, title: str):
    """Biểu đồ cột: Cramér's V của từng thuộc tính với nhãn y."""
    import matplotlib.pyplot as plt
    from src.viz import apply_style

    apply_style()
    data = assoc.iloc[::-1]
    fig, ax = plt.subplots(figsize=(8, 0.4 * len(data) + 1.5))
    ax.barh(data["thuoc_tinh"], data["cramers_v"], color="#2ca02c")
    ax.set_xlabel("Cramér's V (0 = độc lập, 1 = phụ thuộc hoàn toàn)")
    ax.set_ylabel("Thuộc tính")
    ax.set_title(title)
    return fig, _save_fig(fig, filename)


def plot_runtime(compare: pd.DataFrame, filename: str, title: str):
    """So sánh thời gian chạy Apriori vs FP-growth theo ngưỡng support."""
    import matplotlib.pyplot as plt
    from src.viz import apply_style

    apply_style()
    pivot = compare.pivot(index="min_support", columns="thuat_toan", values="thoi_gian_giay")
    pivot = pivot.sort_index(ascending=False)
    fig, ax = plt.subplots()
    pivot.plot.bar(ax=ax, rot=0)
    ax.set_xlabel("Ngưỡng min_support")
    ax.set_ylabel("Thời gian chạy (giây)")
    ax.set_title(title)
    ax.legend(title="Thuật toán")
    return fig, _save_fig(fig, filename)
