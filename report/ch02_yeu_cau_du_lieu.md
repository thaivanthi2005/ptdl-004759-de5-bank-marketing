# Chương 2. Yêu cầu và dữ liệu

*(Phần phụ trách: Thành viên B — nhánh `feat/b-preprocess`)*

## 2.1. Nguồn dữ liệu và bối cảnh sử dụng

Nghiên cứu sử dụng bộ dữ liệu công khai **Bank Marketing** từ UCI Machine Learning Repository (Moro, Cortez & Rita, 2014), ghi nhận kết quả các chiến dịch tiếp thị qua điện thoại của một ngân hàng bán lẻ tại Bồ Đào Nha nhằm mời khách hàng đăng ký tiền gửi có kỳ hạn (*term deposit*).

| Phiên bản tệp | Số bản ghi | Số thuộc tính đầu vào | Nhãn mục tiêu | Dấu phân cách | Vai trò trong đề tài |
|---|---:|---:|---|---|---|
| `bank-full.csv` | 45.211 | 16 | `y` (`yes`/`no`) | `;` | Bộ dữ liệu **chính** cho toàn bộ quy trình B–G |
| `bank-additional-full.csv` | 41.188 | 20 | `y` (`yes`/`no`) | `;` | Bộ dữ liệu **Mở rộng 1** (có thêm `day_of_week` và 5 biến kinh tế vĩ mô) |

- **Nguồn trích dẫn:** https://archive.ics.uci.edu/dataset/222/bank+marketing
- **Dữ liệu đã ẩn danh:** không chứa họ tên, số điện thoại, CCCD hay định danh cá nhân thực, tuân thủ đầy đủ quy định về dữ liệu và đạo đức nghiên cứu của học phần.

## 2.2. Từ điển dữ liệu (`bank-full.csv` — 17 cột gốc và 7 cột phát sinh v1)

Tệp máy đọc tương ứng được lưu tại `data/processed/data_dictionary.csv`. Bảng 2.1 trình bày chi tiết 17 cột gốc của `bank-full.csv`:

| STT | Tên cột | Kiểu dữ liệu | Phân loại | Mô tả | Miền giá trị / Đơn vị | Thiếu (`NaN`) | Số `'unknown'` (%) | Vai trò |
|---:|---|---|---|---|---|---:|---:|---|
| 1 | `age` | `int64` | Định lượng | Độ tuổi khách hàng | 18–95 (năm) | 0 | 0 (0,00%) | Đầu vào |
| 2 | `job` | `str/object` | Định tính | Nghề nghiệp khách hàng | 12 nhóm (có `unknown`) | 0 | 288 (0,64%) | Đầu vào |
| 3 | `marital` | `str/object` | Định tính | Tình trạng hôn nhân | `married`, `single`, `divorced` | 0 | 0 (0,00%) | Đầu vào |
| 4 | `education` | `str/object` | Thứ bậc | Trình độ học vấn | `primary`, `secondary`, `tertiary`, `unknown` | 0 | 1.857 (4,11%) | Đầu vào |
| 5 | `default` | `str/object` | Nhị phân | Có nợ tín dụng quá hạn | `yes`, `no` | 0 | 0 (0,00%) | Đầu vào |
| 6 | `balance` | `int64` | Định lượng | Số dư trung bình hằng năm | −8.019 đến 102.127 (EUR) | 0 | 0 (0,00%) | Đầu vào |
| 7 | `housing` | `str/object` | Nhị phân | Có vay mua nhà | `yes`, `no` | 0 | 0 (0,00%) | Đầu vào |
| 8 | `loan` | `str/object` | Nhị phân | Có vay tiêu dùng cá nhân | `yes`, `no` | 0 | 0 (0,00%) | Đầu vào |
| 9 | `contact` | `str/object` | Định tính | Kênh liên hệ chiến dịch | `cellular`, `telephone`, `unknown` | 0 | 13.020 (28,80%) | Đầu vào |
| 10 | `day` | `int64` | Định lượng | Ngày liên hệ cuối trong tháng | 1–31 (ngày) | 0 | 0 (0,00%) | Đầu vào |
| 11 | `month` | `str/object` | Thứ bậc | Tháng liên hệ cuối trong năm | `jan`–`dec` | 0 | 0 (0,00%) | Đầu vào |
| 12 | `duration` | `int64` | Định lượng | Thời lượng cuộc gọi cuối | 0–4.918 (giây) | 0 | 0 (0,00%) | **Loại bỏ khi mô hình hóa (rò rỉ)** |
| 13 | `campaign` | `int64` | Định lượng | Số lần gọi trong chiến dịch hiện tại | 1–63 (lần) | 0 | 0 (0,00%) | Đầu vào |
| 14 | `pdays` | `int64` | Định lượng | Số ngày từ chiến dịch trước | −1 (chưa gọi) hoặc 1–871 (ngày) | 0 | 0 (0,00%) | Đầu vào (lưu ý `-1`) |
| 15 | `previous` | `int64` | Định lượng | Số lần gọi trước chiến dịch này | 0–275 (lần) | 0 | 0 (0,00%) | Đầu vào |
| 16 | `poutcome` | `str/object` | Định tính | Kết quả chiến dịch trước | `success`, `failure`, `other`, `unknown` | 0 | 36.959 (81,75%) | Đầu vào |
| 17 | `y` | `str→int` | Nhị phân | Đăng ký tiền gửi kỳ hạn | `0` (`no`), `1` (`yes`) | 0 | 0 (0,00%) | **Nhãn mục tiêu (`TARGET`)** |

*Bảng 2.1. Từ điển dữ liệu gốc của bộ `bank-full.csv` (45.211 bản ghi).*

### Các cột phát sinh theo hợp đồng trong `bank_clean_v1.parquet`

| Tên cột | Kiểu dữ liệu | Mô tả | Mục đích |
|---|---|---|---|
| `row_id` | `int64` | Chỉ số dòng gốc 0-based trong `bank-full.csv` (`0..45210`) | Khóa định danh bất biến giữa A, B, C, D |
| `split` | `str` | Nhãn chia tập phân tầng cố định (`seed=42`, `80/20`) | Chống rò rỉ dữ liệu & đồng nhất phép đánh giá |
| `unknown_count_row` | `int64` | Số ô `'unknown'` trên từng dòng (`0..4`) | Kiểm tra chất lượng dữ liệu |
| `has_unknown` | `int64` | Cờ nhị phân đánh dấu dòng có ít nhất 1 `'unknown'` | Phân tích chất lượng / cờ bổ trợ |
| `age_group` | `str` | Nhóm tuổi cố định: `18-29`, `30-39`, `40-49`, `50-59`, `60+` | EDA, luật kết hợp (D) |
| `balance_group` | `str` | Nhóm số dư cố định: `<=0`, `1-500`, `501-2000`, `2001-5000`, `>5000` | EDA, luật kết hợp (D) |
| `was_contacted_before` | `int64` | Cờ nhị phân `pdays != -1` (`0` = chưa liên hệ trước, `1` = đã liên hệ) | Tách nghĩa đặc biệt `-1` của `pdays` |

*Bảng 2.2. Các cột dẫn xuất tuân thủ hợp đồng `bank_clean_v1.parquet`.*

## 2.3. Thống kê mô tả

### Biến định lượng (Bảng 2.3 — từ `outputs/tables/tbl_b_desc_numeric.csv`)

| Biến | Count | Mean | Std | Min | Q1 | Median | Q3 | Max | IQR | Skewness |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `age` | 45.211 | 40,94 | 10,62 | 18,0 | 33,0 | 39,0 | 48,0 | 95,0 | 15,0 | 0,68 |
| `balance` | 45.211 | 1.362,27 | 3.044,77 | −8.019,0 | 72,0 | 448,0 | 1.428,0 | 102.127,0 | 1.356,0 | 8,36 |
| `day` | 45.211 | 15,81 | 8,32 | 1,0 | 8,0 | 16,0 | 21,0 | 31,0 | 13,0 | 0,09 |
| `duration`* | 45.211 | 258,16 | 257,53 | 0,0 | 103,0 | 180,0 | 319,0 | 4.918,0 | 216,0 | 3,14 |
| `campaign` | 45.211 | 2,76 | 3,10 | 1,0 | 1,0 | 2,0 | 3,0 | 63,0 | 2,0 | 4,90 |
| `pdays` | 45.211 | 40,20 | 100,13 | −1,0 | −1,0 | −1,0 | −1,0 | 871,0 | 0,0 | 2,62 |
| `previous` | 45.211 | 0,58 | 2,30 | 0,0 | 0,0 | 0,0 | 0,0 | 275,0 | 0,0 | 41,85 |

*\*`duration` chỉ trình bày để mô tả dữ liệu và minh họa rò rỉ thông tin; bị loại khỏi toàn bộ mô hình phân lớp, luật kết hợp và phân cụm.*

**Nhận xét chính:**
- `balance` có độ lệch phải rất mạnh (`skewness = 8,36`), đồng thời tồn tại **3.766 dòng âm** (thấu chi) và **3.514 dòng bằng 0**, do đó tuyệt đối không dùng biến đổi `log` thường.
- `pdays` có tới **36.954 dòng bằng −1** (81,74%), nên cả Q1, Median, Q3 đều bằng −1 (`IQR = 0`). Đây là mã trạng thái nghiệp vụ, không phải giá trị thiếu.
- `previous` cũng lệch phải cực mạnh (`skewness = 41,85`) vì 81,74% khách hàng chưa từng được gọi trước đó (`previous = 0`).

### Biến định tính và nhãn mục tiêu (Bảng 2.4 — từ `outputs/tables/tbl_b_desc_categorical.csv`)

| Biến | Số nhóm | Mode | Tần suất Mode | Tỷ lệ Mode (%) | Số `'unknown'` | Tỷ lệ `'unknown'` (%) |
|---|---:|---|---:|---:|---:|---:|
| `job` | 12 | `blue-collar` | 9.732 | 21,53% | 288 | 0,64% |
| `marital` | 3 | `married` | 27.214 | 60,19% | 0 | 0,00% |
| `education` | 4 | `secondary` | 23.202 | 51,32% | 1.857 | 4,11% |
| `default` | 2 | `no` | 44.396 | 98,20% | 0 | 0,00% |
| `housing` | 2 | `yes` | 25.130 | 55,58% | 0 | 0,00% |
| `loan` | 2 | `no` | 37.967 | 83,98% | 0 | 0,00% |
| `contact` | 3 | `cellular` | 29.285 | 64,77% | 13.020 | 28,80% |
| `month` | 12 | `may` | 13.766 | 30,45% | 0 | 0,00% |
| `poutcome` | 4 | `unknown` | 36.959 | 81,75% | 36.959 | 81,75% |
| `y` (Target) | 2 | `no` | 39.922 | 88,30% | 0 | 0,00% |

### Kiểm tra mức mất cân bằng nhãn `y`

- Lớp `no (0)`: **39.922 bản ghi (88,30%)**
- Lớp `yes (1)`: **5.289 bản ghi (11,70%)**
- Tỷ lệ mất cân bằng xấp xỉ **7,55 : 1**. Nếu một mô hình ngây thơ luôn dự đoán `no`, accuracy vẫn đạt **88,30%** nhưng Recall lớp `yes` bằng **0%**. Vì vậy toàn nhóm thống nhất dùng **PR-AUC (Average Precision)**, **F1**, **Precision** và **Recall** của lớp `yes` làm độ đo chính, và bắt buộc dùng **StratifiedKFold**.
