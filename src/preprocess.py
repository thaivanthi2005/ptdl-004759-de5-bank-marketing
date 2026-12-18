"""Tiền xử lý dữ liệu — Owner: M2 (khối B).

Hợp đồng chi tiết: docs/contracts.md
- Chỉ trả về ColumnTransformer CHƯA fit; mọi phép fit (imputer, scaler, encoder)
  phải nằm trong pipeline và chỉ fit trên tập train.
- KHÔNG dùng duration.
- "unknown" được xử lý theo strategy:
    * "keep_unknown": giữ "unknown" như một category riêng
    * "mode_train": thay bằng mode tính trên tập train (học trong transformer)
"""

from __future__ import annotations

from sklearn.compose import ColumnTransformer

from src.config import PREPROCESS_STRATEGIES


def get_preprocessor(strategy: str = "keep_unknown") -> ColumnTransformer:
    """Trả về ColumnTransformer chưa fit cho bài toán Bank Marketing.

    Parameters
    ----------
    strategy : str
        Một trong PREPROCESS_STRATEGIES: "keep_unknown" hoặc "mode_train".

    Returns
    -------
    sklearn.compose.ColumnTransformer
        Chưa fit. Không chứa duration trong danh sách đặc trưng.
    """
    # TODO(M2): triển khai theo docs/contracts.md + notebooks/01_preprocess.ipynb
    raise NotImplementedError(
        "M2 triển khai get_preprocessor(); xem docs/contracts.md. "
        f"Strategy hợp lệ: {PREPROCESS_STRATEGIES}"
    )
