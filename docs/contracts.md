# Hợp đồng dữ liệu, API và quy ước (FREEZE cuối tuần 1)

> Mọi người đọc file này trước khi code. Muốn đổi hợp đồng: mở Issue, tag cả nhóm, M1 đồng ý, cập nhật file này + version.
> Nguyên tắc: **chỉ thêm, không phá vỡ** chữ ký/cột đang có.

## 1. Dữ liệu gốc

| File | Dòng | Cột | Ghi chú |
|---|---|---|---|
| `data/raw/bank-full.csv` | 45.211 | 17 (16 đặc trưng + `y`) | Bản chính. `sep=";"`. `y`: no=39.922, yes=5.289 (11,7%) |
| `data/raw/bank-additional-full.csv` | 41.188 | 21 (20 đặc trưng + `y`) | Mở rộng 1. Có `day_of_week` + 5 biến vĩ mô; **không có `balance`, `day`** |

URL + SHA-256: xem `data/raw/README.md`. Không commit raw data.

Lưu ý bắt buộc:
- `duration`: **KHÔNG** đưa vào mô hình, luật kết hợp, phân cụm (chỉ biết sau khi gọi → rò rỉ).
- `unknown`: coi là giá trị thiếu; phải so sánh ≥2 cách xử lý.
- `pdays = -1`: nghĩa là **chưa liên hệ trước**, không phải thiếu. Không đưa `pdays` vào xử lý ngoại lai IQR như biến liên tục.
- `balance` có thể âm/0: không dùng `log` thường; nếu cần dùng symlog/log1p sau khi xử lý dấu.
- Không lấy accuracy làm độ đo chính (đoán "no" đã ~88%).

## 2. `data/processed/bank_clean_v1.parquet` — chủ: M2

- Tên file lấy từ `src/config.py`: `BANK_CLEAN_FILE` (`bank_clean_{DATA_VERSION}.parquet`), version hiện tại `v1`.
- **Chỉ chứa làm sạch theo dòng ổn định** (bỏ trùng, bỏ dòng vô lý, giữ `unknown` dưới dạng category/flag).
  Các phép fit theo train (impute, scale, encode, PCA, cap nếu phụ thuộc dữ liệu) nằm trong `get_preprocessor(strategy)`.
- Cột bắt buộc:
  - `row_id`: **index gốc 0-based trong `bank-full.csv`** (giữ nguyên qua mọi bước lọc/sắp xếp). Không tạo lại từ 0 sau khi lọc.
  - 16 đặc trưng gốc (trừ `y`), kể cả `duration` (để mô tả/EDA; model tự loại bằng `DROP_FOR_MODEL`).
  - `y`: mã hóa `0` = no, `1` = yes.
  - `split`: `"train"` / `"test"`; chia phân tầng theo `y`, một lần duy nhất cho cả nhóm, `random_state=42`, `test_size=0.2`.
  - `age_group`, `balance_group`: rời rạc hóa bằng ngưỡng cố định. Mock đang dùng đề xuất: tuổi `<=29, 30-39, 40-49, 50-59, >=60`; số dư `<0, 0-999, 1000-4999, >=5000`. M2 có thể chốt ngưỡng khác nhưng phải ghi vào `data_dictionary.csv` + báo nhóm trước khi freeze v1.
- `data/processed/data_dictionary.csv`: cột tối thiểu `column, dtype, description, unit, allowed_values, missing_semantics, role` (role: feature/target/drop/id).
- **Bất biến sau v1:** không sửa đè. Cần sửa → bump `DATA_VERSION` trong `config.py`, Issue, báo cả nhóm, tất cả rerun.

## 3. `get_preprocessor(strategy)` — chủ: M2, file `src/preprocess.py`

```python
get_preprocessor(strategy: str = "keep_unknown") -> sklearn.compose.ColumnTransformer
```

- Trả về `ColumnTransformer` **CHƯA fit**.
- `strategy` thuộc `config.PREPROCESS_STRATEGIES`:
  - `keep_unknown`: giữ `"unknown"` thành category riêng.
  - `mode_train`: thay bằng mode **học trên train** bên trong transformer (không tính mode trên toàn bộ dữ liệu trước khi split).
- Không chứa `duration` trong danh sách đặc trưng đầu ra.
- Không fit trên test; mọi so sánh chiến lược `unknown` làm bằng CV trên train, không nhìn test.
- Ai cần đặc trưng riêng: thêm bước trong pipeline của mình (`src/models.py`) hoặc mở Issue cho M2; không tự sửa `preprocess.py`.

## 4. Dự đoán — chủ: M4, thư mục `outputs/predictions/`

- Tên file: `pred_<model>.csv` cho từng mô hình; **`pred_final.csv`** là bản chính thức dùng cho báo cáo (M5 eval, M1/Ch5, …).
- Cột đúng thứ tự `config.PRED_COLUMNS`: `row_id, y_true, y_pred, y_proba`.
  - `row_id`: khớp `bank_clean` (chỉ gồm các dòng `split == "test"`).
  - `y_true`: 0/1.
  - `y_pred`: 0/1 tại ngưỡng đã chọn bằng CV trên train (không chọn threshold trên test).
  - `y_proba`: xác suất lớp yes ∈ [0, 1].
- Ghi rõ model + threshold của bản final trong `outputs/predictions/README.md` hoặc `metrics.json`.
- M5 và M1 chỉ đọc, không sửa. Muốn M4 chạy lại: mở Issue.
- Thời hạn: baseline cuối tuần 2; `pred_final.csv` **đầu tuần 3**; sau đó chỉ rerun nếu có lỗi.

## 5. Luật kết hợp — chủ: M5, `src/rules.py`

- Mỗi khách hàng = một transaction gồm các cặp `thuộc_tính=giá_trị`, gồm cả `y=yes/no`; không có `duration`.
- Item số: dùng `age_group`, `balance_group` từ `bank_clean`; các biến `campaign`, `previous`, `pdays`, `month`, `day`… do M5 rời rạc hóa trong `rules.py` (ghi rõ ngưỡng).
- Apriori/FP-growth (`mlxtend`); tham số (min_support, max_len…) do M5 chốt và ghi trong notebook + docs; nên thử vài ngưỡng support.
- Lọc RHS `y=yes` với lift > 1, đối chiếu luật `y=no`; diễn giải 8–10 luật (đề yêu cầu ≥5).
- Tương quan: lift/χ² (thêm Cramér's V) cho biến phân loại với nhãn; ma trận tương quan số do M2 vẽ.

## 6. Hình & bảng — chủ: người làm khối; M2 giữ style chung

- Hình: `outputs/figures/fig_<block>_<nn>_<desc>.png`; dùng `src/viz.py`: `apply_style()`, `figure_path()`, `save_figure()`.
- Bảng: `outputs/tables/tbl_<block>_<desc>.csv`.
- Mỗi hình bắt buộc: tiêu đề, nhãn trục, đơn vị, chú giải nếu cần; chủ hình tự viết nhận xét trong file `.md` báo cáo.
- Không đổi chữ ký các hàm `viz.py` đang có; chỉ thêm hàm mới. Nếu thiếu hàm, chủ khối có thể tự vẽ Matplotlib trong module mình dùng style chung, không chờ M2.

## 7. Báo cáo — mỗi người một file `.md`

- `report/01_mo_dau.md` (M1), `02_yeu_cau_va_du_lieu.md` (M2), `03_thiet_ke_so_bo.md` (M1),
  `04a_tien_xu_ly.md` (M2), `04b_truc_quan_hoa.md` (M2), `04c_luat_ket_hop.md` (M5),
  `04d_phan_lop.md` (M4), `04e_phan_cum.md` (M1),
  `05a_kiem_thu_danh_gia.md` (M5), `05b_phan_tich_loi.md` (M4),
  `06_ket_luan.md` (M1), `07_quan_ly_nhom.md` (M1).
- Phụ lục: A/B/C (M1), D (M5) trong `report/appendices/`.
- M5 tổng hợp nội dung Chương 5 từ `05a` + `05b`; M1 định dạng, đánh số hình/bảng, ghép DOCX/PDF cuối.
- Times New Roman 13, giãn dòng 1,3, A4, 20–30 trang không kể phụ lục; hình/bảng đánh số, có chú thích, được nhắc trong bài.
- Báo cáo trích dẫn nguồn dữ liệu/tài liệu/mã nguồn tham khảo; khai báo AI trong phụ lục (M1 tổng hợp từ `docs/ai_usage/`).

## 8. Đổi hợp đồng

1. Mở Issue gắn nhãn `contract`.
2. Tag cả nhóm; M1 xác nhận.
3. Cập nhật file này + version (nếu đổi schema/pred: `DATA_VERSION`).
4. Ai bị ảnh hưởng rerun; ghi vào log tuần.

## 9. Deadline chốt cho nhóm 4 người

| Thời điểm | Việc |
|---|---|
| Cuối tuần 1 | Phụ lục A, B; config + API/mock freeze; mỗi người có branch và task rõ ràng |
| Đầu tuần 2 | M2 giao `bank_clean_v1.parquet` + `data_dictionary.csv` |
| Cuối tuần 2 | M4 baseline (`pred_*.csv`); báo cáo tiến độ 1 + notebook B, C, D |
| Đầu tuần 3 | M4 chốt `pred_final.csv`; M5 bắt đầu G trên bản final |
| Cuối tuần 3 | Mọi người xong file `.md` báo cáo; M5 tổng hợp Chương 5; báo cáo tiến độ 2 + bản nháp |
| Ngày 2 tuần 4 | Code freeze; M1 ghép/format DOCX–PDF, slide, chạy lại từ raw, zip |
| Trước buổi báo cáo 2 ngày | Nộp zip `Lớp_Nhóm_De5.zip` |
