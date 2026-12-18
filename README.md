# Đề 5 — Dự đoán khách hàng gửi tiết kiệm từ chiến dịch tiếp thị ngân hàng

**Học phần:** Phân tích và trực quan hóa dữ liệu (004759) · KTHP báo cáo chuyên đề
**Dữ liệu:** UCI Bank Marketing (`bank-full.csv` là bản chính; `bank-additional-full.csv` cho mở rộng 1)
**Nhóm:** 4 người · **Thời gian:** 4 tuần · **Mở rộng:** 1 nội dung (mở rộng 1 — so sánh hai phiên bản dữ liệu)

> Repo này là **bộ khung làm việc chung**. Mỗi người chỉ làm phần mình sở hữu, không làm thay nhau.
> Hợp đồng dữ liệu/API nằm ở [`docs/contracts.md`](docs/contracts.md) — đọc trước khi code.

---

## 1. Phân vai 4 người

> Nhóm 4 người bỏ vai M3 theo kế hoạch gốc; giữ mã **M4, M5** cho khớp file phân công cũ.
> M2 kiêm phần EDA + `src/viz.py`; mỗi chủ khối tự vẽ hình kết quả của khối mình; M1 lo định dạng/báo cáo/slide/zip.
> Chi tiết + tên/MSSV xem [`docs/team.md`](docs/team.md).

| Vai | Phụ trách | Khối | File / thư mục sở hữu | Nhánh đầu tiên |
|---|---|---|---|---|
| **M1** — Nhóm trưởng | Bối cảnh, quy trình, phân cụm, quản lý nhóm, báo cáo/slide/zip | A, F, H | `src/config.py`, `src/clustering.py`, `notebooks/05_clustering.ipynb`, `report/` (format), `slides/`, `docs/` | `feat/a-problem` |
| **M2** — Dữ liệu & Trực quan hóa | Tiền xử lý, EDA, mở rộng 1 | B, C, ext1 | `src/preprocess.py`, `src/viz.py`, `notebooks/01_preprocess.ipynb`, `02_eda.ipynb`, `08_ext_versions.ipynb`, `data/processed/` | `feat/b-preprocess` |
| **M4** — Mô hình | Phân lớp, tuning, phân tích lỗi | E + G (lỗi) | `src/models.py`, `notebooks/04_classification.ipynb`, `04b_error_analysis.ipynb`, `outputs/predictions/` | `feat/e-classification` |
| **M5** — Luật & Đánh giá | Luật kết hợp, tương quan, độ đo, ca kiểm thử | D, G | `src/rules.py`, `src/evaluate.py`, `notebooks/03_rules.ipynb`, `06_evaluation.ipynb`, `report/appendices/phu_luc_D.md` | `feat/d-rules` |

**Mốc bàn giao để không ai phải chờ ai:**
- Tuần 1: nộp **Phiếu đăng ký (Phụ lục A)** cho giảng viên (nhóm 4 người → làm 1 nội dung mở rộng); cuối tuần 1 nộp Phụ lục A, B; config + API/mock freeze.
- Đầu tuần 2: M2 giao `bank_clean_v1.parquet` + `data_dictionary.csv`.
- Cuối tuần 2: M4 có baseline; M3/M5/M2 dùng `pred_mock.csv`/baseline để code trước.
- Đầu tuần 3: M4 chốt `outputs/predictions/pred_final.csv`.
- Cuối tuần 3: mọi người xong file `.md` báo cáo; M5 tổng hợp Chương 5; M1 có bản nháp ghép.
- Tuần 4: chốt code ngày 2; zip nộp trước buổi báo cáo 2 ngày.

---

## 2. Cấu trúc repo

```text
bank-marketing/
├─ data/
│  ├─ raw/              # bank-full.csv, bank-additional-full.csv (KHÔNG commit; có README + script tải)
│  ├─ processed/        # bank_clean_v1.parquet, data_dictionary.csv (M2)
│  └─ sample/           # mock data + pred_mock.csv để code song song (commit)
├─ notebooks/
│  ├─ 01_preprocess.ipynb      (M2)      ├─ 04_classification.ipynb   (M4)
│  ├─ 02_eda.ipynb             (M2)      ├─ 04b_error_analysis.ipynb (M4)
│  ├─ 03_rules.ipynb           (M5)      ├─ 05_clustering.ipynb      (M1)
│  ├─ 06_evaluation.ipynb      (M5)      └─ 08_ext_versions.ipynb    (M2)
├─ src/                 # config, preprocess, viz, models, rules, evaluate, clustering
├─ scripts/             # download_data.py, make_mock_data.py, verify_setup.py
├─ tests/               # smoke test contract cơ bản (pytest)
├─ outputs/             # figures/, tables/, predictions/ (sinh từ code)
├─ report/              # mỗi người viết .md riêng; appendices/; README quy ước
├─ docs/                # contracts.md, team.md, git_workflow.md, plan_4_nguoi.md, log/, qa/, ai_usage/
├─ slides/              # M1 giữ file cuối (không commit pptx)
├─ requirements.txt
├─ README.md
└─ .github/             # CODEOWNERS, PR/Issue template
```

---

## 3. Bắt đầu nhanh

```powershell
# Tại thư mục gốc repo
python -m pip install -r requirements.txt
python scripts/verify_setup.py
```

- **Dữ liệu thô đã có sẵn** trong `data/raw/` trên máy này (không commit lên git).
  Nếu clone repo mới: chạy `python scripts/download_data.py` để tải + kiểm tra SHA-256.
- Mock data đã có trong `data/sample/`: `mock_bank_clean.csv`, `pred_mock.csv`.
- Tạo lại mock: `python scripts/make_mock_data.py` (cần có raw data).
- Chạy thử test contract: `pytest -q`.

### Thứ tự chạy notebook (khi ghép cuối)
`01_preprocess` → `02_eda` → `03_rules` → `04_classification` → `04b_error_analysis` → `05_clustering` → `06_evaluation` → `08_ext_versions`

---

## 4. Quy tắc vàng

1. **Mỗi file một chủ.** Không sửa file người khác; cần sửa thì mở Issue, chủ file sửa.
2. **Mỗi task một branch** rẽ từ `develop` mới nhất. Không push thẳng `main`/`develop`.
3. **PR nhỏ, xong task nào merge task đó**, có reviewer approve. Không để branch sống 4 tuần.
4. Trước khi PR: `git fetch origin && git rebase origin/develop`; sau khi merge: xóa branch, pull `develop`.
5. **Không đổi chữ ký API/contract** đang có (`get_preprocessor`, `viz.py`, `pred_*.csv`, `row_id`…). Muốn đổi: Issue + tag cả nhóm + M1 đồng ý; ưu tiên chỉ thêm, không phá code cũ.
6. **KHÔNG dùng `duration`** trong mô hình, luật kết hợp, phân cụm. `unknown` là thiếu; `pdays = -1` là chưa liên hệ (không phải thiếu).
7. Không commit raw data, file DOCX/PPTX, output rác; xóa output notebook trước khi commit (M1 chạy lại toàn bộ cuối tuần 4).
8. Mọi hình lưu theo quy ước `outputs/figures/fig_<block>_<nn>_<desc>.png`; bảng `outputs/tables/tbl_<block>_<desc>.csv`.
9. Ghi nhật ký tuần vào `docs/log/<Vai>.md`; ghi dùng AI vào `docs/ai_usage/<Vai>.md`; soạn Q&A vào `docs/qa/<Vai>.md`.
10. Commit nhỏ, thông điệp rõ: `feat(B): ...`, `fix(D): ...`, `docs(report): ...`; đặt đúng `user.name` / `user.email` GitHub của mình.

Chi tiết Git: [`docs/git_workflow.md`](docs/git_workflow.md).
Kế hoạch 4 tuần: [`docs/plan_4_nguoi.md`](docs/plan_4_nguoi.md).
Hợp đồng dữ liệu/API: [`docs/contracts.md`](docs/contracts.md).
Checklist đối chiếu đề bài: [`docs/submission_checklist.md`](docs/submission_checklist.md).
Map Rubric R3: [`docs/rubric_mapping.md`](docs/rubric_mapping.md).
Báo cáo tiến độ mốc 2/3: [`docs/progress/`](docs/progress/).

---

## 5. Những gì đã có sẵn trong bộ khung này

- Repo git với nhánh `main`, `develop` và 4 nhánh task đầu tiên cho 4 người.
- `src/config.py` lõi + stub có docstring cho từng module (`preprocess`, `viz`, `models`, `rules`, `evaluate`, `clustering`).
- `src/viz.py` đã có `apply_style()`, `figure_path()`, `save_figure()` dùng chung.
- Raw data + checksum + script tải lại; mock data 300 dòng đúng schema; `pred_mock.csv`.
- Notebook skeleton có sẵn đường dẫn import `src.config`.
- Template báo cáo từng chương, Phụ lục A–D, log/QA/AI usage, risk register, PR/Issue template.
- `scripts/verify_setup.py` và smoke test `tests/test_setup.py`.

**Chưa làm (để dành cho đúng người):** nội dung nghiệp vụ từng khối, `bank_clean` thật, mô hình, luật, cụm, báo cáo, slide. Đó là việc của M1–M4 theo phân vai.
