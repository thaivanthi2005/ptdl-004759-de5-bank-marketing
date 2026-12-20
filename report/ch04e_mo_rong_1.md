# Mở rộng 1. So sánh hai phiên bản dữ liệu UCI Bank Marketing

*(Phần phụ trách: Thành viên B — nhánh `feat/b-preprocess` · Mã nguồn: `scripts/run_08_ext_versions.py`, `notebooks/08_ext_versions.ipynb`)*

## 1. Khác biệt schema và tổng quan chất lượng

Hai phiên bản có **15 cột chung**. Bảng sau tóm tắt những khác biệt quan trọng nhất:

| Tiêu chí | `bank-full.csv` (chính) | `bank-additional-full.csv` (mở rộng) |
|---|---:|---:|
| Số bản ghi | 45.211 | 41.188 |
| Số thuộc tính đầu vào (gồm `duration`) | 16 | 20 |
| Số thuộc tính đầu vào (bỏ `duration`) | 15 | 19 |
| Dòng trùng lặp hoàn toàn | 0 | **12** |
| Tổng số ô `'unknown'` | **52.124** | 12.718 |
| Tỷ lệ nhãn `y = yes` | **11,70%** | **11,27%** |
| Mã `'chưa từng liên hệ'` của `pdays` | `-1` | **`999`** |
| Cột chỉ có ở phiên bản này | `balance`, `day` | `day_of_week` + **5 biến kinh tế vĩ mô** (`emp.var.rate`, `cons.price.idx`, `cons.conf.idx`, `euribor3m`, `nr.employed`) |

## 2. So sánh hiệu năng 3 mô hình phân lớp (KHÔNG chứa `duration`)

Cùng một quy trình tiền xử lý (`keep_unknown`, `StandardScaler`, `OneHotEncoder`), cùng 3 mô hình (`LogisticRegression`, `DecisionTree max_depth=4`, `RandomForest`), cùng `StratifiedKFold 5-fold` trên tập train và chấm một lần trên tập test 80/20 (`seed=42`):

| Phiên bản | Mô hình | CV PR-AUC | Test PR-AUC | Test F1 (`yes`) | Test Precision | Test Recall | Test ROC-AUC |
|---|---|---:|---:|---:|---:|---:|---:|
| `bank-full.csv` | LogisticRegression | 0,3985 | 0,4093 | 0,3732 | 0,2662 | 0,6238 | 0,7722 |
| `bank-full.csv` | DecisionTree (`d=4`) | 0,2937 | 0,2996 | 0,3446 | 0,2459 | 0,5756 | 0,7226 |
| `bank-full.csv` | RandomForest | 0,4300 | 0,4396 | 0,4341 | 0,3359 | 0,6134 | 0,7979 |
| **`bank-additional-full.csv`** | **LogisticRegression** | **0,4438** | **0,4600** | **0,4689** | **0,3679** | **0,6466** | **0,8009** |
| **`bank-additional-full.csv`** | **DecisionTree (`d=4`)** | **0,3950** | **0,4112** | **0,4759** | **0,3872** | **0,6175** | **0,7844** |
| **`bank-additional-full.csv`** | **RandomForest** | **0,4641** | **0,4877** | **0,5002** | **0,4118** | **0,6369** | **0,8135** |

![So sánh hiệu năng 3 mô hình trên 2 phiên bản](../outputs/figures/fig_ext1_01_versions_model_comparison.png)
*Hình M1.1. Mọi mô hình trên `bank-additional-full.csv` đều tăng mạnh cả PR-AUC (+0,048 đến +0,112) lẫn F1 (+0,066 đến +0,131) so với `bank-full.csv`.*

![Top 12 đặc trưng quan trọng của RandomForest trên additional](../outputs/figures/fig_ext1_02_additional_macro_importance.png)
*Hình M1.2. Các biến kinh tế vĩ mô (đỏ cam: `nr.employed`, `euribor3m`, `emp.var.rate`, `cons.conf.idx`) chiếm các vị trí cao nhất về độ quan trọng Gini.*

## 3. Kết luận rút ra
Trong bối cảnh ngân hàng bán lẻ, **thời điểm kinh tế vĩ mô** (lãi suất liên ngân hàng `euribor3m`, chỉ số việc làm `nr.employed`, biến động việc làm `emp.var.rate`, niềm tin tiêu dùng `cons.conf.idx`) ảnh hưởng mạnh hơn nhiều so với chỉ riêng thông tin cá nhân/số dư tài khoản. Đây là cơ sở thực tiễn để ngân hàng kết hợp dữ liệu CRM với dữ liệu vĩ mô khi lập kế hoạch chiến dịch tiếp thị.
