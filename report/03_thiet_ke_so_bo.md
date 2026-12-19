<!-- Owner: A (tổng hợp từ B, C, D) | File này chỉ chủ sở hữu được sửa. Xem report/README.md -->

# Chương 3 — Thiết kế sơ bộ

## 3.1 Quy trình phân tích (CRISP-DM)

Đề tài được triển khai theo **CRISP-DM** (Cross-Industry Standard Process for Data Mining) gồm 6 giai đoạn có tính lặp. Lý do chọn: quy trình này bắt đầu từ hiểu nghiệp vụ và dữ liệu, tách rõ bước chuẩn bị dữ liệu khỏi mô hình hóa, yêu cầu đánh giá bằng độ đo gắn với bài toán và kết thúc bằng sản phẩm bàn giao — phù hợp với một đề tài vừa mô tả – khám phá (EDA, luật kết hợp, phân cụm) vừa dự đoán (phân lớp) trên dữ liệu bảng có cả biến số và biến phân loại. Quy trình cũng giúp nhóm phân công song song và ghi rõ minh chứng cho từng giai đoạn.

```
Hiểu nghiệp vụ → Hiểu dữ liệu → Chuẩn bị dữ liệu → Mô hình hóa → Đánh giá → Triển khai
       ↑__________________ lặp lại khi phát hiện vấn đề __________________|          |
       |________________________ phản hồi từ người dùng / bài học ____________________|
```

| Giai đoạn CRISP-DM | Nội dung áp dụng cho Đề 5 | Sản phẩm / minh chứng | Phụ trách |
|---|---|---|---|
| 1. Hiểu nghiệp vụ (Business Understanding) | Xác định bối cảnh ngân hàng bán lẻ, chiến dịch tiếp thị qua điện thoại, người dùng kết quả; đặt mục tiêu và 4 câu hỏi phân tích (gồm câu hỏi cho mở rộng 1) | Chương 1; Phụ lục A | A + cả nhóm |
| 2. Hiểu dữ liệu (Data Understanding) | Tải và kiểm chứng `bank-full.csv` (45.211×17) và `bank-additional-full.csv` (41.188×21); lập từ điển dữ liệu; thống kê mô tả; EDA ≥8 hình/≥4 loại; nhận diện `unknown`, `pdays=-1`, nhãn mất cân bằng ≈11,7% | Chương 2; `notebooks/01_preprocess.ipynb`, `02_eda.ipynb`; `data/processed/data_dictionary.csv`; Chương 4b | B |
| 3. Chuẩn bị dữ liệu (Data Preparation) | Làm sạch theo dòng ổn định, giữ `row_id`, chia stratified 80/20 (`random_state=42`), giữ `unknown` dạng category/flag và so sánh `keep_unknown` vs `mode_train` bằng CV trên train; chuẩn hóa/mã hóa trong pipeline fit trên train; loại `duration` khỏi mô hình/luật/cụm; tạo `bank_clean_v1.parquet` bất biến | `data/processed/bank_clean_v1.parquet`; `src/preprocess.py`; Chương 4a | B |
| 4. Mô hình hóa (Modeling) | Ba khối song song: (D) luật kết hợp Apriori/FP-growth + tương quan; (C) ≥3 mô hình phân lớp LR/DT/RF, StratifiedKFold + tuning, chọn ngưỡng bằng CV; (A) K-means với elbow/silhouette, PCA 2D, mô tả cụm kèm tỷ lệ đăng ký. Mở rộng 1 chạy lại so sánh hai phiên bản dữ liệu | `src/rules.py`, `src/models.py`, `src/clustering.py`; `notebooks/03_rules.ipynb`, `04_classification.ipynb`, `05_clustering.ipynb`, `08_ext_versions.ipynb`; Chương 4c–4e | D, C, A; B (mở rộng 1) |
| 5. Đánh giá (Evaluation) | Chấm `pred_final.csv` bằng precision/recall/F1/PR-AUC cho lớp `yes`, ma trận nhầm lẫn, so với gọi ngẫu nhiên/gọi tất cả; phân tích FN/FP và thử điều chỉnh; kiểm thử dữ liệu/quy trình/mô hình và bảng ca kiểm thử; đối chiếu câu hỏi phân tích | `src/evaluate.py`; `notebooks/06_evaluation.ipynb`, `04b_error_analysis.ipynb`; Chương 5; Phụ lục D | D, C |
| 6. Triển khai (Deployment) | Đóng gói mã nguồn tái lập (`README.md`, `requirements.txt`, notebook), báo cáo DOCX/PDF, slide 10–12, hồ sơ nhóm và tệp nộp `Lớp_Nhóm_De5.zip`; ghi nhật ký, rủi ro, khai báo AI | `report/`, `slides/`, `docs/`, `Lớp_Nhóm_De5.zip` | A + cả nhóm |

**Tính lặp và kiểm soát rủi ro:** nếu bước đánh giá phát hiện mô hình/luật chưa đạt hoặc dữ liệu có vấn đề, nhóm quay lại giai đoạn chuẩn bị dữ liệu hoặc mô hình hóa thay vì chỉnh trên tập test. Vì vậy hợp đồng dữ liệu (`bank_clean_v1` bất biến, `row_id` giữ index gốc, `duration` bị loại, mọi phép fit chỉ trên train) được chốt trước khi các khối chạy song song; muốn đổi phải mở Issue và cập nhật phiên bản (xem `docs/contracts.md`, `docs/risk_register.md`). Nội dung mở rộng 1 — so sánh `bank-full.csv` với `bank-additional-full.csv` — được thực hiện bằng cách chạy lại các bước 3–5 trên phiên bản thứ hai, có bảng đối chiếu schema để tránh so sánh khập khiễng.

## 3.2 Kế hoạch tiền xử lý
<!-- Từ B: làm sạch, unknown, ngoại lai, chuyển hóa, giảm chiều; chống rò rỉ -->

## 3.3 Danh mục biểu đồ
<!-- Bảng: mã hình, tên, loại, khối, người vẽ, mục đích; đủ ≥8 hình, ≥4 loại -->

## 3.4 Thuật toán và độ đo dự kiến
<!-- Bảng: khối, thuật toán, tham số chính, độ đo, lý do chọn -->

## 3.5 Kế hoạch kiểm thử
<!-- Ca kiểm thử dữ liệu/quy trình + ca kiểm thử mô hình; tham chiếu Phụ lục D -->
