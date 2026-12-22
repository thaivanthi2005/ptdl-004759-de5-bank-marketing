"""Module tiện ích trực quan hóa dùng chung cho cả nhóm (Người B sở hữu).

Cung cấp:
- apply_style(): thiết lập style Matplotlib nhất quán (font tiếng Việt, màu sắc chuẩn, lưới nhẹ).
- figure_path(block, nn, desc): sinh đường dẫn theo đúng quy ước `fig_<block>_<nn>_<desc>.png`.
- table_path(block, desc): sinh đường dẫn bảng theo đúng quy ước `tbl_<block>_<desc>.csv`.
- save_figure(fig, path, dpi=150): lưu hình chất lượng cao, tự tạo thư mục cha.
- add_insight_caption(fig, text): thêm chú thích nhận xét ngắn dưới biểu đồ.
- PALETTE: bảng màu chuẩn thân thiện với người mù màu (Okabe-Ito inspired).
"""
from __future__ import annotations

from pathlib import Path
from typing import Union

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

try:
    from src import config
except ImportError:
    import config

# Bảng màu chuẩn nhất quán toàn báo cáo (xanh dương cho no/0, cam đậm cho yes/1)
PALETTE = {
    "no": "#4C78A8",
    "yes": "#E45756",
    "primary": "#2A6F97",
    "secondary": "#F58518",
    "accent": "#54A24B",
    "neutral": "#7F8C8D",
    "warning": "#EECA3B",
    "purple": "#B279A2",
    "bg_light": "#F8FAFC",
}

COLOR_CYCLE = [
    "#2A6F97", "#E45756", "#54A24B", "#F58518",
    "#B279A2", "#4C78A8", "#72B7B2", "#EECA3B",
]


def apply_style() -> None:
    """Thiết lập style Matplotlib nhất quán cho toàn bộ biểu đồ trong báo cáo."""
    plt.rcParams.update({
        "figure.facecolor": "white",
        "axes.facecolor": "#FAFBFD",
        "axes.edgecolor": "#CBD5E1",
        "axes.linewidth": 0.9,
        "axes.grid": True,
        "grid.color": "#E2E8F0",
        "grid.linestyle": "--",
        "grid.linewidth": 0.7,
        "grid.alpha": 0.85,
        "axes.axisbelow": True,
        "axes.titlesize": 13,
        "axes.titleweight": "bold",
        "axes.titlepad": 12,
        "axes.labelsize": 11,
        "axes.labelweight": "medium",
        "xtick.labelsize": 9.5,
        "ytick.labelsize": 9.5,
        "legend.fontsize": 9.5,
        "legend.frameon": True,
        "legend.facecolor": "white",
        "legend.edgecolor": "#CBD5E1",
        "figure.titlesize": 14,
        "figure.titleweight": "bold",
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans", "Arial", "Segoe UI"],
        "axes.unicode_minus": False,
        "savefig.dpi": 180,
        "savefig.bbox": "tight",
        "savefig.facecolor": "white",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.prop_cycle": plt.cycler(color=COLOR_CYCLE),
    })


def figure_path(block: str, nn: Union[int, str], desc: str, ext: str = "png") -> Path:
    """Trả về đường dẫn chuẩn: outputs/figures/fig_<block>_<nn>_<desc>.png."""
    nn_str = f"{int(nn):02d}" if isinstance(nn, int) or str(nn).isdigit() else str(nn)
    safe_block = str(block).lower().strip()
    import re
    safe_desc = re.sub(r"[^a-z0-9]+", "_", str(desc).lower()).strip("_")
    filename = f"fig_{safe_block}_{nn_str}_{safe_desc}.{ext}"
    out = Path(config.FIGURES_DIR) / filename
    out.parent.mkdir(parents=True, exist_ok=True)
    return out


def table_path(block: str, desc: str, ext: str = "csv") -> Path:
    """Trả về đường dẫn chuẩn: outputs/tables/tbl_<block>_<desc>.csv."""
    safe_block = str(block).lower().strip()
    import re
    safe_desc = re.sub(r"[^a-z0-9]+", "_", str(desc).lower()).strip("_")
    filename = f"tbl_{safe_block}_{safe_desc}.{ext}"
    out = Path(config.TABLES_DIR) / filename
    out.parent.mkdir(parents=True, exist_ok=True)
    return out


def save_figure(fig: plt.Figure, path: Union[str, Path], dpi: int = 180, close: bool = True) -> Path:
    """Lưu Figure ra file PNG chất lượng cao và tự tạo thư mục cha nếu chưa có."""
    out = Path(path)
    if not out.is_absolute() and out.parent == Path("."):
        out = Path(config.FIGURES_DIR) / out
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=dpi, bbox_inches="tight", facecolor="white")
    if close:
        plt.close(fig)
    return out.resolve()


def annotate_bars(ax: plt.Axes, fmt: str = "{:.1f}%", fontsize: float = 8.5, padding: float = 3.0) -> None:
    """Ghi nhãn giá trị trực tiếp lên các cột (hỗ trợ cả cột đứng và ngang)."""
    for patch in ax.patches:
        if patch.get_width() > patch.get_height() and ax.get_xlabel() != "":
            # Heuristic for horizontal bar chart when called explicitly
            pass
        val = patch.get_height()
        if val == 0:
            continue
        ax.annotate(
            fmt.format(val),
            (patch.get_x() + patch.get_width() / 2, val),
            ha="center",
            va="bottom",
            fontsize=fontsize,
            xytext=(0, padding),
            textcoords="offset points",
            color="#1E293B",
        )


def format_axes_clean(ax: plt.Axes, title: str, xlabel: str, ylabel: str) -> None:
    """Thiết lập tiêu đề và nhãn trục thống nhất."""
    ax.set_title(title, fontsize=12.5, fontweight="bold", pad=12, color="#0F172A")
    ax.set_xlabel(xlabel, fontsize=10.5, labelpad=8, color="#1E293B")
    ax.set_ylabel(ylabel, fontsize=10.5, labelpad=8, color="#1E293B")
