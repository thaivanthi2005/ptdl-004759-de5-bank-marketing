<!-- Owner: D -->

# Phụ lục D — Bảng ca kiểm thử

> Ca KT01–KT05 và KT11 đã chạy với dữ liệu THẬT của B (`bank_clean_v1.parquet`, `get_preprocessor` của B); KT06–KT10 phụ thuộc `pred_final.csv` của C nên còn chờ.
> Khi C đã merge: chạy lại `notebooks/06_evaluation.ipynb`, thay bảng dưới bằng `outputs/tables/tbl_g_phu_luc_D.md`, rồi viết nhận xét cho mọi ca FAIL/SKIP.

| Mã ca | Mục tiêu kiểm thử | Dữ liệu kiểm thử | Kết quả mong đợi | Kết quả thực tế | Nhận xét và điều chỉnh |
|---|---|---|---|---|---|
| KT01 | Hàm compute_metrics tính đúng precision/recall/F1 | Ví dụ 10 khách tính tay (TP=3, FP=2, FN=1, TN=4) | precision=0,600; recall=0,750; F1=0,6667 | [PASS] TP=3, FP=2, FN=1, TN=4, precision=0.600, recall=0.750, F1=0.6667 | Đạt, không cần điều chỉnh. |
| KT02 | Chia tập phân tầng giữ nguyên tỷ lệ yes | bank_clean_v1: cột split, y | Chênh lệch tỷ lệ yes train/test < 0.5 điểm % | [PASS] train=11.70%, test=11.70%, chênh=0.001 điểm % | Đạt, không cần điều chỉnh. |
| KT03 | Train và test không giao nhau, row_id duy nhất | bank_clean_v1: row_id, split | Giao(train, test) = rỗng; row_id không trùng | [PASS] \|train∩test\|=0; row_id duy nhất=True | Đạt, không cần điều chỉnh. |
| KT04 | duration không nằm trong đặc trưng của model/luật/preprocessor | Kiểm tra: config.DROP_FOR_MODEL, rules.RULE_FEATURES, get_preprocessor().transformers | Không đâu chứa duration | [PASS] không thấy duration | Đạt, không cần điều chỉnh. |
| KT05 | Preprocessor trả về chưa fit và chỉ học trên train | fit trên 36168 dòng train | Chưa fit khi trả về; mọi scaler chỉ thấy đúng số dòng train | [PASS] chưa fit khi trả về; n_samples_seen_=[36168] | Đạt, không cần điều chỉnh. |
| KT06 | File dự đoán đúng hợp đồng (cột, 0/1, [0,1], không NaN) | pred_final.csv | Không có lỗi hợp đồng | [ĐIỀN: chạy lại khi C đã merge pred_final.csv thật] |  |
| KT07 | pred_final chỉ gồm đúng các dòng thuộc tập test | pred_final.row_id so với bank_clean split=test | Hai tập row_id bằng nhau | [ĐIỀN: chạy lại khi C đã merge pred_final.csv thật] |  |
| KT08 | y_pred nhất quán với một ngưỡng duy nhất trên y_proba | pred_final: y_pred, y_proba | min(y_proba \| y_pred=1) >= max(y_proba \| y_pred=0) | [ĐIỀN: chạy lại khi C đã merge pred_final.csv thật] |  |
| KT09 | Recall lớp yes đạt ngưỡng đặt trước | pred_final trên tập test | recall_yes >= 0.50 | [ĐIỀN: chạy lại khi C đã merge pred_final.csv thật] | [ĐIỀN sau khi có pred_final thật. Nếu FAIL: không hạ ngưỡng 0,50 cho vừa số; báo C chọn lại ngưỡng bằng CV (ví dụ ràng buộc recall ≥ 0,50 trên OOF) — đây cũng là đề xuất điều chỉnh cho mục 5.3 phân tích lỗi] |
| KT10 | Precision hơn hẳn gọi ngẫu nhiên cùng khối lượng | pred_final vs mô phỏng gọi ngẫu nhiên (1000 lần, seed 42) | precision >= 2 x precision ngẫu nhiên; PR-AUC > tỷ lệ yes nền | [ĐIỀN: chạy lại khi C đã merge pred_final.csv thật] |  |
| KT11 | Các luật top (y=yes) có lift > 1 và ổn định trên test | Top 10 luật khai phá trên train; tính lại trên test | Mọi luật top có lift > 1 trên train; >= 80% còn lift > 1 trên test | [PASS] train: lift nhỏ nhất trong top 10 = 2.88; test: 100% luật còn lift > 1 (lift nhỏ nhất 2.84) | Đạt, không cần điều chỉnh. |
