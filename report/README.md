# Báo cáo thuyết minh (report/)

## Quy ước chung

- Mỗi người viết phần của mình trong **file `.md` riêng** (đúng file được phân trong `docs/team.md` / `docs/contracts.md`). Không sửa file người khác.
- D tổng hợp nội dung Chương 5 từ `05a_kiem_thu_danh_gia.md` + `05b_phan_tich_loi.md`.
- A định dạng, đánh số hình/bảng, ghép DOCX/PDF cuối (Times New Roman 13, giãn dòng 1,3, A4, 20–30 trang không kể phụ lục).
- Mỗi hình/bảng trong bài phải: có số hiệu + chú thích, được nhắc trong văn bản, và với hình thì có 1 nhận xét ngay sau hình.
- Không chèn số liệu/hình bằng tay: mọi số liệu và hình lấy từ code trong repo; ghi rõ nguồn dữ liệu/tài liệu tham khảo.
- Khai báo công cụ AI: mỗi người ghi vào `docs/ai_usage/<A|B|C|D>.md`; A tổng hợp vào phụ lục báo cáo.
- Không commit DOCX/PPTX vào git (đã ignore); bản xuất để trong `report/export/` (cũng ignore) và đóng vào zip cuối.

## Cấu trúc file

| File | Người viết | Nội dung chính |
|---|---|---|
| `01_mo_dau.md` | A | Bối cảnh, người dùng, mục tiêu, câu hỏi phân tích, phạm vi (khối A) |
| `02_yeu_cau_va_du_lieu.md` | B | Yêu cầu phân tích, nguồn dữ liệu, từ điển dữ liệu, thống kê mô tả (A, B) |
| `03_thiet_ke_so_bo.md` | A tổng hợp | Sơ đồ quy trình, kế hoạch tiền xử lý, danh mục biểu đồ, thuật toán & độ đo kèm lý do |
| `04a_tien_xu_ly.md` | B | Làm sạch, trước/sau, xử lý unknown, chuyển hóa, giảm chiều (B) |
| `04b_truc_quan_hoa.md` | B | Các biểu đồ EDA + nhận xét (C) |
| `04c_luat_ket_hop.md` | D | Tập mục thường xuyên, luật kết hợp, tương quan (D — trọng tâm) |
| `04d_phan_lop.md` | C | Mô hình phân lớp, tuning, xử lý mất cân bằng, cây quyết định → quy tắc (E — trọng tâm) |
| `04e_phan_cum.md` | A | K-means, chọn k, mô tả cụm kèm tỷ lệ đăng ký (F) |
| `05a_kiem_thu_danh_gia.md` | D | Bảng ca kiểm thử, độ đo, so sánh mô hình, so với gọi ngẫu nhiên (G) |
| `05b_phan_tich_loi.md` | C | Phân tích FN/FP, đề xuất và thử điều chỉnh, trước/sau (G) |
| `06_ket_luan.md` | A | Trả lời từng câu hỏi phân tích, hạn chế, hướng phát triển |
| `07_quan_ly_nhom.md` | A | Kế hoạch, phân công, tiến độ, rủi ro, tự đánh giá đóng góp (H) |
| `appendices/phu_luc_A.md` | A | Phiếu đăng ký nhóm và đề tài |
| `appendices/phu_luc_B.md` | A | Kế hoạch, phân công và rủi ro |
| `appendices/phu_luc_C.md` | A | Bảng tự đánh giá đóng góp (có xác nhận) |
| `appendices/phu_luc_D.md` | D | Bảng ca kiểm thử |
| `appendices/tai_lieu_tham_khao_va_AI.md` | A tổng hợp | Tài liệu tham khảo, nguồn dữ liệu, khai báo công cụ AI |
