<!-- Owner: D -->

# Phụ lục D — Bảng ca kiểm thử

> Kết quả chạy `notebooks/06_evaluation.ipynb` với dữ liệu thật: `bank_clean_v1.parquet` (B), `get_preprocessor` (B) và `pred_final.csv` (C, Random Forest, ngưỡng 0,20). **11/11 ca PASS.**
> Ngưỡng của KT09 (recall ≥ 0,50), KT10 (precision ≥ 2 lần ngẫu nhiên), KT02 (< 0,5 điểm %), KT11 (≥ 80% luật còn lift > 1) được đặt trước khi chạy.

| Mã ca | Mục tiêu kiểm thử | Dữ liệu kiểm thử | Kết quả mong đợi | Kết quả thực tế | Nhận xét và điều chỉnh |
|---|---|---|---|---|---|
| KT01 | Hàm compute_metrics tính đúng precision/recall/F1 | Ví dụ 10 khách tính tay (TP=3, FP=2, FN=1, TN=4) | precision=0,600; recall=0,750; F1=0,6667 | [PASS] TP=3, FP=2, FN=1, TN=4, precision=0.600, recall=0.750, F1=0.6667 | Đạt, không cần điều chỉnh. |
| KT02 | Chia tập phân tầng giữ nguyên tỷ lệ yes | bank_clean_v1: cột split, y | Chênh lệch tỷ lệ yes train/test < 0.5 điểm % | [PASS] train=11.70%, test=11.70%, chênh=0.001 điểm % | Đạt, không cần điều chỉnh. |
| KT03 | Train và test không giao nhau, row_id duy nhất | bank_clean_v1: row_id, split | Giao(train, test) = rỗng; row_id không trùng | [PASS] \|train∩test\|=0; row_id duy nhất=True | Đạt, không cần điều chỉnh. |
| KT04 | duration không nằm trong đặc trưng của model/luật/preprocessor | Kiểm tra: config.DROP_FOR_MODEL, rules.RULE_FEATURES, get_preprocessor().transformers | Không đâu chứa duration | [PASS] không thấy duration | Đạt, không cần điều chỉnh. |
| KT05 | Preprocessor trả về chưa fit và chỉ học trên train | fit trên 36168 dòng train | Chưa fit khi trả về; mọi scaler chỉ thấy đúng số dòng train | [PASS] chưa fit khi trả về; n_samples_seen_=[36168] | Đạt, không cần điều chỉnh. |
| KT06 | File dự đoán đúng hợp đồng (cột, 0/1, [0,1], không NaN) | pred_final.csv | Không có lỗi hợp đồng | [PASS] không lỗi | Đạt, không cần điều chỉnh. |
| KT07 | pred_final chỉ gồm đúng các dòng thuộc tập test | pred_final.row_id so với bank_clean split=test | Hai tập row_id bằng nhau | [PASS] pred=9043 dòng, test=9043 dòng, trùng khớp=True | Đạt, không cần điều chỉnh. |
| KT08 | y_pred nhất quán với một ngưỡng duy nhất trên y_proba | pred_final: y_pred, y_proba | min(y_proba \| y_pred=1) >= max(y_proba \| y_pred=0) | [PASS] min1=0.2001, max0=0.2000 | Đạt, không cần điều chỉnh. |
| KT09 | Recall lớp yes đạt ngưỡng đặt trước | pred_final trên tập test | recall_yes >= 0.50 | [PASS] recall=0.551 (precision=0.438, F1=0.488) | Đạt nhưng sát ngưỡng đặt trước: recall 0,551 so với 0,50; vẫn bỏ sót 475/1 058 khách yes (xem phân tích lỗi của C). |
| KT10 | Precision hơn hẳn gọi ngẫu nhiên cùng khối lượng | pred_final vs mô phỏng gọi ngẫu nhiên (1000 lần, seed 42) | precision >= 2 x precision ngẫu nhiên; PR-AUC > tỷ lệ yes nền | [PASS] precision=0.438 vs ngẫu nhiên=0.117 (gấp 3.74 lần); PR-AUC=0.456 vs nền=0.117 | Đạt, không cần điều chỉnh. |
| KT11 | Các luật top (y=yes) có lift > 1 và ổn định trên test | Top 10 luật khai phá trên train; tính lại trên test | Mọi luật top có lift > 1 trên train; >= 80% còn lift > 1 trên test | [PASS] train: lift nhỏ nhất trong top 10 = 2.88; test: 100% luật còn lift > 1 (lift nhỏ nhất 2.84) | Đạt, không cần điều chỉnh. |
