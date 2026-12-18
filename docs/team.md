# Thành viên & phân quyền sở hữu (nhóm 4 người)

> **Điền tên/MSSV/GitHub thật vào cột còn trống rồi commit lại trước khi mời nhóm vào repo.**
> Ký hiệu thành viên: **A, B, C, D**. **Ai cũng làm tính toán:** mỗi người phụ trách code + notebook + kết quả số/hình của phần mình; không ai chỉ làm báo cáo/format.

| Thành viên | Họ và tên | MSSV | GitHub handle | Phần tính toán & phụ trách |
|---|---|---|---|---|
| A | Thái Văn Thi (sửa nếu sai) | 23810310037 | `@thaivanthi2005` | K-means (elbow, silhouette, PCA 2D, mô tả cụm kèm tỷ lệ đăng ký) + Chương 1, 3, 6, 7 + tổng hợp/định dạng báo cáo, slide, zip, repo/config |
| B | `[Điền họ tên]` | `[Điền MSSV]` | `@...` | Làm sạch + so sánh 2 chiến lược `unknown` bằng CV, EDA ≥8 hình/≥4 loại, PCA/chọn đặc trưng, chạy lại pipeline so sánh 2 phiên bản dữ liệu (mở rộng 1) |
| C | `[Điền họ tên]` | `[Điền MSSV]` | `@...` | ≥3 mô hình phân lớp, StratifiedKFold + tuning, chọn threshold bằng CV, cây quyết định → luật, phân tích lỗi FN/FP và thử điều chỉnh |
| D | `[Điền họ tên]` | `[Điền MSSV]` | `@...` | Apriori/FP-growth, luật `y=yes` lift > 1, tương quan lift/χ²/Cramér's V, precision/recall/F1/PR-AUC, ma trận nhầm lẫn, bảng ca kiểm thử |

## File / thư mục sở hữu

| Thành viên | Sở hữu (chỉ người này commit) | Được đọc / import |
|---|---|---|
| A | `src/config.py`, `src/clustering.py`, `notebooks/05_clustering.ipynb`, `report/01_*`, `03_*`, `06_*`, `07_*`, `report/appendices/phu_luc_A/B/C.md`, `report/export/`, `slides/`, `README.md`, `docs/` (điều phối) | tất cả |
| B | `src/preprocess.py`, `src/viz.py`, `notebooks/01_preprocess.ipynb`, `02_eda.ipynb`, `08_ext_versions.ipynb`, `data/processed/`, `report/02_*`, `04a_*`, `04b_*` | `outputs/predictions/` (khi có) |
| C | `src/models.py`, `notebooks/04_classification.ipynb`, `04b_error_analysis.ipynb`, `outputs/predictions/`, `report/04d_*`, `05b_*` | `data/processed/`, `src/preprocess.py` |
| D | `src/rules.py`, `src/evaluate.py`, `notebooks/03_rules.ipynb`, `06_evaluation.ipynb`, `report/04c_*`, `05a_*`, `report/appendices/phu_luc_D.md` | `outputs/predictions/`, `data/processed/` |

- File dùng chung khác: mỗi người tự ghi `docs/log/<A|B|C|D>.md`, `docs/qa/<A|B|C|D>.md`, `docs/ai_usage/<A|B|C|D>.md`.
- `docs/contracts.md`, `docs/phan_cong.md`, `docs/risk_register.md`: A cập nhật sau khi cả nhóm thống nhất (mọi người góp ý qua Issue/PR).
- `requirements.txt`: A duyệt thay đổi (mở PR nhỏ hoặc Issue).

## Nhánh Git (4 nhánh cố định — không tạo thêm, không xóa)

| Nhánh | Thành viên | Phụ trách toàn bộ |
|---|---|---|
| `main` | A | Bản chốt ổn định, chỉ nhận merge từ `develop` tại mốc ổn định |
| `develop` | cả nhóm | Nhánh tích hợp, chỉ nhận PR từ 4 nhánh `feat/...` |
| `feat/a-problem` | A | A, F, H, `src/config.py`, `docs/`, `slides/`, báo cáo/slide/zip |
| `feat/b-preprocess` | B | B, C, mở rộng 1 |
| `feat/c-classification` | C | E + phân tích lỗi (04b) |
| `feat/d-rules` | D | D, G, Phụ lục D |

- Mỗi người chỉ commit/push trên đúng nhánh `feat/...` của mình. **Không tạo thêm nhánh, không xóa nhánh, không commit sang nhánh bạn khác.**
- Đầu việc mới = Issue mới + commit mới trên cùng nhánh của mình; xong đầu việc nhỏ nào mở PR nhỏ ngay đầu việc đó vào `develop` (không gom cả khối vào 1 PR to).
- Trước khi PR: `git fetch origin && git merge origin/develop` (không merge `feat/...` của bạn khác, không rebase/force push).

## Reviewer vòng tròn (4 người)

| PR của | Người review |
|---|---|
| A | B |
| B | C |
| C | D |
| D | A |

Reviewer chỉ approve khi đọc và **tự giải thích lại được** đoạn code/PR đó. Sau khi approve, reviewer hoặc A merge (tránh A thành nút cổ chai); nếu reviewer bận quá 24h, báo A để đổi người review.
