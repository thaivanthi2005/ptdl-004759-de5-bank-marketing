"""Mô hình phân lớp — Owner: M4 (khối E + phân tích lỗi).

Hợp đồng chi tiết: docs/contracts.md
- Mỗi mô hình là một Pipeline(preprocessor, classifier); KHÔNG có duration.
- Tuning bằng StratifiedKFold trên train; không tuning/threshold trên test.
- Xuất dự đoán vào outputs/predictions/pred_<model>.csv và pred_final.csv
  với các cột: row_id, y_true, y_pred, y_proba.
"""

# TODO(M4): triển khai build model, tuning, threshold, xuất predictions theo hợp đồng.
