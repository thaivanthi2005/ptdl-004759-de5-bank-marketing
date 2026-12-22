<!-- Owner: D | File này chỉ chủ sở hữu được sửa. Xem report/README.md -->
<!-- Số liệu đã lấy từ outputs/tables/tbl_d_*.csv (chạy notebooks/03_rules.ipynb với bank_clean_v1.parquet THẬT của B). Chỉ còn [ĐIỀN] ở mục thời gian chạy: ghi số đo trên máy nhóm. Nếu B đổi bank_clean (DATA_VERSION) phải chạy lại và cập nhật mọi số. -->

# Chương 4.3 — Mẫu thường xuyên, luật kết hợp và tương quan (khối D — trọng tâm)

## 4.3.1 Biểu diễn giao dịch

Mỗi khách hàng được biểu diễn thành một giao dịch gồm các item dạng `thuộc_tính=giá_trị` và item nhãn `y=yes` hoặc `y=no`. Giao dịch gồm 15 thuộc tính: `age_group`, `balance_group` (do thành viên B rời rạc hóa trong `bank_clean_v1`), `job`, `marital`, `education`, `default`, `housing`, `loan`, `contact`, `month`, `poutcome` và bốn thuộc tính do khối D rời rạc hóa (Bảng 4.x).

**Bảng 4.x — Ngưỡng rời rạc hóa của khối D** (khai báo trong `src/rules.py`)

| Biến gốc | Thuộc tính mới | Các nhóm |
|---|---|---|
| `campaign` | `campaign_group` | 1; 2–3; 4–5; ≥6 |
| `previous` | `previous_group` | 0; 1–2; ≥3 |
| `pdays` | `pdays_group` | `chua_lien_he` (pdays = −1); 1–90; 91–180; >180 |
| `day` | `day_group` | 1–10; 11–20; 21–31 |

Ba quyết định thiết kế cần nêu rõ khi bảo vệ:

1. **Không dùng `duration`**: thời lượng cuộc gọi chỉ biết sau khi cuộc gọi kết thúc nên dùng nó là rò rỉ thông tin; chương trình có kiểm tra `assert "duration" not in tx.columns`.
2. **`pdays = −1` là "chưa từng liên hệ trước đó"**, không phải giá trị thiếu; vì vậy được tạo thành nhóm riêng `chua_lien_he` thay vì rời rạc hóa như số.
3. **`unknown` không trở thành item**: các item như `poutcome=unknown` hay `contact=unknown` chỉ nghĩa là "không có thông tin", xuất hiện rất nhiều và làm luật nhiễu. Đây là cách xử lý `unknown` dành riêng cho khối luật (hai cách xử lý `unknown` cho mô hình phân lớp do thành viên B so sánh ở mục 4.1).

Luật được khai phá trên **tập huấn luyện** (cột `split = train`, 36 168 dòng, tỷ lệ yes 11,70%; tập kiểm tra 9 043 dòng, cũng 11,70%) để tránh dùng thông tin của tập kiểm tra; tập kiểm tra chỉ dùng ở mục 4.3.3 để kiểm tra độ ổn định của luật.

## 4.3.2 Tập mục thường xuyên

Nhóm dùng thư viện `mlxtend` với hai thuật toán **FP-growth** (dùng chính) và **Apriori** (đối chứng), `max_len = 4` (tối đa 3 item vế trái + 1 item vế phải). Vì lớp `yes` chỉ chiếm khoảng 11,7%, các itemset chứa `y=yes` có support nhỏ, nên ngưỡng `min_support` được hạ xuống 0,01 (đề gợi ý 0,01–0,03); thử thêm 0,02 và 0,03 để so sánh.

**Bảng 4.x — Số itemset thường xuyên theo ngưỡng support** (`tbl_d_so_sanh_apriori_fpgrowth.csv`)

| min_support | Số itemset (Apriori) | Số itemset (FP-growth) | Thời gian Apriori (giây) | Thời gian FP-growth (giây) |
|---|---|---|---|---|
| 0,03 | 13 241 | 13 241 | 0,778 | 1,564 |
| 0,02 | 20 236 | 20 236 | 0,995 | 2,143 |
| 0,01 | 38 316 | 38 316 | 1,475 | 3,488 |

Ở `min_support = 0,01`, 38 316 itemset gồm 65 itemset 1 phần tử, 1 197 itemset 2 phần tử, 8 342 itemset 3 phần tử và 28 712 itemset 4 phần tử (`tbl_d_so_itemset_theo_do_dai.csv`). Thời gian chạy đo trên máy của nhóm (tập huấn luyện 36 168 dòng, một lần chạy); giữa các lần chạy có dao động nhỏ.

**Hình 4.x** (`fig_d_01_thoi_gian_apriori_fpgrowth.png`). *Nhận xét:* Hai thuật toán cho **cùng tập itemset** ở cả ba ngưỡng (đã kiểm tra trong notebook); số itemset tăng gần 3 lần (13 241 → 38 316) khi hạ support từ 0,03 xuống 0,01. Về thời gian, Apriori nhanh hơn FP-growth ở cả ba ngưỡng: khoảng 2,0 lần ở support 0,03 (0,778 s so với 1,564 s), 2,2 lần ở 0,02 (0,995 s so với 2,143 s) và 2,4 lần ở 0,01 (1,475 s so với 3,488 s); chênh lệch tăng nhẹ khi hạ support. Kết quả này không trái với lý thuyết: dữ liệu chỉ có khoảng 66 item và `max_len = 4`, nên cài đặt Apriori của `mlxtend` (dùng phép toán mảng của NumPy) chạy nhanh hơn việc dựng và duyệt cây FP bằng Python thuần; ưu thế của FP-growth, vốn không phải sinh tập ứng viên, thường rõ hơn khi số item hoặc độ dài mẫu lớn hơn nhiều. Apriori được chạy với `low_memory=True` vì ở support 0,01 chế độ mặc định có thể đòi hơn 4 GB RAM.

## 4.3.3 Luật kết hợp có vế phải y=yes

Từ các itemset, sinh luật có lift ≥ 1, giữ luật có **vế phải đúng bằng `y=yes`**, vế trái ≤ 3 item và **lift > 1**; sau đó loại luật "thừa" (vế trái dài hơn nhưng lift không hơn luật con quá 5%) để danh sách dễ diễn giải. Ba độ đo:

- **support** = P(A ∧ B): tỷ lệ khách thuộc nhóm A **và** đăng ký, trên toàn bộ khách;
- **confidence** = P(B | A): trong nhóm A, tỷ lệ đăng ký;
- **lift** = confidence / P(B): nhóm A đăng ký gấp bao nhiêu lần mức chung (11,70%).

Trên tập huấn luyện có 286 550 luật với lift ≥ 1; trong đó 643 luật có vế phải `y=yes`, vế trái ≤ 3 item, lift > 1; còn **141 luật** sau khi loại luật thừa (`tbl_d_luat_yes_day_du.csv`).

**Bảng 4.x — Top 10 luật có vế phải y=yes** (`tbl_d_luat_yes_top10.csv`; support, confidence tính trên tập huấn luyện)

| # | Luật | Support | Confidence | Lift |
|---|---|---|---|---|
| 1 | housing=no & poutcome=success → y=yes | 1,61% | 69,95% | 5,98 |
| 2 | poutcome=success → y=yes | 2,15% | 64,65% | 5,53 |
| 3 | housing=no & loan=no & previous_group=≥3 → y=yes | 1,16% | 43,93% | 3,76 |
| 4 | housing=no & loan=no & pdays_group=>180 → y=yes | 1,20% | 43,13% | 3,69 |
| 5 | housing=no & previous_group=≥3 → y=yes | 1,21% | 41,09% | 3,51 |
| 6 | housing=no & loan=no & pdays_group=91-180 → y=yes | 1,03% | 41,08% | 3,51 |
| 7 | housing=no & pdays_group=>180 → y=yes | 1,24% | 40,56% | 3,47 |
| 8 | housing=no & previous_group=1-2 → y=yes | 1,54% | 39,25% | 3,36 |
| 9 | housing=no & pdays_group=91-180 → y=yes | 1,08% | 38,94% | 3,33 |
| 10 | age_group=60+ → y=yes | 1,35% | 33,72% | 2,88 |

Top 10 theo lift bị chi phối bởi một chủ đề (lịch sử liên hệ trước đó), nên để có danh sách đa dạng, nhóm chọn **10 luật đại diện** cho ba chủ đề, đều lấy từ `tbl_d_luat_yes_day_du.csv` (mức nền `yes` = 11,70%):

*Lịch sử liên hệ trước đó*
1. `poutcome=success → yes` (support 2,15%; confidence 64,65%; lift 5,53): khách mà chiến dịch trước đã thành công đăng ký lại với xác suất gần 65%, gấp hơn 5 lần mức chung — nhóm nên được ưu tiên gọi đầu tiên.
2. `housing=no & poutcome=success → yes` (1,61%; 69,95%; 5,98): trong nhóm trên, khách **không vay mua nhà** còn cao hơn (gần 70%) — luật có lift cao nhất.
3. `housing=no & loan=no & previous_group=≥3 → yes` (1,16%; 43,93%; 3,76): khách đã được liên hệ từ 3 lần trở lên ở các chiến dịch trước, không vay nhà và không vay cá nhân, đăng ký gấp ~3,8 lần mức chung.
4. `housing=no & pdays_group=>180 → yes` (1,24%; 40,56%; 3,47): khách được liên hệ lần gần nhất cách đây hơn 180 ngày và không vay nhà đăng ký ~40,6%.
5. `pdays_group=91-180 → yes` (1,49%; 27,41%; 2,34): chỉ riêng việc lần liên hệ trước cách 91–180 ngày đã nâng xác suất lên gấp ~2,3 lần.

*Tuổi và nghề nghiệp*

6. `age_group=60+ → yes` (1,35%; 33,72%; 2,88): người từ 60 tuổi đăng ký gấp ~2,9 lần mức chung.
7. `housing=no & job=retired → yes` (1,03%; 26,16%; 2,24): người đã nghỉ hưu không vay nhà đăng ký ~26,2%.
8. `age_group=18-29 & housing=no & marital=single → yes` (1,34%; 31,47%; 2,69): người trẻ, độc thân, không vay nhà đăng ký ~31,5% — nhóm trẻ là nhóm đăng ký cao thứ hai sau nhóm lớn tuổi.

*Tài chính và kênh liên hệ*

9. `balance_group=2001-5000 & contact=cellular & housing=no → yes` (1,31%; 28,94%; 2,47): khách có số dư khá (2 001–5 000), liên hệ qua di động và không vay nhà đăng ký ~28,9%.
10. `campaign_group=1 & contact=cellular & housing=no → yes` (3,12%; 26,95%; 2,30): luật có support lớn nhất trong danh sách; gọi **một lần** qua di động cho khách không vay nhà đã cho kết quả tốt, gợi ý không cần gọi lặp nhiều lần.

Nhận xét chung: `housing=no` (không vay mua nhà) xuất hiện trong phần lớn luật; riêng `housing=no` → `y=yes` có confidence 16,73%, lift 1,43, support 7,40% (tỷ lệ khách vừa không vay nhà vừa đăng ký) — tức là yếu tố nền làm "khuếch đại" các yếu tố khác.

**Hình 4.x** (`fig_d_02_scatter_support_confidence_yes.png`). *Nhận xét:* Các luật có support cao (từ 6% trở lên) đều có confidence thấp (khoảng 12–22%) và lift gần 1; ngược lại hai luật có lift cao nhất (khoảng 5,5–6) có confidence 65–70% nhưng support chỉ khoảng 1,6–2,2%. Đây là đánh đổi giữa luật "phổ biến" và luật "đặc trưng".
**Hình 4.x** (`fig_d_03_top_luat_theo_lift.png`). *Nhận xét:* Luật có lift cao nhất đều chứa poutcome=success; các luật còn lại xoay quanh housing=no kết hợp với lịch sử liên hệ trước (previous_group, pdays_group), nên top 10 chủ yếu mô tả cùng một chủ đề..

**Đối chiếu với luật y=no** (`tbl_d_luat_no_top10.csv`). Vì `no` chiếm ~88% nên luật `→ y=no` có confidence rất cao (92–94%) nhưng lift tối đa về lý thuyết chỉ ≈ 1/0,883 ≈ 1,13; thực tế lift lớn nhất là **1,07** (so với **5,98** của luật `y=yes`). Các nhóm ít đăng ký nhất: gọi từ 6 lần trở lên trong một chiến dịch (`campaign_group=≥6`, confidence no 94,14%), khách có nợ quá hạn (`default=yes`, 94,13%), và khách liên hệ vào tháng 5 (`month=may`, 93,32%, support lớn nhất 28,54%). Điều này cho thấy các luật `→ y=no` ít giá trị phân biệt, còn luật `→ y=yes` mới giúp chọn khách để gọi.

**Độ ổn định trên tập kiểm tra** (`tbl_d_luat_yes_train_vs_test.csv`): cả **10/10 luật top** còn lift > 1 trên tập kiểm tra 9 043 dòng; lift trên test dao động từ 2,84 (luật `age_group=60+`) đến 6,04 (luật `housing=no & poutcome=success`: 5,98 trên train và 6,04 trên test). Các luật vì vậy ổn định, không chỉ là trùng hợp trên tập huấn luyện.

## 4.3.4 Tương quan thuộc tính với nhãn

Với từng thuộc tính phân loại nhóm tính: (i) **lift theo giá trị** = P(yes | giá trị) / P(yes); (ii) kiểm định **χ²** về tính độc lập với `y`; (iii) **Cramér's V** ∈ [0, 1] (có hiệu chỉnh Bergsma) để đo độ mạnh. Vì mẫu lớn nên p-value của χ² gần như luôn nhỏ; do đó nhóm so sánh các thuộc tính bằng V (V < 0,1: yếu; 0,1–0,3: vừa; > 0,3: mạnh), không so bằng p-value.

**Bảng 4.x — χ² và Cramér's V** (`tbl_d_chi2_cramers_v.csv`; mọi p-value < 0,05 trừ `contact`)

| Thuộc tính | n | χ² | V | Mức |
|---|---|---|---|---|
| poutcome | 6 579* | 1 474,99 | 0,473 | mạnh* |
| month | 36 168 | 2 395,21 | 0,257 | vừa |
| pdays_group | 36 168 | 1 157,93 | 0,179 | vừa |
| previous_group | 36 168 | 1 005,83 | 0,167 | vừa |
| age_group | 36 168 | 938,89 | 0,161 | vừa |
| housing | 36 168 | 703,15 | 0,139 | vừa |
| job | 35 934 | 687,04 | 0,137 | vừa |
| balance_group | 36 168 | 344,41 | 0,097 | yếu |
| campaign_group | 36 168 | 269,64 | 0,086 | yếu |
| education | 34 686 | 174,40 | 0,071 | yếu |
| marital | 36 168 | 168,00 | 0,068 | yếu |
| loan | 36 168 | 160,06 | 0,066 | yếu |
| default | 36 168 | 21,64 | 0,024 | yếu |
| day_group | 36 168 | 18,45 | 0,021 | yếu |
| contact | 25 782 | 1,34 (p = 0,247) | 0,004 | yếu, không có ý nghĩa thống kê |

\* Các dòng `unknown` bị bỏ khỏi từng phép tính nên `n` khác nhau. `poutcome` chỉ còn 6 579 khách đã từng được liên hệ trước đó, nên V = 0,473 không so sánh công bằng với các thuộc tính có đủ ~36 000 dòng.

**Bảng 4.x — Giá trị có lift cao/thấp nhất** (`tbl_d_lift_theo_gia_tri.csv`, chỉ xét giá trị có ≥ 100 khách)

| Nhóm đăng ký nhiều (lift cao) | Tỷ lệ yes | Lift | Nhóm đăng ký ít (lift thấp) | Tỷ lệ yes | Lift |
|---|---|---|---|---|---|
| poutcome=success (1 205 khách) | 64,6% | 5,53 | campaign ≥ 6 (3 483) | 5,9% | 0,50 |
| month=mar (391) | 50,9% | 4,35 | default=yes (647) | 5,9% | 0,50 |
| month=dec (178) | 47,2% | 4,03 | month=may (11 062) | 6,7% | 0,57 |
| month=sep (451) | 45,2% | 3,87 | balance ≤ 0 (5 810) | 6,8% | 0,58 |
| month=oct (592) | 43,8% | 3,74 | loan=yes (5 813) | 6,8% | 0,58 |
| pdays 1–90 ngày (584) | 35,3% | 3,02 | job=blue-collar (7 830) | 7,3% | 0,62 |
| age 60+ (1 447) | 33,7% | 2,88 | housing=yes (20 182) | 7,7% | 0,66 |
| job=student (758) | 28,9% | 2,47 | job=housemaid (1 013) | 8,4% | 0,72 |

**Hình 4.x** (`fig_d_04_cramers_v_thuoc_tinh_voi_y.png`). *Nhận xét:* Thuộc tính liên hệ mạnh nhất với nhãn là kết quả chiến dịch trước (`poutcome`), sau đó là tháng liên hệ (V = 0,257), khoảng cách ngày từ lần liên hệ trước (`pdays_group`), số lần liên hệ trước (`previous_group`) và tuổi. Thuộc tính gần như không liên quan: `contact` (V = 0,004; p = 0,247), `day_group`, `default`. Kết quả chiến dịch trước và tháng liên hệ liên quan mạnh nhất vì chiến dịch được thực hiện theo từng đợt và khách đã từng đăng ký có xu hướng đăng ký lại. Kênh liên hệ (contact) hầu như không phân biệt được khách đăng ký, nên không nên dùng riêng nó để chọn khách.

Ma trận tương quan giữa các biến số do thành viên B trình bày ở mục 4.2.

## 4.3.5 Nhận xét và liên hệ nghiệp vụ

**Trả lời câu hỏi phân tích 1 (nhóm khách nào đăng ký cao).** Theo tuổi: người từ 60 tuổi (33,7%, lift 2,88) và 18–29 tuổi (17,5%, lift 1,50); theo nghề: sinh viên (28,9%, lift 2,47) và người nghỉ hưu (23,0%, lift 1,96); khách làm công nhân (`blue-collar`, 7,3%) và người vay nhà (7,7%) đăng ký ít. Về học vấn, nhóm đại học (`tertiary`) đăng ký 14,9% (lift 1,27) — liên hệ yếu (V = 0,071).

**Trả lời câu hỏi phân tích 2 (kênh, tháng, số lần gọi).** Về kênh: gọi qua di động (`cellular`) 14,8% so với `telephone` 13,9%, nhưng `contact` không có ý nghĩa thống kê khi xét riêng (V = 0,004); kênh chỉ đáng kể khi kết hợp với yếu tố khác (luật 9, 10). Về tháng: các tháng 3, 9, 10, 12 có tỷ lệ đăng ký 44–51% nhưng ít khách; tháng 5 có nhiều khách nhất (11 062) nhưng chỉ 6,7% đăng ký. Về số lần gọi: gọi từ 6 lần trở lên trong một chiến dịch chỉ đạt 5,9% (lift 0,50), còn gọi một lần đạt 14,6% (lift 1,25) — **gọi lặp nhiều lần không hiệu quả**.

**Gợi ý nghiệp vụ.** (1) Ưu tiên gọi lại nhóm đã từng đăng ký ở chiến dịch trước (`poutcome=success`) và nhóm được liên hệ từ 3 lần trở lên ở các đợt trước nhưng đã cách xa; (2) tập trung vào người cao tuổi/nghỉ hưu, sinh viên, người không vay nhà; (3) hạn chế gọi một khách quá 5 lần trong một chiến dịch.

**Hạn chế.** (a) Luật chỉ mô tả mối liên hệ, không khẳng định quan hệ nhân quả (ví dụ chiến dịch tập trung vào một số tháng nhất định). (b) Với `min_support = 0,01`, các nhóm hiếm nhưng đăng ký rất cao (ví dụ `month=mar`: 391 khách, 50,9%; `job=student`) không xuất hiện thành luật vì support của `{nhóm, y=yes}` dưới 1%; các nhóm này chỉ thể hiện ở bảng lift theo giá trị. (c) Nhiều luật top là biến thể của cùng một chủ đề (lịch sử liên hệ) nên phải chọn luật đại diện. (d) Dữ liệu của một ngân hàng ở Bồ Đào Nha, chia train/test một lần (seed 42).
