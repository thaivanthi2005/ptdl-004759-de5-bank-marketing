<!-- Owner: M4 | File này chỉ chủ sở hữu được sửa. Xem report/README.md -->

# Chương 4.4 — Phân lớp và dự đoán (khối E — trọng tâm)

## 4.4.1 Tổ chức dữ liệu huấn luyện
<!-- Split 80/20 phân tầng seed 42; Pipeline(preprocessor, model); KHÔNG duration; chỉ fit trên train -->

## 4.4.2 Các mô hình và điều chỉnh tham số
<!-- ≥3 mô hình (LR baseline, Decision Tree, Random Forest); StratifiedKFold 5; Grid/RandomizedSearchCV; scoring F1/PR-AUC -->

## 4.4.3 Xử lý mất cân bằng
<!-- So sánh class_weight='balanced', resample trong từng fold trên train, không xử lý -->

## 4.4.4 Chọn ngưỡng quyết định
<!-- Chọn bằng CV trên train, không chọn trên test; lý do -->

## 4.4.5 Diễn giải cây quyết định thành quy tắc nghiệp vụ
<!-- max_depth 3–4; 3–5 quy tắc bằng lời -->

## 4.4.6 Bảng so sánh kết quả các mô hình
<!-- Bảng metric trên test/cv; tham chiếu outputs/tables/ -->
