"""Dark-mode Pareto frontier visualization for perceptual & aesthetic compression."""

from __future__ import annotations

from pathlib import Path

from aesthetic_compress_probe.core import PERCEPTUAL_8BIT_LIMIT, AestheticReport


def render_pareto_chart(report: AestheticReport, out_path: Path) -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    bg = "#0b0f17"
    panel = "#111827"
    grid_col = "#1f2937"
    text_col = "#e5e7eb"
    muted = "#9ca3af"
    cyan = "#22d3ee"
    emerald = "#34d399"
    rose = "#fb7185"
    amber = "#f59e0b"

    xs = [p.compression_x for p in report.points]
    max_errs = [p.max_abs_err for p in report.points]
    saliency = [p.saliency_retention for p in report.points]
    lossless_flags = [p.within_8bit_lossless for p in report.points]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 5.4), dpi=160)
    fig.patch.set_facecolor(bg)

    for ax in (ax1, ax2):
        ax.set_facecolor(panel)
        ax.set_xscale("log")
        ax.grid(True, which="both", color=grid_col, lw=0.75, alpha=0.85)
        ax.tick_params(colors=muted, labelsize=9.2)
        for sp in ax.spines.values():
            sp.set_color("#334155")

    ax1.semilogy(xs, max_errs, color=cyan, lw=2.4, zorder=3, label="Max Pixel Error (L-inf)")
    ax1.axhline(PERCEPTUAL_8BIT_LIMIT, color=rose, lw=1.8, ls="--", label="8-bit Lossless Threshold (1/255 = 0.00392)")
    for x, y, ok in zip(xs, max_errs, lossless_flags):
        ax1.scatter([x], [y], color=emerald if ok else rose, s=68, zorder=5, edgecolors=bg, linewidths=1.0)

    ax1.set_xlabel("Spectral Compression Ratio (x)", color=text_col, fontsize=10.5)
    ax1.set_ylabel("Max Absolute Pixel Error", color=text_col, fontsize=10.5)
    ax1.set_title("Perceptual Lossless Frontier (< 1/255)", color="#f8fafc", fontsize=11.8, fontweight="bold", pad=10)
    if report.best_lossless_compression_x > 1.0:
        best_pt = next(p for p in report.points if p.compression_x == report.best_lossless_compression_x)
        ax1.annotate(
            f"Best 8-bit Lossless\n{best_pt.compression_x:.0f}x (PSNR {best_pt.psnr_db:.1f} dB)",
            xy=(best_pt.compression_x, best_pt.max_abs_err),
            xytext=(best_pt.compression_x * 0.25, best_pt.max_abs_err * 0.22),
            color=emerald,
            fontsize=8.8,
            fontweight="bold",
            arrowprops={"arrowstyle": "->", "color": emerald, "lw": 1.2},
        )
    leg1 = ax1.legend(loc="upper left", facecolor="#0f172a", edgecolor="#334155", labelcolor=text_col, fontsize=8.4)
    leg1.get_frame().set_alpha(0.92)

    ax2.plot(xs, saliency, color=amber, lw=2.4, marker="o", ms=6.2, label="Compositional Saliency Retention (%)")
    ax2.axhline(95.0, color=emerald, lw=1.4, ls=":", label="95% Aesthetic Structure Floor")
    ax2.set_ylim(max(50.0, min(saliency) - 8.0), 102.0)
    ax2.set_xlabel("Spectral Compression Ratio (x)", color=text_col, fontsize=10.5)
    ax2.set_ylabel("Gradient Saliency Retained (%)", color=text_col, fontsize=10.5)
    ax2.set_title(
        f"Aesthetic Focus Preservation (Base Score {report.baseline_focus_score})",
        color="#f8fafc",
        fontsize=11.8,
        fontweight="bold",
        pad=10,
    )
    leg2 = ax2.legend(loc="lower left", facecolor="#0f172a", edgecolor="#334155", labelcolor=text_col, fontsize=8.4)
    leg2.get_frame().set_alpha(0.92)

    fig.suptitle(
        f"Aesthetic & Perceptual Compression Pareto · {report.width}x{report.height}",
        color="#f8fafc",
        fontsize=13.2,
        fontweight="bold",
        y=0.98,
    )
    fig.text(
        0.985,
        0.015,
        "SiliconProbe Lab · aesthetic-compress-probe (MIT)",
        ha="right",
        color="#64748b",
        fontsize=8.5,
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout(rect=(0, 0.03, 1, 0.93))
    fig.savefig(out_path, facecolor=bg, dpi=160)
    plt.close(fig)
    return out_path
