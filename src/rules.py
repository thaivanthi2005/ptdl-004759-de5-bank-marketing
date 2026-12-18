"""Luật kết hợp & tương quan — Owner: M5 (khối D).

Hợp đồng chi tiết: docs/contracts.md
- Mỗi khách hàng là một transaction gồm các cặp thuộc_tính=giá_trị (kèm y=yes/no).
- KHÔNG dùng duration.
- Rời rạc hóa các biến số (age_group, balance_group từ bank_clean; các biến khác tự chốt
  trong module này), chạy Apriori/FP-growth (mlxtend), lọc RHS y=yes với lift > 1,
  so sánh với luật y=no, kiểm tra lift/χ²/Cramér's V.
"""

# TODO(M5): triển khai theo docs/contracts.md + notebooks/03_rules.ipynb
