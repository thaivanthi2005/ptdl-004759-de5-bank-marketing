# Đề 5 — Dự đoán khách hàng gửi tiết kiệm từ chiến dịch tiếp thị ngân hàng

**Học phần:** Phân tích và trực quan hóa dữ liệu (004759) · KTHP báo cáo chuyên đề
**Dữ liệu:** UCI Bank Marketing (`bank-full.csv` là bản chính; `bank-additional-full.csv` cho mở rộng 1)
**Nhóm:** 4 người · **Mở rộng:** 1 nội dung (mở rộng 1 — so sánh hai phiên bản dữ liệu)

> Repo này là **bộ khung làm việc chung**. Mỗi người chỉ làm phần mình sở hữu, không làm thay nhau.
> Hợp đồng dữ liệu/API nằm ở [`docs/contracts.md`](docs/contracts.md) — đọc trước khi code.

---

## 1. Phân vai 4 người

> Nhóm 4 người bỏ vai M3 theo kế hoạch gốc; giữ mã **M1, M2, M4, M5** cho khớp file phân công cũ.
> M2 kiêm phần EDA + `src/viz.py`; mỗi chủ khối tự vẽ hình kết quả của khối mình; M1 lo định dạng/báo cáo/slide/zip.
> Chi tiết + tên/MSSV xem [`docs/team.md`](docs/team.md); nhiệm vụ cụ thể xem [`docs/phan_cong.md`](docs/phan_cong.md).

| Vai | Phụ trách | Khối | File / thư mục sở hữu | Nhánh cố định (1 người 1 nhánh) |
|---|---|---|---|---|
| **M1** — Nhóm trưởng | Bối cảnh, quy trình, phân cụm, quản lý nhóm, báo cáo/slide/zip | A, F, H | `src/config.py`, `src/clustering.py`, `notebooks/05_clustering.ipynb`, `report/` (format), `slides/`, `docs/` | `feat/a-problem` |
| **M2** — Dữ liệu & Trực quan hóa | Tiền xử lý, EDA, mở rộng 1 | B, C, ext1 | `src/preprocess.py`, `src/viz.py`, `notebooks/01_preprocess.ipynb`, `02_eda.ipynb`, `08_ext_versions.ipynb`, `data/processed/` | `feat/b-preprocess` |
| **M4** — Mô hình | Phân lớp, tuning, phân tích lỗi | E + G (lỗi) | `src/models.py`, `notebooks/04_classification.ipynb`, `04b_error_analysis.ipynb`, `outputs/predictions/` | `feat/e-classification` |
| **M5** — Luật & Đánh giá | Luật kết hợp, tương quan, độ đo, ca kiểm thử | D, G | `src/rules.py`, `src/evaluate.py`, `notebooks/03_rules.ipynb`, `06_evaluation.ipynb`, `report/appendices/phu_luc_D.md` | `feat/d-rules` |

**Làm song song — không ai phải chờ ai:**
- Base đã có sẵn `src/config.py`, hợp đồng `docs/contracts.md`, mock data `data/sample/` và notebook skeleton: cả 4 người bắt đầu code ngay trên nhánh của mình.
- M1 làm A + F + báo cáo/slide; M2 làm B (`get_preprocessor` + mock, PR sớm) → C (EDA) → ext1; M4 làm E + phân tích lỗi trên mock, nối `bank_clean_v1` khi M2 merge; M5 làm D + G trên mock/`pred_mock.csv`, nối `pred_final.csv` khi M4 merge.
- Ai xong đầu việc nhỏ nào mở PR nhỏ ngay đầu việc đó vào `develop`; người khác `git fetch origin && git merge origin/develop` để lấy tiếp, không chờ cả khối.
- Chi tiết: [`docs/phan_cong.md`](docs/phan_cong.md).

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
├─ docs/                # contracts.md, team.md, phan_cong.md, git_workflow.md, log/, qa/, ai_usage/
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
2. **4 nhánh cố định — mỗi người 1 nhánh** (`feat/a-problem`, `feat/b-preprocess`, `feat/e-classification`, `feat/d-rules`). Chỉ commit/push trên nhánh của mình; **không tạo thêm nhánh, không xóa nhánh**, không push thẳng `main`/`develop`.
3. **PR nhỏ — xong đầu việc nào mở PR ngay đầu việc đó**, có reviewer vòng tròn approve. Không gom nhiều đầu việc vào 1 PR to.
4. Trước khi PR: `git fetch origin && git merge origin/develop`; sau khi merge: tiếp tục làm trên nhánh của mình (không xóa nhánh) và đồng bộ `origin/develop`. Không force push.
5. **Không đổi chữ ký API/contract** đang có (`get_preprocessor`, `viz.py`, `pred_*.csv`, `row_id`…). Muốn đổi: Issue + tag cả nhóm + M1 đồng ý; ưu tiên chỉ thêm, không phá code cũ.
6. **KHÔNG dùng `duration`** trong mô hình, luật kết hợp, phân cụm. `unknown` là thiếu; `pdays = -1` là chưa liên hệ (không phải thiếu).
7. Không commit raw data, file DOCX/PPTX, output rác; xóa output notebook trước khi commit (M1 chạy lại toàn bộ khi chốt báo cáo).
8. Mọi hình lưu theo quy ước `outputs/figures/fig_<block>_<nn>_<desc>.png`; bảng `outputs/tables/tbl_<block>_<desc>.csv`.
9. Ghi nhật ký vào `docs/log/<Vai>.md`; ghi dùng AI vào `docs/ai_usage/<Vai>.md`; soạn Q&A vào `docs/qa/<Vai>.md`.
10. Commit nhỏ, thông điệp rõ: `feat(B): ...`, `fix(D): ...`, `docs(report): ...`; đặt đúng `user.name` / `user.email` GitHub của mình.

Chi tiết Git: [`docs/git_workflow.md`](docs/git_workflow.md).
Phân công nhiệm vụ: [`docs/phan_cong.md`](docs/phan_cong.md).
Hợp đồng dữ liệu/API: [`docs/contracts.md`](docs/contracts.md).
Checklist đối chiếu đề bài: [`docs/submission_checklist.md`](docs/submission_checklist.md).
Map Rubric R3: [`docs/rubric_mapping.md`](docs/rubric_mapping.md).

---

## 5. Những gì đã có sẵn trong bộ khung này

- Repo git với nhánh `main`, `develop` và 4 nhánh cố định cho 4 người (mỗi người 1 nhánh, không tạo thêm).
- `src/config.py` lõi + stub có docstring cho từng module (`preprocess`, `viz`, `models`, `rules`, `evaluate`, `clustering`).
- `src/viz.py` đã có `apply_style()`, `figure_path()`, `save_figure()` dùng chung.
- Raw data + checksum + script tải lại; mock data 300 dòng đúng schema; `pred_mock.csv`.
- Notebook skeleton có sẵn đường dẫn import `src.config`.
- Template báo cáo từng chương, Phụ lục A–D, log/QA/AI usage, risk register, PR/Issue template.
- `scripts/verify_setup.py` và smoke test `tests/test_setup.py`.

**Chưa làm (để dành cho đúng người):** nội dung nghiệp vụ từng khối, `bank_clean` thật, mô hình, luật, cụm, báo cáo, slide. Đó là việc của M1, M2, M4, M5 theo phân vai.
