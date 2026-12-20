# Khai báo sử dụng công cụ AI — Thành viên B (`feat/b-preprocess`)

Tuân thủ quy định về liêm chính học thuật (trang 15 đề bài), dưới đây là khai báo việc sử dụng công cụ AI trong phần việc của Thành viên B:

| Thời điểm | Công cụ AI | Mục đích sử dụng | Phạm vi kiểm tra lại của sinh viên |
|---|---|---|---|
| Tuần 2–4 | Trợ lý AI (Antigravity / Gemini) | Gợi ý cấu trúc module `src/preprocess.py`, `src/viz.py`, kiểm tra lỗi tương thích Pandas 3.x (`StringDtype`), hỗ trợ sinh bản nháp notebook, định dạng biểu đồ Matplotlib và biên tập Markdown báo cáo từ kết quả chạy thực tế. | Sinh viên tự chạy lại toàn bộ mã nguồn (`scripts/run_01_preprocess.py`, `run_02_eda.py`, `run_08_ext_versions.py`), kiểm tra kết quả `pytest`, đối chiếu từng con số/hình ảnh với dữ liệu gốc UCI Bank Marketing và chịu trách nhiệm giải thích khi vấn đáp. |
