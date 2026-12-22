# Bộ câu hỏi – đáp vấn đáp cá nhân — Thành viên B (Khối B, C & Mở rộng 1)

## Câu 1. Vì sao không được `fit` `StandardScaler` hoặc bộ điền `mode` trên toàn bộ dữ liệu trước khi chia train/test?
**Trả lời:** Vì sẽ gây **rò rỉ dữ liệu (data leakage)**: thông tin thống kê (trung bình, độ lệch chuẩn, giá trị phổ biến nhất) của tập test bị lộ vào quá trình huấn luyện. Kết quả đánh giá trên test sẽ lạc quan giả tạo và không phản ánh hiệu năng thực tế trên khách hàng mới. Do đó trong `src/preprocess.py`, mọi bước cần `fit` (`SimpleImputer`, `StandardScaler`, `OneHotEncoder`, `PCA`) đều nằm trong `ColumnTransformer`/`Pipeline` và chỉ `fit` trên tập `train` (hoặc từng fold CV).

## Câu 2. Vì sao bắt buộc loại bỏ cột `duration` khỏi mô hình, luật kết hợp và phân cụm?
**Trả lời:** `duration` là thời lượng cuộc gọi cuối cùng — chỉ biết **sau khi cuộc gọi đã kết thúc**. Trong bài toán thực tế (xếp hạng khách hàng để ưu tiên gọi điện), tại thời điểm trước khi nhấc máy ngân hàng chưa thể biết cuộc gọi kéo dài bao lâu. Biểu đồ heatmap `fig_c_08_correlation_heatmap.png` cho thấy `duration` có tương quan `r = 0,3945` với `y` — mạnh nhất toàn bộ bảng dữ liệu. Nếu đưa vào mô hình sẽ gây rò rỉ nhãn nghiêm trọng. Hàm `get_preprocessor()` có chốt chặn tự động ném `ValueError` nếu ai đó vô tình truyền `duration`.

## Câu 3. Vì sao chọn capping (winsorizing) ngoại lai cho `balance` và `campaign` thay vì xóa dòng? Và tại sao không cap `previous` theo `1.5 × IQR`?
**Trả lời:**
- Nếu xóa dòng ngoại lai (10,42% ở `balance`, 6,82% ở `campaign`), chúng ta sẽ làm mất rất nhiều khách hàng quan trọng — trong đó có thể có nhiều mẫu lớp thiểu số `yes` (vốn chỉ chiếm 11,70%). Capping giữ nguyên 100% số dòng nhưng hạn chế ảnh hưởng kéo lệch của giá trị cực đoan (ví dụ `balance` max 102.127 EUR → 3.464,62 EUR trên train).
- Riêng `previous` có tới 81,74% dòng bằng `0` nên `Q1 = Q3 = 0` và `IQR = 0`, dẫn đến `upper_bound = 0,0`. Nếu cap máy móc sẽ xóa sạch toàn bộ 6.584 khách hàng từng được liên hệ (`previous > 0`). Do đó chúng ta không cap `previous` về 0.

## Câu 4. `pdays = -1` được xử lý như thế nào?
**Trả lời:** Trong `bank-full.csv`, `pdays = -1` (36.954 dòng, 81,74%) có nghĩa là **khách hàng chưa từng được liên hệ trong chiến dịch trước**, không phải giá trị thiếu hay ngoại lai âm. Nếu áp IQR hoặc điền mean/median sẽ làm sai lệch hoàn toàn ý nghĩa. Vì vậy chúng ta **không áp IQR cho `pdays`** và tách thêm cột nhị phân `was_contacted_before = (pdays != -1)`. Ở bộ mở rộng `bank-additional-full.csv`, mã tương đương là `999` và hàm `add_derived_bins()` tự động xử lý đúng cả hai mã.

## Câu 5. Tại sao dùng thang `symlog` / `signed_log1p` cho `balance` và giữ `'unknown'` thay vì thay bằng mode?
**Trả lời:**
- `balance` có **3.766 giá trị âm** (thấu chi) và **3.514 giá trị bằng 0**, nên `log(x)` thường bị lỗi `NaN`/`-inf`. Biến đổi `signed_log1p(x) = sign(x) × ln(1 + |x|)` và thang trục `symlog` khi vẽ biểu đồ xử lý mượt cả số âm, 0 lẫn số dương rất lớn, giúp tăng PR-AUC CV từ `0,4007` lên `0,4028`.
- So sánh trên 5-fold Stratified CV (chỉ train), `keep_unknown` đạt **PR-AUC 0,4007 / F1 0,3727 / ROC-AUC 0,7646**, vượt rõ `mode_train` (**0,3858 / 0,3654 / 0,7471**), vì `'unknown'` không phải thiếu ngẫu nhiên (ví dụ `contact=unknown` có tỷ lệ `yes` chỉ 4,07% so với `cellular` 14,92%).

## Câu 6. Vì sao PCA dù giữ 90% phương sai nhưng không được chọn làm đầu vào chính cho mô hình phân lớp? Và Mở rộng 1 cho thấy điều gì?
**Trả lời:** Từ 50 đặc trưng sau One-Hot, PCA cần 17 PC để giữ 90% phương sai, nhưng PR-AUC trên CV giảm mạnh từ **0,4028** xuống **0,2778** vì PCA là kỹ thuật không giám sát, ưu tiên hướng phương sai lớn và làm mờ các biến one-hot hiếm nhưng dự đoán mạnh (`poutcome=success`, `month=mar/sep/oct`). Ở Mở rộng 1, việc bổ sung 5 biến kinh tế vĩ mô trong `bank-additional-full.csv` (`nr.employed`, `euribor3m`, `emp.var.rate`, `cons.conf.idx`) giúp `RandomForest` tăng PR-AUC từ **0,4396 → 0,4877** và F1 từ **0,4341 → 0,5002**.
