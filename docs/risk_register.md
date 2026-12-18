# Bảng rủi ro (M1 cập nhật khi có thay đổi, cả nhóm xác nhận)

> Dùng cho Phụ lục B. Cột theo mẫu đề: Rủi ro | Khả năng xảy ra | Mức ảnh hưởng | Biện pháp xử lý | Người theo dõi.
> Mức: Thấp / Trung bình / Cao.

| # | Rủi ro | Khả năng xảy ra | Mức ảnh hưởng | Biện pháp xử lý | Người theo dõi | Trạng thái |
|---|---|---|---|---|---|---|
| R1 | Rò rỉ dữ liệu: dùng `duration`, fit scaler/imputer trên toàn bộ dữ liệu, chọn threshold trên test | Trung bình | Cao | Pipeline fit trên train; test `duration` không có trong đặc trưng; CV-only khi so sánh/chỉnh; test chấm một lần cuối | M4 / M5 | Đang theo dõi |
| R2 | M2 giao `bank_clean_v1` muộn hoặc sửa đè sau khi đã chốt → cả nhóm rerun | Trung bình | Cao | Chốt schema + mock sớm; giữ `unknown` trong preprocessor; version hóa, sửa phải Issue + bump version | M1 / M2 | Đang theo dõi |
| R3 | M4 là nút chặn (baseline/`pred_final` muộn) → M2 ext1, M5 G chờ | Trung bình | Cao | `pred_mock.csv` cho code trước; chốt `pred_final.csv` sớm để M5 đánh giá; báo trễ ngay khi phát hiện | M4 / M1 | Đang theo dõi |
| R4 | Schema `bank-additional-full` khác bản chính (không có `balance`, `day`; có `day_of_week` + 5 biến vĩ mô) → mở rộng 1 so sánh khập khiễng | Cao | Trung bình | Lập bảng mapping schema; chốt so sánh trên tập đặc trưng chung hoặc nêu rõ khác biệt; M2 chuẩn bị dữ liệu additional sớm | M2 | Đang theo dõi |
| R5 | Xung đột Git (notebook, file dùng chung) hoặc ai đó sửa file người khác | Trung bình | Trung bình | Mỗi file một chủ; branch theo task; xóa output notebook; API freeze; reviewer approve mới merge | cả nhóm | Đang theo dõi |
| R6 | Một thành viên chậm/ốm/vắng → ảnh hưởng đầu ra chung | Trung bình | Cao | Mock/contract để người khác chạy tiếp; xin partial/stub, tái phân công + ghi log; xử lý sớm, không để sát hạn | M1 + người liên quan | Đang theo dõi |
| R7 | Môi trường/libraries khác phiên bản (pandas/sklearn/pyarrow) → kết quả lệch, notebook lỗi | Trung bình | Trung bình | Pin `requirements.txt`; `scripts/verify_setup.py`; chạy thử trên máy khác/Colab trước khi nộp | M1 | Đang theo dõi |
| R8 | Tuning/luật kết hợp chạy lâu hoặc ra quá ít/quá nhiều luật | Trung bình | Trung bình | Giới hạn không gian tham số, timebox; thử vài ngưỡng support; dùng sample khi thử nhanh | M4 / M5 | Đang theo dõi |
| R9 | Báo cáo vượt 30 trang hoặc trễ khâu ghép DOCX/PDF/slide/zip | Trung bình | Cao | Page budget từng chương; template + đánh số sớm; chốt text trước, để buffer trước hạn nộp | M1 / M5 | Đang theo dõi |
| R10 | Điểm cá nhân thấp do không giải thích được code phần mình | Thấp | Cao | Họp giải thích code; `docs/qa/` mỗi người 5 Q&A; mock vấn đáp; commit bằng tài khoản thật | cả nhóm | Đang theo dõi |

## Lịch sử cập nhật

| Ngày | Người cập nhật | Thay đổi chính |
|---|---|---|
| | M1 | Tạo bảng ban đầu |
