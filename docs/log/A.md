# Nhật ký tiến độ — A (Thái Văn Thi)

> Mỗi tuần ghi tối thiểu 1 dòng; ghi ngày, việc đã làm, minh chứng (commit/PR/file), khó khăn, kế hoạch tiếp theo.
> Dùng làm minh chứng Phụ lục C + rubric 6.1/6.2.

| Tuần | Ngày | Công việc đã làm | Minh chứng (commit/PR/file) | Khó khăn / vướng | Kế hoạch tiếp theo | Trạng thái |
|---|---|---|---|---|---|---|
| 1 | 19/12/2026 | Viết Chương 1 (bối cảnh, người dùng, mục tiêu, 4 câu hỏi phân tích, phạm vi/giới hạn) và điền Phụ lục A (còn placeholder tên/MSSV 3 bạn) | `report/01_mo_dau.md`, `report/appendices/phu_luc_A.md` | Chưa có tên/MSSV/GitHub của 3 thành viên còn lại; cần cả nhóm chốt 4 câu hỏi phân tích | Cài `src/clustering.py` + chạy notebook 05 trên mock | Hoàn thành bước 1 |
| 1 | 19/12/2026 | Cài pipeline K-means: preprocessor riêng (scale + one-hot), elbow/silhouette k=2..10 trên train, chọn k, PCA 2D fit trên train, mô tả cụm kèm tỷ lệ y (chỉ mô tả); chạy notebook 05 trên mock, lưu 4 hình + 3 bảng; thêm 6 test (tổng 10 test pass) | `src/clustering.py`, `notebooks/05_clustering.ipynb`, `tests/test_clustering.py`, `outputs/figures/fig_f_01..04_*.png`, `outputs/tables/tbl_f_*.csv` | Chưa có `bank_clean_v1.parquet` từ B nên kết quả hiện tại là trên mock (k=3, silhouette=0.1911) — không dùng chốt báo cáo | Chờ B merge dữ liệu thật để rerun notebook 05; dựng khung phương pháp 04e | Hoàn thành bước 2 |
| 1 | 19/12/2026 | Viết bản nháp `report/04e_phan_cum.md`: phương pháp đặc trưng/tiền xử lý, công thức & quy tắc chọn k, bảng/hình kiểm tra pipeline trên mock (đánh dấu rõ chưa chốt), khung nhận xét chờ dữ liệu thật | `report/04e_phan_cum.md`, `outputs/figures/fig_f_*.png`, `outputs/tables/tbl_f_*.csv` | Chưa thể viết nhận xét/đề xuất cuối vì chưa có `bank_clean_v1.parquet` | Rerun notebook 05 khi B merge dữ liệu thật, cập nhật 04e; soạn Q&A phần A | Hoàn thành bước 3 |
