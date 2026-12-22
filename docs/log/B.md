# Nhật ký tiến độ cá nhân — Thành viên B (`feat/b-preprocess`)

| Tuần | Mốc | Công việc thực hiện | Sản phẩm / Minh chứng | Trạng thái |
|---|---|---|---|---|
| 1 | Mốc 1 | Đọc kỹ đề bài Đề 5, hợp đồng dữ liệu `bank_clean_v1.parquet`, khảo sát `bank-full.csv` (45.211 dòng) và `bank-additional-full.csv` (41.188 dòng) | `docs/qa/B.md`, kế hoạch nhánh `feat/b-preprocess` | Hoàn thành |
| 2 | Mốc 2 | Xây dựng `src/viz.py` (style chung + helper đặt tên) và `src/preprocess.py` (`get_preprocessor(strategy)` chống rò rỉ `duration`). Kiểm tra nhất quán, ngoại lai IQR, so sánh `keep_unknown` vs `mode_train` trên 5-fold CV train, đánh giá PCA, xuất `bank_clean_v1.parquet` và `data_dictionary.csv`. | `src/viz.py`, `src/preprocess.py`, `notebooks/01_preprocess.ipynb`, `data/processed/bank_clean_v1.parquet`, `data/processed/data_dictionary.csv`, `outputs/tables/tbl_b_*.csv`, `outputs/figures/fig_b_*.png` | Hoàn thành |
| 2–3 | Mốc 2–3 | Vẽ 9 biểu đồ EDA thuộc 5 loại khác nhau kèm bảng số liệu và nhận xét. Chạy kiểm thử tự động `pytest`. | `notebooks/02_eda.ipynb`, `outputs/figures/fig_c_01..09_*.png`, `outputs/tables/tbl_c_*.csv`, `tests/test_preprocess_b.py` | Hoàn thành |
| 3 | Mốc 3 | Hoàn thành Mở rộng 1: đối chiếu schema và chạy lại pipeline 3 mô hình trên `bank-full.csv` vs `bank-additional-full.csv`. | `notebooks/08_ext_versions.ipynb`, `outputs/tables/tbl_ext1_*.csv`, `outputs/figures/fig_ext1_*.png` | Hoàn thành |
| 4 | Mốc 4 | Viết báo cáo Chương 2, Chương 4 mục 4.1 & 4.2, Mở rộng 1; gửi tóm tắt Chương 3, 6 và 2 slide cho A; rà soát style biểu đồ toàn nhóm và chuẩn bị vấn đáp. | `report/ch02_yeu_cau_du_lieu.md`, `report/ch04a_tien_xu_ly.md`, `report/ch04b_truc_quan_hoa.md`, `report/ch04e_mo_rong_1.md`, `report/gui_A_tom_tat_ch3_ch6_slide.md` | Hoàn thành |
