"""Cấu hình lõi dùng chung cho cả nhóm.

Owner: A — chỉ A sửa file này.
Trạng thái: FREEZE trước ngày 3 tuần 1. Muốn đổi giá trị lõi phải mở Issue, cả nhóm đồng ý.
Hằng số riêng của từng khối nên đặt trong module của khối đó (không thêm bừa vào đây).
"""

from __future__ import annotations

from pathlib import Path

# ---------------------------------------------------------------------------
# Đường dẫn
# ---------------------------------------------------------------------------
ROOT_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = ROOT_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
SAMPLE_DATA_DIR = DATA_DIR / "sample"

OUTPUTS_DIR = ROOT_DIR / "outputs"
FIGURES_DIR = OUTPUTS_DIR / "figures"
TABLES_DIR = OUTPUTS_DIR / "tables"
PREDICTIONS_DIR = OUTPUTS_DIR / "predictions"

REPORT_DIR = ROOT_DIR / "report"
DOCS_DIR = ROOT_DIR / "docs"
SLIDES_DIR = ROOT_DIR / "slides"

# ---------------------------------------------------------------------------
# Dữ liệu
# ---------------------------------------------------------------------------
BANK_FULL_FILE = RAW_DATA_DIR / "bank-full.csv"
BANK_ADDITIONAL_FULL_FILE = RAW_DATA_DIR / "bank-additional-full.csv"

# Dataset chính (bank-full): 45.211 dòng x 17 cột (16 đặc trưng + y)
RAW_SEP = ";"
RAW_ENCODING = "utf-8"

# ---------------------------------------------------------------------------
# Chia tập & biến mục tiêu
# ---------------------------------------------------------------------------
RANDOM_STATE = 42
TEST_SIZE = 0.2
TARGET = "y"
POSITIVE_LABEL = "yes"

# KHÔNG đưa duration vào mô hình / luật kết hợp / phân cụm (rò rỉ thông tin)
DROP_FOR_MODEL = ["duration"]

ROW_ID_COL = "row_id"
SPLIT_COL = "split"
TRAIN_SPLIT = "train"
TEST_SPLIT = "test"

# ---------------------------------------------------------------------------
# Hợp đồng file dữ liệu / dự đoán
# ---------------------------------------------------------------------------
DATA_VERSION = "v1"  # bump lên v2 nếu B buộc phải sửa bank_clean sau khi đã freeze

BANK_CLEAN_FILE = PROCESSED_DATA_DIR / f"bank_clean_{DATA_VERSION}.parquet"
DATA_DICTIONARY_FILE = PROCESSED_DATA_DIR / "data_dictionary.csv"
CLEAN_DATA_PATH = BANK_CLEAN_FILE
DATA_DICT_PATH = DATA_DICTIONARY_FILE

PRED_COLUMNS = ["row_id", "y_true", "y_pred", "y_proba"]
PRED_FINAL_FILE = PREDICTIONS_DIR / "pred_final.csv"

# Hai chiến lược xử lý "unknown" mà B phải so sánh (fit trên train)
PREPROCESS_STRATEGIES = ("keep_unknown", "mode_train")

# ---------------------------------------------------------------------------
# Quy ước hình / bảng
# ---------------------------------------------------------------------------
FIG_DPI = 150
FIG_FORMAT = "png"
FIG_PREFIX = "fig_"
TBL_PREFIX = "tbl_"

# Các khoảng trống cho khối D/E/F/G — chủ khối tự chốt và ghi vào docs/contracts.md
# Ví dụ: MIN_SUPPORT_RULES, MAX_LEN_RULES, MIN_RECALL_YES, PRECISION_LIFT_MIN...
