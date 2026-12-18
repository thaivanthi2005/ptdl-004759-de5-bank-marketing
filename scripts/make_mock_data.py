"""Sinh data pack nhỏ (mock) để cả nhóm code song song không cần chờ bank_clean thật.

Chạy (từ thư mục gốc repo):
    python scripts/make_mock_data.py

Đầu ra trong data/sample/:
- bank_sample_raw.csv   : 300 dòng mẫu phân tầng từ bank-full.csv, giữ nguyên 17 cột gốc, sep=';'
- mock_bank_clean.csv   : 300 dòng đúng schema hợp đồng bank_clean (row_id, y 0/1, split,
                          age_group, balance_group) — CHỈ LÀ MOCK, không dùng số liệu báo cáo
- pred_mock.csv         : dự đoán giả đúng cột row_id, y_true, y_pred, y_proba cho M3/M5 code trước
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import (  # noqa: E402
    BANK_FULL_FILE,
    PRED_COLUMNS,
    RANDOM_STATE,
    RAW_SEP,
    SAMPLE_DATA_DIR,
    TARGET,
    TEST_SIZE,
)

N_SAMPLE = 300
AGE_EDGES = [-np.inf, 29, 39, 49, 59, np.inf]
AGE_LABELS = ["<=29", "30-39", "40-49", "50-59", ">=60"]
BALANCE_EDGES = [-np.inf, -1, 999, 4999, np.inf]
BALANCE_LABELS = ["<0", "0-999", "1000-4999", ">=5000"]


def main() -> int:
    if not BANK_FULL_FILE.exists():
        print("[ERROR] Chưa có data/raw/bank-full.csv. Chạy: python scripts/download_data.py")
        return 1

    SAMPLE_DATA_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(BANK_FULL_FILE, sep=RAW_SEP, encoding="utf-8")
    sample_idx, _ = train_test_split(
        np.arange(len(df)), train_size=N_SAMPLE, stratify=df[TARGET], random_state=RANDOM_STATE
    )
    sample_idx = np.sort(sample_idx)
    raw = df.iloc[sample_idx].reset_index(drop=True)

    # 1) raw sample (giữ đúng cột gốc)
    raw.to_csv(SAMPLE_DATA_DIR / "bank_sample_raw.csv", sep=RAW_SEP, index=False)

    # 2) mock_bank_clean: schema hợp đồng, CHỈ LÀ MOCK
    mock = raw.drop(columns=[TARGET]).copy()
    mock.insert(0, "row_id", sample_idx)
    mock["y"] = (raw[TARGET].to_numpy() == "yes").astype(int)
    mock["split"] = "train"
    _, test_pos = train_test_split(
        np.arange(len(mock)), test_size=TEST_SIZE, stratify=mock["y"], random_state=RANDOM_STATE
    )
    mock.loc[test_pos, "split"] = "test"
    mock["age_group"] = pd.cut(mock["age"], bins=AGE_EDGES, labels=AGE_LABELS).astype(str)
    mock["balance_group"] = pd.cut(
        mock["balance"], bins=BALANCE_EDGES, labels=BALANCE_LABELS
    ).astype(str)
    mock.to_csv(SAMPLE_DATA_DIR / "mock_bank_clean.csv", index=False)

    # 3) pred_mock: xác suất giả, có tương quan nhẹ với nhãn để test metric/chart
    rng = np.random.default_rng(RANDOM_STATE)
    y_true = mock["y"].to_numpy()
    proba = np.where(
        y_true == 1,
        rng.beta(5, 2, size=len(mock)),
        rng.beta(2, 5, size=len(mock)),
    )
    pred = pd.DataFrame(
        {
            "row_id": mock["row_id"],
            "y_true": y_true,
            "y_pred": (proba >= 0.5).astype(int),
            "y_proba": np.round(proba, 4),
        }
    )[PRED_COLUMNS]
    pred.to_csv(SAMPLE_DATA_DIR / "pred_mock.csv", index=False)

    print(f"[OK] Đã tạo mock trong {SAMPLE_DATA_DIR}")
    print(f"     mock_bank_clean.csv: {mock.shape[0]} dòng x {mock.shape[1]} cột")
    print(f"     tỷ lệ yes: {mock['y'].mean():.3f}")
    print(f"     split: {mock['split'].value_counts().to_dict()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
