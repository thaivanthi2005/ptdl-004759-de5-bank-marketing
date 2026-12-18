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

## Nhánh Git (4 nhánh cố định — không tạo thêm, không xóa)

| Nhánh | Vai | Phụ trách toàn bộ |
|---|---|---|
| `main` | M1 | Bản chốt ổn định, chỉ nhận merge từ `develop` tại mốc ổn định |
| `develop` | cả nhóm | Nhánh tích hợp, chỉ nhận PR từ 4 nhánh `feat/...` |
| `feat/a-problem` | M1 | A, F, H, `src/config.py`, `docs/`, `slides/`, báo cáo/slide/zip |
| `feat/b-preprocess` | M2 | B, C, mở rộng 1 |
| `feat/e-classification` | M4 | E + phân tích lỗi (04b) |
| `feat/d-rules` | M5 | D, G, Phụ lục D |

- Mỗi người chỉ commit/push trên đúng nhánh `feat/...` của mình. **Không tạo thêm nhánh, không xóa nhánh, không commit sang nhánh bạn khác.**
- Đầu việc mới = Issue mới + commit mới trên cùng nhánh của mình; xong đầu việc nhỏ nào mở PR nhỏ ngay đầu việc đó vào `develop` (không gom cả khối vào 1 PR to).
- Trước khi PR: `git fetch origin && git merge origin/develop` (không merge `feat/...` của bạn khác, không rebase/force push).

## Reviewer vòng tròn (4 người)

| PR của | Người review |
|---|---|
| M1 | M2 |
| M2 | M4 |
| M4 | M5 |
| M5 | M1 |

Reviewer chỉ approve khi đọc và **tự giải thích lại được** đoạn code/PR đó. Sau khi approve, reviewer hoặc M1 merge (tránh M1 thành nút cổ chai); nếu reviewer bận quá 24h, báo M1 để đổi người review.
