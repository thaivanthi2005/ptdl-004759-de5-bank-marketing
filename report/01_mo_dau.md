<!-- Owner: A | File này chỉ chủ sở hữu được sửa. Xem report/README.md -->

# Chương 1 — Mở đầu

## 1.1 Bối cảnh

Ngân hàng bán lẻ cần huy động vốn ổn định thông qua sản phẩm **tiền gửi có kỳ hạn (term deposit)**. Một trong các kênh hiệu quả là **tiếp thị qua điện thoại**: nhân viên gọi khách hàng để giới thiệu sản phẩm, thuyết phục và ghi nhận khách có đăng ký hay không. Vì mỗi cuộc gọi tốn chi phí (thời gian nhân viên, cước liên lạc) và khách hàng thường từ chối, ngân hàng cần hiểu rõ **khách hàng nào có khả năng đăng ký cao** để ưu tiên nguồn lực.

Bộ dữ liệu công khai **UCI Bank Marketing** (Moro et al., 2014) ghi lại các cuộc gọi tiếp thị của một ngân hàng bán lẻ tại Bồ Đào Nha trong giai đoạn 2008–2010. Bản chính `bank-full.csv` gồm **45.211 bản ghi**, **16 thuộc tính đầu vào + nhãn `y`**:
- Thông tin nhân khẩu – tài chính của khách hàng: `age`, `job`, `marital`, `education`, `default`, `balance`, `housing`, `loan`.
- Thông tin liên hệ trong chiến dịch: `contact`, `day`, `month`, `duration`, `campaign`, `pdays`, `previous`, `poutcome`.
- Nhãn mục tiêu `y`: `yes` nếu khách đăng ký tiền gửi có kỳ hạn, `no` nếu không.

Nhãn `y` **mất cân bằng**: chỉ 5.289/45.211 bản ghi (≈11,7%) là `yes`, còn lại 39.922 bản ghi `no`. Trong đó `duration` (thời lượng cuộc gọi) chỉ được biết **sau khi cuộc gọi kết thúc**, nên không được dùng để dự đoán trước khi gọi. Bản mở rộng `bank-additional-full.csv` (41.188 bản ghi, 20 thuộc tính đầu vào + `y`) bổ sung `day_of_week` và 5 biến vĩ mô nhưng không có `balance`, `day` — được dùng cho nội dung mở rộng 1 (so sánh hai phiên bản dữ liệu).

## 1.2 Người dùng kết quả

| Người dùng | Nhu cầu chính | Sản phẩm phân tích đáp ứng |
|---|---|---|
| Ban quản lý khối bán lẻ / bộ phận tiếp thị | Phân bổ ngân sách và nhân lực gọi điện vào nhóm khách hàng tiềm năng; giảm cuộc gọi lãng phí | Mô tả chân dung khách hàng, luật kết hợp dễ diễn giải, xếp hạng/ngưỡng dự đoán, mô tả cụm khách hàng |
| Nhân viên tư vấn / quản lý chiến dịch | Biết đặc điểm nào gắn với đăng ký để điều chỉnh kịch bản tư vấn | Quy tắc nghiệp vụ từ cây quyết định/luật kết hợp, bảng tỷ lệ đăng ký theo nhóm |
| Nhóm phân tích dữ liệu của ngân hàng | Quy trình tái lập được từ dữ liệu thô đến kết quả | Repo mã nguồn, notebook, bảng/hình, báo cáo và slide |

## 1.3 Mục tiêu phân tích

**Mục tiêu tổng quát:** khai thác dữ liệu Bank Marketing để mô tả đặc điểm khách hàng, phát hiện các tổ hợp đặc điểm và quy luật liên quan đến việc đăng ký tiền gửi có kỳ hạn, từ đó hỗ trợ ra quyết định tiếp thị và đề xuất phân khúc khách hàng.

**Mục tiêu cụ thể:**
1. Kiểm tra chất lượng dữ liệu, làm sạch, xử lý giá trị `unknown`, chuẩn hóa/chuyển hóa và lưu dữ liệu sạch phục vụ các bước sau.
2. Trực quan hóa phân bố, so sánh nhóm và tương quan giữa các thuộc tính với nhãn `y`.
3. Khai phá luật kết hợp (Apriori/FP-growth) và đánh giá tương quan giữa các thuộc tính phân loại với việc đăng ký.
4. Xây dựng, điều chỉnh tham số và so sánh ít nhất 3 mô hình phân lớp để dự đoán khách hàng tiềm năng; chọn ngưỡng quyết định phù hợp.
5. Phân cụm khách hàng bằng K-means theo đặc điểm nhân khẩu – tài chính và mô tả tỷ lệ đăng ký của từng cụm.
6. Đánh giá mô hình bằng các độ đo phù hợp với lớp `yes`, phân tích lỗi và thử điều chỉnh.
7. Thực hiện nội dung mở rộng 1: chạy lại quy trình trên `bank-additional-full.csv` và so sánh với `bank-full.csv`.

## 1.4 Câu hỏi phân tích

1. **Nhóm khách hàng (phân cụm theo nhân khẩu – tài chính):** Khách hàng có thể được chia thành những nhóm nào theo `age`, `balance`, `job`, `marital`, `education`, `default`, `housing`, `loan`? Nhóm nào có tỷ lệ đăng ký tiền gửi có kỳ hạn cao nhất và đặc điểm của nhóm đó là gì?
2. **Luật kết hợp và tương quan:** Những tổ hợp đặc điểm nào (luật kết hợp) và thuộc tính phân loại nào có liên hệ mạnh nhất với việc khách hàng đăng ký (`y = yes`)? Các luật này khác gì so với nhóm không đăng ký (`y = no`)?
3. **Mô hình phân lớp:** Mô hình phân lớp nào (Logistic Regression, Decision Tree, Random Forest…) dự đoán tốt nhất khách hàng sẽ đăng ký theo precision, recall, F1 lớp `yes` và PR-AUC? Ngưỡng quyết định nào cân bằng giữa bỏ sót khách hàng tiềm năng và gọi nhầm? Kết quả tốt hơn gọi ngẫu nhiên/gọi tất cả ở mức nào?
4. **Mở rộng 1 — so sánh hai phiên bản dữ liệu:** Khi dùng `bank-additional-full.csv` (có `day_of_week` và 5 biến vĩ mô, không có `balance`, `day`) thay cho `bank-full.csv`, kết quả phân tích/mô hình thay đổi như thế nào và khác biệt schema ảnh hưởng gì đến so sánh?

## 1.5 Phạm vi và giới hạn

**Phạm vi:**
- Dữ liệu chính: `bank-full.csv` — 45.211 bản ghi, 16 thuộc tính đầu vào + nhãn `y` (17 cột), giai đoạn 2008–2010.
- Dữ liệu cho mở rộng 1: `bank-additional-full.csv` — 41.188 bản ghi, 20 thuộc tính đầu vào + `y` (21 cột).
- Các khối phân tích: tiền xử lý & EDA, luật kết hợp & tương quan, phân lớp & phân tích lỗi, phân cụm K-means, đánh giá/ca kiểm thử; chỉ làm **1 nội dung mở rộng** (mở rộng 1).
- Công cụ: Python với NumPy, Pandas, Matplotlib, scikit-learn, mlxtend, statsmodels, NetworkX, pyarrow (không dùng thêm thư viện ngoài danh sách đã thống nhất nếu chưa hỏi giảng viên).

**Giới hạn:**
- Dữ liệu là một ngân hàng bán lẻ tại Bồ Đào Nha giai đoạn 2008–2010, không đại diện cho thị trường hiện tại hay mọi ngân hàng.
- `duration` không được đưa vào mô hình/luật kết hợp/phân cụm vì chỉ biết sau cuộc gọi (rò rỉ thông tin).
- Nhãn `yes` chỉ chiếm ≈11,7% nên phải dùng độ đo phù hợp lớp thiểu số (precision, recall, F1, PR-AUC), không lấy accuracy làm độ đo chính.
- `unknown` được xem là giá trị thiếu và phải so sánh ít nhất 2 cách xử lý; `pdays = -1` nghĩa là chưa từng liên hệ, không phải thiếu.
- Dữ liệu thiếu các biến tài chính chi tiết (thu nhập, lịch sử tín dụng, quan hệ với ngân hàng) và thông tin cạnh tranh; kết quả mang tính khám phá, cần kiểm chứng thêm trước khi triển khai thực tế.
