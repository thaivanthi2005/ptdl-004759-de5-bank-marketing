<!-- Owner: M2 | File này chỉ chủ sở hữu được sửa. Xem report/README.md -->

# Chương 4.1 — Tiền xử lý dữ liệu (khối B)

## 4.1.1 Tổng quan quy trình tiền xử lý
<!-- Sơ đồ/số bước; row_id, split phân tầng 80/20 seed 42 -->

## 4.1.2 Làm sạch dữ liệu — số liệu trước và sau
<!-- Bảng: vấn đề | trước | xử lý | sau (unknown, ngoại lai, trùng lặp, không nhất quán) -->

## 4.1.3 Xử lý "unknown" — so sánh ≥2 cách
<!-- keep_unknown vs mode_train; đánh giá bằng CV trên train; bảng kết quả + lựa chọn -->

## 4.1.4 Chuyển hóa dữ liệu
<!-- Rời rạc hóa tuổi/số dư, mã hóa phân loại, chuẩn hóa, log/symlog nếu có -->

## 4.1.5 Giảm chiều / chọn thuộc tính
<!-- PCA hoặc chọn thuộc tính; chỉ fit trên train; loại duration -->

## 4.1.6 Lưu dữ liệu sạch
<!-- bank_clean_v1.parquet, data_dictionary.csv; version + bất biến -->
