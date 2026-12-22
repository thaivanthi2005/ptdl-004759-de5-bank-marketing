<!-- Owner: D | File này chỉ chủ sở hữu được sửa. Xem report/README.md -->
<!-- Số liệu lấy từ outputs/tables/tbl_g_*.csv, chạy notebooks/06_evaluation.ipynb với bank_clean_v1.parquet (B) và pred_*.csv thật (C, commit "train classification models on real bank data"). Nếu C huấn luyện lại, phải chạy lại và cập nhật mọi số. Còn [ĐIỀN] = phần bạn tự viết sau khi xem hình. -->

# Chương 5.1 — Kiểm thử và đánh giá (khối G)

## 5.1 Bảng ca kiểm thử

Nhóm xây dựng 11 ca kiểm thử chạy tự động bằng `src/evaluate.py::run_test_cases` (đầy đủ ở Phụ lục D). Các ngưỡng chấp nhận được **đặt trước** khi chạy: recall lớp `yes` ≥ 0,50; precision ≥ 2 lần gọi ngẫu nhiên; chênh lệch tỷ lệ `yes` giữa train và test < 0,5 điểm phần trăm; ≥ 80% luật top còn lift > 1 trên test.

| Nhóm kiểm thử | Ca | Nội dung |
|---|---|---|
| Hàm tính độ đo | KT01 | `compute_metrics` đúng trên ví dụ tính tay |
| Dữ liệu & chống rò rỉ | KT02–KT05 | chia tập phân tầng, train/test không giao nhau, không có `duration`, preprocessor chưa fit và chỉ học trên train |
| Dự đoán của mô hình | KT06–KT10 | đúng hợp đồng, chỉ gồm dòng test, nhất quán ngưỡng, recall, precision so với ngẫu nhiên |
| Luật kết hợp | KT11 | luật top có lift > 1 trên train và ổn định trên test |

**Kết quả: cả 11 ca đều PASS** với dữ liệu thật. Cụ thể: tỷ lệ `yes` của train và test cùng bằng 11,70%; train và test không giao nhau; `duration` không có trong đặc trưng; preprocessor của B chưa fit khi trả về và chỉ thấy 36 168 dòng train; `pred_final.csv` đúng hợp đồng, gồm đúng 9 043 dòng của tập test; recall lớp `yes` = 0,551 (≥ 0,50); precision = 0,438, gấp 3,74 lần gọi ngẫu nhiên (≥ 2); PR-AUC = 0,456 so với mức nền 0,117; 10/10 luật top còn lift > 1 trên test.

## 5.2 Độ đo và so sánh mô hình

Do nhãn mất cân bằng (`yes` ≈ 11,7%), **accuracy không phải độ đo chính**: mô hình luôn đoán `no` đạt accuracy 88,3% nhưng recall của `yes` bằng 0. Thậm chí mô hình final có accuracy 86,5% — *thấp hơn* mô hình "luôn đoán no" — nhưng lại bắt được 55,1% khách sẽ đăng ký. Độ đo chính là **precision, recall, F1 của lớp `yes`** và **PR-AUC**, kèm ma trận nhầm lẫn.

**Bảng 5.x — So sánh các mô hình trên tập kiểm tra (9 043 khách, 1 058 khách `yes`)** (`tbl_g_so_sanh_mo_hinh.csv`)

| Mô hình / mốc | Số khách được gọi | Precision | Recall | F1 | PR-AUC | Precision gấp (so với ngẫu nhiên) |
|---|---|---|---|---|---|---|
| **Random Forest (final)** | 1 332 (14,7%) | 0,438 | 0,551 | **0,488** | **0,456** | 3,74 |
| Logistic Regression | 938 (10,4%) | 0,483 | 0,428 | 0,454 | 0,411 | 4,13 |
| Decision Tree | 2 442 (27,0%) | 0,249 | 0,574 | 0,347 | 0,299 | 2,12 |
| Gọi tất cả | 9 043 (100%) | 0,117 | 1,000 | 0,210 | — | 1,00 |
| Gọi ngẫu nhiên cùng khối lượng | 1 332 | 0,117 | 0,147 | 0,131 | — | 1,00 |

Ba mô hình dùng ngưỡng khác nhau (do C chọn theo F1 cao nhất trên dự đoán out-of-fold của tập train), nên precision và recall của chúng không so sánh trực tiếp được; **PR-AUC** không phụ thuộc ngưỡng nên là căn cứ xếp hạng công bằng: Random Forest (0,456) > Logistic Regression (0,411) > Decision Tree (0,299). Cấu hình được chọn: Random Forest, chiến lược `keep_unknown`, ngưỡng 0,20, `max_depth = 20`, `min_samples_leaf = 2` (CV average precision trên train = 0,446).

**Hình 5.x** (`fig_g_01_ma_tran_nham_lan_pred_final.png`). Ma trận nhầm lẫn của mô hình final: TP = 583, FP = 749, FN = 475, TN = 7 236. *Nhận xét:* mô hình gọi 1 332 khách và đúng 583 người đăng ký, nhưng vẫn **bỏ sót 475 khách** (44,9% số khách `yes`) và gọi nhầm 749 người. Tính theo hàng, mô hình nhận đúng 55,1% khách thực sự đăng ký (583/1 058) và loại đúng 90,6% khách không đăng ký (7 236/7 985); tỷ lệ gọi nhầm trong nhóm khách no là 9,4% (749/7 985). Như vậy sai sót nghiêng về phía bỏ sót khách tiềm năng nhiều hơn là gọi nhầm, đúng với việc ngưỡng 0,20 được chọn theo F1 chứ không ưu tiên recall..
**Hình 5.x** (`fig_g_02_so_sanh_mo_hinh_va_moc_co_so.png`). *Nhận xét:* Random Forest có F1 cao nhất; "gọi tất cả" đạt recall tuyệt đối nhưng precision chỉ bằng tỷ lệ nền; Decision Tree có recall cao (0,574) nhờ gọi tới 27% khách nhưng precision thấp nhất (0,249). Logistic Regression có precision cao nhất (0,483) nhưng recall thấp (0,428) vì chỉ gọi 938 khách; ngược lại Decision Tree gọi nhiều nhất (2 442 khách) nên recall cao nhưng precision thấp. Random Forest cân bằng nhất giữa hai độ đo nên đạt F1 cao nhất (0,488). Hai mốc cơ sở có F1 rất thấp (0,210 và 0,131), cho thấy cả ba mô hình đều hơn rõ rệt so với chọn khách không dựa trên dữ liệu.
**Hình 5.x** (`fig_g_03_duong_precision_recall.png`). *Nhận xét:* đường precision–recall của Random Forest nằm trên hai mô hình còn lại ở hầu hết các mức recall và cao hơn rõ rệt so với đường nền 0,117. khi recall từ khoảng 0,2 đến 0,9, đường của Random Forest nằm trên hai mô hình còn lại; ví dụ ở recall khoảng 0,6 precision của Random Forest xấp xỉ 0,4 trong khi Logistic Regression khoảng 0,3. Ở recall rất thấp (dưới 0,15) ba đường đan xen nhau vì chỉ xét một số ít khách có xác suất dự đoán cao nhất. Đường của Decision Tree gồm các đoạn thẳng vì cây chỉ sâu 4 tầng nên chỉ cho một số ít giá trị xác suất khác nhau. Khi recall tiến tới 1, cả ba đường đều hội tụ về mức nền 0,117 của việc gọi ngẫu nhiên.

**Đánh đổi precision/recall.** Hạ ngưỡng làm tăng số khách được gọi: recall tăng nhưng precision giảm. Bảng dưới (chỉ minh họa trên dự đoán của mô hình final; ngưỡng thật 0,20 do C chọn bằng CV trên train, **không** chọn trên test) cho thấy ở ngưỡng 0,10 gọi 2 836 khách thu được 72,1% khách `yes` nhưng precision chỉ 26,9%; ở ngưỡng 0,50 gọi 330 khách precision đạt 68,5% nhưng chỉ bắt được 21,4% khách `yes`.

| Ngưỡng | Khách được gọi | Precision | Recall | F1 |
|---|---|---|---|---|
| 0,10 | 2 836 | 0,269 | 0,721 | 0,392 |
| **0,20 (final)** | **1 332** | **0,438** | **0,551** | **0,488** |
| 0,30 | 910 | 0,509 | 0,438 | 0,471 |
| 0,40 | 556 | 0,581 | 0,305 | 0,400 |
| 0,50 | 330 | 0,685 | 0,214 | 0,326 |
| 0,60 | 205 | 0,722 | 0,140 | 0,234 |

## 5.3 So với gọi ngẫu nhiên / gọi tất cả

- **Gọi tất cả:** gọi toàn bộ 9 043 khách (1 058 khách `yes`, 11,70%): recall = 1, precision = 0,1170, F1 = 0,2095.
- **Gọi ngẫu nhiên cùng khối lượng:** gọi cùng 1 332 khách nhưng chọn ngẫu nhiên; mô phỏng 1 000 lần (seed 42) cho precision ≈ 0,117 và recall ≈ 0,147.
- **Precision lift** của mô hình final = 3,74 lần so với gọi ngẫu nhiên.

Diễn giải nghiệp vụ: với cùng chi phí gọi 1 332 cuộc, mô hình thu được 583 khách đăng ký, so với khoảng 156 khách nếu gọi bừa (1 332 × 0,117) — **gấp ~3,7 lần**. So với gọi tất cả 9 043 cuộc, mô hình dùng chỉ 14,7% số cuộc gọi nhưng vẫn bắt được 55,1% số khách `yes`.

## 5.4 Nhận xét chung về hiệu quả

Mỗi kỹ thuật dùng độ đo riêng: luật kết hợp — support, confidence, lift và độ ổn định train→test (10/10 luật top giữ lift > 1 trên test); tương quan — lift theo giá trị, χ², Cramér's V; phân lớp — precision/recall/F1 lớp `yes`, PR-AUC; phân cụm — inertia và hệ số silhouette (thành viên A).

Kết luận chính: dữ liệu có tín hiệu dự đoán thực sự (PR-AUC 0,456 so với nền 0,117; ROC-AUC 0,803), nhưng độ chính xác vẫn vừa phải: ở ngưỡng chốt, hơn một nửa số cuộc gọi (749/1 332) là gọi nhầm và gần một nửa khách tiềm năng (475/1 058) bị bỏ sót. Nguyên nhân hợp lý: bộ dữ liệu không có `duration` (loại có chủ đích để tránh rò rỉ), và nhiều yếu tố quyết định quyết định đăng ký không có trong dữ liệu. **Hạn chế:** chỉ một lần chia train/test (seed 42); chưa có khoảng tin cậy cho các độ đo; dữ liệu của một ngân hàng Bồ Đào Nha; ngưỡng chọn theo F1 chưa tính chi phí thực của một cuộc gọi. Hướng phát triển: (1) chọn ngưỡng quyết định theo chi phí và lợi ích của một cuộc gọi (bảng đánh đổi ở mục 5.2 cho thấy mỗi ngưỡng ứng với một số cuộc gọi và số khách thu được khác nhau), thay vì chỉ tối đa hóa F1; (2) bổ sung đặc trưng hoặc dữ liệu về hành vi khách hàng trước chiến dịch vì thông tin hiện có chưa đủ để phân biệt tốt (gần nửa số khách tiềm năng vẫn bị bỏ sót); (3) lặp lại phép chia train/test nhiều lần hoặc dùng kiểm định chéo cho cả đánh giá cuối để có khoảng tin cậy cho precision, recall; (4) kết hợp luật kết hợp ở mục 4.3 (ví dụ nhóm poutcome=success) thành đặc trưng bổ sung hoặc quy tắc ưu tiên gọi trước.

> Phần "Phân tích lỗi và điều chỉnh" (FN/FP theo nhóm khách) do thành viên C viết ở `05b_phan_tich_loi.md`; D tổng hợp Chương 5 từ `05a` + `05b`.
