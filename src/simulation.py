"""二阶 ARX 真值系统仿真：AR / MA / ARMA 有色噪声场景。"""

from __future__ import annotations

import numpy as np

from .config import NOISE_COEF, SEED, SIGMA_E, THETA_TRUE

A_TRUE = THETA_TRUE[:2]  # (a1, a2)
B_TRUE = THETA_TRUE[2:]  # (b1, b2)


def make_noise(e, kind, coef=NOISE_COEF):
    """由白噪声序列 e 生成有色噪声 w。

    kind 取值:
        "AR"   : w(k) = coef*w(k-1) + e(k)                  w = e/(1-coef z^-1)
        "MA"   : w(k) = e(k) + coef*e(k-1)                  w = (1+coef z^-1) e
        "ARMA" : w(k) = coef*w(k-1) + e(k) + coef*e(k-1)
    """
    n = len(e)
    w = np.zeros(n)
    for k in range(n):
        prev_w = w[k - 1] if k >= 1 else 0.0
        prev_e = e[k - 1] if k >= 1 else 0.0
        if kind == "AR":
            w[k] = coef * prev_w + e[k]
        elif kind == "MA":
            w[k] = e[k] + coef * prev_e
        elif kind == "ARMA":
            w[k] = coef * prev_w + e[k] + coef * prev_e
        else:
            raise ValueError(f"未知噪声类型: {kind}")
    return w


def simulate_from_arrays(u, w):
    """按真值系统递推输出 y(k) = -a1 y(k-1) - a2 y(k-2) + b1 u(k-1)
    + b2 u(k-2) + w(k)，初值取零。"""
    n = len(u)
    y = np.zeros(n)
    a1, a2 = A_TRUE
    b1, b2 = B_TRUE
    for k in range(n):
        acc = w[k]
        if k >= 1:
            acc += -a1 * y[k - 1] + b1 * u[k - 1]
        if k >= 2:
            acc += -a2 * y[k - 2] + b2 * u[k - 2]
        y[k] = acc
    return y


def simulate(kind, n=10000, seed=SEED, sigma_e=SIGMA_E, coef=NOISE_COEF):
    """一次完整仿真，返回 (u, e, w, y)。

    相同 seed 下各噪声场景共用同一组 u 与 e，保证算法间公平对比。
    """
    rng = np.random.default_rng(seed)
    u = rng.standard_normal(n)
    e = sigma_e * rng.standard_normal(n)
    w = make_noise(e, kind, coef)
    y = simulate_from_arrays(u, w)
    return u, e, w, y
