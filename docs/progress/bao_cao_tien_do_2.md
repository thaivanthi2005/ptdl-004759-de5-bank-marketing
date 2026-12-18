# Báo cáo tiến độ 2 — Hết tuần 3 (Mốc 3)

> **Người lập:** M1 (tổng hợp) · **Người nộp:** M1 · **Độ dài:** 1–2 trang
> Nộp kèm **bản nháp báo cáo**. File này là minh chứng rubric 6.1.

| Thông tin | Nội dung |
|---|---|
| Lớp / Nhóm | `[Điền]` |
| Đề tài | Đề 5 — Dự đoán khách hàng gửi tiết kiệm từ chiến dịch tiếp thị ngân hàng |
| Thành viên | M1: … · M2: … · M4: … · M5: … |
| Ngày nộp | ... / ... / 20... |

## 1. Công việc đã hoàn thành

| Khối / Hạng mục | Người phụ trách | Công việc đã làm | Sản phẩm / minh chứng (file, commit, PR) | Trạng thái |
|---|---|---|---|---|
| E — Phân lớp & dự đoán | M4 | | `04_classification.ipynb`, `pred_final.csv`, `report/04d_phan_lop.md` | |
| Phân tích lỗi & điều chỉnh | M4 | | `04b_error_analysis.ipynb`, `report/05b_phan_tich_loi.md` | |
| F — Phân cụm K-means | M1 | | `05_clustering.ipynb`, `src/clustering.py`, `report/04e_phan_cum.md` | |
| D — Luật kết hợp (chốt) | M5 | | `report/04c_luat_ket_hop.md` | |
| G — Đánh giá & ca kiểm thử | M5 | | `06_evaluation.ipynb`, `src/evaluate.py`, Phụ lục D | |
| Mở rộng 1 — so sánh 2 phiên bản dữ liệu | M2 | | `08_ext_versions.ipynb` | |
| Báo cáo | cả nhóm / M1 / M5 | | `report/*.md` (bản nháp), Chương 5 tổng hợp | |

## 2. Kết quả chính đạt được đến hết tuần 3

| Nội dung | Kết quả tóm tắt |
|---|---|
| Mô hình tốt nhất (`pred_final`) | Model: … · Threshold: … · Precision yes: … · Recall yes: … · F1 yes: … · PR-AUC: … |
| So sánh với gọi ngẫu nhiên / gọi tất cả | … |
| Luật kết hợp nổi bật | Số luật diễn giải: … · lift cao nhất: … |
| Phân cụm | k = … · silhouette = … · tỷ lệ đăng ký theo cụm: … |
| Mở rộng 1 | Kết quả bank-full vs bank-additional-full: … |
| Phân tích lỗi & điều chỉnh | Trước: … → Sau: … (đánh giá trên CV/train) |

## 3. Vấn đề phát sinh / rủi ro / điều chỉnh

| Vấn đề | Ảnh hưởng | Cách xử lý | Người theo dõi |
|---|---|---|---|
| | | | |

## 4. Kế hoạch tuần 4

| Việc | Người | Deadline |
|---|---|---|
| Chốt code, không thêm feature mới | cả nhóm | ngày 2 tuần 4 |
| Format báo cáo, đánh số hình/bảng, xuất DOCX + PDF | M1 | trước hạn nộp 1–2 ngày |
| Slide 10–12 (mỗi người gửi 2 slide) + ghép | cả nhóm → M1 | đầu tuần 4 |
| Chạy lại toàn bộ từ raw, pytest, kiểm tra zip | M1 + chủ file | ngày 2–3 tuần 4 |
| Tập thuyết trình 2 lần + mock vấn đáp | cả nhóm | trước buổi thi |
| Zip `Lớp_Nhóm_De5.zip` | M1 | trước buổi báo cáo 2 ngày |

## 5. Xác nhận

- Nhóm trưởng: ……………………
- Các thành viên đã xem: M2 ☐  M4 ☐  M5 ☐
