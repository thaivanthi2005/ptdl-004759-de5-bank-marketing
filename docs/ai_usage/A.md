# Khai báo công cụ AI — A (Thái Văn Thi)

> Ghi mỗi lần dùng AI: công cụ nào, dùng để làm gì (tra cứu / giải thích / gỡ lỗi), phần nào.
> A tổng hợp vào Phụ lục báo cáo. Mỗi thành viên vẫn phải tự giải thích mã nguồn/kết quả của mình.

| Ngày | Công cụ | Mục đích sử dụng | Phần việc / file liên quan | Tự kiểm chứng kết quả thế nào |
|---|---|---|---|---|
| 19/12/2026 | AI assistant (OpenCode) | Gợi ý khung nội dung Chương 1, Phụ lục A và cách diễn đạt câu hỏi phân tích | `report/01_mo_dau.md`, `report/appendices/phu_luc_A.md` | Đối chiếu số liệu với `bank-full.csv`/`bank-additional-full.csv`; đọc lại, chỉnh nội dung theo đề bài và giải thích được từng câu hỏi |
| 19/12/2026 | AI assistant (OpenCode) | Gợi ý cấu trúc `src/clustering.py`, các ô notebook 05 và test kiểm tra chống rò rỉ dữ liệu | `src/clustering.py`, `notebooks/05_clustering.ipynb`, `tests/test_clustering.py` | Chạy notebook trên mock + `python -m pytest -q` (10 passed); kiểm tra test đổi dữ liệu test không làm đổi tham số fit, đổi `y` không làm đổi nhãn cụm; tự đối chiếu công thức silhouette/PCA/one-hot |
| 19/12/2026 | AI assistant (OpenCode) | Gợi ý cách trình bày phương pháp K-means (inertia, silhouette, PCA 2D) và khung nhận xét cho báo cáo | `report/04e_phan_cum.md` | Đối chiếu từng số/hình với `outputs/tables/tbl_f_*.csv` và `outputs/figures/fig_f_*.png`; tự viết lại công thức, kiểm tra lại ý nghĩa silhouette và quy tắc chống rò rỉ |
