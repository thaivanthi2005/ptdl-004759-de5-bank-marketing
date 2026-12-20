# Chương 4 — Mục 4.1. Tiền xử lý dữ liệu và giảm chiều (Khối B)

*(Phần phụ trách: Thành viên B — nhánh `feat/b-preprocess` · Mã nguồn: `src/preprocess.py`, `notebooks/01_preprocess.ipynb`)*

## 4.1.1. Quy trình làm sạch và bảng số liệu trước / sau

Dữ liệu `bank-full.csv` không chứa giá trị `NaN` chuẩn nhưng biểu diễn giá trị thiếu bằng chuỗi `'unknown'` ở **4 cột** với tổng cộng **52.124 ô `'unknown'`**. Toàn bộ kiểm tra nhất quán nghiệp vụ được thực hiện tự động trong `scripts/run_01_preprocess.py`:

- Không có dòng trùng lặp hoàn toàn trên 17 cột gốc (`0` dòng).
- Không có tuổi bất thường (`age < 18` hoặc `age > 100`: `0` dòng), `campaign < 1` (`0`), `previous < 0` (`0`), `day` ngoài `[1, 31]` (`0`), `duration < 0` (`0`).
- Có `3` dòng `duration == 0` (cuộc gọi bị ngắt ngay), vẫn hợp lệ và không ảnh hưởng mô hình vì `duration` đã bị loại.
- Kiểm tra chéo `pdays` với `previous`: **0 dòng** mâu thuẫn (`pdays == -1 & previous > 0` = 0; `pdays != -1 & previous == 0` = 0). Có đúng **5 dòng** có `pdays != -1` nhưng `poutcome == 'unknown'` (36.959 − 36.954 = 5).

### Bảng 4.1. Tổng hợp trước và sau làm sạch (nguồn: `outputs/tables/tbl_b_cleaning_before_after.csv`)

| Chỉ tiêu | Trước xử lý | Sau xử lý | Ghi chú kỹ thuật |
|---|---:|---:|---|
| Số bản ghi (`rows`) | 45.211 | 45.211 | Không xóa dòng; capping ngoại lai thay vì xóa để bảo toàn lớp `yes` |
| Số cột | 17 | 24 | Thêm `row_id`, `split`, `unknown_count_row`, `has_unknown`, `age_group`, `balance_group`, `was_contacted_before` |
| Giá trị `'unknown'` (tổng ô) | 52.124 | 52.124 (giữ dạng category/flag trong v1) | So sánh và xử lý trong `get_preprocessor(strategy)` khi fit trên train |
| Ngoại lai `balance` trên train (`1.5 × IQR`) | 3.770 (10,42%) | 0 (sau cap `[−1.960,38; 3.464,62]`) | Giảm độ lệch `std` từ `3.068,54` xuống `1.176,64` |
| Ngoại lai `campaign` trên train (`1.5 × IQR`) | 2.465 (6,82%) | 0 (sau cap `[−2,00; 6,00]`) | Giảm `max` từ `63` xuống `6`, `std` từ `3,10` xuống `1,60` |
| Ngoại lai `previous` trên train (`1.5 × IQR`) | 6.584 (18,20%) | 0 nếu cap máy móc | **Cảnh báo:** `IQR = 0` nên cap về `0` sẽ xóa sạch thông tin `previous > 0`; không khuyến nghị cap máy móc cột này |
| Số cột đầu vào mô hình | 16 | 15 | Loại bỏ hoàn toàn `duration` để chống rò rỉ thông tin |

![So sánh phân bố balance và campaign trước và sau capping ngoại lai IQR](../outputs/figures/fig_b_03_iqr_capping_before_after.png)
*Hình 4.1. Phân bố `balance` và `campaign` trên tập train trước và sau capping theo quy tắc `1.5 × IQR`. Nhận xét: Capping giữ nguyên 100% số dòng nhưng triệt tiêu ảnh hưởng kéo lệch trung bình của các giá trị cực đoan.*

### Lưu ý quan trọng về ngoại lai IQR của `pdays` và `previous`

1. **Không áp IQR cho `pdays`:** `36.954/45.211` dòng (81,74%) mang giá trị `-1` với nghĩa *"chưa từng được liên hệ ở chiến dịch trước"*. Đây là mã trạng thái rời rạc chứ không phải số đo liên tục. Giải pháp đúng là tách cờ nhị phân `was_contacted_before = (pdays != -1)`.
2. **Phát hiện bẫy `IQR = 0` ở `previous`:** Do 81,74% dòng có `previous = 0`, cả `Q1 = 0` lẫn `Q3 = 0`, khiến `upper_bound = 0,0`. Nếu áp capping `1.5 × IQR` một cách máy móc, toàn bộ **6.584 dòng** `previous > 0` trên tập train đều bị đưa về `0`, làm mất hoàn toàn tín hiệu lịch sử tương tác khách hàng! Do đó chỉ capping `balance` và `campaign` khi cần, không cap `previous` về 0.

## 4.1.2. Phân chia train/test phân tầng cố định

Dữ liệu sạch `bank_clean_v1.parquet` được chia phân tầng một lần duy nhất (`test_size = 0.2`, `random_state = 42`):

| Tập | Số bản ghi | Tỷ lệ tổng | Số mẫu `yes` | Tỷ lệ `yes` (%) |
|---|---:|---:|---:|---:|
| `train` | 36.168 | 80,0% | 4.231 | **11,698%** |
| `test` | 9.043 | 20,0% | 1.058 | **11,700%** |

Độ chênh lệch tỷ lệ lớp `yes` giữa hai tập chỉ là **0,0020 điểm %** (vượt xa ngưỡng kiểm thử `< 0,5 điểm %`).

## 4.1.3. So sánh ≥ 2 chiến lược xử lý `'unknown'` (trên 5-fold Stratified CV, chỉ tập train)

Tất cả thí nghiệm sử dụng `Pipeline(preprocessor + LogisticRegression(class_weight='balanced'))`, tuyệt đối **không nhìn tập test**.

### Bảng 4.2. Kết quả 5-fold Stratified CV (nguồn: `outputs/tables/tbl_b_unknown_strategy_cv.csv`)

| Thí nghiệm | PR-AUC (mean ± std) | F1 (`yes`) | Precision (`yes`) | Recall (`yes`) | ROC-AUC |
|---|---:|---:|---:|---:|---:|
| **`keep_unknown` (raw numeric)** | **0,4007 ± 0,0116** | **0,3727** | **0,2663** | **0,6207** | **0,7646** |
| `mode_train` (raw numeric) | 0,3858 ± 0,0130 | 0,3654 | 0,2651 | 0,5876 | 0,7471 |
| `keep_unknown` + `signed_log(balance)` | 0,4028 ± 0,0114 | 0,3714 | 0,2635 | 0,6294 | 0,7670 |
| **`keep_unknown` + `signed_log(balance)` + IQR cap** | **0,4036 ± 0,0110** | **0,3732** | 0,2652 | **0,6299** | 0,7661 |
| `mode_train` + `signed_log(balance)` + IQR cap | 0,3887 ± 0,0123 | 0,3700 | 0,2677 | 0,5989 | 0,7493 |

![So sánh hai chiến lược xử lý unknown trên CV](../outputs/figures/fig_b_01_unknown_strategy_cv.png)
*Hình 4.2. So sánh `keep_unknown` và `mode_train` trên 5-fold Stratified CV (tập train). Nhận xét: `keep_unknown` vượt trội `mode_train` ở cả PR-AUC (+0,0149), Recall (+0,0331) và ROC-AUC (+0,0175), vì bản thân việc thiếu kênh liên hệ (`contact=unknown`, tỷ lệ `yes` chỉ 4,07%) mang thông tin dự đoán rất mạnh.*

**Kết luận chọn chiến lược:** Cả nhóm chọn `strategy="keep_unknown"` làm mặc định trong `get_preprocessor()` vì vừa giữ lại thông tin có ý nghĩa nghiệp vụ của `'unknown'`, vừa đạt điểm CV cao hơn và ổn định hơn.

## 4.1.4. Chuyển hóa dữ liệu và đóng gói chống rò rỉ (`get_preprocessor`)

- **Mã hóa biến phân loại:** `OneHotEncoder(handle_unknown="ignore", sparse_output=False)` → tổng cộng **50 đặc trưng** sau mã hóa (đã loại `duration`).
- **Chuẩn hóa biến số:** `StandardScaler()` đặt bên trong `ColumnTransformer` và chỉ `fit` trên từng fold huấn luyện.
- **Biến đổi `balance`:** Dùng `signed_log1p(x) = sign(x) × ln(1 + |x|)` (an toàn cho 3.766 giá trị âm và 3.514 giá trị 0), giúp cải thiện PR-AUC từ `0,4007` lên `0,4028`.
- **Rời rạc hóa bằng ngưỡng cố định (không rò rỉ):** `age_group` (`18-29`, `30-39`, `40-49`, `50-59`, `60+`) và `balance_group` (`<=0`, `1-500`, `501-2000`, `2001-5000`, `>5000`).
- **Chốt chặn chống rò rỉ:** Hàm `get_preprocessor()` tự động ném `ValueError` nếu phát hiện bất kỳ cột nào thuộc `{"duration", "y", "row_id", "split"}` nằm trong danh sách đặc trưng đầu vào.

## 4.1.5. Giảm chiều bằng PCA (chỉ fit trên tập train)

PCA được thực hiện trên ma trận **50 đặc trưng** đã chuẩn hóa và mã hóa của tập train:
- Giữ **80%** phương sai: cần **11 thành phần chính (PC)**.
- Giữ **90%** phương sai: cần **17 thành phần chính (PC)**.
- Giữ **95%** phương sai: cần **24 thành phần chính (PC)**.

| Cấu hình | Số chiều | PR-AUC (CV) | F1 (CV) | ROC-AUC (CV) |
|---|---:|---:|---:|---:|
| **Không PCA (đủ 50 đặc trưng)** | **50** | **0,4028** | **0,3714** | **0,7670** |
| PCA (90% phương sai) | 17 | 0,2778 | 0,3150 | 0,7272 |
| PCA (95% phương sai) | 24 | 0,2942 | 0,3331 | 0,7407 |

![Biểu đồ Scree Plot và phương sai tích lũy của PCA](../outputs/figures/fig_b_02_pca_scree_cumulative.png)
*Hình 4.3. Scree plot và đường phương sai tích lũy của PCA trên tập train. Nhận xét: Dù 17 PC giữ được 90% phương sai, PCA lại làm giảm mạnh PR-AUC từ 0,4028 xuống 0,2778 vì các biến one-hot hiếm nhưng mang tín hiệu rất mạnh (như `poutcome=success`, `month=mar/oct/sep`) bị nén mất.*

**Quyết định:** Không dùng PCA làm đầu vào chính cho các mô hình phân lớp (Chương 4 của C); PCA chỉ nên dùng cho mục đích trực quan hóa không gian 2D (như cụm K-means của A).
