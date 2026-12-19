<!-- Owner: A | File này chỉ chủ sở hữu được sửa. Xem report/README.md -->

# Chương 7 — Quản lý công việc nhóm

## 7.1 Kế hoạch và phân công

Nhóm 4 người dùng ký hiệu **A, B, C, D**; mỗi người sở hữu một nhánh Git cố định `feat/a-problem`, `feat/b-preprocess`, `feat/c-classification`, `feat/d-rules` và chỉ commit/push trên nhánh của mình. Nguyên tắc xuyên suốt: **ai cũng trực tiếp làm tính toán** (code + chạy notebook + tạo bảng/hình cho phần mình), không đẩy việc tính toán sang người khác; A phụ trách thêm tổng hợp, định dạng báo cáo, slide và đóng gói. Chi tiết đầy đủ ở `docs/team.md`, `docs/phan_cong.md`, `docs/contracts.md`.

| Thành viên | Khối / phần tính toán chính | Sản phẩm bàn giao chính | Nhánh cố định | Reviewer PR |
|---|---|---|---|---|
| A | A, F, H: bối cảnh, câu hỏi phân tích, CRISP-DM; K-means (elbow, silhouette, PCA 2D, mô tả cụm kèm tỷ lệ đăng ký); tổng hợp/định dạng báo cáo, slide, zip | Chương 1, 3, 4.5, 6, 7; Phụ lục A, B, C; `src/clustering.py`; `notebooks/05_clustering.ipynb`; `report/` (format); `slides/`; `docs/` (điều phối) | `feat/a-problem` | B |
| B | B, C, mở rộng 1: làm sạch, so sánh ≥2 chiến lược `unknown` bằng CV, EDA ≥8 hình/≥4 loại, PCA/chọn đặc trưng; chạy lại pipeline so sánh `bank-full` vs `bank-additional-full` | `data/processed/bank_clean_v1.parquet`, `data_dictionary.csv`; `src/preprocess.py`, `src/viz.py`; `notebooks/01_preprocess.ipynb`, `02_eda.ipynb`, `08_ext_versions.ipynb`; Chương 2, 4a, 4b | `feat/b-preprocess` | C |
| C | E + phân tích lỗi: ≥3 mô hình phân lớp (LR, DT, RF), StratifiedKFold + tuning, chọn ngưỡng bằng CV, cây quyết định → luật, phân tích FN/FP và thử điều chỉnh | `src/models.py`; `notebooks/04_classification.ipynb`, `04b_error_analysis.ipynb`; `outputs/predictions/pred_*.csv`, `pred_final.csv`; Chương 4d, 5b | `feat/c-classification` | D |
| D | D, G: luật kết hợp Apriori/FP-growth, luật `y=yes` lift > 1, tương quan lift/χ²/Cramér's V; precision/recall/F1/PR-AUC, ma trận nhầm lẫn, bảng ca kiểm thử, tổng hợp Chương 5 | `src/rules.py`, `src/evaluate.py`; `notebooks/03_rules.ipynb`, `06_evaluation.ipynb`; Chương 4c, 5a; Phụ lục D | `feat/d-rules` | A |

**Cách phối hợp:** cả nhóm khởi động song song từ base + mock (`data/sample/mock_bank_clean.csv`, `pred_mock.csv`) và hợp đồng dữ liệu, không chờ nhau. Mỗi đầu việc nhỏ gắn với một Issue, commit trên nhánh riêng, mở PR nhỏ vào `develop` ngay khi xong; trước khi PR chạy `git fetch origin && git merge origin/develop`. Reviewer vòng tròn A → B → C → D → A; merge bằng **merge commit**, không squash, không xóa nhánh, không rebase/force push. `bank_clean_v1.parquet` là bất biến sau khi chốt; mọi phép fit (chuẩn hóa, mã hóa, imputer, resampling) chỉ thực hiện trên tập train. Khi một khối hoàn thành, các khối khác lấy kết quả từ `develop` để nối tiếp (B dùng API `src/models.py` khi C có baseline; C/D dùng `bank_clean_v1` và `pred_final.csv`; A dùng `bank_clean_v1` để rerun phân cụm).

## 7.2 Nhật ký tiến độ
<!-- Tóm tắt nhật ký trong docs/log/ + bảng rủi ro -->

## 7.3 Quản lý rủi ro

Bảng rủi ro đầy đủ nằm ở `docs/risk_register.md`; dưới đây là bản tóm tắt các rủi ro trọng yếu và biện pháp đang áp dụng.

| # | Rủi ro | Khả năng xảy ra | Mức ảnh hưởng | Biện pháp xử lý | Người theo dõi |
|---|---|---|---|---|---|
| R1 | Rò rỉ dữ liệu: dùng `duration`, fit scaler/imputer trên toàn bộ dữ liệu, chọn threshold trên test | Trung bình | Cao | Chỉ fit trên train; `duration` không có trong đặc trưng mô hình/luật/cụm; so sánh/chỉnh bằng CV; test chấm một lần cuối | C / D |
| R2 | `bank_clean_v1` giao muộn hoặc bị sửa đè sau khi chốt → cả nhóm phải rerun | Trung bình | Cao | Chốt schema + mock sớm; version hóa, muốn sửa phải mở Issue + bump `DATA_VERSION` | A / B |
| R3 | C là nút chặn (`pred_final.csv` muộn) → B mở rộng 1, D đánh giá bị chờ | Trung bình | Cao | Dùng `pred_mock.csv` để code trước; chốt `pred_final.csv` sớm; báo trễ ngay khi phát hiện | C / A |
| R4 | Schema `bank-additional-full` khác bản chính (không có `balance`, `day`; có `day_of_week` + 5 biến vĩ mô) → so sánh khập khiễng | Cao | Trung bình | Lập bảng mapping schema; so sánh trên tập đặc trưng chung hoặc nêu rõ khác biệt; B chuẩn bị dữ liệu phiên bản 2 sớm | B |
| R5 | Xung đột Git (notebook, file dùng chung) hoặc sửa nhầm file người khác | Trung bình | Trung bình | Mỗi file một chủ; mỗi người một nhánh; merge `origin/develop` trước khi PR; reviewer approve mới merge | cả nhóm |
| R6 | Một thành viên chậm/ốm/vắng → ảnh hưởng đầu ra chung | Trung bình | Cao | Mock + hợp đồng để người khác chạy tiếp; xin partial/stub, tái phân công và ghi log; xử lý sớm, không để sát hạn | A + người liên quan |
| R7 | Môi trường/thư viện khác phiên bản → kết quả lệch, notebook lỗi | Trung bình | Trung bình | Pin `requirements.txt`; chạy `scripts/verify_setup.py`; kiểm tra trên máy khác trước khi nộp | A |
| R8 | Tuning/luật kết hợp chạy lâu hoặc ra quá ít/quá nhiều luật | Trung bình | Trung bình | Giới hạn không gian tham số, timebox; thử vài ngưỡng support; dùng mẫu khi thử nhanh | C / D |
| R9 | Báo cáo vượt 30 trang hoặc trễ khâu ghép DOCX/PDF/slide/zip | Trung bình | Cao | Phân bổ trang theo chương; template + đánh số sớm; chốt nội dung trước, để thời gian dự phòng trước hạn nộp | A / D |
| R10 | Điểm cá nhân thấp do không giải thích được code phần mình | Thấp | Cao | Họp giải thích code; mock vấn đáp; commit bằng tài khoản thật | cả nhóm |

## 7.4 Tự đánh giá đóng góp
<!-- Tóm tắt Phụ lục C; minh chứng commit/PR/Issue -->
