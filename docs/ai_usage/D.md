# Khai báo công cụ AI — D (Phạm Minh Tuân)

> Ghi mỗi lần dùng AI: công cụ nào, dùng để làm gì (tra cứu / giải thích / gỡ lỗi), phần nào.
> A tổng hợp vào Phụ lục báo cáo. Mỗi thành viên vẫn phải tự giải thích mã nguồn/kết quả của mình.

| Ngày | Công cụ | Mục đích sử dụng | Phần việc / file liên quan | Tự kiểm chứng kết quả thế nào |
|---|---|---|---|---|
| 19/12/2026 | Claude (Anthropic) | Đọc đề/slide/repo, sinh khung mã nguồn, notebook, test và bản nháp tài liệu cho khối D; giải thích khái niệm support/confidence/lift, Cramér's V, precision/recall | `src/rules.py`, `src/evaluate.py`, `notebooks/03_rules.ipynb`, `06_evaluation.ipynb`, `tests/test_d_rules_evaluate.py`, `docs/qa/D.md`, khung `report/04c`, `05a`, Phụ lục D | `pytest -q` pass; đọc từng hàm và tự giải thích lại (docs/qa/D.md); chạy lại notebook bằng dữ liệu thật và đối chiếu số liệu — [chỉnh lại cho đúng việc bạn đã tự làm] |
