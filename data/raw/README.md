# Dữ liệu thô (data/raw)

> Thư mục này **không commit** file dữ liệu lên git (xem `.gitignore`).
> Trên máy hiện tại dữ liệu đã có sẵn. Khi clone repo mới, chạy:

```powershell
python scripts/download_data.py
```

Script tải file zip từ UCI, bóc đúng 4 file dưới đây và kiểm tra SHA-256.

## Nguồn

- Bộ dữ liệu: **Bank Marketing** — UCI Machine Learning Repository, ID 222
- Trang: https://archive.ics.uci.edu/dataset/222/bank+marketing
- File tải trực tiếp: https://archive.ics.uci.edu/static/public/222/bank+marketing.zip
- Trích dẫn: S. Moro, P. Cortez and P. Rita. A Data-Driven Approach to Predict the Success of Bank Telemarketing. *Decision Support Systems*, Elsevier, 62:22–31, 2014.

## File cần có

| File | Dòng | Cột | Dung lượng | SHA-256 |
|---|---|---|---|---|
| `bank-full.csv` | 45.211 | 17 (16 đặc trưng + `y`) | 4.610.348 bytes | `d1513ec63b385506f7cfce9f2c5caa9fe99e7ba4e8c3fa264b3aaf0f849ed32d` |
| `bank-additional-full.csv` | 41.188 | 21 (20 đặc trưng + `y`) | 5.834.924 bytes | `74adfc578bf77a7ff4bb1ba4a9f8709d9e3c6907342959c2c8416847e0afb4d8` |
| `bank-names.txt` | — | mô tả dữ liệu gốc | 3.864 bytes | `3899a77082573ed676a7dfce3765a5307915c7f11b1fe2f6f55fd3c5467c12f7` |
| `bank-additional-names.txt` | — | mô tả bản additional | 5.458 bytes | `10045462a4c026f858dffa159370c4270510230c1fc63c6c91ca51bba4b3df26` |

## Cách đọc

```python
import pandas as pd
df = pd.read_csv("data/raw/bank-full.csv", sep=";", encoding="utf-8")
```

## Đặc điểm quan trọng

### `bank-full.csv` (bản chính)
- 17 cột: `age, job, marital, education, default, balance, housing, loan, contact, day, month, duration, campaign, pdays, previous, poutcome, y`
- `y`: `no` = 39.922, `yes` = 5.289 (11,70%) → mất cân bằng.
- `duration`: **rò rỉ thông tin** (chỉ biết sau khi gọi xong) → KHÔNG dùng trong mô hình/luật/cụm.
- `unknown` (ở `job`, `marital`, `education`, `default`, `housing`, `loan`, `poutcome`): coi là giá trị thiếu, phải so sánh ≥2 cách xử lý.
- `pdays = -1`: khách chưa từng được liên hệ trước đó, **không phải thiếu**. Không xử lý ngoại lai IQR cho `pdays` như biến liên tục.
- `balance`: có thể âm hoặc bằng 0.
- Không có giá trị NaN theo nghĩa trống ô, nhưng có `"unknown"`.

### `bank-additional-full.csv` (mở rộng 1)
- 21 cột: `age, job, marital, education, default, housing, loan, contact, month, day_of_week, duration, campaign, pdays, previous, poutcome, emp.var.rate, cons.price.idx, cons.conf.idx, euribor3m, nr.employed, y`
- **Khác bản chính:** không có `balance` và `day`; thay bằng `day_of_week` + 5 biến vĩ mô (`emp.var.rate`, `cons.price.idx`, `cons.conf.idx`, `euribor3m`, `nr.employed`).
- `y`: `no` = 36.548, `yes` = 4.640 (11,27%).
- Vì schema khác, "chạy lại pipeline M4" cần adapter/mapping; không so sánh khập khiễng 2 bản khi đặc trưng khác nhau. Xem `docs/contracts.md` mục 1 và kế hoạch mở rộng 1.
