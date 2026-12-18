# Bảng rủi ro (M1 cập nhật mỗi tuần, cả nhóm xác nhận)

> Dùng cho Phụ lục B. Cột theo mẫu đề: Rủi ro | Khả năng xảy ra | Mức ảnh hưởng | Biện pháp xử lý | Người theo dõi.
> Mức: Thấp / Trung bình / Cao. Cập nhật trạng thái thực tế vào cuối mỗi tuần.

| # | Rủi ro | Khả năng xảy ra | Mức ảnh hưởng | Biện pháp xử lý | Người theo dõi | Trạng thái |
|---|---|---|---|---|---|---|
| R1 | Rò rỉ dữ liệu: dùng `duration`, fit scaler/imputer trên toàn bộ dữ liệu, chọn threshold trên test | Trung bình | Cao | Pipeline fit trên train; test `duration` không có trong đặc trưng; CV-only khi so sánh/chỉnh; test chấm một lần cuối | M4 / M5 | Đang theo dõi |
| R2 | M2 giao `bank_clean_v1` muộn hoặc sửa đè sau khi đã freeze → cả nhóm rerun | Trung bình | Cao | Giao schema + mock cuối tuần 1; v1 đầu tuần 2; giữ `unknown` trong preprocessor; version hóa, sửa phải Issue + bump version | M1 / M2 | Đang theo dõi |
| R3 | M4 là nút chặn tuần 3 (baseline/pred_final muộn) → M2 ext1, M5 G chờ | Trung bình | Cao | Baseline cuối tuần 2; `pred_mock.csv` cho code trước; chốt `pred_final` đầu tuần 3; báo trễ >1 ngày | M4 / M1 | Đang theo dõi |
| R4 | Schema `bank-additional-full` khác bản chính (không có `balance`, `day`; có `day_of_week` + 5 biến vĩ mô) → mở rộng 1 so sánh khập khiễng | Cao | Trung bình | Lập bảng mapping schema tuần 1–2; chốt so sánh trên tập đặc trưng chung hoặc nêu rõ khác biệt; M2 chuẩn bị dữ liệu additional từ tuần 2 | M2 | Đang theo dõi |
| R5 | Xung đột Git (notebook, file dùng chung) hoặc ai đó sửa file người khác | Trung bình | Trung bình | Mỗi file một chủ; branch theo task; xóa output notebook; API freeze; reviewer approve mới merge | cả nhóm | Đang theo dõi |
| R6 | Một thành viên chậm/ốm/vắng → ảnh hưởng đầu ra chung | Trung bình | Cao | Mock/contract để người khác chạy tiếp; xin partial/stub sau 2 ngày; tái phân công + ghi log; KHÔNG để tuần 4 mới xử lý | M1 + người liên quan | Đang theo dõi |
| R7 | Môi trường/libraries khác phiên bản (pandas/sklearn/pyarrow) → kết quả lệch, notebook lỗi | Trung bình | Trung bình | Pin `requirements.txt`; `scripts/verify_setup.py`; chạy thử trên máy khác/Colab cuối tuần 4 | M1 | Đang theo dõi |
| R8 | Tuning/luật kết hợp chạy lâu hoặc ra quá ít/quá nhiều luật | Trung bình | Trung bình | Giới hạn không gian tham số, timebox; thử vài ngưỡng support; dùng sample khi thử nhanh | M4 / M5 | Đang theo dõi |
| R9 | Báo cáo vượt 30 trang hoặc trễ khâu ghép DOCX/PDF/slide/zip tuần 4 | Trung bình | Cao | Page budget từng chương; template + đánh số từ tuần 2–3; chốt text cuối tuần 3; buffer 2 ngày trước hạn | M1 / M5 | Đang theo dõi |
| R10 | Điểm cá nhân thấp do không giải thích được code phần mình | Thấp | Cao | Họp cuối tuần giải thích code; `docs/qa/` mỗi người 5 Q&A; mock vấn đáp tuần 4; commit bằng tài khoản thật | cả nhóm | Đang theo dõi |

## Lịch sử cập nhật

| Tuần | Ngày | Người cập nhật | Thay đổi chính |
|---|---|---|---|
| 1 | | M1 | Tạo bảng ban đầu |
