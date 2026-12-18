# Báo cáo tiến độ 1 — Hết tuần 2 (Mốc 2)

> **Người lập:** M1 (tổng hợp) · **Người nộp:** M1 · **Độ dài:** 1–2 trang
> Nộp kèm notebook của các khối B, C, D. File này là minh chứng rubric 6.1.

| Thông tin | Nội dung |
|---|---|
| Lớp / Nhóm | `[Điền]` |
| Đề tài | Đề 5 — Dự đoán khách hàng gửi tiết kiệm từ chiến dịch tiếp thị ngân hàng |
| Thành viên | M1: … · M2: … · M4: … · M5: … |
| Ngày nộp | ... / ... / 20... |

## 1. Công việc đã hoàn thành

| Khối / Hạng mục | Người phụ trách | Công việc đã làm | Sản phẩm / minh chứng (file, commit, PR) | Trạng thái |
|---|---|---|---|---|
| A — Bài toán, câu hỏi, CRISP-DM | M1 | | `report/01_mo_dau.md`, `03_thiet_ke_so_bo.md`, Phụ lục A | |
| B — Tiền xử lý | M2 | | `data/processed/bank_clean_v1.parquet`, `data_dictionary.csv`, `01_preprocess.ipynb` | |
| C — Trực quan hóa EDA | M2 | | `02_eda.ipynb`, `outputs/figures/` | |
| D — Luật kết hợp & tương quan | M5 | | `03_rules.ipynb`, `src/rules.py` | |
| Chuẩn bị E (baseline) | M4 | | `04_classification.ipynb`, `outputs/predictions/pred_*.csv` | |
| H — Hồ sơ nhóm | M1 | | Phụ lục A, B; `docs/log/`, `docs/risk_register.md` | |

## 2. Số liệu / kết quả chính đạt được đến hết tuần 2

- Kích thước dữ liệu sạch: … dòng × … cột; tỷ lệ `yes` train/test: … / …
- Số hình EDA đã có: … hình, thuộc … loại
- Số luật/luật `y=yes` tiêu biểu: … (lift cao nhất: …)
- Kết quả baseline M4 (nếu có): precision … / recall … / F1 lớp yes …

## 3. Vấn đề phát sinh / rủi ro / điều chỉnh

| Vấn đề | Ảnh hưởng | Cách xử lý | Người theo dõi |
|---|---|---|---|
| | | | |

## 4. Kế hoạch tuần 3

| Việc | Người | Sản phẩm | Deadline |
|---|---|---|---|
| Hoàn thiện E (tuning, `pred_final.csv`) + 04b phân tích lỗi | M4 | | Đầu tuần 3 / cuối ngày 3 |
| G — đánh giá, ca kiểm thử | M5 | | cuối tuần 3 |
| F — phân cụm K-means | M1 | | cuối tuần 3 |
| Mở rộng 1 — so sánh hai phiên bản dữ liệu | M2 | | cuối tuần 3 |
| Viết báo cáo từng phần + tổng hợp Chương 5 | cả nhóm / M5 | | cuối tuần 3 |

## 5. Xác nhận

- Nhóm trưởng: ……………………
- Các thành viên đã xem: M2 ☐  M4 ☐  M5 ☐
