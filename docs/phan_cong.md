# Phân công nhiệm vụ — nhóm 4 người (Đề 5)

> Ký hiệu thành viên: **A, B, C, D** — mỗi người một nhánh cố định, không tạo thêm nhánh.
> Chỉ làm **1 nội dung mở rộng: mở rộng 1 — so sánh hai phiên bản dữ liệu** (`bank-full` vs `bank-additional-full`).
> **Ai cũng làm tính toán:** mỗi thành viên phụ trách code + notebook + kết quả số/hình của phần mình; không ai chỉ làm báo cáo/format. Cả nhóm làm song song từ base + mock data, không chờ nhau.

## 1. Nhiệm vụ theo thành viên

| Thành viên | Khối | Phần tính toán chính | Sản phẩm chính | File / thư mục sở hữu |
|---|---|---|---|---|
| **A** | A, F, H | K-means: chọn k bằng elbow + silhouette (mẫu con), PCA 2D, mô tả cụm kèm tỷ lệ đăng ký; bối cảnh + câu hỏi phân tích; tổng hợp/định dạng báo cáo, slide, zip | `report/01_mo_dau.md`, `03_thiet_ke_so_bo.md`, `04e_phan_cum.md`, `06_ket_luan.md`, `07_quan_ly_nhom.md`; Phụ lục A, B, C; báo cáo DOCX/PDF; slide 10–12 | `src/config.py`, `src/clustering.py`, `notebooks/05_clustering.ipynb`, `report/` (format), `slides/`, `docs/`, `.github/` |
| **B** | B, C, ext1 | Làm sạch + so sánh ≥2 chiến lược `unknown` (`keep_unknown`/`mode_train`) bằng CV; rời rạc hóa, mã hóa, chuẩn hóa, PCA/chọn đặc trưng; EDA ≥8 hình/≥4 loại; chạy lại pipeline so sánh 2 phiên bản dữ liệu | `data/processed/bank_clean_v1.parquet`, `data_dictionary.csv`; `notebooks/01_preprocess.ipynb`, `02_eda.ipynb`, `08_ext_versions.ipynb`; `report/02_yeu_cau_va_du_lieu.md`, `04a_tien_xu_ly.md`, `04b_truc_quan_hoa.md` | `src/preprocess.py`, `src/viz.py`, `data/processed/` |
| **C** | E + G (lỗi) | ≥3 mô hình phân lớp (LR, Decision Tree, Random Forest); StratifiedKFold + tuning, xử lý mất cân bằng, chọn threshold bằng CV; cây quyết định → luật; phân tích lỗi FN/FP + thử điều chỉnh | `src/models.py`; `notebooks/04_classification.ipynb`, `04b_error_analysis.ipynb`; `outputs/predictions/pred_*.csv`, `pred_final.csv`; `report/04d_phan_lop.md`, `05b_phan_tich_loi.md` | `outputs/predictions/` |
| **D** | D, G | Transaction `thuộc_tính=giá_trị` + `y`; Apriori/FP-growth; luật `y=yes` lift > 1, đối chiếu `y=no`; tương quan lift/χ²/Cramér's V; precision/recall/F1/PR-AUC, ma trận nhầm lẫn, so với gọi ngẫu nhiên; bảng ca kiểm thử | `src/rules.py`, `src/evaluate.py`; `notebooks/03_rules.ipynb`, `06_evaluation.ipynb`; `report/04c_luat_ket_hop.md`, `05a_kiem_thu_danh_gia.md`; Phụ lục D; tổng hợp Chương 5 | `report/appendices/phu_luc_D.md` |

## 2. Bốn nhánh Git cố định — mỗi người 1 nhánh

| Nhánh | Thành viên | Phụ trách toàn bộ |
|---|---|---|
| `feat/a-problem` | A | A, F, H; `src/config.py`, `docs/`, `slides/`, định dạng/ghép báo cáo, zip |
| `feat/b-preprocess` | B | B, C, mở rộng 1; `src/preprocess.py`, `src/viz.py`, `data/processed/` |
| `feat/c-classification` | C | E + phân tích lỗi (04b); `src/models.py`, `outputs/predictions/` |
| `feat/d-rules` | D | D, G; `src/rules.py`, `src/evaluate.py`, `report/appendices/phu_luc_D.md` |

Chỉ commit/push trên nhánh của mình; **không tạo thêm nhánh, không xóa nhánh, không commit sang nhánh bạn khác**. PR nhỏ vào `develop`, reviewer vòng tròn ở `docs/team.md`.

## 3. Làm song song — không ai phải chờ ai

Base đã có sẵn `src/config.py`, hợp đồng `docs/contracts.md`, mock data `data/sample/` (`mock_bank_clean.csv`, `pred_mock.csv`) và notebook skeleton, nên cả 4 người bắt đầu ngay:

| Thành viên | Bắt đầu ngay (không chờ) | Nối vào khi `develop` có |
|---|---|---|
| **A** | Bối cảnh + K-means (elbow/silhouette/PCA trên mock), Chương 1/3/7, format báo cáo/slide | Dùng `bank_clean_v1.parquet` khi B merge để rerun phân cụm và chốt số; ghép báo cáo/slide/zip cuối |
| **B** | Tiền xử lý: `get_preprocessor` + mock → PR sớm; EDA trên mock; mở rộng 1: so sánh schema + loader `bank-additional-full.csv` | Dùng `bank_clean_v1` thật để chốt hình/số; dùng API trong `src/models.py` khi C merge baseline để chạy mở rộng 1 |
| **C** | Phân lớp: pipeline LR/DT/RF trên mock + `get_preprocessor` contract; 04b phân tích lỗi trên mock | Rerun trên `bank_clean_v1` khi B merge; chốt `pred_final.csv` cho D |
| **D** | Luật kết hợp trên mock; `src/evaluate.py` chạy với `pred_mock.csv` đúng hợp đồng `pred_*` | Rerun luật trên data thật; chấm điểm `pred_final.csv` khi C merge; tổng hợp Chương 5 |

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
