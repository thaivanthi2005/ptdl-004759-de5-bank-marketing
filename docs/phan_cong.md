# Phân công nhiệm vụ — nhóm 4 người (Đề 5)

> Nhóm 4 người bỏ vai M3 theo kế hoạch gốc; giữ mã **M1, M2, M4, M5** cho khớp file phân công cũ.
> Chỉ làm **1 nội dung mở rộng: mở rộng 1 — so sánh hai phiên bản dữ liệu** (`bank-full` vs `bank-additional-full`).
> Chỉ dùng **4 nhánh Git cố định** (mỗi người 1 nhánh, không tạo thêm, không xóa); cả nhóm làm song song từ base + mock data, không chờ nhau.

## 1. Nhiệm vụ theo vai

| Vai | Khối | Nhiệm vụ cụ thể | Sản phẩm chính | File / thư mục sở hữu |
|---|---|---|---|---|
| **M1** — Nhóm trưởng | A, F, H | Bối cảnh, người dùng, câu hỏi phân tích, quy trình CRISP-DM; thiết kế sơ bộ; phân cụm K-means; quản lý nhóm; định dạng báo cáo, slide, zip | `report/01_mo_dau.md`, `03_thiet_ke_so_bo.md`, `04e_phan_cum.md`, `06_ket_luan.md`, `07_quan_ly_nhom.md`; Phụ lục A, B, C; báo cáo DOCX/PDF; slide 10–12 | `src/config.py`, `src/clustering.py`, `notebooks/05_clustering.ipynb`, `report/` (format), `slides/`, `docs/`, `.github/` |
| **M2** — Dữ liệu & Trực quan hóa | B, C, ext1 | Từ điển dữ liệu, thống kê mô tả; làm sạch, xử lý `unknown` (so sánh ≥2 cách), chuyển hóa, giảm chiều; lưu `bank_clean_v1.parquet`; EDA ≥8 hình/≥4 loại; mở rộng 1 so sánh 2 phiên bản dữ liệu | `data/processed/bank_clean_v1.parquet`, `data_dictionary.csv`; `notebooks/01_preprocess.ipynb`, `02_eda.ipynb`, `08_ext_versions.ipynb`; `report/02_yeu_cau_va_du_lieu.md`, `04a_tien_xu_ly.md`, `04b_truc_quan_hoa.md` | `src/preprocess.py`, `src/viz.py`, `data/processed/` |
| **M4** — Mô hình | E + G (lỗi) | ≥3 mô hình phân lớp (LR, Decision Tree, Random Forest); CV phân tầng, xử lý mất cân bằng, tuning, chọn threshold bằng CV; diễn giải cây quyết định; phân tích lỗi FN/FP, thử điều chỉnh | `src/models.py`; `notebooks/04_classification.ipynb`, `04b_error_analysis.ipynb`; `outputs/predictions/pred_*.csv`, `pred_final.csv`; `report/04d_phan_lop.md`, `05b_phan_tich_loi.md` | `outputs/predictions/` |
| **M5** — Luật & Đánh giá | D, G | Transaction `thuộc_tính=giá_trị` + `y`; Apriori/FP-growth; luật `y=yes` lift > 1, đối chiếu `y=no`; tương quan lift/χ²/Cramér's V; đánh giá precision/recall/F1/PR-AUC, ma trận nhầm lẫn, so với gọi ngẫu nhiên; bảng ca kiểm thử | `src/rules.py`, `src/evaluate.py`; `notebooks/03_rules.ipynb`, `06_evaluation.ipynb`; `report/04c_luat_ket_hop.md`, `05a_kiem_thu_danh_gia.md`; Phụ lục D; tổng hợp Chương 5 | `report/appendices/phu_luc_D.md` |

## 2. Bốn nhánh Git cố định — mỗi người 1 nhánh

| Nhánh | Vai | Phụ trách toàn bộ |
|---|---|---|
| `feat/a-problem` | M1 | A, F, H; `src/config.py`, `docs/`, `slides/`, định dạng/ghép báo cáo, zip |
| `feat/b-preprocess` | M2 | B, C, mở rộng 1; `src/preprocess.py`, `src/viz.py`, `data/processed/` |
| `feat/e-classification` | M4 | E + phân tích lỗi (04b); `src/models.py`, `outputs/predictions/` |
| `feat/d-rules` | M5 | D, G; `src/rules.py`, `src/evaluate.py`, `report/appendices/phu_luc_D.md` |

Chỉ commit/push trên nhánh của mình; **không tạo thêm nhánh, không xóa nhánh, không commit sang nhánh bạn khác**. PR nhỏ vào `develop`, reviewer vòng tròn ở `docs/team.md`.

## 3. Làm song song — không ai phải chờ ai

Base đã có sẵn `src/config.py`, hợp đồng `docs/contracts.md`, mock data `data/sample/` (`mock_bank_clean.csv`, `pred_mock.csv`) và notebook skeleton, nên cả 4 người bắt đầu ngay:

| Vai | Bắt đầu ngay (không chờ) | Nối vào khi `develop` có |
|---|---|---|
| **M1** | A + F (phân cụm trên mock), Chương 1/3/7, format báo cáo/slide | Dùng `bank_clean_v1.parquet` khi M2 merge để rerun phân cụm và chốt số; ghép báo cáo/slide/zip cuối |
| **M2** | B: `get_preprocessor` + mock → PR sớm; C: EDA trên mock; ext1: so sánh schema + loader `bank-additional-full.csv` | Dùng `bank_clean_v1` thật để chốt hình/số; dùng API trong `src/models.py` khi M4 merge baseline để chạy ext1 |
| **M4** | E: pipeline LR/DT/RF trên mock + `get_preprocessor` contract; 04b phân tích lỗi trên mock | Rerun trên `bank_clean_v1` khi M2 merge; chốt `pred_final.csv` cho M5 |
| **M5** | D: luật kết hợp trên mock; G: `src/evaluate.py` chạy với `pred_mock.csv` đúng hợp đồng `pred_*` | Rerun luật trên data thật; chấm điểm `pred_final.csv` khi M4 merge; tổng hợp Chương 5 |

Cách nối không chờ: ai xong đầu việc nhỏ nào mở **PR nhỏ ngay đầu việc đó** vào `develop`; người khác `git fetch origin && git merge origin/develop` vào nhánh mình để lấy tiếp. `bank_clean_v1.parquet` bất biến sau v1 (muốn sửa phải bump `DATA_VERSION` + Issue).

## 4. Sản phẩm nộp (theo đề bài)

- Báo cáo thuyết minh PDF + DOCX (20–30 trang A4 không kể phụ lục, Times New Roman 13, giãn dòng 1,3).
- Mã nguồn chạy lại được từ dữ liệu gốc (`notebooks/`, `src/`, `scripts/`, `README.md`, `requirements.txt`).
- Dữ liệu đã làm sạch `bank_clean_v1.parquet` + `data_dictionary.csv`; nguồn/liên kết tải dữ liệu gốc.
- Slide 10–12 (PDF/PPTX).
- Hồ sơ nhóm: Phụ lục A, B, C, D; nhật ký tiến độ; bảng rủi ro; bảng tự đánh giá đóng góp có xác nhận.
- Tệp nén đặt tên `Lớp_Nhóm_De5.zip`.

Đối chiếu chi tiết từng yêu cầu: [`submission_checklist.md`](submission_checklist.md) · Rubric R3: [`rubric_mapping.md`](rubric_mapping.md).

## 5. Điểm dễ mất điểm

- Không đưa `duration` vào mô hình/luật/cụm.
- `unknown` là thiếu (so sánh ≥2 cách xử lý); `pdays = -1` là chưa liên hệ, không phải thiếu.
- Nhãn `yes` ~11,7%: dùng CV phân tầng, chỉ cân bằng lớp trên train, không lấy accuracy làm độ đo chính.
- Scaler/encoder/imputer/resampling chỉ fit trên train; test chỉ chấm một lần cuối.
- Bảng ca kiểm thử (Phụ lục D), phân tích lỗi và thử điều chỉnh được chấm riêng ở rubric mục 5.
- Mỗi người commit bằng tài khoản của mình và phải giải thích được toàn bộ pipeline khi vấn đáp.
