# Map Rubric R3 — 7 tiêu chí / 20 hạng mục (tổng 10, nhóm 8,5 + cá nhân 1,5)

> Đối chiếu từ `KTHP_DeBai_BaoCaoChuyenDe_004759.pdf` (mục Hạng mục chấm điểm).
> Cột "Minh chứng trong repo" để M1 cập nhật `[ ]` → `[x]` khi có sản phẩm thật.

| Hạng mục | Điểm | Chấm theo | Khối / nội dung | Người chính | Minh chứng trong repo | Trạng thái |
|---|---|---|---|---|---|---|
| **1. Cơ sở lý thuyết, quy trình phân tích dữ liệu (5%)** | 0,5 | Nhóm | | | | |
| 1.1 Xác định bài toán, người dùng, câu hỏi phân tích; liên hệ quy trình phân tích với đề tài và giải thích lý do chọn cách tiếp cận | 0,5 | Nhóm | A | M1 | `report/01_mo_dau.md`, `03_thiet_ke_so_bo.md`, Phụ lục A | [ ] |
| **2. Thu thập, tiền xử lý và lưu trữ dữ liệu (10%)** | 1,0 | Nhóm | | | | |
| 2.1 Nguồn dữ liệu, từ điển dữ liệu, thống kê mô tả, phân loại thuộc tính | 0,25 | Nhóm | A, B | M2 | `report/02_yeu_cau_va_du_lieu.md`, `data/processed/data_dictionary.csv` | [ ] |
| 2.2 Làm sạch dữ liệu (thiếu, ngoại lai, trùng lặp, không nhất quán), có số liệu trước và sau | 0,5 | Nhóm | B | M2 | `01_preprocess.ipynb`, `report/04a_tien_xu_ly.md` | [ ] |
| 2.3 Tích hợp, chuyển hóa, giảm chiều; lưu dữ liệu sạch đúng định dạng | 0,25 | Nhóm | B | M2 | `data/processed/bank_clean_v1.parquet`, `src/preprocess.py`, `report/04a_tien_xu_ly.md` | [ ] |
| **3. Trực quan hóa dữ liệu (20%)** | 2,0 | Nhóm | | | | |
| 3.1 Biểu đồ phân bố và so sánh theo nhóm, theo thời gian | 0,5 | Nhóm | C | M2 | `02_eda.ipynb`, `outputs/figures/fig_c_*` | [ ] |
| 3.2 Biểu đồ quan hệ và tương quan giữa các thuộc tính; trực quan hóa luật kết hợp | 0,5 | Nhóm | C, D | M2, M5 | heatmap tương quan; scatter support–confidence (`fig_d_*`/`fig_g_*`) | [ ] |
| 3.3 Trực quan hóa kết quả mô hình: ma trận nhầm lẫn, cụm, dự báo hoặc đồ thị | 0,5 | Nhóm | C, E, F | M4, M1 | confusion matrix, elbow/silhouette/PCA 2D (`fig_e_*`, `fig_f_*`) | [ ] |
| 3.4 Chọn đúng loại biểu đồ; đủ tiêu đề, nhãn trục, đơn vị, chú giải; có nhận xét rút ra từ mỗi hình | 0,5 | Nhóm | C | M2 + mỗi chủ hình | `report/04b_truc_quan_hoa.md` + nhận xét từng hình | [ ] |
| **4. Cài đặt các mô hình học máy phù hợp (20%)** | 2,0 | Nhóm | | | | |
| 4.1 Khối D: tập mục thường xuyên và luật kết hợp bằng Apriori hoặc FP-growth | 0,5 | Nhóm | D | M5 | `03_rules.ipynb`, `src/rules.py`, `report/04c_luat_ket_hop.md` | [ ] |
| 4.2 Khối E: các mô hình phân lớp và dự đoán | 0,5 | Nhóm | E | M4 | `04_classification.ipynb`, `src/models.py`, `report/04d_phan_lop.md` | [ ] |
| 4.3 Khối F: phân cụm, chuỗi thời gian hoặc đồ thị | 0,5 | Nhóm | F | M1 | `05_clustering.ipynb`, `src/clustering.py`, `report/04e_phan_cum.md` | [ ] |
| 4.4 Tổ chức dữ liệu huấn luyện (chia tập, tránh rò rỉ dữ liệu) và điều chỉnh tham số mô hình | 0,5 | Nhóm | B, E | M2, M4 | Pipeline fit train; `split` cố định; CV tuning; `docs/contracts.md` | [ ] |
| **5. Phân tích dữ liệu và đánh giá độ chính xác (15%)** | 1,5 | Nhóm | | | | |
| 5.1 Bảng ca kiểm thử: dữ liệu kiểm thử, kết quả mong đợi, kết quả thực tế | 0,5 | Nhóm | G | M5 | `src/evaluate.py`, Phụ lục D | [ ] |
| 5.2 Độ đo phù hợp và bảng so sánh các mô hình | 0,5 | Nhóm | G | M5 | `06_evaluation.ipynb`, `report/05a_kiem_thu_danh_gia.md` | [ ] |
| 5.3 Phân tích lỗi; đề xuất và thử điều chỉnh để cải thiện độ chính xác; trả lời các câu hỏi phân tích | 0,5 | Nhóm | G, A | M4, M1 | `04b_error_analysis.ipynb`, `report/05b_phan_tich_loi.md`, `06_ket_luan.md` | [ ] |
| **6. Quản lý dự án, phối hợp nhóm và trách nhiệm cá nhân (15%)** | 1,5 | Nhóm + cá nhân | | | | |
| 6.1 Kế hoạch, phân công, nhật ký tiến độ, quản lý rủi ro | 0,75 | Nhóm | H | M1 | `docs/team.md`, `docs/plan_4_nguoi.md`, `docs/log/`, `docs/progress/`, `docs/risk_register.md`, Phụ lục B | [ ] |
| 6.2 Đóng góp cá nhân có minh chứng: phần việc, sản phẩm, lịch sử mã nguồn, bảng tự đánh giá được nhóm xác nhận | 0,75 | Cá nhân | H | cả nhóm | commit/PR/Issue theo tài khoản GitHub; `docs/qa/`, `docs/ai_usage/`; Phụ lục C có xác nhận | [ ] |
| **7. Báo cáo thuyết minh, trình bày/demo và vấn đáp (15%)** | 1,5 | Nhóm + cá nhân | | | | |
| 7.1 Báo cáo thuyết minh đầy đủ, cấu trúc logic, có trích dẫn nguồn | 0,5 | Nhóm | A–H | M1 + cả nhóm | `report/` → DOCX + PDF; appendices/tài liệu tham khảo | [ ] |
| 7.2 Trình bày rõ ràng và demo chạy được trong buổi báo cáo | 0,25 | Nhóm | H | M1 + cả nhóm | `slides/` 10–12 slide; demo chạy lại từ raw | [ ] |
| 7.3 Vấn đáp: trả lời chính xác, thể hiện hiểu biết và vai trò thực hiện | 0,75 | Cá nhân | H | từng người | `docs/qa/` (5 câu phần mình + câu chung); mock vấn đáp | [ ] |
| **Tổng** | **10,0** | **Nhóm 8,5 + cá nhân 1,5** | | | | |

## Ghi chú khi vấn đáp (đề bài)

- Mỗi sinh viên trả lời **ít nhất 2 câu**: 1 câu về phần việc mình phụ trách + 1 câu về phần chung của nhóm.
- Mỗi thành viên phải giải thích được mã nguồn và kết quả thuộc phần mình; demo phải chạy được.
- Điểm bài = điểm nhóm + điểm cá nhân (ví dụ 7,25/8,5 + 1,25/1,5 = 8,5).
