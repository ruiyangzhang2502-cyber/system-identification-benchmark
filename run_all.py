"""一键运行系统辨识对比实验，生成图表、数据表格与 PDF 报告。

用法:
    python run_all.py                # 运行实验并生成 PDF 报告
    python run_all.py --skip-report  # 只运行实验、输出图表与表格
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

from src import algorithms, metrics, plots
from src.config import (MISG_P, N_SAMPLES, NOISE_CASES, NOISE_COEF,
                        RLS_P0, RML_CLAMP, RML_P0, RML_P_NOISE0, RML_WARMUP,
                        SEED, SIGMA_E, TAIL, THETA_TRUE)
from src.report import build_report
from src.simulation import simulate

ROOT = Path(__file__).resolve().parent
FIG_DIR = ROOT / "results" / "figures"
TAB_DIR = ROOT / "results" / "tables"


def run_experiments():
    """三种噪声场景 × 四种算法，返回结果、汇总、表格行与示例数据。"""
    results = {}
    rows = []
    rml_noise = {}
    example = None

    for case in NOISE_CASES:
        u, e, w, y = simulate(case, n=N_SAMPLES, seed=SEED,
                              sigma_e=SIGMA_E, coef=NOISE_COEF)
        if case == "ARMA":
            example = (u.copy(), y.copy())

        hist_rml, noise_hist = algorithms.rml(
            y, u, noise_model=case, p0=RML_P0,
            p_noise0=RML_P_NOISE0, clamp=RML_CLAMP,
            warmup=RML_WARMUP)
        hist = {
            "RLS": algorithms.rls(y, u, p0=RLS_P0),
            "RML": hist_rml,
            "SG": algorithms.sg(y, u),
            "MISG": algorithms.misg(y, u, p=MISG_P),
        }

        c1_tail = float(noise_hist[-TAIL:, 0].mean())
        d1_tail = float(noise_hist[-TAIL:, 1].mean())
        rml_noise[case] = {
            "c1": None if case == "AR" else c1_tail,
            "d1": None if case == "MA" else d1_tail,
        }

        results[case] = {}
        for algo in metrics.ALGORITHMS:
            summ = metrics.summarize(hist[algo], THETA_TRUE, tail=TAIL)
            results[case][algo] = {
                "hist": hist[algo],
                "err_hist": summ["err_hist"],
                "final": summ["final"],
                "err_rms": summ["err_rms"],
            }
            rows.append({
                "noise": case,
                "algorithm": algo,
                "a1": float(summ["final"][0]),
                "a2": float(summ["final"][1]),
                "b1": float(summ["final"][2]),
                "b2": float(summ["final"][3]),
                "err_rms": summ["err_rms"],
                "c1_hat": (rml_noise[case]["c1"]
                           if algo == "RML"
                           and rml_noise[case]["c1"] is not None else ""),
                "d1_hat": (rml_noise[case]["d1"]
                           if algo == "RML"
                           and rml_noise[case]["d1"] is not None else ""),
            })

    settings = {
        "N": N_SAMPLES,
        "sigma_e": SIGMA_E,
        "seed": SEED,
        "noise_coef": NOISE_COEF,
        "misg_p": MISG_P,
        "rls_p0": RLS_P0,
        "rml_p0": RML_P0,
        "rml_p_noise0": RML_P_NOISE0,
        "rml_warmup": RML_WARMUP,
        "tail": TAIL,
        "theta_true": list(THETA_TRUE),
    }
    summary = {
        "settings": settings,
        "results": {
            case: {
                algo: {
                    "final": {
                        name: float(value) for name, value in
                        zip(("a1", "a2", "b1", "b2"),
                            results[case][algo]["final"])
                    },
                    "err_rms": results[case][algo]["err_rms"],
                }
                for algo in metrics.ALGORITHMS
            }
            for case in NOISE_CASES
        },
        "rml_noise": rml_noise,
    }
    return results, summary, rows, example


def save_outputs(results, summary, rows):
    """保存 CSV、JSON 与参数历史。"""
    TAB_DIR.mkdir(parents=True, exist_ok=True)
    (TAB_DIR / "results.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2),
        encoding="utf-8")
    metrics.write_final_estimates_csv(rows, TAB_DIR / "final_estimates.csv")
    metrics.write_settings_csv(summary["settings"],
                               TAB_DIR / "settings.csv")
    np.savez_compressed(
        TAB_DIR / "estimate_histories.npz",
        **{f"{case}_{algo}": results[case][algo]["hist"]
           for case in NOISE_CASES for algo in metrics.ALGORITHMS},
    )


def make_plots(results, summary, example):
    """生成全部对比图（PDF + PNG）。"""
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    plots.setup_style()
    u_ex, y_ex = example
    plots.plot_data_example(u_ex, y_ex, FIG_DIR / "fig1_data_example")
    for idx, case in enumerate(NOISE_CASES, start=2):
        plots.plot_trajectories(case, results[case],
                                FIG_DIR / f"fig{idx}_traj_{case}")
    plots.plot_error_norms(results, FIG_DIR / "fig5_error_norms")
    plots.plot_final_bars(summary, FIG_DIR / "fig6_final_error_rms")


def print_summary(summary):
    """控制台打印末段估计与误差指标。"""
    print("\n末段参数估计（真值 a1=-1.5, a2=0.7, b1=1.0, b2=0.5）")
    print(f"{'场景':<6}{'算法':<6}{'a1':>9}{'a2':>9}{'b1':>9}"
          f"{'b2':>9}{'RMS':>10}")
    for case in NOISE_CASES:
        for algo in metrics.ALGORITHMS:
            entry = summary["results"][case][algo]
            final = entry["final"]
            print(f"{case:<6}{algo:<6}{final['a1']:>9.4f}"
                  f"{final['a2']:>9.4f}{final['b1']:>9.4f}"
                  f"{final['b2']:>9.4f}{entry['err_rms']:>10.4f}")
    print("\nRML 噪声参数估计（末段均值）：")
    for case in NOISE_CASES:
        nn = summary["rml_noise"][case]
        c_text = f"{nn['c1']:.4f}" if nn["c1"] is not None else "—"
        d_text = f"{nn['d1']:.4f}" if nn["d1"] is not None else "—"
        print(f"  {case:<5} c1={c_text:<10} d1={d_text}")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="系统辨识对比实验")
    parser.add_argument("--skip-report", action="store_true",
                        help="跳过 PDF 报告编译")
    args = parser.parse_args()

    results, summary, rows, example = run_experiments()
    save_outputs(results, summary, rows)
    make_plots(results, summary, example)
    print_summary(summary)

    if not args.skip_report:
        pdf = build_report()
        print(f"\nPDF 报告: {pdf}")
    print(f"图表目录: {FIG_DIR}")
    print(f"表格目录: {TAB_DIR}")


if __name__ == "__main__":
    main()
