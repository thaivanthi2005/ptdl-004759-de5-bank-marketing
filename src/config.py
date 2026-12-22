"""Hợp đồng cấu hình chung của dự án (Đề 5 - UCI Bank Marketing).

Lưu ý: Trong repo nhóm thật, file này do Thành viên A sở hữu trên nhánh feat/a-problem.
Khi merge vào repo nhóm, B KHÔNG commit đè file này nếu repo đã có sẵn.
"""
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
SAMPLE_DATA_DIR = DATA_DIR / "sample"

OUTPUT_DIR = ROOT_DIR / "outputs"
FIGURES_DIR = OUTPUT_DIR / "figures"
TABLES_DIR = OUTPUT_DIR / "tables"
PREDICTIONS_DIR = OUTPUT_DIR / "predictions"

RAW_BANK_FULL = RAW_DATA_DIR / "bank-full.csv"
RAW_BANK_ADDITIONAL = RAW_DATA_DIR / "bank-additional-full.csv"
CLEAN_DATA_PATH = PROCESSED_DATA_DIR / "bank_clean_v1.parquet"
DATA_DICT_PATH = PROCESSED_DATA_DIR / "data_dictionary.csv"

DATA_VERSION = "v1"
RANDOM_STATE = 42
TEST_SIZE = 0.2
CV_FOLDS = 5

TARGET = "y"
DROP_FOR_MODEL = ["duration"]
ROW_ID_COL = "row_id"
SPLIT_COL = "split"
PRED_COLUMNS = ["row_id", "y_true", "y_pred", "y_proba"]
