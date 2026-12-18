# Kế hoạch 4 tuần — nhóm 4 người (Đề 5)

> Bản rút gọn từ `Phan_cong_nhiem_vu_De5.pdf` điều chỉnh cho nhóm 4 người (bỏ vai M3, bỏ mở rộng 2; chỉ làm **1 nội dung mở rộng: mở rộng 1 — so sánh hai phiên bản dữ liệu**).
> Đề bài gốc: `KTHP_DeBai_BaoCaoChuyenDe_004759.pdf` (để ngoài repo, thư mục cha).

## Phân vai nhanh

| Vai | Khối | Chương báo cáo | Notebook / code |
|---|---|---|---|
| M1 | A, F, H | 1, 3, 6, 7 + mục phân cụm Ch4; format báo cáo, slide, zip | `05_clustering.ipynb`, `clustering.py`, `config.py` |
| M2 | B, C, mở rộng 1 | 2 + mục tiền xử lý & trực quan Ch4 | `01_preprocess`, `02_eda`, `08_ext_versions`, `preprocess.py`, `viz.py` |
| M4 | E + phân tích lỗi | mục phân lớp Ch4 + `05b_phan_tich_loi.md` | `04_classification`, `04b_error_analysis`, `models.py` |
| M5 | D, G | mục luật kết hợp Ch4 + tổng hợp Chương 5 + Phụ lục D | `03_rules`, `06_evaluation`, `rules.py`, `evaluate.py` |

## Tuần 1 — Mốc 1: chốt đề, dữ liệu, hợp đồng

| Việc | Người | Sản phẩm |
|---|---|---|
| Khởi tạo repo, config, contracts, mock, branch, Issues/Milestones | M1 | repo + `docs/` + `src/config.py` |
| Phụ lục A (đăng ký nhóm, đề tài, ≥3 câu hỏi), Phụ lục B (kế hoạch, rủi ro) | M1 | `report/appendices/phu_luc_A.md`, `phu_luc_B.md` |
| Khảo sát dữ liệu, chốt schema, `data_dictionary` v0 | M2 | `data/processed/data_dictionary.csv` (draft) |
| `get_preprocessor` contract + `viz.py` style chạy với mock | M2 | `src/preprocess.py`, `src/viz.py` |
| Skeleton model + đọc hiểu contract `pred_*.csv` | M4 | `04_classification.ipynb` (khung) |
| Skeleton rules/evaluate trên dữ liệu thô/mock | M5 | `03_rules.ipynb`, `06_evaluation.ipynb` (khung) |

**Cuối tuần 1:** nộp Phụ lục A, B; config + API/mock freeze; mọi người có branch + task rõ ràng.

## Tuần 2 — Mốc 2: B, C, D

| Việc | Người | Sản phẩm / deadline |
|---|---|---|
| `bank_clean_v1.parquet` + data dictionary + bảng trước/sau; so sánh ≥2 cách xử lý `unknown` bằng CV trên train | M2 | **đầu tuần 2** (v1); notebook `01_preprocess` |
| EDA ≥6–7 hình (tỷ lệ đăng ký theo nghề/học vấn/tháng/kênh; phân bố tuổi, số dư theo nhãn; heatmap tương quan) | M2 | `02_eda.ipynb` + hình `outputs/figures/` |
| Chuẩn bị dữ liệu `bank-additional-full` (mapping schema, làm sạch/EDA riêng) cho mở rộng 1 | M2 | nửa cuối tuần 2 (không chờ model M4) |
| E: ≥3 mô hình, tuning CV phân tầng, xử lý mất cân bằng, threshold bằng CV; **baseline xong cuối tuần 2** | M4 | `04_classification.ipynb`, `pred_*.csv` baseline |
| D: transaction `thuộc_tính=giá_trị` + `y`, Apriori/FP-growth, luật RHS `y=yes` lift > 1, so sánh `y=no`, lift/χ²/Cramér's V, diễn giải 8–10 luật | M5 | `03_rules.ipynb`, `src/rules.py` |
| Khung Chương 3 + bắt đầu F trên v1; viết Chương 1 | M1 | `report/01_*`, `03_*` (nháp), `05_clustering` |
| Gửi M1 3–5 dòng thuật toán/độ đo của khối mình | M2, M4, M5 | cuối ngày 3–4 tuần 2 |

**Nộp:** Báo cáo tiến độ 1 (1–2 trang) + notebook B, C, D.

## Tuần 3 — Mốc 3: E, F, G, mở rộng 1

| Việc | Người | Sản phẩm / deadline |
|---|---|---|
| Chốt model/threshold, `pred_final.csv`, phân tích lỗi FN/FP, thử điều chỉnh trên CV, viết `05b_phan_tich_loi.md` | M4 | **`pred_final.csv` đầu tuần 3**; `04b_error_analysis.ipynb`; md cuối ngày 3 tuần 3 |
| G: precision/recall/F1 lớp yes, PR-AUC, ma trận nhầm lẫn, so sánh mô hình + gọi ngẫu nhiên/gọi tất cả, bảng ca kiểm thử tự động | M5 | `06_evaluation.ipynb`, `evaluate.py`, Phụ lục D |
| F: k-means, elbow + silhouette, mô tả cụm kèm tỷ lệ đăng ký, PCA 2D chỉ để vẽ | M1 | `05_clustering.ipynb`, `src/clustering.py` |
| Mở rộng 1: chạy lại pipeline M4 trên `bank-additional-full`, so sánh 2 phiên bản (cùng tập đặc trưng chung hoặc nêu rõ khác biệt) | M2 | `08_ext_versions.ipynb` |
| Tổng hợp Chương 5, đặt `05b` của M4 vào đúng mục, viết `05a_*` | M5 | `05a_kiem_thu_danh_gia.md` + Chương 5 nháp |
| Viết mục Ch4 của mình + trả lời từng câu hỏi phân tích cho Chương 6 | cả nhóm | file `.md` của mình |
| Tổng hợp Chương 3, Chương 6, Chương 7, Phụ lục C; ghép nháp báo cáo | M1 | `report/` nháp |

**Nộp:** Báo cáo tiến độ 2 (1–2 trang) + bản nháp báo cáo.

## Tuần 4 — Hoàn thiện

| Việc | Người | Deadline |
|---|---|---|
| Chốt code, không thêm feature mới | cả nhóm | ngày 2 tuần 4 |
| Format báo cáo, đánh số hình/bảng, xuất DOCX + PDF 20–30 trang (không kể phụ lục) | M1 | trước ngày nộp 1–2 ngày |
| Slide 10–12 (mỗi người ~2 phút, 2 slide phần mình), gửi M1 ghép | cả nhóm → M1 | đầu tuần 4 |
| Chạy lại toàn bộ từ raw (tốt nhất máy khác/Colab), pytest, kiểm tra zip | M1 + chủ file | ngày 2–3 tuần 4 |
| Tập thuyết trình 2 lần + mock vấn đáp (5 câu phần mình + câu chung) | cả nhóm | trước buổi thi |
| Zip `Lớp_Nhóm_De5.zip`: báo cáo PDF+DOCX, mã nguồn, dữ liệu sạch + từ điển, slide, hồ sơ nhóm (A–D, log, risk, tự đánh giá) | M1 | trước buổi báo cáo 2 ngày |

## Checklist sản phẩm nộp

- [ ] Báo cáo thuyết minh PDF + DOCX (20–30 trang A4 không kể phụ lục, Times New Roman 13, giãn dòng 1,3)
- [ ] Mã nguồn `.ipynb`/`.py` chạy lại được từ dữ liệu gốc; README + requirements
- [ ] Dữ liệu sạch `bank_clean_v1.parquet` + `data_dictionary.csv`; link/checksum dữ liệu gốc
- [ ] Slide 10–12 (PDF/PPTX)
- [ ] Hồ sơ nhóm: Phụ lục A, B, C, D; nhật ký tiến độ hằng tuần; bảng rủi ro; tự đánh giá đóng góp có xác nhận
- [ ] Tên file nén: `Lớp_Nhóm_De5.zip`

## Nhắc nhanh điểm dễ mất điểm

- Không đưa `duration` vào mô hình/luật/cụm.
- `unknown` là thiếu (so sánh ≥2 cách xử lý); `pdays = -1` không phải thiếu.
- Nhãn yes ~11,7%: dùng CV phân tầng, chỉ cân bằng lớp trên train, không lấy accuracy làm độ đo chính.
- Scaler/encoder/imputer/resampling chỉ fit trên train; test chỉ chấm một lần cuối.
- Bảng ca kiểm thử (Phụ lục D) và phân tích lỗi + thử điều chỉnh được chấm riêng ở rubric mục 5.
- Rubric 6.2: mỗi người commit bằng tài khoản mình, hiểu cả pipeline để vấn đáp.
