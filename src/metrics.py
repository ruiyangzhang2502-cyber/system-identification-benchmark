"""参数误差指标与结果表格导出。"""

from __future__ import annotations

import csv

import numpy as np

ALGORITHMS = ("RLS", "RML", "SG", "MISG")
ALGO_NAMES_CN = {
    "RLS": "递推最小二乘（RLS）",
    "RML": "递推极大似然（RML）",
    "SG": "递推随机梯度（SG）",
    "MISG": "多新息随机梯度（MISG）",
}


def error_norm_hist(theta_hist, theta_true):
    """参数误差范数序列 ||theta_hat(k) - theta_true||_2。"""
    return np.linalg.norm(theta_hist - np.asarray(theta_true), axis=1)


def summarize(theta_hist, theta_true, tail=1000):
    """末段参数均值与末段 RMS 误差范数。

    返回 dict: final（末段均值向量）, err_rms（末段 RMS）, err_hist（全序列）。
    """
    err = error_norm_hist(theta_hist, theta_true)
    return {
        "final": theta_hist[-tail:].mean(axis=0),
        "err_rms": float(np.sqrt(np.mean(err[-tail:] ** 2))),
        "err_hist": err,
    }


def write_final_estimates_csv(rows, path):
    """写最终估计表（长表）。缺失的噪声参数写作空字符串。"""
    fields = ["noise", "algorithm", "a1", "a2", "b1", "b2",
              "err_rms", "c1_hat", "d1_hat"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def write_settings_csv(settings, path):
    """写实验参数表（key-value 两列）。"""
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["parameter", "value"])
        for key, value in settings.items():
            writer.writerow([key, value])
