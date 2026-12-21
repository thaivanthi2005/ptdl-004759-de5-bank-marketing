<!-- Owner: D | File này chỉ chủ sở hữu được sửa. Xem report/README.md -->
<!-- Số liệu trong [ĐIỀN: ...] lấy từ outputs/tables/tbl_g_*.csv sau khi chạy notebooks/06_evaluation.ipynb với DỮ LIỆU THẬT (pred_final của C + bank_clean_v1 của B). -->

# Chương 5.1 — Kiểm thử và đánh giá (khối G)

## 5.1 Bảng ca kiểm thử

Nhóm xây dựng 11 ca kiểm thử chạy tự động bằng `src/evaluate.py::run_test_cases` (đầy đủ ở Phụ lục D). Các ngưỡng chấp nhận được **đặt trước** khi chạy: recall lớp `yes` ≥ 0,50; precision ≥ 2 lần gọi ngẫu nhiên; chênh lệch tỷ lệ `yes` giữa train và test < 0,5 điểm phần trăm; ≥ 80% luật top còn lift > 1 trên test.

| Nhóm kiểm thử | Ca | Nội dung |
|---|---|---|
| Hàm tính độ đo | KT01 | `compute_metrics` đúng trên ví dụ tính tay |
| Dữ liệu & chống rò rỉ | KT02–KT05 | chia tập phân tầng, train/test không giao nhau, không có `duration`, preprocessor chưa fit và chỉ học trên train |
| Dự đoán của mô hình | KT06–KT10 | đúng hợp đồng, chỉ gồm dòng test, nhất quán ngưỡng, recall, precision so với ngẫu nhiên |
| Luật kết hợp | KT11 | luật top có lift > 1 trên train và ổn định trên test |

Kết quả: KT01–KT05 và KT11 **PASS** với dữ liệu thật (tỷ lệ `yes` train 11,70% / test 11,70%; `duration` không lọt vào đặc trưng; preprocessor của B chưa fit khi trả về và chỉ thấy 36 168 dòng train; 10/10 luật top còn lift > 1 trên test). [ĐIỀN: KT06–KT10 sau khi C merge `pred_final.csv`; với mỗi ca FAIL nêu nguyên nhân và điều chỉnh đã làm.]

## 5.2 Độ đo và so sánh mô hình

Do nhãn mất cân bằng (`yes` ≈ 11,7%), **accuracy không phải độ đo chính**: mô hình luôn đoán `no` đã đạt accuracy ≈ 88% nhưng recall của `yes` bằng 0. Độ đo chính là **precision, recall, F1 của lớp `yes`** và **PR-AUC**, kèm ma trận nhầm lẫn.

**Bảng 5.x — So sánh các mô hình trên tập kiểm tra** [ĐIỀN: tbl_g_so_sanh_mo_hinh.csv]
**Hình 5.x** (`fig_g_01_ma_tran_nham_lan_pred_final.png`). *Nhận xét:* [ĐIỀN: TP/FP/FN/TN, mô hình bỏ sót bao nhiêu khách].
**Hình 5.x** (`fig_g_02_so_sanh_mo_hinh_va_moc_co_so.png`). *Nhận xét:* [ĐIỀN].
**Hình 5.x** (`fig_g_03_duong_precision_recall.png`). *Nhận xét:* [ĐIỀN: mô hình nào có PR-AUC cao nhất].

**Đánh đổi precision/recall.** Hạ ngưỡng quyết định làm tăng số khách được gọi: recall tăng (ít bỏ sót) nhưng precision giảm (nhiều cuộc gọi lãng phí). Ngưỡng của bản final do thành viên C chọn bằng kiểm định chéo trên tập huấn luyện, **không** chọn trên tập kiểm tra [ĐIỀN: tbl_g_danh_doi_nguong_minh_hoa.csv — chỉ để minh họa].

## 5.3 So với gọi ngẫu nhiên / gọi tất cả

- **Gọi tất cả:** gọi toàn bộ 9 043 khách của tập kiểm tra (1 058 khách `yes`, 11,70%): recall = 1, precision = 0,1170, F1 = 0,2095.
- **Gọi ngẫu nhiên cùng khối lượng:** gọi cùng số khách ([ĐIỀN: n_goi]) nhưng chọn ngẫu nhiên; mô phỏng 1000 lần (seed 42) cho precision ≈ tỷ lệ nền và recall ≈ tỷ lệ khách được gọi.
- **Precision lift** của mô hình final = [ĐIỀN] lần so với gọi ngẫu nhiên.

Diễn giải nghiệp vụ: với cùng chi phí gọi [ĐIỀN: n_goi] cuộc, mô hình thu được [ĐIỀN: TP] khách đăng ký, so với khoảng [ĐIỀN: kỳ vọng ngẫu nhiên] nếu gọi bừa.

## 5.4 Nhận xét chung về hiệu quả

Mỗi kỹ thuật dùng độ đo riêng: luật kết hợp — support, confidence, lift và độ ổn định train→test; tương quan — lift theo giá trị, χ², Cramér's V; phân lớp — precision/recall/F1 lớp `yes`, PR-AUC; phân cụm — inertia và hệ số silhouette (thành viên A). [ĐIỀN: nhận xét chung, hạn chế (ví dụ chỉ một lần chia train/test, dữ liệu một ngân hàng), hướng phát triển.]

> Phần "Phân tích lỗi và điều chỉnh" (FN/FP theo nhóm khách) do thành viên C viết ở `05b_phan_tich_loi.md`; D tổng hợp Chương 5 từ `05a` + `05b`.
