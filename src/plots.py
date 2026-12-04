"""对比图绘制：中文标签，同时输出 PDF 矢量图与 PNG 预览。"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from .config import THETA_TRUE

ALGO_ORDER = ("RLS", "RML", "SG", "MISG")
COLORS = {
    "RLS": "#0072B2",
    "RML": "#009E73",
    "SG": "#D55E00",
    "MISG": "#CC79A7",
}
CASE_CN = {"AR": "AR 噪声", "MA": "MA 噪声", "ARMA": "ARMA 噪声"}
PARAM_LABELS = (r"$a_1$", r"$a_2$", r"$b_1$", r"$b_2$")


def setup_style():
    """设置中文字体与统一绘图风格。"""
    from matplotlib import font_manager

    names = {f.name for f in font_manager.fontManager.ttflist}
    cjk = next((name for name in ("Microsoft YaHei", "SimHei",
                                  "Noto Sans CJK SC") if name in names), None)
    sans = ([cjk] if cjk else []) + ["DejaVu Sans"]
    plt.rcParams.update({
        "font.sans-serif": sans,
        "axes.unicode_minus": False,
        "font.size": 9.5,
        "axes.labelsize": 9.5,
        "axes.titlesize": 10,
        "legend.fontsize": 8,
        "xtick.labelsize": 8.5,
        "ytick.labelsize": 8.5,
        "figure.dpi": 150,
        "savefig.bbox": "tight",
    })


def _save(fig, path_base):
    path_base = Path(path_base)
    fig.savefig(path_base.with_suffix(".pdf"))
    fig.savefig(path_base.with_suffix(".png"), dpi=170)
    plt.close(fig)


def plot_data_example(u, y, path_base, n_show=800):
    """输入输出数据示例（前 n_show 点）。"""
    fig, axes = plt.subplots(2, 1, figsize=(6.8, 3.2), sharex=True)
    k = np.arange(n_show)
    axes[0].plot(k, u[:n_show], lw=0.7, color="#444444")
    axes[0].set_ylabel("输入 u(k)")
    axes[1].plot(k, y[:n_show], lw=0.7, color="#0072B2")
    axes[1].set_ylabel("输出 y(k)")
    axes[1].set_xlabel("采样时刻 k")
    fig.align_ylabels(axes)
    fig.tight_layout()
    _save(fig, path_base)


def plot_trajectories(case, results_case, path_base):
    """某噪声场景下四个算法的参数估计轨迹（2×2 面板）。

    纵轴范围按 k >= 200 的数据设定，避免初始暂态压缩稳态差异。
    """
    fig, axes = plt.subplots(2, 2, figsize=(7.0, 4.4), sharex=True)
    for idx, ax in enumerate(axes.flat):
        ax.axhline(THETA_TRUE[idx], color="black", ls="--", lw=0.9,
                   label="真值")
        series = []
        for algo in ALGO_ORDER:
            hist = results_case[algo]["hist"]
            ax.plot(hist[:, idx], color=COLORS[algo], lw=1.0, label=algo)
            series.append(hist[200:, idx])
        lo = min(s.min() for s in series + [np.array([THETA_TRUE[idx]])])
        hi = max(s.max() for s in series + [np.array([THETA_TRUE[idx]])])
        pad = 0.08 * (hi - lo + 1e-9)
        ax.set_ylim(lo - pad, hi + pad)
        ax.set_title(PARAM_LABELS[idx])
        ax.grid(alpha=0.3, ls=":")
    for ax in axes[-1]:
        ax.set_xlabel("采样时刻 k")
    for ax in axes[:, 0]:
        ax.set_ylabel("估计值")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=5,
               frameon=False, bbox_to_anchor=(0.5, 1.03))
    fig.suptitle(f"{CASE_CN[case]}场景", y=1.09, fontsize=11)
    fig.tight_layout()
    _save(fig, path_base)


def plot_error_norms(results, path_base):
    """三种噪声场景下的参数误差范数曲线（对数坐标，3 面板）。"""
    fig, axes = plt.subplots(1, 3, figsize=(7.4, 2.6))
    for ax, case in zip(axes, ("AR", "MA", "ARMA")):
        for algo in ALGO_ORDER:
            err = np.maximum(results[case][algo]["err_hist"], 1e-6)
            ax.semilogy(err, color=COLORS[algo], lw=0.9, label=algo)
        ax.set_title(CASE_CN[case] + "场景")
        ax.set_xlabel("采样时刻 k")
        ax.grid(alpha=0.3, ls=":", which="both")
    axes[0].set_ylabel(r"$\|\hat{\theta}(k)-\theta\|_2$")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=4,
               frameon=False, bbox_to_anchor=(0.5, 1.04))
    fig.tight_layout()
    _save(fig, path_base)


def plot_final_bars(summary, path_base):
    """末段 RMS 误差柱状图（噪声场景 × 算法）。"""
    cases = ("AR", "MA", "ARMA")
    x = np.arange(len(cases))
    width = 0.19
    fig, ax = plt.subplots(figsize=(6.0, 3.0))
    for i, algo in enumerate(ALGO_ORDER):
        vals = [summary["results"][c][algo]["err_rms"] for c in cases]
        pos = x + (i - 1.5) * width
        bars = ax.bar(pos, vals, width * 0.9, color=COLORS[algo],
                      label=algo)
        for rect, value in zip(bars, vals):
            ax.annotate(f"{value:.3f}",
                        (rect.get_x() + rect.get_width() / 2, value),
                        xytext=(0, 2), textcoords="offset points",
                        ha="center", fontsize=6.2)
    ax.set_yscale("log")
    ax.set_ylim(top=ax.get_ylim()[1] * 1.6)
    ax.set_xticks(x)
    ax.set_xticklabels([CASE_CN[c] + "场景" for c in cases])
    ax.set_ylabel("末段 RMS 参数误差范数")
    handles, labels = ax.get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=4,
               frameon=False, bbox_to_anchor=(0.5, 1.04))
    ax.grid(axis="y", alpha=0.3, ls=":")
    fig.tight_layout()
    _save(fig, path_base)
