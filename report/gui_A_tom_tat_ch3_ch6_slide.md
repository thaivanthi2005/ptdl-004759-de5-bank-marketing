# Nội dung Người B gửi Thành viên A (Chương 3, Chương 6 & 2 Slide)

## 1. Gửi A cho Chương 3 (Thiết kế sơ bộ — 3–5 dòng thuật toán/độ đo & danh mục biểu đồ)

- **Tiền xử lý & giảm chiều (Khối B):** Kiểm tra `'unknown'` (52.124 ô), trùng lặp (0), nhất quán `pdays`/`previous` và ngoại lai theo quy tắc `1,5 × IQR` (loại trừ `pdays` vì `-1` là mã chưa từng liên hệ; phát hiện `previous` có `IQR=0`). So sánh 2 chiến lược xử lý `'unknown'` (`keep_unknown` vs `mode_train`) bằng `LogisticRegression(class_weight='balanced')` trên 5-fold Stratified CV chỉ trên tập train (không nhìn test), đo bằng **PR-AUC, F1, Precision, Recall, ROC-AUC**. Chuyển hóa bằng `signed_log1p` cho `balance`, rời rạc hóa cố định `age_group`/`balance_group`, mã hóa `OneHotEncoder` + `StandardScaler` trong `ColumnTransformer` (loại bỏ `duration`). Đánh giá PCA (chỉ fit trên train) để quyết định giữ đủ 50 đặc trưng.
- **Mở rộng 1:** Đối chiếu schema giữa `bank-full.csv` (45.211 dòng, 15 đầu vào sau khi bỏ `duration`) và `bank-additional-full.csv` (41.188 dòng, 19 đầu vào + 5 biến vĩ mô) và chạy lại pipeline 3 mô hình để đo tác động của biến kinh tế vĩ mô.
- **Danh mục 9 biểu đồ EDA (Khối C — 5 loại):** Bar chart (`fig_c_01`, `fig_c_03`), Horizontal bar (`fig_c_02`), Combo Bar+Line (`fig_c_04`), Side-by-side bar (`fig_c_05`), Histogram density (`fig_c_06`), Histogram `symlog` + Boxplot (`fig_c_07`), Heatmap tương quan (`fig_c_08`), Line chart (`fig_c_09`), kèm 3 biểu đồ Khối B (`fig_b_01..03`) và 2 biểu đồ Mở rộng 1 (`fig_ext1_01..02`).

## 2. Gửi A cho Chương 6 (Kết luận — trả lời câu hỏi phân tích phần B)

1. **Nhóm khách hàng nào có tỷ lệ đăng ký cao?** `student` (**28,68%**), `retired` (**22,79%**), `unemployed` (**15,50%**), `management` (**13,76%**); trình độ học vấn tăng đều (`primary` 8,63% → `secondary` 10,56% → `tertiary` 15,01%); khách hàng có độ tuổi hai đầu (`<30` và `≥60`) và số dư trung vị cao hơn.
2. **Kênh liên hệ, tháng và số lần gọi ảnh hưởng thế nào?** Kênh `cellular` (14,92%) hiệu quả gấp ~3,6 lần `unknown` (4,07%). Các tháng gọi nhiều (`may`: 13.766 cuộc) lại có tỷ lệ thấp nhất (6,72%), trong khi `mar/dec/sep/oct` đạt 43,8–52,0%. Số lần gọi càng tăng tỷ lệ chuyển đổi càng giảm mạnh: 1 lần (14,60%) → ≥5 lần (<7,9%) → ≥10 lần (4,17%).
3. **Giá trị mở rộng từ dữ liệu vĩ mô (Mở rộng 1):** Khi bổ sung 5 biến kinh tế vĩ mô (`bank-additional-full.csv`), `RandomForest` tăng PR-AUC từ `0,4396` → `0,4877` và F1 từ `0,4341` → `0,5002`, cho thấy bối cảnh lãi suất và việc làm quyết định rất lớn hiệu quả chiến dịch.

## 3. Nội dung 2 Slide phần Người B

### Slide B1 — Dữ liệu & Tiền xử lý chống rò rỉ (Khối B)
- **Dữ liệu:** `bank-full.csv` (45.211 dòng, 17 cột, nhãn `y=yes`: **11,70%** — mất cân bằng 1:7,55).
- **Làm sạch:** 0 trùng lặp; 52.124 ô `'unknown'` (chủ yếu `poutcome` 81,75%, `contact` 28,80%); `pdays=-1` tách cờ `was_contacted_before`; phát hiện `previous` có `IQR=0` (không cap máy móc về 0); loại bỏ hoàn toàn `duration`.
- **So sánh `unknown` (5-fold CV train):** `keep_unknown` đạt **PR-AUC 0,4007 / F1 0,3727** > `mode_train` (**0,3858 / 0,3654**).
- **Hình chèn:** `fig_b_01_unknown_strategy_cv.png` + `fig_b_02_pca_scree_cumulative.png`.

### Slide B2 — Khám phá EDA & Mở rộng 1 (Khối C + Ext1)
- **Insight EDA nổi bật:**
  - Nghề nghiệp: `student` (28,7%), `retired` (22,8%) vs `blue-collar` (7,3%).
  - Chiến dịch trước: `poutcome=success` đạt **64,7%**; `contact=cellular` (14,9%) vs `unknown` (4,1%).
  - Quy luật gọi: nên giới hạn ≤ 3–4 lần/chiến dịch (≥5 lần tụt dưới 7,9%).
- **Mở rộng 1 (`bank-additional-full.csv`):** 5 biến vĩ mô (`nr.employed`, `euribor3m`, `emp.var.rate`, `cons.conf.idx`) giúp RandomForest tăng **PR-AUC 0,440 → 0,488** và **F1 0,434 → 0,500**.
- **Hình chèn:** `fig_c_04_volume_and_rate_by_month.png` + `fig_ext1_01_versions_model_comparison.png`.
