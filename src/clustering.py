"""Phân cụm khách hàng bằng K-means — Owner: M1 (khối F).

Hợp đồng chi tiết: docs/contracts.md
- Đặc trưng nhân khẩu + tài chính: age, balance, job, marital, education, default,
  housing, loan (chuẩn hóa + one-hot). KHÔNG đưa y và duration vào phân cụm.
- Chọn k bằng khuỷu tay + silhouette (silhouette tính trên mẫu con).
- Mô tả từng cụm kèm tỷ lệ đăng ký (chỉ dùng y để mô tả cụm).
"""

# TODO(M1): triển khai theo docs/contracts.md + notebooks/05_clustering.ipynb
