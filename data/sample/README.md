# Mock data (data/sample)

> **CHỈ LÀ MOCK để code song song — KHÔNG dùng số liệu trong báo cáo.**
> Sinh lại bằng: `python scripts/make_mock_data.py` (cần `data/raw/bank-full.csv`).

## File

| File | Mô tả |
|---|---|
| `bank_sample_raw.csv` | 300 dòng phân tầng từ `bank-full.csv`, giữ nguyên 17 cột gốc, `sep=";"`, `y` là `yes/no` |
| `mock_bank_clean.csv` | 300 dòng đúng schema hợp đồng `bank_clean` (M2 sẽ thay bằng file thật) |
| `pred_mock.csv` | Dự đoán giả đúng cột `row_id, y_true, y_pred, y_proba` cho M4/M5 code trước |

## Schema `mock_bank_clean.csv`

- `row_id`: index gốc 0-based trong `bank-full.csv` (int)
- 16 đặc trưng gốc (kể cả `duration` — model phải tự loại theo `DROP_FOR_MODEL`)
- `y`: 0/1
- `split`: `train` / `test` (phân tầng theo `y`, tỷ lệ 80/20, `random_state=42`)
- `age_group`: `<=29`, `30-39`, `40-49`, `50-59`, `>=60` *(ngưỡng đề xuất — M2 có thể chốt khác)*
- `balance_group`: `<0`, `0-999`, `1000-4999`, `>=5000` *(ngưỡng đề xuất — M2 có thể chốt khác)*

Tổng: 300 dòng x 21 cột; `y=1` chiếm 11,7%; `split`: train 240 / test 60.

## `pred_mock.csv`

- 300 dòng khớp `row_id` với `mock_bank_clean.csv`.
- `y_proba` sinh giả (Beta) có tương quan nhẹ với `y_true` để test metric/biểu đồ; không có ý nghĩa thống kê.
- `y_pred` = `y_proba >= 0.5`.
- Khi M4 có dự đoán thật, thay bằng `outputs/predictions/pred_<model>.csv` / `pred_final.csv` (cùng schema).
