<!-- Owner: A -->

# Phụ lục B — Kế hoạch, phân công và rủi ro

## B.1 Phân công nhiệm vụ

| Khối / Nhiệm vụ | Người phụ trách | Sản phẩm | Trạng thái |
|---|---|---|---|
| A — Bối cảnh, người dùng, câu hỏi phân tích, CRISP-DM | A | Chương 1, 3; Phụ lục A | |
| B — Tiền xử lý, từ điển dữ liệu, lưu dữ liệu sạch | B | `bank_clean_v1.parquet`, `data_dictionary.csv`, `01_preprocess.ipynb` | |
| C — Trực quan hóa EDA (≥8 hình, ≥4 loại) | B | `02_eda.ipynb`, `outputs/figures/` | |
| D — Luật kết hợp & tương quan | D | `03_rules.ipynb`, `src/rules.py` | |
| E — Phân lớp & dự đoán | C | `04_classification.ipynb`, `src/models.py`, `pred_*.csv` | |
| F — Phân cụm K-means | A | `05_clustering.ipynb`, `src/clustering.py` | |
| G — Đánh giá, ca kiểm thử, phân tích lỗi | D + C | `06_evaluation.ipynb`, `04b_error_analysis.ipynb`, Phụ lục D | |
| Mở rộng 1 — so sánh hai phiên bản dữ liệu | B | `08_ext_versions.ipynb` | |
| H — Báo cáo, slide, zip, quản lý nhóm | A + cả nhóm | Báo cáo DOCX/PDF, slide 10–12, `Lớp_Nhóm_De5.zip` | |

## B.2 Bảng rủi ro

<!-- Chép/đồng bộ từ docs/risk_register.md: Rủi ro | Khả năng xảy ra | Mức ảnh hưởng | Biện pháp xử lý | Người theo dõi -->

| Rủi ro | Khả năng xảy ra | Mức ảnh hưởng | Biện pháp xử lý | Người theo dõi |
|---|---|---|---|---|
| | | | | |
