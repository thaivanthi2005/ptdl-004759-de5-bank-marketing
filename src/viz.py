"""Style và helper vẽ hình dùng chung — Owner: M2 (sau khi nhóm 4 người bỏ vai M3).

Nguyên tắc:
- Dùng Matplotlib thuần (không seaborn).
- Mọi hình lưu vào outputs/figures/ theo tên fig_<block>_<nn>_<desc>.png.
- Mỗi hình phải có tiêu đề, nhãn trục, đơn vị; chủ hình tự viết nhận xét trong báo cáo.
- Không đổi chữ ký các hàm đang có; chỉ thêm hàm mới.
"""

from __future__ import annotations

import re
from pathlib import Path

import matplotlib.pyplot as plt

from src.config import FIG_DPI, FIG_FORMAT, FIGURES_DIR


def apply_style() -> None:
    """Áp style thống nhất cho toàn nhóm (gọi đầu notebook / trước khi vẽ)."""
    plt.rcParams.update(
        {
            "figure.figsize": (8, 5),
            "figure.dpi": 100,
            "savefig.dpi": FIG_DPI,
            "font.size": 11,
            "axes.titlesize": 13,
            "axes.titleweight": "bold",
            "axes.labelsize": 11,
            "axes.grid": True,
            "grid.alpha": 0.3,
            "grid.linestyle": "--",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "legend.frameon": False,
        }
    )


def _slug(text: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "_", text.strip()).strip("_").lower()
    return slug or "chart"


def figure_path(block: str, index: int, desc: str) -> Path:
    """Tạo đường dẫn chuẩn: outputs/figures/fig_<block>_<nn>_<desc>.png."""
    return FIGURES_DIR / f"fig_{block.lower()}_{index:02d}_{_slug(desc)}.{FIG_FORMAT}"


def save_figure(fig: plt.Figure, filename: str, *, tight: bool = True) -> Path:
    """Lưu hình vào outputs/figures/ và trả về Path.

    filename phải bắt đầu bằng "fig_" và kết thúc bằng ".png" (đúng quy ước).
    """
    if not filename.startswith("fig_") or not filename.endswith(f".{FIG_FORMAT}"):
        raise ValueError(
            f"Tên hình phải có dạng fig_<block>_<nn>_<desc>.{FIG_FORMAT}, nhận được: {filename!r}"
        )
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    out = FIGURES_DIR / filename
    if tight:
        fig.tight_layout()
    fig.savefig(out, bbox_inches="tight")
    return out


# TODO(M2): thêm các hàm vẽ dùng chung khi cần, ví dụ:
# - plot_target_rate_by(...)
# - plot_distribution_by_target(...)
# - plot_confusion_matrix(...)
# - plot_model_comparison(...)
# - plot_rules_scatter(...)
# - plot_elbow_silhouette(...)
# Nhớ giữ đúng chữ ký đã ghi trong docs/contracts.md nếu đã có người gọi.
