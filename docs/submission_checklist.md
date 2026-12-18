# Checklist đối chiếu yêu cầu đề bài (004759 — Đề 5, nhóm 4 người)

> Nguồn: `KTHP_DeBai_BaoCaoChuyenDe_004759.pdf` (để ở thư mục cha). M1 cập nhật trạng thái mỗi tuần.
> Ký hiệu: `[ ]` chưa làm — `[x]` đã có minh chứng.

## 0. Điều kiện nhóm & đăng ký

- [ ] Nhóm 3–5 sinh viên cùng lớp học phần; nhóm hiện tại: **4 người** → phải làm thêm **ít nhất 1 nội dung mở rộng** (đã chọn: mở rộng 1 — so sánh hai phiên bản dữ liệu).
- [ ] Nộp **Phiếu đăng ký (Phụ lục A)** cho giảng viên **trong tuần 1**: danh sách thành viên, đề tài, dữ liệu sử dụng, ít nhất 3 câu hỏi phân tích.
- [ ] Các nhóm cùng làm Đề 5 phải khác nhau về câu hỏi phân tích hoặc phạm vi dữ liệu (kiểm tra với giảng viên khi đăng ký).
- [ ] Sau tuần 1: chỉ đổi thành viên/đổi đề khi giảng viên đồng ý; dùng dữ liệu khác dữ liệu gợi ý phải được duyệt trước khi hết tuần 1.
- [ ] Đăng ký xong mới bắt đầu chốt phạm vi; lưu minh chứng đăng ký vào hồ sơ nhóm.

## 1. Năm sản phẩm phải nộp trong MỘT tệp nén

Tên tệp nén theo mẫu `Lớp_Nhóm_Đề`, ví dụ `D18CNPM1_Nhom03_De5.zip` (thay Lớp/Nhóm thật; giữ đúng `De5`).

| # | Sản phẩm | Yêu cầu bắt buộc | Nơi làm trong repo | Người chịu trách nhiệm | Trạng thái |
|---|---|---|---|---|---|
| 1 | **Báo cáo thuyết minh** | 20–30 trang A4 **không kể phụ lục**; **PDF + DOCX**; cấu trúc 7 chương: Mở đầu, Yêu cầu & dữ liệu, Thiết kế sơ bộ, Cài đặt, Kiểm thử & đánh giá, Kết luận, Quản lý nhóm; Tài liệu tham khảo + phụ lục. Times New Roman 13, giãn dòng 1,3; hình/bảng đánh số, có chú thích, được nhắc trong bài; ghi nguồn dữ liệu/tài liệu/mã nguồn; khai báo AI trong phụ lục | `report/*.md` → xuất `report/export/` (DOCX + PDF) | M1 format/tổng hợp; mỗi người viết phần mình; M5 tổng hợp Chương 5 | [ ] |
| 2 | **Mã nguồn** | Notebook hoặc chương trình Python **chạy lại được từ dữ liệu gốc đến kết quả cuối**; có **README hướng dẫn chạy** + **danh sách thư viện**; mọi số liệu/hình trong báo cáo phải sinh từ mã nguồn đã nộp | `notebooks/01→08`, `src/`, `scripts/`, `README.md`, `requirements.txt` | M1 chạy lại/chốt; mỗi người giữ file mình | [ ] |
| 3 | **Dữ liệu** | Dữ liệu đã làm sạch + **từ điển dữ liệu** (CSV/Parquet); dữ liệu gốc hoặc **liên kết tải** nếu tệp lớn | `data/processed/bank_clean_v1.parquet`, `data_dictionary.csv`; `data/raw/README.md` + `scripts/download_data.py` | M2 | [ ] |
| 4 | **Slide trình bày** | **10–12 slide**: bài toán, dữ liệu, kết quả chính, bài học rút ra, phân công; định dạng **PDF hoặc PPTX** | `slides/README.md` → `slides/export/` | M1 giữ file cuối; mỗi người gửi 2 slide phần mình | [ ] |
| 5 | **Hồ sơ làm việc nhóm** | Phiếu đăng ký (A), kế hoạch & phân công (B), **nhật ký tiến độ hằng tuần**, **bảng rủi ro**, **bảng tự đánh giá đóng góp có xác nhận của cả nhóm** (C); kèm Phụ lục D (ca kiểm thử) trong báo cáo | `report/appendices/phu_luc_A/B/C/D.md`; `docs/log/`, `docs/progress/`, `docs/risk_register.md` | M1 (A, B, C); M5 (D); cả nhóm xác nhận C | [ ] |

## 2. Tám khối nội dung bắt buộc A–H

| Khối | Yêu cầu tối thiểu theo đề | Nơi thể hiện | Người | Trạng thái |
|---|---|---|---|---|
| **A** | Bối cảnh, người dùng, ≥3 câu hỏi phân tích; chọn CRISP-DM/KDD/SEMMA và giải thích áp dụng | `report/01_mo_dau.md`, `03_thiet_ke_so_bo.md`, Phụ lục A | M1 | [ ] |
| **B** | Từ điển dữ liệu + thống kê mô tả; làm sạch (thiếu, ngoại lai, trùng lặp, không nhất quán) có **số liệu trước/sau**; ≥1 tích hợp/chuyển hóa (chuẩn hóa, rời rạc hóa, mã hóa); giảm chiều/chọn thuộc tính; lưu dữ liệu sạch ra tệp riêng | `notebooks/01_preprocess.ipynb`, `src/preprocess.py`, `data/processed/` | M2 | [ ] |
| **C** | ≥8 biểu đồ thuộc ≥4 loại (phân bố, quan hệ, so sánh nhóm/thời gian, kết quả mô hình); mỗi hình có tiêu đề, nhãn trục, đơn vị, 1 nhận xét | `notebooks/02_eda.ipynb` + hình từng khối trong `outputs/figures/`; `report/04b_truc_quan_hoa.md` | M2 chủ trì; mỗi chủ khối tự vẽ hình kết quả | [ ] |
| **D** | Apriori/FP-growth (mlxtend); luật có support, confidence, lift; diễn giải ≥5 luật (nhóm làm 8–10); phân tích tương quan giữa các thuộc tính | `notebooks/03_rules.ipynb`, `src/rules.py`, `report/04c_luat_ket_hop.md` | M5 | [ ] |
| **E** | ≥2 mô hình đã học ở Chương 4 (nhóm làm ≥3: LR, Decision Tree, Random Forest) cho cùng bài toán; chia train/test hợp lý; điều chỉnh ≥1 tham số và so sánh | `notebooks/04_classification.ipynb`, `src/models.py`, `report/04d_phan_lop.md` | M4 | [ ] |
| **F** | ≥1 kỹ thuật Chương 5 phù hợp; giải thích cách chọn tham số (số cụm k…); nhóm làm K-means + elbow/silhouette | `notebooks/05_clustering.ipynb`, `src/clustering.py`, `report/04e_phan_cum.md` | M1 | [ ] |
| **G** | Độ đo phù hợp từng kỹ thuật; **bảng ca kiểm thử** (dữ liệu kiểm thử, kết quả mong đợi, kết quả thực tế); phân tích lỗi và đề xuất điều chỉnh | `notebooks/04b_error_analysis.ipynb`, `06_evaluation.ipynb`, `src/evaluate.py`, Phụ lục D | M4 + M5 | [ ] |
| **H** | Kế hoạch, phân công, **nhật ký tiến độ hằng tuần**, bảng rủi ro, tự đánh giá đóng góp; báo cáo thuyết minh, slide, demo chạy được | `docs/`, `report/07_quan_ly_nhom.md`, `slides/`, repo | M1 + cả nhóm | [ ] |

## 3. Yêu cầu riêng Đề 5 (bắt buộc kiểm tra)

- [ ] Dữ liệu: `bank-full.csv` 45.211 bản ghi, 16 đặc trưng + `y`; `bank-additional-full.csv` 41.188 bản ghi, 20 đặc trưng (cho mở rộng 1).
- [ ] **B:** coi `unknown` là giá trị thiếu, so sánh **≥2 cách xử lý**; xử lý ngoại lai ở số dư và số lần liên hệ; rời rạc hóa tuổi và số dư; mã hóa phân loại; **KHÔNG đưa `duration` vào mô hình dự đoán**; kiểm tra mức mất cân bằng nhãn (~11,7% yes).
- [ ] **C:** tỷ lệ đăng ký theo nghề nghiệp, học vấn, tháng, kênh liên hệ; phân bố tuổi và số dư theo nhãn; bản đồ nhiệt tương quan; ma trận nhầm lẫn; biểu đồ so sánh các mô hình.
- [ ] **D (trọng tâm):** mỗi khách hàng → giao dịch các cặp `thuộc_tính=giá_trị`; Apriori/FP-growth; tìm luật vế phải `y=yes` với lift > 1 và so sánh luật `y=no`; tương quan thuộc tính phân loại với nhãn bằng lift hoặc χ².
- [ ] **E (trọng tâm):** ≥3 mô hình phân lớp; kiểm định chéo phân tầng; xử lý mất cân bằng (chỉ trên train); điều chỉnh tham số; diễn giải cây quyết định thành quy tắc nghiệp vụ.
- [ ] **F:** phân cụm khách hàng theo đặc điểm nhân khẩu và tài chính bằng K-means; mô tả từng cụm kèm tỷ lệ đăng ký.
- [ ] **G:** precision, recall, F1 lớp `yes` + ma trận nhầm lẫn; so sánh với cách gọi ngẫu nhiên; phân tích các ca dự đoán sai.
- [ ] **Mở rộng 1 (nhóm 4 người cần ≥1):** so sánh kết quả trên hai phiên bản dữ liệu `bank-full` vs `bank-additional-full`; nêu rõ khác biệt schema (`balance`, `day` vs `day_of_week` + 5 biến vĩ mô).

## 4. Tiến độ & minh chứng mốc

| Mốc | Thời hạn | Việc cần hoàn thành | Sản phẩm nộp | Template |
|---|---|---|---|---|
| 1 | Hết tuần 1 | Lập nhóm, chọn đề, khảo sát dữ liệu, câu hỏi phân tích, kế hoạch & phân công | **Phụ lục A; Phụ lục B + bảng rủi ro** | `report/appendices/phu_luc_A.md`, `phu_luc_B.md`, `docs/risk_register.md` |
| 2 | Hết tuần 2 | Khối B, C, D | **Báo cáo tiến độ 1 (1–2 trang) + notebook** | `docs/progress/bao_cao_tien_do_1.md` |
| 3 | Hết tuần 3 | Khối E, F, G | **Báo cáo tiến độ 2 (1–2 trang) + bản nháp báo cáo** | `docs/progress/bao_cao_tien_do_2.md` |
| 4 | Trước buổi báo cáo 2 ngày | Hoàn thiện báo cáo, mã nguồn, slide; chạy thử demo | **Tệp nén sản phẩm cuối** | checklist mục 1 |
| 5 | Buổi thi kết thúc học phần | Trình bày + demo 10 phút; vấn đáp 5–10 phút | Cả nhóm có mặt; mỗi thành viên trình bày phần mình | — |

> Hai báo cáo tiến độ là minh chứng chấm tiêu chí quản lý dự án và phối hợp nhóm (rubric 6.1). Nhớ nộp đúng hạn và lưu bản trong zip cuối.

## 5. Quy định khác cần nhớ

- [ ] **Liêm chính học thuật:** ghi rõ nguồn dữ liệu, tài liệu, mã nguồn tham khảo.
- [ ] **Công cụ AI:** được dùng để tra cứu, giải thích, gỡ lỗi; phải khai báo công cụ + mục đích trong phụ lục; mỗi thành viên phải giải thích được mã nguồn/kết quả phần mình khi vấn đáp.
- [ ] **Dữ liệu:** chỉ dùng dữ liệu công khai hoặc có quyền sử dụng; không dùng dữ liệu cá nhân chưa ẩn danh (UCI Bank Marketing là dữ liệu công khai).
- [ ] **Nộp muộn:** chỉ được nhận khi có lý do chính đáng và giảng viên đồng ý trước.
- [ ] **Vắng buổi báo cáo:** xử lý theo quy chế thi của Trường.
- [ ] **Phân công trình bày:** mỗi thành viên trình bày ít nhất 2 câu vấn đáp (1 câu phần mình + 1 câu phần chung); demo chạy được.

## 6. Rubric R3 — nơi đối chiếu điểm

Xem bảng map chi tiết 7 tiêu chí / 20 hạng mục con ở [`docs/rubric_mapping.md`](rubric_mapping.md).
