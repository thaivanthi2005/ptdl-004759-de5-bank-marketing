# Thành viên & phân quyền sở hữu (nhóm 4 người)

> **Điền tên/MSSV/GitHub thật vào cột còn trống rồi commit lại trước khi mời nhóm vào repo.**
> Mã vai: M1 (Nhóm trưởng), M2 (Dữ liệu & Trực quan hóa), M4 (Mô hình), M5 (Luật & Đánh giá).
> Vai M3 trong kế hoạch 5 người đã bỏ; M4/M5 giữ mã cũ cho khớp PDF phân công.

| Vai | Họ và tên | MSSV | GitHub handle | Vai trò chính |
|---|---|---|---|---|
| M1 | Thái Văn Thi (sửa nếu sai) | 23810310037 | `@thaivanthi2005` | Nhóm trưởng; A, F, H; Chương 1, 3, 6, 7 + mục phân cụm Ch4; format báo cáo, slide, zip, repo/config |
| M2 | `[Điền họ tên]` | `[Điền MSSV]` | `@...` | Dữ liệu & trực quan hóa: B, C, mở rộng 1; Chương 2 + mục tiền xử lý/trực quan Ch4 |
| M4 | `[Điền họ tên]` | `[Điền MSSV]` | `@...` | Mô hình: E + phân tích lỗi; mục phân lớp Ch4 + `05b_phan_tich_loi.md` |
| M5 | `[Điền họ tên]` | `[Điền MSSV]` | `@...` | Luật & đánh giá: D, G; mục luật kết hợp Ch4 + tổng hợp Chương 5 + Phụ lục D |

## File / thư mục sở hữu

| Vai | Sở hữu (chỉ người này commit) | Được đọc / import |
|---|---|---|
| M1 | `src/config.py`, `src/clustering.py`, `notebooks/05_clustering.ipynb`, `report/01_*`, `03_*`, `06_*`, `07_*`, `report/appendices/phu_luc_A/B/C.md`, `report/export/`, `slides/`, `README.md`, `docs/` (điều phối) | tất cả |
| M2 | `src/preprocess.py`, `src/viz.py`, `notebooks/01_preprocess.ipynb`, `02_eda.ipynb`, `08_ext_versions.ipynb`, `data/processed/`, `report/02_*`, `04a_*`, `04b_*` | `outputs/predictions/` (khi có) |
| M4 | `src/models.py`, `notebooks/04_classification.ipynb`, `04b_error_analysis.ipynb`, `outputs/predictions/`, `report/04d_*`, `05b_*` | `data/processed/`, `src/preprocess.py` |
| M5 | `src/rules.py`, `src/evaluate.py`, `notebooks/03_rules.ipynb`, `06_evaluation.ipynb`, `report/04c_*`, `05a_*`, `report/appendices/phu_luc_D.md` | `outputs/predictions/`, `data/processed/` |

- File dùng chung khác: mỗi người tự ghi `docs/log/<Vai>.md`, `docs/qa/<Vai>.md`, `docs/ai_usage/<Vai>.md`.
- `docs/contracts.md`, `docs/phan_cong.md`, `docs/risk_register.md`: M1 cập nhật sau khi cả nhóm thống nhất (mọi người góp ý qua Issue/PR).
- `requirements.txt`: M1 duyệt thay đổi (mở PR nhỏ hoặc Issue).

## Nhánh Git

| Nhánh | Vai | Mục đích | Trạng thái ban đầu |
|---|---|---|---|
| `main` | M1 | Bản chốt ổn định | có commit khởi tạo |
| `develop` | cả nhóm | Nhánh tích hợp | tạo từ `main` |
| `feat/a-problem` | M1 | Khối A: bối cảnh, câu hỏi, CRISP-DM | tạo sẵn |
| `feat/b-preprocess` | M2 | Khối B: tiền xử lý | tạo sẵn |
| `feat/e-classification` | M4 | Khối E: phân lớp | tạo sẵn |
| `feat/d-rules` | M5 | Khối D: luật kết hợp | tạo sẵn |
| `feat/c-eda` | M2 | Khối C: EDA (tạo khi bắt đầu) | chưa tạo |
| `feat/ext1-two-versions` | M2 | Mở rộng 1 | chưa tạo |
| `feat/f-clustering` | M1 | Khối F: phân cụm | chưa tạo |
| `feat/g-error-analysis` | M4 | 04b phân tích lỗi | chưa tạo |
| `feat/g-evaluation` | M5 | Khối G: đánh giá, ca kiểm thử | chưa tạo |
| `docs/h-*` | M1 | Phụ lục, slide, nhật ký | chưa tạo |

## Reviewer vòng tròn (4 người)

| PR của | Người review |
|---|---|
| M1 | M2 |
| M2 | M4 |
| M4 | M5 |
| M5 | M1 |

Reviewer chỉ approve khi đọc và **tự giải thích lại được** đoạn code/PR đó. Sau khi approve, reviewer hoặc M1 merge (tránh M1 thành nút cổ chai); nếu reviewer bận quá 24h, báo M1 để đổi người review.
