# Dữ liệu đã xử lý (data/processed) — chủ: M2

Thư mục này ban đầu trống. M2 sẽ tạo:

| File | Mô tả | Deadline |
|---|---|---|
| `bank_clean_v1.parquet` | Dữ liệu sạch theo dòng, đúng hợp đồng `docs/contracts.md` mục 2 | Đầu tuần 2 |
| `data_dictionary.csv` | Từ điển dữ liệu: `column, dtype, description, unit, allowed_values, missing_semantics, role` | Bản nháp cuối tuần 1; chốt cùng v1 |

Quy tắc:
- `row_id` = index gốc 0-based trong `bank-full.csv`.
- `y` mã hóa 0/1; `split` = train/test (phân tầng, 80/20, seed 42) — chia **một lần duy nhất** cho cả nhóm.
- Giữ `unknown` dưới dạng category/flag; không impute trong parquet — impute/scale/encode nằm trong `get_preprocessor(strategy)`.
- Sau khi chốt v1: **không sửa đè**; muốn đổi phải bump `DATA_VERSION` trong `src/config.py`, mở Issue, báo cả nhóm.
- Không commit dữ liệu thô vào đây.
