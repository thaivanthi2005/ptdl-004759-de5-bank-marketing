"""Kiểm tra nhanh môi trường + dữ liệu + mock + contract cơ bản.

Chạy (từ thư mục gốc repo):
    python scripts/verify_setup.py
"""

from __future__ import annotations

import hashlib
import importlib.metadata as md
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src import config  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

EXPECTED_RAW = {
    "bank-full.csv": {
        "rows": 45211,
        "cols": 17,
        "sha256": "ada45d7c04ac65e4bf1a0a27996e73510848c28095dd40df9f5d4c153af67931",
    },
    "bank-additional-full.csv": {
        "rows": 41188,
        "cols": 21,
        "sha256": "74adfc578bf77a7ff4bb1ba4a9f8709d9e3c6907342959c2c8416847e0afb4d8",
    },
}

PACKAGES = [
    "numpy",
    "pandas",
    "matplotlib",
    "scikit-learn",
    "mlxtend",
    "statsmodels",
    "networkx",
    "pyarrow",
    "nbformat",
    "pytest",
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    errors: list[str] = []

    print("== 1. Packages ==")
    for pkg in PACKAGES:
        try:
            print(f"[OK] {pkg}=={md.version(pkg)}")
        except md.PackageNotFoundError:
            errors.append(f"Thiếu package: {pkg} (chạy: pip install -r requirements.txt)")
            print(f"[MISSING] {pkg}")

    print("\n== 2. Config ==")
    assert config.RANDOM_STATE == 42
    assert config.TEST_SIZE == 0.2
    assert config.TARGET == "y"
    assert config.DROP_FOR_MODEL == ["duration"]
    print("[OK] config lõi đúng hợp đồng")

    print("\n== 3. Dữ liệu thô (data/raw) ==")
    for name, info in EXPECTED_RAW.items():
        path = config.RAW_DATA_DIR / name
        if not path.exists():
            errors.append(f"Thiếu {path} — chạy: python scripts/download_data.py")
            print(f"[MISSING] {name}")
            continue
        digest = sha256_file(path)
        if digest != info["sha256"]:
            errors.append(f"SHA-256 lệch: {name}")
            print(f"[ERROR] {name} sai SHA-256")
            continue
        df = pd.read_csv(path, sep=";", encoding="utf-8")
        ok = df.shape == (info["rows"], info["cols"]) and "y" in df.columns
        print(
            f"[{'OK' if ok else 'ERROR'}] {name}: {df.shape[0]:,} dòng x {df.shape[1]} cột"
            f" | y={df['y'].value_counts().to_dict()}"
        )
        if not ok:
            errors.append(f"Shape/cột không như mong đợi: {name}")

    print("\n== 4. Mock data (data/sample) ==")
    mock_path = config.SAMPLE_DATA_DIR / "mock_bank_clean.csv"
    pred_path = config.SAMPLE_DATA_DIR / "pred_mock.csv"
    if not mock_path.exists() or not pred_path.exists():
        errors.append("Thiếu mock data — chạy: python scripts/make_mock_data.py")
        print("[MISSING] mock files")
    else:
        mock = pd.read_csv(mock_path)
        pred = pd.read_csv(pred_path)
        required_mock = {
            "row_id",
            "y",
            "split",
            "age_group",
            "balance_group",
            "duration",
        }
        missing = required_mock - set(mock.columns)
        if missing:
            errors.append(f"mock thiếu cột: {missing}")
        if list(pred.columns) != config.PRED_COLUMNS:
            errors.append(f"pred_mock sai cột: {list(pred.columns)}")
        if len(pred) != len(mock) or not pred["row_id"].equals(mock["row_id"]):
            errors.append("pred_mock không khớp row_id với mock_bank_clean")
        if not set(mock["split"]).issubset({config.TRAIN_SPLIT, config.TEST_SPLIT}):
            errors.append("split phải là train/test")
        if "duration" not in config.DROP_FOR_MODEL:
            errors.append("DROP_FOR_MODEL phải chứa duration")
        print(
            f"[OK] mock_bank_clean.csv: {mock.shape[0]} dòng x {mock.shape[1]} cột"
            f" | split={mock['split'].value_counts().to_dict()}"
        )
        print(f"[OK] pred_mock.csv: {pred.shape[0]} dòng, cột={list(pred.columns)}")

    print("\n== 5. Contract check (config) ==")
    if config.PRED_COLUMNS != ["row_id", "y_true", "y_pred", "y_proba"]:
        errors.append("PRED_COLUMNS sai hợp đồng")
    if "duration" not in config.DROP_FOR_MODEL:
        errors.append("Thiếu duration trong DROP_FOR_MODEL")

    print("\n====================")
    if errors:
        print("CHƯA OK — cần xử lý:")
        for e in errors:
            print(" -", e)
        return 1
    print("TẤT CẢ OK — sẵn sàng làm việc.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
