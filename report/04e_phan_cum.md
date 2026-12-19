<!-- Owner: A | File này chỉ chủ sở hữu được sửa. Xem report/README.md -->

# Chương 4.5 — Phân cụm khách hàng (khối F)

> **Trạng thái bản nháp:** mục 4.5.1–4.5.2 đã chốt phương pháp; các số/hình ở mục 4.5.2–4.5.4 hiện được tạo từ **mock 300 dòng** (`data/sample/mock_bank_clean.csv`) để kiểm tra pipeline, **không dùng làm kết quả cuối**. Khi B merge `data/processed/bank_clean_v1.parquet`, A chạy lại `notebooks/05_clustering.ipynb` trên dữ liệu thật rồi cập nhật số/hình và bỏ ghi chú này.

## 4.5.1 Đặc trưng và tiền xử lý

Phân cụm nhằm trả lời câu hỏi phân tích 1: khách hàng được chia thành những nhóm nào theo hồ sơ nhân khẩu – tài chính và nhóm nào có tỷ lệ đăng ký tiền gửi có kỳ hạn cao nhất. Vì vậy khối F chỉ dùng **8 đặc trưng biết trước khi thực hiện cuộc gọi**:

| Nhóm | Biến | Kiểu | Tiền xử lý | Lý do |
|---|---|---|---|---|
| Nhân khẩu | `age` | Số nguyên | Chuẩn hóa `StandardScaler` | Tuổi khác đơn vị/thang đo với số dư |
| Tài chính | `balance` | Số nguyên (có thể âm) | Chuẩn hóa `StandardScaler` | Số dư lệch phải mạnh; chuẩn hóa giúp K-means không bị chi phối bởi vài giá trị lớn |
| Nghề nghiệp | `job` | Phân loại | One-hot (`OneHotEncoder`, giữ `unknown` là một category) | Không có thứ tự; giữ `unknown` để không tự ý gán nhóm |
| Hôn nhân | `marital` | Phân loại | One-hot | Không có thứ tự |
| Học vấn | `education` | Phân loại có thứ tự | One-hot (không giả định khoảng cách tuyến tính giữa các bậc) | Tránh áp đặt thứ tự khi chưa kiểm định |
| Vỡ nợ | `default` | Phân loại | One-hot | Gồm `yes/no/unknown` |
| Vay nhà | `housing` | Phân loại | One-hot | Gồm `yes/no/unknown` |
| Vay cá nhân | `loan` | Phân loại | One-hot | Gồm `yes/no/unknown` |

Các nguyên tắc bắt buộc:

- **Không** đưa `duration` vào phân cụm: thời lượng cuộc gọi chỉ biết sau khi gọi, sẽ gây rò rỉ thông tin. **Không** đưa `y` vào bước fit/chọn `k`; `y` chỉ dùng để mô tả tỷ lệ đăng ký của từng cụm sau khi đã gán nhãn.
- **Chỉ fit trên tập train** (`split == "train"`): `StandardScaler`, `OneHotEncoder`, `PCA` và `KMeans` đều fit trên train; sau đó transform/predict cho toàn bộ dữ liệu để không dùng thông tin test vào mô hình.
- `OneHotEncoder(handle_unknown="ignore")` để an toàn nếu dữ liệu test có category chưa xuất hiện trong train.
- Không xử lý `unknown` thay B: khối F giữ nguyên `unknown` như một category riêng khi mã hóa; so sánh chiến lược `keep_unknown`/`mode_train` thuộc khối B.

## 4.5.2 Chọn số cụm `k`

Với mỗi `k = 2..10`, fit `KMeans(n_clusters=k, n_init=10, random_state=42)` trên ma trận đặc trưng đã chuẩn hóa + one-hot của tập train, rồi tính:

- **Inertia** (tổng bình phương khoảng cách từ điểm đến tâm cụm): \(W(k)=\sum_{j=1}^{k}\sum_{x\in C_j}\lVert x-\mu_j\rVert^2\). Inertia luôn giảm khi `k` tăng nên dùng để quan sát **điểm khuỷu tay** — nơi mức giảm bắt đầu chậm lại.
- **Silhouette** trên mẫu con tối đa **5.000 dòng train** (mock 240 dòng nên dùng toàn bộ), `random_state=42`: với mỗi điểm, \(a\) là khoảng cách trung bình tới các điểm cùng cụm, \(b\) là khoảng cách trung bình tới cụm gần nhất khác; \(s=(b-a)/\max(a,b)\in[-1,1]\), càng gần 1 càng tách cụm tốt.

Quy tắc chọn: mặc định lấy `k` có silhouette trung bình cao nhất, kết hợp quan sát khuỷu tay và khả năng diễn giải cụm; nếu chọn `k` khác vì lý do diễn giải, ghi rõ trong notebook (`chosen_k=...`) và báo cáo.

**PCA 2D** được fit trên tập train (không dùng `y`), sau đó chiếu toàn bộ dữ liệu lên 2 thành phần chính **chỉ để trực quan hóa**; KMeans vẫn chạy trên toàn bộ đặc trưng đã mã hóa, không chạy trên 2 thành phần PCA.

### Kiểm tra pipeline trên mock (không dùng chốt báo cáo)

Bảng dưới là kết quả chạy thử trên 240 dòng train của mock:

| k | Inertia | Silhouette | Chọn |
|---:|---:|---:|:---:|
| 2 | 943,364 | 0,1884 | |
| 3 | 794,290 | 0,1911 | ✓ |
| 4 | 717,342 | 0,1488 | |
| 5 | 671,705 | 0,1455 | |
| 6 | 620,456 | 0,1592 | |
| 7 | 590,478 | 0,1486 | |
| 8 | 563,847 | 0,1599 | |
| 9 | 543,539 | 0,1556 | |
| 10 | 526,012 | 0,1737 | |

Nguồn: `outputs/tables/tbl_f_k_selection.csv` (chạy `notebooks/05_clustering.ipynb` trên mock).

![Hình 4.5.1 — Phương pháp khuỷu tay trên mock](../outputs/figures/fig_f_01_elbow.png)

*Hình 4.5.1 (mock).* Inertia giảm đều khi `k` tăng; đường đỏ đánh dấu `k = 3` đang được chọn theo silhouette.

![Hình 4.5.2 — Silhouette theo k trên mock](../outputs/figures/fig_f_02_silhouette.png)

*Hình 4.5.2 (mock).* Silhouette cao nhất tại `k = 3` (0,1911); mức chênh giữa các `k` nhỏ, cho thấy dữ liệu mock chưa có cấu trúc cụm rõ ràng — cần chạy lại trên dữ liệu thật trước khi kết luận.

## 4.5.3 Mô tả từng cụm

Sau khi fit KMeans trên train, nhãn cụm được gán cho toàn bộ dữ liệu bằng `predict` (240 dòng train + 60 dòng test của mock). Bảng mô tả gồm kích thước, tỷ lệ dữ liệu, tuổi, số dư (trung bình và trung vị do lệch phải), nghề/hôn nhân/học vấn phổ biến nhất, tỷ lệ có vay nhà/vay cá nhân/vỡ nợ và tỷ lệ `y=yes`.

| Cụm | n | Tỷ lệ (%) | Tuổi TB | Số dư trung vị | Nghề phổ biến | Hôn nhân phổ biến | Học vấn phổ biến | Vay nhà (%) | Vay cá nhân (%) | Vỡ nợ (%) | y=yes | Tỷ lệ y=yes (%) |
|---:|---:|---:|---:|---:|---|---|---|---:|---:|---:|---:|---:|
| 0 | 173 | 57,67 | 34,3 | 290,0 | management (26,59%) | single (50,29%) | secondary (56,07%) | 63,58 | 14,45 | 2,31 | 22 | 12,72 |
| 1 | 122 | 40,67 | 51,4 | 345,5 | blue-collar (26,23%) | married (80,33%) | secondary (40,98%) | 45,08 | 13,93 | 2,46 | 13 | 10,66 |
| 2 | 5 | 1,67 | 51,0 | 17.413,0 | management (40,00%) | married (80,00%) | tertiary (80,00%) | 40,00 | 40,00 | 0,00 | 0 | 0,00 |

Nguồn: `outputs/tables/tbl_f_clusters.csv` (mock). Cột `y_rate_pct` chỉ mang tính mô tả, không tham gia fit.

![Hình 4.5.3 — PCA 2D các cụm trên mock](../outputs/figures/fig_f_03_pca_2d.png)

*Hình 4.5.3 (mock).* Hai thành phần chính đầu giải thích 45,4% phương sai (PC1 26,7%, PC2 18,7%). Cụm 2 chỉ có 5 khách hàng với số dư rất cao nên tách xa trên PC2; đây là dấu hiệu outlier của mock, không nên diễn giải là một phân khúc thực tế.

![Hình 4.5.4 — Tỷ lệ đăng ký theo cụm trên mock](../outputs/figures/fig_f_04_target_rate_by_cluster.png)

*Hình 4.5.4 (mock).* Trên mock, cụm 0 có tỷ lệ `y=yes` cao nhất (12,72%), cụm 1 là 10,66%, cụm 2 không có khách đăng ký (0/5). Chênh lệch nhỏ và cụm 2 quá nhỏ nên chưa thể đề xuất chính sách từ mock.

## 4.5.4 Nhận xét và đề xuất chính sách

> Phần này sẽ được viết lại sau khi chạy notebook trên `bank_clean_v1.parquet` (dữ liệu thật 45.211 dòng). Khung nhận xét dự kiến:

- So sánh kết quả elbow, silhouette và kích thước cụm trên dữ liệu thật; nêu `k` chốt và lý do (silhouette + khuỷu tay + diễn giải), nêu rõ nếu có cụm nhỏ bất thường.
- Với mỗi cụm: mô tả chân dung (tuổi, số dư, nghề, hôn nhân, học vấn, vay nhà/vay cá nhân) và tỷ lệ đăng ký `y=yes`; so sánh với tỷ lệ chung toàn dữ liệu (≈11,7%) để thấy cụm nào cao/thấp hơn.
- Đề xuất ưu tiên nguồn lực gọi điện cho cụm có tỷ lệ đăng ký cao nhất, ghi chú rủi ro cỡ mẫu nhỏ và bản chất quan sát (không khẳng định nhân quả).
- Liên hệ câu hỏi phân tích 1 và hạn chế: phân cụm chỉ dùng 8 đặc trưng nhân khẩu – tài chính, chưa dùng thông tin chiến dịch (`contact`, `campaign`, `poutcome`...) và `duration` bị loại vì rò rỉ.
