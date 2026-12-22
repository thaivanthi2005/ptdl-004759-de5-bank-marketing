"""Chạy toàn bộ Khối C (Trực quan hóa EDA) — sinh ≥ 8 biểu đồ thuộc ≥ 4 loại khác nhau."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from src import config, preprocess, viz


def main() -> None:
    viz.apply_style()
    df = pd.read_parquet(config.CLEAN_DATA_PATH)
    overall_rate = df["y"].mean() * 100
    print(f"Đọc {config.CLEAN_DATA_PATH}: shape={df.shape}, tỷ lệ yes chung={overall_rate:.2f}%")

    # =========================================================
    # Hình 1 (Bar chart): Phân bố mất cân bằng nhãn mục tiêu y
    # =========================================================
    fig, ax = plt.subplots(figsize=(6.8, 4.6))
    vc = df["y"].value_counts().sort_index()
    labels = ["no (0 — Không đăng ký)", "yes (1 — Có đăng ký)"]
    colors = [viz.PALETTE["no"], viz.PALETTE["yes"]]
    bars = ax.bar(labels, vc.values, color=colors, width=0.52)
    for rect, cnt in zip(bars, vc.values):
        pct = cnt / len(df) * 100
        ax.annotate(
            f"{cnt:,} ({pct:.1f}%)",
            (rect.get_x() + rect.get_width() / 2, cnt),
            ha="center", va="bottom", fontsize=10, fontweight="bold",
            xytext=(0, 5), textcoords="offset points",
        )
    ax.set_ylim(0, vc.max() * 1.18)
    viz.format_axes_clean(
        ax,
        "Phân bố nhãn mục tiêu y (mất cân bằng lớp nghiêm trọng)",
        "Kết quả đăng ký tiền gửi có kỳ hạn",
        "Số lượng khách hàng (bản ghi)",
    )
    fig.text(
        0.01, -0.05,
        f"Nhận xét: Lớp yes chỉ chiếm {overall_rate:.2f}% (tỷ lệ ~1:{vc[0]/vc[1]:.1f}), do đó KHÔNG dùng accuracy làm độ đo chính; ưu tiên PR-AUC, F1, Recall.",
        fontsize=9, color="#334155", style="italic",
    )
    viz.save_figure(fig, viz.figure_path("c", 1, "target_imbalance"))

    # =========================================================
    # Hình 2 (Horizontal Bar chart): Tỷ lệ đăng ký theo nghề nghiệp (job)
    # =========================================================
    job_stats = (
        df.groupby("job", as_index=False)
        .agg(total=("y", "count"), yes_count=("y", "sum"), rate=("y", "mean"))
    )
    job_stats["rate_pct"] = job_stats["rate"] * 100
    job_stats = job_stats.sort_values("rate_pct", ascending=True)
    job_stats.to_csv(viz.table_path("c", "rate_by_job"), index=False)

    fig, ax = plt.subplots(figsize=(9.5, 6.0))
    colors = [viz.PALETTE["yes"] if r >= overall_rate else viz.PALETTE["no"] for r in job_stats["rate_pct"]]
    bars = ax.barh(job_stats["job"], job_stats["rate_pct"], color=colors, height=0.68)
    ax.axvline(overall_rate, color="#1E293B", linestyle="--", linewidth=1.3, label=f"Trung bình toàn bộ ({overall_rate:.1f}%)")
    for rect, (_, row) in zip(bars, job_stats.iterrows()):
        ax.annotate(
            f"{row['rate_pct']:.1f}% (n={int(row['total']):,})",
            (rect.get_width(), rect.get_y() + rect.get_height() / 2),
            ha="left", va="center", fontsize=8.5, xytext=(5, 0), textcoords="offset points", color="#0F172A",
        )
    ax.set_xlim(0, job_stats["rate_pct"].max() * 1.28)
    ax.legend(loc="lower right")
    viz.format_axes_clean(
        ax,
        "Tỷ lệ đăng ký tiền gửi kỳ hạn theo nghề nghiệp (job)",
        "Tỷ lệ đăng ký yes (%)",
        "Nhóm nghề nghiệp",
    )
    fig.text(
        0.01, -0.04,
        "Nhận xét: student và retired dẫn đầu tỷ lệ đăng ký (>22%), trong khi blue-collar thấp nhất (~7.3%) dù có số lượng khách hàng lớn nhất.",
        fontsize=9, color="#334155", style="italic",
    )
    viz.save_figure(fig, viz.figure_path("c", 2, "rate_by_job"))

    # =========================================================
    # Hình 3 (Bar chart): Tỷ lệ đăng ký theo học vấn (education)
    # =========================================================
    edu_order = ["primary", "secondary", "tertiary", "unknown"]
    edu_stats = (
        df.groupby("education", as_index=False)
        .agg(total=("y", "count"), yes_count=("y", "sum"), rate=("y", "mean"))
    )
    edu_stats["rate_pct"] = edu_stats["rate"] * 100
    edu_stats["order"] = edu_stats["education"].map({k: i for i, k in enumerate(edu_order)})
    edu_stats = edu_stats.sort_values("order").drop(columns="order")
    edu_stats.to_csv(viz.table_path("c", "rate_by_education"), index=False)

    fig, ax = plt.subplots(figsize=(8.0, 5.0))
    bars = ax.bar(edu_stats["education"], edu_stats["rate_pct"], color=[viz.PALETTE["no"], viz.PALETTE["primary"], viz.PALETTE["yes"], viz.PALETTE["neutral"]], width=0.55)
    ax.axhline(overall_rate, color="#1E293B", linestyle="--", linewidth=1.3, label=f"Trung bình ({overall_rate:.1f}%)")
    for rect, (_, row) in zip(bars, edu_stats.iterrows()):
        ax.annotate(
            f"{row['rate_pct']:.1f}%\n(n={int(row['total']):,})",
            (rect.get_x() + rect.get_width() / 2, rect.get_height()),
            ha="center", va="bottom", fontsize=9, xytext=(0, 4), textcoords="offset points",
        )
    ax.set_ylim(0, edu_stats["rate_pct"].max() * 1.28)
    ax.legend(loc="upper left")
    viz.format_axes_clean(
        ax,
        "Tỷ lệ đăng ký tiền gửi kỳ hạn theo trình độ học vấn (education)",
        "Trình độ học vấn",
        "Tỷ lệ đăng ký yes (%)",
    )
    fig.text(
        0.01, -0.05,
        "Nhận xét: Tỷ lệ đăng ký tăng đều theo trình độ học vấn (primary 8.6% → secondary 10.6% → tertiary 15.0%); nhóm unknown ở mức trung bình cao.",
        fontsize=9, color="#334155", style="italic",
    )
    viz.save_figure(fig, viz.figure_path("c", 3, "rate_by_education"))

    # =========================================================
    # Hình 4 (Combo Bar + Line): Số lượng gọi và tỷ lệ đăng ký theo tháng
    # =========================================================
    m_stats = (
        df.groupby("month", as_index=False)
        .agg(total=("y", "count"), yes_count=("y", "sum"), rate=("y", "mean"))
    )
    m_stats["rate_pct"] = m_stats["rate"] * 100
    m_stats["order"] = m_stats["month"].map({m: i for i, m in enumerate(preprocess.MONTH_ORDER)})
    m_stats = m_stats.sort_values("order").drop(columns="order")
    m_stats.to_csv(viz.table_path("c", "rate_by_month"), index=False)

    fig, ax1 = plt.subplots(figsize=(10.2, 5.4))
    x = np.arange(len(m_stats))
    ax1.bar(x, m_stats["total"], color="#93C5FD", alpha=0.85, label="Tổng số liên hệ (cột)")
    ax1.set_ylabel("Số lượng liên hệ (bản ghi)", color=viz.PALETTE["primary"])
    ax1.set_xticks(x)
    ax1.set_xticklabels([m.capitalize() for m in m_stats["month"]])
    ax1.set_ylim(0, m_stats["total"].max() * 1.24)

    ax2 = ax1.twinx()
    ax2.spines["top"].set_visible(False)
    ax2.plot(x, m_stats["rate_pct"], color=viz.PALETTE["yes"], marker="o", linewidth=2.3, markersize=6, label="Tỷ lệ đăng ký yes (%)")
    ax2.axhline(overall_rate, color=viz.PALETTE["yes"], linestyle=":", linewidth=1.2, alpha=0.7, label=f"Trung bình ({overall_rate:.1f}%)")
    for xi, rp in zip(x, m_stats["rate_pct"]):
        ax2.annotate(f"{rp:.1f}%", (xi, rp), ha="center", va="bottom", fontsize=8, xytext=(0, 6), textcoords="offset points", color="#991B1B")
    ax2.set_ylabel("Tỷ lệ đăng ký yes (%)", color=viz.PALETTE["yes"])
    ax2.set_ylim(0, m_stats["rate_pct"].max() * 1.30)

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.01))
    ax1.set_title("Khối lượng liên hệ và tỷ lệ đăng ký theo tháng trong năm (month)", fontsize=12.5, fontweight="bold", pad=16)
    ax1.set_xlabel("Tháng liên hệ cuối")
    fig.text(
        0.01, -0.05,
        "Nhận xét: Có nghịch lý rõ rệt: các tháng cao điểm gọi (may–aug) tỷ lệ đăng ký thấp (~6–11%), còn mar, sep, oct, dec ít gọi nhưng tỷ lệ đạt 43–52%.",
        fontsize=9, color="#334155", style="italic",
    )
    viz.save_figure(fig, viz.figure_path("c", 4, "volume_and_rate_by_month"))

    # =========================================================
    # Hình 5 (Grouped / Comparison Bar): Tỷ lệ đăng ký theo kênh liên hệ & poutcome
    # =========================================================
    c_stats = (
        df.groupby("contact", as_index=False)
        .agg(total=("y", "count"), yes_count=("y", "sum"), rate=("y", "mean"))
    )
    c_stats["rate_pct"] = c_stats["rate"] * 100
    c_stats = c_stats.sort_values("rate_pct", ascending=False)
    c_stats.to_csv(viz.table_path("c", "rate_by_contact"), index=False)

    p_stats = (
        df.groupby("poutcome", as_index=False)
        .agg(total=("y", "count"), yes_count=("y", "sum"), rate=("y", "mean"))
    )
    p_stats["rate_pct"] = p_stats["rate"] * 100
    p_stats = p_stats.sort_values("rate_pct", ascending=False)
    p_stats.to_csv(viz.table_path("c", "rate_by_poutcome"), index=False)

    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.9))
    for ax, st, col_name, title_sub in [
        (axes[0], c_stats, "contact", "Theo kênh liên hệ (contact)"),
        (axes[1], p_stats, "poutcome", "Theo kết quả chiến dịch trước (poutcome)"),
    ]:
        bar_colors = [viz.PALETTE["yes"] if r >= overall_rate else viz.PALETTE["no"] for r in st["rate_pct"]]
        bars = ax.bar(st[col_name], st["rate_pct"], color=bar_colors, width=0.55)
        ax.axhline(overall_rate, color="#1E293B", linestyle="--", linewidth=1.2, label=f"TB ({overall_rate:.1f}%)")
        for rect, (_, row) in zip(bars, st.iterrows()):
            ax.annotate(
                f"{row['rate_pct']:.1f}%\n(n={int(row['total']):,})",
                (rect.get_x() + rect.get_width() / 2, rect.get_height()),
                ha="center", va="bottom", fontsize=8.5, xytext=(0, 4), textcoords="offset points",
            )
        ax.set_ylim(0, st["rate_pct"].max() * 1.28)
        ax.legend(loc="upper right")
        viz.format_axes_clean(ax, title_sub, col_name, "Tỷ lệ đăng ký yes (%)")

    fig.suptitle("So sánh tỷ lệ đăng ký theo kênh liên hệ và kết quả chiến dịch trước", fontsize=13.5, fontweight="bold")
    plt.tight_layout(rect=[0, 0.03, 1, 0.94])
    fig.text(
        0.01, -0.02,
        "Nhận xét: Kênh cellular (14.9%) hiệu quả gấp ~3.6 lần unknown (4.1%); khách có poutcome=success đạt tỷ lệ đăng ký áp đảo (~64.7%).",
        fontsize=9, color="#334155", style="italic",
    )
    viz.save_figure(fig, viz.figure_path("c", 5, "rate_by_contact_poutcome"))

    # =========================================================
    # Hình 6 (Histogram overlay): Phân bố độ tuổi (age) theo nhãn y
    # =========================================================
    fig, ax = plt.subplots(figsize=(9.5, 5.1))
    age_no = df.loc[df["y"] == 0, "age"]
    age_yes = df.loc[df["y"] == 1, "age"]
    bins = np.arange(18, 96, 3)
    ax.hist(age_no, bins=bins, density=True, alpha=0.55, color=viz.PALETTE["no"], edgecolor="white", label=f"y=no (n={len(age_no):,}, median={age_no.median():.0f})")
    ax.hist(age_yes, bins=bins, density=True, alpha=0.55, color=viz.PALETTE["yes"], edgecolor="white", label=f"y=yes (n={len(age_yes):,}, median={age_yes.median():.0f})")
    ax.axvline(age_no.median(), color=viz.PALETTE["no"], linestyle="--", linewidth=1.6)
    ax.axvline(age_yes.median(), color=viz.PALETTE["yes"], linestyle="--", linewidth=1.6)
    ax.legend(loc="upper right")
    viz.format_axes_clean(
        ax,
        "Phân bố độ tuổi khách hàng (age) theo nhãn đăng ký y (mật độ xác suất)",
        "Độ tuổi (năm)",
        "Mật độ xác suất (Density)",
    )
    fig.text(
        0.01, -0.05,
        "Nhận xét: Hai nhóm có trung vị gần nhau, nhưng lớp yes tập trung rõ hơn ở hai đầu phân bố: người trẻ (<30 tuổi) và người lớn tuổi (≥60 tuổi).",
        fontsize=9, color="#334155", style="italic",
    )
    viz.save_figure(fig, viz.figure_path("c", 6, "age_distribution_by_y"))

    # =========================================================
    # Hình 7 (Boxplot + Histogram symlog): Phân bố số dư (balance) theo nhãn y
    # =========================================================
    fig, axes = plt.subplots(1, 2, figsize=(11.6, 5.0))
    bal_no = df.loc[df["y"] == 0, "balance"]
    bal_yes = df.loc[df["y"] == 1, "balance"]

    # Subplot trái: Histogram với thang symlog (trục X)
    ax_h = axes[0]
    sym_edges = np.unique(np.concatenate([
        -np.geomspace(10000, 100, 8),
        np.array([-50, 0, 50]),
        np.geomspace(100, 100000, 14),
    ]))
    ax_h.hist(bal_no, bins=sym_edges, density=False, alpha=0.55, color=viz.PALETTE["no"], label="y=no")
    ax_h.hist(bal_yes, bins=sym_edges, density=False, alpha=0.65, color=viz.PALETTE["yes"], label="y=yes")
    ax_h.set_xscale("symlog", linthresh=100)
    ax_h.legend(loc="upper left")
    viz.format_axes_clean(ax_h, "Histogram số dư theo thang symlog", "Số dư tài khoản (EUR, thang symlog)", "Số lượng khách hàng")

    # Subplot phải: Boxplot cắt hiển thị phân vị 1%–99%
    ax_b = axes[1]
    bp = ax_b.boxplot(
        [bal_no, bal_yes],
        tick_labels=[f"y=no\n(median={bal_no.median():.0f}€)", f"y=yes\n(median={bal_yes.median():.0f}€)"],
        patch_artist=True,
        showfliers=False,
        medianprops=dict(color="#0F172A", linewidth=2),
    )
    bp["boxes"][0].set_facecolor(viz.PALETTE["no"])
    bp["boxes"][0].set_alpha(0.75)
    bp["boxes"][1].set_facecolor(viz.PALETTE["yes"])
    bp["boxes"][1].set_alpha(0.75)
    viz.format_axes_clean(ax_b, "Boxplot số dư (ẩn outliers để dễ so sánh)", "Nhãn mục tiêu y", "Số dư tài khoản (EUR)")

    fig.suptitle("Phân bố số dư tài khoản trung bình năm (balance) theo nhãn y", fontsize=13.5, fontweight="bold")
    plt.tight_layout(rect=[0, 0.03, 1, 0.94])
    fig.text(
        0.01, -0.02,
        f"Nhận xét: balance có 3.766 giá trị âm và 3.514 giá trị 0 nên dùng thang symlog. Nhóm y=yes có số dư trung vị cao hơn hẳn ({bal_yes.median():.0f}€ so với {bal_no.median():.0f}€).",
        fontsize=9, color="#334155", style="italic",
    )
    viz.save_figure(fig, viz.figure_path("c", 7, "balance_symlog_by_y"))

    # =========================================================
    # Hình 8 (Heatmap): Ma trận tương quan Pearson các biến số
    # =========================================================
    corr_cols = ["age", "balance", "day", "duration", "campaign", "pdays", "previous", "was_contacted_before", "y"]
    corr_mat = df[corr_cols].corr(method="pearson")
    corr_mat.round(4).to_csv(viz.table_path("c", "corr_pearson"))

    fig, ax = plt.subplots(figsize=(8.8, 7.2))
    im = ax.imshow(corr_mat.values, cmap="coolwarm", vmin=-1, vmax=1, aspect="auto")
    ax.set_xticks(np.arange(len(corr_cols)))
    ax.set_yticks(np.arange(len(corr_cols)))
    ax.set_xticklabels(corr_cols, rotation=35, ha="right")
    ax.set_yticklabels(corr_cols)
    ax.grid(False)
    for i in range(len(corr_cols)):
        for j in range(len(corr_cols)):
            val = corr_mat.values[i, j]
            txt_color = "white" if abs(val) > 0.52 else "#0F172A"
            ax.text(j, i, f"{val:.2f}", ha="center", va="center", fontsize=8.5, color=txt_color, fontweight="medium")
    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cbar.set_label("Hệ số tương quan Pearson (r)")
    ax.set_title("Ma trận tương quan Pearson giữa các biến số (lưu ý: duration CHỈ để minh họa rò rỉ)", fontsize=12, fontweight="bold", pad=12)
    fig.text(
        0.01, -0.04,
        "Nhận xét: duration tương quan mạnh nhất với y (r ≈ 0.39) — chứng minh nếu đưa vào mô hình sẽ gây rò rỉ nghiêm trọng. was_contacted_before & pdays liên hệ chặt với nhau.",
        fontsize=9, color="#334155", style="italic",
    )
    viz.save_figure(fig, viz.figure_path("c", 8, "correlation_heatmap"))

    # =========================================================
    # Hình 9 (Line plot): Tỷ lệ đăng ký theo số lần gọi trong chiến dịch (campaign)
    # =========================================================
    df_camp = df.copy()
    df_camp["camp_bin"] = df_camp["campaign"].clip(upper=10)
    camp_stats = (
        df_camp.groupby("camp_bin", as_index=False)
        .agg(total=("y", "count"), yes_count=("y", "sum"), rate=("y", "mean"))
    )
    camp_stats["rate_pct"] = camp_stats["rate"] * 100
    camp_stats.to_csv(viz.table_path("c", "rate_by_campaign"), index=False)

    fig, ax = plt.subplots(figsize=(9.0, 4.9))
    labels_c = [str(int(v)) if v < 10 else "10+" for v in camp_stats["camp_bin"]]
    ax.plot(labels_c, camp_stats["rate_pct"], marker="o", linewidth=2.4, markersize=7, color=viz.PALETTE["yes"], label="Tỷ lệ đăng ký yes (%)")
    ax.fill_between(range(len(labels_c)), camp_stats["rate_pct"], alpha=0.14, color=viz.PALETTE["yes"])
    ax.axhline(overall_rate, color="#1E293B", linestyle="--", linewidth=1.2, label=f"Trung bình ({overall_rate:.1f}%)")
    for i, (_, row) in enumerate(camp_stats.iterrows()):
        ax.annotate(f"{row['rate_pct']:.1f}%", (i, row["rate_pct"]), ha="center", va="bottom", fontsize=8.5, xytext=(0, 6), textcoords="offset points")
    ax.set_ylim(0, camp_stats["rate_pct"].max() * 1.25)
    ax.legend(loc="upper right")
    viz.format_axes_clean(
        ax,
        "Tỷ lệ đăng ký giảm mạnh khi số lần gọi (campaign) tăng",
        "Số lần liên hệ trong chiến dịch hiện tại (gộp 10+)",
        "Tỷ lệ đăng ký yes (%)",
    )
    fig.text(
        0.01, -0.05,
        "Nhận xét: Khách chỉ gọi 1 lần đạt tỷ lệ cao nhất (~14.6%), gọi từ 5 lần trở lên tỷ lệ giảm dưới 8% — gọi lặp lại nhiều gây lãng phí chi phí tiếp thị.",
        fontsize=9, color="#334155", style="italic",
    )
    viz.save_figure(fig, viz.figure_path("c", 9, "rate_by_campaign"))

    print("=== HOÀN TẤT KHỐI C: Đã sinh 9 biểu đồ EDA thuộc 5 loại khác nhau ===")


if __name__ == "__main__":
    main()
