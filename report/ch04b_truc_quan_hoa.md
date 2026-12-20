# Chương 4 — Mục 4.2. Trực quan hóa dữ liệu khám phá (EDA — Khối C)

*(Phần phụ trách: Thành viên B — nhánh `feat/b-preprocess` · Mã nguồn: `src/viz.py`, `notebooks/02_eda.ipynb`)*

Tất cả biểu đồ trong toàn báo cáo sử dụng chung module `src/viz.py` (bảng màu thống nhất: xanh dương `#4C78A8` cho `no`, đỏ cam `#E45756` cho `yes`; lưới mờ, font nhất quán, đủ tiêu đề, nhãn trục, đơn vị, chú giải và 1 câu nhận xét). Riêng phần EDA của B cung cấp **9 biểu đồ thuộc 5 loại khác nhau** (vượt yêu cầu tối thiểu ≥ 8 biểu đồ, ≥ 4 loại).

## Bảng tổng hợp danh mục biểu đồ EDA (Khối C)

| STT | Tệp hình | Loại biểu đồ | Nội dung chính | Nhận xét ngắn (Insight) |
|---:|---|---|---|---|
| 1 | `fig_c_01_target_imbalance.png` | Bar chart | Phân bố nhãn mục tiêu `y` | Lớp `yes` chỉ chiếm **11,70%** (1:7,55), bắt buộc dùng PR-AUC/F1/Recall thay cho accuracy |
| 2 | `fig_c_02_rate_by_job.png` | Horizontal bar | Tỷ lệ đăng ký theo nghề nghiệp (`job`) | `student` (**28,7%**) và `retired` (**22,8%**) cao nhất; `blue-collar` (**7,3%**) thấp nhất dù đông nhất (9.732 người) |
| 3 | `fig_c_03_rate_by_education.png` | Bar chart | Tỷ lệ đăng ký theo học vấn (`education`) | Tăng đều theo trình độ: `primary` **8,6%** → `secondary` **10,6%** → `tertiary` **15,0%** |
| 4 | `fig_c_04_volume_and_rate_by_month.png` | Combo Bar + Line | Lượng gọi & tỷ lệ đăng ký theo tháng | Nghịch lý gọi nhiều (`may`: 13.766 cuộc) tỷ lệ chỉ **6,7%**; `mar/dec/sep/oct` ít gọi nhưng đạt **43,8–52,0%** |
| 5 | `fig_c_05_rate_by_contact_poutcome.png` | Side-by-side Bar | Tỷ lệ đăng ký theo `contact` và `poutcome` | `cellular` (**14,9%**) gấp ~3,6 lần `unknown` (**4,1%**); `poutcome=success` áp đảo (**64,7%**) |
| 6 | `fig_c_06_age_distribution_by_y.png` | Histogram density | Phân bố độ tuổi (`age`) theo nhãn `y` | Hai đầu phân bố — trẻ (`<30`) và lớn tuổi (`≥60`) — có mật độ `yes` vượt trội |
| 7 | `fig_c_07_balance_symlog_by_y.png` | Histogram (`symlog`) + Boxplot | Phân bố số dư (`balance`) theo nhãn `y` | Dùng thang `symlog` do có số âm/0; trung vị nhóm `yes` cao hơn rõ rệt so với nhóm `no` |
| 8 | `fig_c_08_correlation_heatmap.png` | Heatmap | Ma trận tương quan Pearson các biến số | `duration` có `r = 0,3945` với `y` (chứng minh rò rỉ thông tin nếu đưa vào mô hình) |
| 9 | `fig_c_09_rate_by_campaign.png` | Line chart (area) | Tỷ lệ đăng ký theo số lần gọi (`campaign`) | Gọi 1 lần đạt **14,6%**, gọi ≥5 lần tụt dưới **7,9%**, gọi ≥10 lần chỉ còn **4,2%** |

## Trình bày chi tiết từng biểu đồ

![Phân bố nhãn mục tiêu y](../outputs/figures/fig_c_01_target_imbalance.png)
*Hình 4.4 (`fig_c_01_target_imbalance.png`): Tỷ lệ `no` (88,30%, n=39.922) áp đảo `yes` (11,70%, n=5.289).*

![Tỷ lệ đăng ký theo nghề nghiệp](../outputs/figures/fig_c_02_rate_by_job.png)
*Hình 4.5 (`fig_c_02_rate_by_job.png`): Hai phân khúc nổi bật nhất là sinh viên (`student`, 28,68%) và hưu trí (`retired`, 22,79%).*

![Tỷ lệ đăng ký theo học vấn](../outputs/figures/fig_c_03_rate_by_education.png)
*Hình 4.6 (`fig_c_03_rate_by_education.png`): Nhóm học vấn cao (`tertiary`) đạt 15,01%, cao gần gấp đôi nhóm tiểu học (`primary`, 8,63%).*

![Khối lượng liên hệ và tỷ lệ đăng ký theo tháng](../outputs/figures/fig_c_04_volume_and_rate_by_month.png)
*Hình 4.7 (`fig_c_04_volume_and_rate_by_month.png`): Sự lệch pha rõ giữa mùa cao điểm gọi (tháng 5–8) và mùa chuyển đổi cao (tháng 3, 9, 10, 12).*

![Tỷ lệ đăng ký theo contact và poutcome](../outputs/figures/fig_c_05_rate_by_contact_poutcome.png)
*Hình 4.8 (`fig_c_05_rate_by_contact_poutcome.png`): Kênh liên hệ di động và lịch sử chiến dịch trước thành công là hai tín hiệu mạnh nhất trước khi gọi.*

![Phân bố tuổi theo nhãn y](../outputs/figures/fig_c_06_age_distribution_by_y.png)
*Hình 4.9 (`fig_c_06_age_distribution_by_y.png`): Phân bố độ tuổi có xu hướng hai đỉnh đối với lớp `yes` (trẻ và lớn tuổi).*

![Phân bố số dư theo nhãn y](../outputs/figures/fig_c_07_balance_symlog_by_y.png)
*Hình 4.10 (`fig_c_07_balance_symlog_by_y.png`): Dùng thang `symlog` giữ nguyên thông tin số dư âm (thấu chi) và số dư bằng 0.*

![Ma trận tương quan Pearson](../outputs/figures/fig_c_08_correlation_heatmap.png)
*Hình 4.11 (`fig_c_08_correlation_heatmap.png`): `duration` (`r = 0,3945`) là minh chứng trực quan rõ nhất vì sao phải loại khỏi mọi mô hình; `was_contacted_before` có tương quan `r = 0,1673` với `y`, cao hơn cả `pdays` gốc (`0,1036`).*

![Tỷ lệ đăng ký theo số lần gọi campaign](../outputs/figures/fig_c_09_rate_by_campaign.png)
*Hình 4.12 (`fig_c_09_rate_by_campaign.png`): Hiệu suất gọi giảm dần đều (diminishing returns) theo số lần gọi lặp lại trong cùng chiến dịch.*

## Gợi ý nghiệp vụ rút ra từ EDA cho bộ phận Tiếp thị
1. Ưu tiên gọi phân khúc **`student`, `retired`, `unemployed`, `management`** có học vấn **`tertiary`**.
2. Ưu tiên tệp khách có **`poutcome = success`** (tỷ lệ chốt ~64,7%) và liên hệ qua **`cellular`**.
3. **Giới hạn tần suất gọi** (nên ≤ 3–4 lần/chiến dịch) vì từ lần thứ 5 trở đi tỷ lệ chuyển đổi tụt xuống dưới 8%.
4. **Phân bổ lại nguồn lực theo mùa**: giảm tải gọi dàn trải trong tháng 5 và tăng chất lượng chiến dịch vào các tháng có tỷ lệ chuyển đổi cao.
